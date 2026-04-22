"""
Script para extrair dados das tabelas do MySQL
e preparar artefatos de ingestão bronze para o pipeline GCP.
"""

import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
import mysql.connector
from mysql.connector import Error

# Configurar encoding UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configurações de conexão MySQL
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', '3306')),
    'database': os.getenv('MYSQL_DB', 'crm_db'),
    'user': os.getenv('MYSQL_USER', 'mysql'),
    'password': os.getenv('MYSQL_PASSWORD', 'mysql')
}

# Configurações de extração
OUTPUT_DIR = os.getenv('EXTRACT_OUTPUT_DIR', 'extracted_data')
EXTRACT_FORMATS = [
    fmt.strip().lower()
    for fmt in os.getenv('EXTRACT_FORMATS', 'csv,json').split(',')
    if fmt.strip()
]
RUN_TIMESTAMP = datetime.now(timezone.utc)
RUN_ID = RUN_TIMESTAMP.strftime('%Y%m%dT%H%M%SZ')
RUN_OUTPUT_DIR = os.path.join(OUTPUT_DIR, f"mysql_{RUN_ID}")
AVAILABLE_FORMATS = {'csv', 'json'}


def ensure_directory(path):
    """Cria diretório se não existir."""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"[OK] Diretório '{path}' criado")


def create_output_directories():
    """Cria estrutura de saída da execução."""
    ensure_directory(OUTPUT_DIR)
    ensure_directory(RUN_OUTPUT_DIR)


