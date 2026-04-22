"""
Script para extrair dados das tabelas do PostgreSQL local
e preparar artefatos de ingestão bronze para o pipeline GCP.
"""

import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
import psycopg2

# Configurar encoding UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configurações de conexão
DB_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_PORT', '5432')),
    'database': os.getenv('POSTGRES_DB', 'dados_sinteticos'),
    'user': os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', 'postgres')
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
RUN_OUTPUT_DIR = os.path.join(OUTPUT_DIR, RUN_ID)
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
    """Conecta ao banco de dados PostgreSQL."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("[OK] Conectado ao banco de dados PostgreSQL")
        return conn
    except Exception as e:
        print(f"[ERRO] Erro ao conectar ao banco de dados: {e}")
        return None


def get_table_names(conn):
    """Obtém a lista de tabelas do schema public."""
    query = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
    """
    try:
        df = pd.read_sql_query(query, conn)
        tables = df['table_name'].tolist()
        print(f"[OK] Tabelas encontradas: {', '.join(tables)}")
        return tables
    except Exception as e:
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
        count_query = f"SELECT COUNT(*) as total FROM {table_name}"
        count_df = pd.read_sql_query(count_query, conn)
        total = count_df['total'][0]

        columns_query = f"""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = '{table_name}'
            ORDER BY ordinal_position;
        """
        columns_df = pd.read_sql_query(columns_query, conn)

        return {
            'table': table_name,
            'total_records': int(total),
            'columns': columns_df.to_dict('records')
        }
    except Exception as e:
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
    print("EXTRAÇÃO DE DADOS DO POSTGRESQL PARA BRONZE")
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
                    'database': DB_CONFIG['database'],
                    'schema': 'public'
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
            'source_database': DB_CONFIG['database'],
            'source_schema': 'public',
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
