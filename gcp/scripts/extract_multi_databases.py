"""
Script para extrair dados de múltiplos bancos PostgreSQL
e preparar artefatos de ingestão bronze para o pipeline GCP.

Suporta extração paralela de múltiplas fontes de dados.
"""

import json
import os
import sys
from datetime import datetime, timezone
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import psycopg2

# Configurar encoding UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Configurações de bancos de dados
DB_CONFIGS = {
    'dados_sinteticos': {
        'host': os.getenv('POSTGRES_HOST_1', 'localhost'),
        'port': int(os.getenv('POSTGRES_PORT_1', '5432')),
        'database': os.getenv('POSTGRES_DB_1', 'dados_sinteticos'),
        'user': os.getenv('POSTGRES_USER_1', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD_1', 'postgres'),
        'enabled': os.getenv('ENABLE_DB_1', 'true').lower() == 'true'
    },
    'vendas': {
        'host': os.getenv('POSTGRES_HOST_2', 'localhost'),
        'port': int(os.getenv('POSTGRES_PORT_2', '5433')),
        'database': os.getenv('POSTGRES_DB_2', 'vendas_db'),
        'user': os.getenv('POSTGRES_USER_2', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD_2', 'postgres'),
        'enabled': os.getenv('ENABLE_DB_2', 'true').lower() == 'true'
    }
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
PARALLEL_EXTRACTION = os.getenv('PARALLEL_EXTRACTION', 'true').lower() == 'true'
MAX_WORKERS = int(os.getenv('MAX_WORKERS', '3'))


def ensure_directory(path):
    """Cria diretório se não existir."""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"[OK] Diretório '{path}' criado")


def create_output_directories():
    """Cria estrutura de saída da execução."""
    ensure_directory(OUTPUT_DIR)
    ensure_directory(RUN_OUTPUT_DIR)


def connect_to_database(db_config):
    """Conecta ao banco de dados PostgreSQL."""
    try:
        conn = psycopg2.connect(**db_config)
        return conn
    except Exception as e:
        print(f"[ERRO] Erro ao conectar ao banco {db_config.get('database')}: {e}")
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
        return df['table_name'].tolist()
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


def build_table_output_paths(db_name, table_name):
    """Monta caminhos dos artefatos por banco e tabela."""
    db_dir = os.path.join(RUN_OUTPUT_DIR, db_name)
    table_dir = os.path.join(db_dir, table_name)
    ensure_directory(table_dir)

    return {
        'db_dir': db_dir,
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


def extract_database(db_name: str, db_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extrai dados de um banco de dados específico.
    
    Args:
        db_name: Nome identificador do banco
        db_config: Configuração de conexão
    
    Returns:
        Dicionário com resultado da extração
    """
    print(f"\n{'='*60}")
    print(f"EXTRAINDO BANCO: {db_name}")
    print(f"Database: {db_config['database']}")
    print(f"Host: {db_config['host']}:{db_config['port']}")
    print(f"{'='*60}\n")

    result = {
        'database_name': db_name,
        'database': db_config['database'],
        'host': db_config['host'],
        'success': False,
        'tables': [],
        'total_records': 0,
        'error': None
    }

    conn = connect_to_database(db_config)
    if not conn:
        result['error'] = 'Falha na conexão'
        return result

    try:
        tables = get_table_names(conn)
        if not tables:
            print(f"[AVISO] Nenhuma tabela encontrada em {db_name}")
            result['success'] = True
            return result

        print(f"[OK] Tabelas encontradas em {db_name}: {', '.join(tables)}\n")

        for table in tables:
            try:
                stats = get_table_statistics(conn, table)
                if not stats:
                    continue

                print(f"  [{db_name}] {table}: {stats['total_records']} registros")

                paths = build_table_output_paths(db_name, table)
                df = read_table_data(conn, table)
                exported_files = export_table_data(df, table, paths)

                table_metadata = {
                    'table_name': table,
                    'source': {
                        'database_alias': db_name,
                        'database': db_config['database'],
                        'host': db_config['host'],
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

                result['tables'].append({
                    'table_name': table,
                    'record_count': len(df),
                    'files': exported_files
                })
                result['total_records'] += len(df)

            except Exception as e:
                print(f"[ERRO] Erro ao processar tabela {table} em {db_name}: {e}")
                continue

        result['success'] = True
        print(f"\n[OK] Extração de {db_name} concluída: {len(result['tables'])} tabelas, {result['total_records']} registros\n")

    except Exception as e:
        print(f"[ERRO] Erro durante extração de {db_name}: {e}")
        result['error'] = str(e)

    finally:
        conn.close()

    return result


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
    print("EXTRAÇÃO MULTI-DATABASE - POSTGRESQL PARA BRONZE")
    print("=" * 60)
    print(f"Run ID: {RUN_ID}")
    print(f"Diretório base de saída: {RUN_OUTPUT_DIR}")
    print(f"Formatos habilitados: {', '.join(EXTRACT_FORMATS)}")
    print(f"Extração paralela: {'Sim' if PARALLEL_EXTRACTION else 'Não'}")
    if PARALLEL_EXTRACTION:
        print(f"Workers máximos: {MAX_WORKERS}")
    print()

    create_output_directories()

    # Filtrar bancos habilitados
    enabled_dbs = {
        name: config for name, config in DB_CONFIGS.items()
        if config.get('enabled', True)
    }

    if not enabled_dbs:
        print("[ERRO] Nenhum banco de dados habilitado!")
        return

    print(f"Bancos habilitados: {', '.join(enabled_dbs.keys())}\n")

    # Extrair dados
    all_results = []

    if PARALLEL_EXTRACTION and len(enabled_dbs) > 1:
        print("[INFO] Executando extração em paralelo...\n")
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {
                executor.submit(extract_database, db_name, db_config): db_name
                for db_name, db_config in enabled_dbs.items()
            }

            for future in as_completed(futures):
                db_name = futures[future]
                try:
                    result = future.result()
                    all_results.append(result)
                except Exception as e:
                    print(f"[ERRO] Exceção ao processar {db_name}: {e}")
                    all_results.append({
                        'database_name': db_name,
                        'success': False,
                        'error': str(e)
                    })
    else:
        print("[INFO] Executando extração sequencial...\n")
        for db_name, db_config in enabled_dbs.items():
            result = extract_database(db_name, db_config)
            all_results.append(result)

    # Gerar manifesto consolidado
    successful_extractions = [r for r in all_results if r['success']]
    failed_extractions = [r for r in all_results if not r['success']]

    total_tables = sum(len(r.get('tables', [])) for r in successful_extractions)
    total_records = sum(r.get('total_records', 0) for r in successful_extractions)

    manifest = {
        'run_id': RUN_ID,
        'extracted_at_utc': RUN_TIMESTAMP.isoformat(),
        'output_directory': RUN_OUTPUT_DIR,
        'formats': EXTRACT_FORMATS,
        'parallel_extraction': PARALLEL_EXTRACTION,
        'summary': {
            'databases_attempted': len(all_results),
            'databases_successful': len(successful_extractions),
            'databases_failed': len(failed_extractions),
            'total_tables': total_tables,
            'total_records': total_records
        },
        'databases': all_results
    }

    manifest_file = os.path.join(RUN_OUTPUT_DIR, 'extraction_manifest.json')
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    # Relatório final
    print("\n" + "=" * 60)
    print("RELATÓRIO FINAL")
    print("=" * 60)
    print(f"Bancos processados: {len(all_results)}")
    print(f"  ✓ Sucesso: {len(successful_extractions)}")
    print(f"  ✗ Falhas: {len(failed_extractions)}")
    print(f"Total de tabelas extraídas: {total_tables}")
    print(f"Total de registros extraídos: {total_records}")
    print(f"\nManifesto salvo em: {manifest_file}")
    print(f"Artefatos salvos em: {RUN_OUTPUT_DIR}")

    if failed_extractions:
        print("\n[AVISO] Bancos com falha:")
        for failed in failed_extractions:
            print(f"  - {failed['database_name']}: {failed.get('error', 'Erro desconhecido')}")

    print("=" * 60)


if __name__ == "__main__":
    main()

# Made with Bob