def connect_to_database():
    """Conecta ao banco de dados MySQL."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        print("[OK] Conectado ao banco de dados MySQL")
        return conn
    except Error as e:
        print(f"[ERRO] Erro ao conectar ao banco de dados: {e}")
        return None


def get_table_names(conn):
    """Obtém a lista de tabelas do banco."""
    query = "SHOW TABLES"
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        tables = [table[0] for table in cursor.fetchall()]
        cursor.close()
        print(f"[OK] Tabelas encontradas: {', '.join(tables)}")
        return tables
    except Error as e:
        print(f"[ERRO] Erro ao obter lista de tabelas: {e}")
        return []


def read_table_data(conn, table_name):
    """Extrai todos os dados de uma tabela."""
    query = f"SELECT * FROM {table_name}"
    return pd.read_sql_query(query, conn)


def serialize_dataframe_for_json(df):
    """Converte tipos de data/hora para string antes de exportar JSON."""
    serialized_df = df.copy()
    datetime_columns = serialized_df.select_dtypes(include=['datetime64']).columns
    for col in datetime_columns:
        serialized_df[col] = serialized_df[col].astype(str)
    return serialized_df


def build_table_output_paths(table_name):
    """Monta caminhos dos artefatos por tabela."""
    table_dir = os.path.join(RUN_OUTPUT_DIR, table_name)
    ensure_directory(table_dir)

    return {
        'table_dir': table_dir,
        'csv': os.path.join(table_dir, f'{table_name}.csv'),
        'json': os.path.join(table_dir, f'{table_name}.json'),
        'metadata': os.path.join(table_dir, 'metadata.json')
    }


def write_table_metadata(paths, metadata):
    """Salva metadados da tabela extraída."""
    with open(paths['metadata'], 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)


def export_table_data(df, table_name, paths):
    """Exporta dados da tabela nos formatos configurados."""
    exported_files = []

    if 'csv' in EXTRACT_FORMATS:
        df.to_csv(paths['csv'], index=False, encoding='utf-8')
        exported_files.append(paths['csv'])

    if 'json' in EXTRACT_FORMATS:
        json_df = serialize_dataframe_for_json(df)
        json_df.to_json(paths['json'], orient='records', indent=2, force_ascii=False)
        exported_files.append(paths['json'])

    print(
        f"[OK] Tabela '{table_name}': {len(df)} registros exportados "
        f"em {', '.join(EXTRACT_FORMATS)}"
    )
    return exported_files


def get_table_statistics(conn, table_name):
    """Obtém estatísticas e esquema da tabela."""
    try:
        # Contagem de registros
        count_query = f"SELECT COUNT(*) as total FROM {table_name}"
        cursor = conn.cursor()
        cursor.execute(count_query)
        total = cursor.fetchone()[0]
        cursor.close()

        # Esquema da tabela
        columns_query = f"""
            SELECT COLUMN_NAME, DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = '{DB_CONFIG['database']}'
            AND TABLE_NAME = '{table_name}'
            ORDER BY ORDINAL_POSITION
        """
        columns_df = pd.read_sql_query(columns_query, conn)

        return {
            'table': table_name,
            'total_records': int(total),
            'columns': columns_df.to_dict('records')
        }
    except Error as e:
        print(f"[ERRO] Erro ao obter estatísticas da tabela '{table_name}': {e}")
        return None


def validate_formats():
    """Valida formatos solicitados para a extração."""
    invalid_formats = sorted(set(EXTRACT_FORMATS) - AVAILABLE_FORMATS)
    if invalid_formats:
        raise ValueError(
            f"Formatos inválidos: {', '.join(invalid_formats)}. "
            f"Use apenas: {', '.join(sorted(AVAILABLE_FORMATS))}"
        )


def main():
    """Função principal."""
    validate_formats()

    print("=" * 60)
    print("EXTRAÇÃO DE DADOS DO MYSQL PARA BRONZE")
    print("=" * 60)
    print(f"Run ID: {RUN_ID}")
    print(f"Diretório base de saída: {RUN_OUTPUT_DIR}")
    print(f"Formatos habilitados: {', '.join(EXTRACT_FORMATS)}")
    print()

    create_output_directories()
    print()

    conn = connect_to_database()
    if not conn:
        return
    print()

    try:
        tables = get_table_names(conn)
        if not tables:
            print("Nenhuma tabela encontrada!")
            return
        print()

        print("ESTATÍSTICAS DAS TABELAS:")
        print("-" * 60)
        all_stats = []
        manifest_tables = []
        total_records = 0

        for table in tables:
            stats = get_table_statistics(conn, table)
            if not stats:
                continue

            all_stats.append(stats)
            print(f"  {table}: {stats['total_records']} registros, {len(stats['columns'])} colunas")

            paths = build_table_output_paths(table)
            df = read_table_data(conn, table)
            exported_files = export_table_data(df, table, paths)

            table_metadata = {
                'table_name': table,
                'source': {
                    'type': 'mysql',
                    'database': DB_CONFIG['database'],
                    'host': DB_CONFIG['host']
                },
                'bronze': {
                    'layer': 'bronze',
                    'ingestion_mode': 'full_extract',
                    'run_id': RUN_ID,
                    'extracted_at_utc': RUN_TIMESTAMP.isoformat()
                },
                'statistics': stats,
                'export': {
                    'formats': EXTRACT_FORMATS,
                    'files': exported_files,
                    'record_count': len(df)
                }
            }
            write_table_metadata(paths, table_metadata)

            manifest_tables.append(table_metadata)
            total_records += len(df)
            print()

        stats_file = os.path.join(RUN_OUTPUT_DIR, 'database_statistics.json')
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(all_stats, f, indent=2, ensure_ascii=False)

        manifest_file = os.path.join(RUN_OUTPUT_DIR, 'extraction_manifest.json')
        manifest = {
            'run_id': RUN_ID,
            'extracted_at_utc': RUN_TIMESTAMP.isoformat(),
            'source_type': 'mysql',
            'source_database': DB_CONFIG['database'],
            'source_host': DB_CONFIG['host'],
            'output_directory': RUN_OUTPUT_DIR,
            'formats': EXTRACT_FORMATS,
            'tables': manifest_tables,
            'summary': {
                'table_count': len(manifest_tables),
                'total_records': total_records
            }
        }

        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        print("ARTEFATOS GERADOS:")
        print("-" * 60)
        print(f"[OK] Estatísticas salvas em {stats_file}")
        print(f"[OK] Manifesto salvo em {manifest_file}")
        print()
        print("=" * 60)
        print("EXTRAÇÃO CONCLUÍDA!")
        print(f"Total de tabelas extraídas: {len(manifest_tables)}")
        print(f"Total de registros extraídos: {total_records}")
        print(f"Artefatos salvos em: {RUN_OUTPUT_DIR}")
        print("=" * 60)

    finally:
        conn.close()
        print("\n[OK] Conexão com o banco de dados fechada")


if __name__ == "__main__":
    main()

# Made with Bob