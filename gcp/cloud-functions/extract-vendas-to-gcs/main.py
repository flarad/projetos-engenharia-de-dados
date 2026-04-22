"""
Cloud Function para extrair dados do PostgreSQL (Vendas) e salvar no Google Cloud Storage.

Trigger: HTTP ou Cloud Scheduler
Funcionalidade: Extrai dados de tabelas PostgreSQL do banco vendas_db e salva em formato CSV/JSON no GCS
"""

import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Any
import functions_framework
import pandas as pd
import psycopg2
from google.cloud import storage
from flask import Request


# Configurações
PROJECT_ID = os.getenv('GCP_PROJECT_ID')
BUCKET_NAME = os.getenv('GCS_BUCKET_NAME')
POSTGRES_HOST = os.getenv('POSTGRES_HOST')
POSTGRES_PORT = int(os.getenv('POSTGRES_PORT', '5433'))
POSTGRES_DB = os.getenv('POSTGRES_DB', 'vendas_db')
POSTGRES_USER = os.getenv('POSTGRES_USER')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')

# Configurações de extração
EXTRACT_FORMATS = os.getenv('EXTRACT_FORMATS', 'csv,json').split(',')
BASE_PATH = os.getenv('GCS_BASE_PATH', 'bronze/vendas')


class PostgresExtractor:
    """Classe para extrair dados do PostgreSQL."""
    
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.conn = None
    
    def connect(self):
        """Conecta ao banco de dados PostgreSQL."""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            print(f"[OK] Conectado ao PostgreSQL: {self.db_config['database']}")
            return True
        except Exception as e:
            print(f"[ERRO] Falha ao conectar ao PostgreSQL: {e}")
            return False
    
    def disconnect(self):
        """Fecha conexão com o banco."""
        if self.conn:
            self.conn.close()
            print("[OK] Conexão fechada")
    
    def get_tables(self) -> List[str]:
        """Obtém lista de tabelas do schema public."""
        query = """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """
        try:
            df = pd.read_sql_query(query, self.conn)
            tables = df['table_name'].tolist()
            print(f"[OK] Tabelas encontradas: {', '.join(tables)}")
            return tables
        except Exception as e:
            print(f"[ERRO] Erro ao obter tabelas: {e}")
            return []
    
    def extract_table(self, table_name: str) -> pd.DataFrame:
        """Extrai dados de uma tabela."""
        query = f"SELECT * FROM {table_name}"
        try:
            df = pd.read_sql_query(query, self.conn)
            print(f"[OK] Tabela '{table_name}': {len(df)} registros extraídos")
            return df
        except Exception as e:
            print(f"[ERRO] Erro ao extrair tabela '{table_name}': {e}")
            return pd.DataFrame()
    
    def get_table_metadata(self, table_name: str) -> Dict[str, Any]:
        """Obtém metadados da tabela."""
        try:
            # Contagem de registros
            count_query = f"SELECT COUNT(*) as total FROM {table_name}"
            count_df = pd.read_sql_query(count_query, self.conn)
            total = int(count_df['total'][0])
            
            # Esquema da tabela
            columns_query = f"""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = '{table_name}'
                ORDER BY ordinal_position;
            """
            columns_df = pd.read_sql_query(columns_query, self.conn)
            
            return {
                'table_name': table_name,
                'total_records': total,
                'columns': columns_df.to_dict('records')
            }
        except Exception as e:
            print(f"[ERRO] Erro ao obter metadados de '{table_name}': {e}")
            return {}


class GCSUploader:
    """Classe para upload de dados no Google Cloud Storage."""
    
    def __init__(self, bucket_name: str):
        self.bucket_name = bucket_name
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)
    
    def upload_dataframe(self, df: pd.DataFrame, blob_path: str, format: str = 'csv'):
        """Faz upload de DataFrame para GCS."""
        try:
            blob = self.bucket.blob(blob_path)
            
            if format == 'csv':
                csv_data = df.to_csv(index=False, encoding='utf-8')
                blob.upload_from_string(csv_data, content_type='text/csv')
            elif format == 'json':
                # Serializar datas para string
                df_copy = df.copy()
                datetime_cols = df_copy.select_dtypes(include=['datetime64']).columns
                for col in datetime_cols:
                    df_copy[col] = df_copy[col].astype(str)
                
                json_data = df_copy.to_json(orient='records', indent=2, force_ascii=False)
                blob.upload_from_string(json_data, content_type='application/json')
            
            print(f"[OK] Upload concluído: gs://{self.bucket_name}/{blob_path}")
            return f"gs://{self.bucket_name}/{blob_path}"
        except Exception as e:
            print(f"[ERRO] Falha no upload para '{blob_path}': {e}")
            return None
    
    def upload_json(self, data: Dict[str, Any], blob_path: str):
        """Faz upload de JSON para GCS."""
        try:
            blob = self.bucket.blob(blob_path)
            json_data = json.dumps(data, indent=2, ensure_ascii=False)
            blob.upload_from_string(json_data, content_type='application/json')
            print(f"[OK] JSON salvo: gs://{self.bucket_name}/{blob_path}")
            return f"gs://{self.bucket_name}/{blob_path}"
        except Exception as e:
            print(f"[ERRO] Falha ao salvar JSON '{blob_path}': {e}")
            return None


def extract_and_upload(tables: List[str] = None) -> Dict[str, Any]:
    """
    Extrai dados do PostgreSQL (Vendas) e faz upload para GCS.
    
    Args:
        tables: Lista de tabelas para extrair. Se None, extrai todas.
    
    Returns:
        Dicionário com resultado da operação
    """
    run_timestamp = datetime.now(timezone.utc)
    run_id = run_timestamp.strftime('%Y%m%dT%H%M%SZ')
    
    # Configuração do banco
    db_config = {
        'host': POSTGRES_HOST,
        'port': POSTGRES_PORT,
        'database': POSTGRES_DB,
        'user': POSTGRES_USER,
        'password': POSTGRES_PASSWORD
    }
    
    # Inicializar extrator e uploader
    extractor = PostgresExtractor(db_config)
    uploader = GCSUploader(BUCKET_NAME)
    
    if not extractor.connect():
        return {
            'success': False,
            'error': 'Falha ao conectar ao PostgreSQL',
            'run_id': run_id
        }
    
    try:
        # Obter lista de tabelas
        if tables is None:
            tables = extractor.get_tables()
        
        if not tables:
            return {
                'success': False,
                'error': 'Nenhuma tabela encontrada',
                'run_id': run_id
            }
        
        # Processar cada tabela
        results = []
        total_records = 0
        
        for table_name in tables:
            print(f"\n[INFO] Processando tabela: {table_name}")
            
            # Extrair dados
            df = extractor.extract_table(table_name)
            if df.empty:
                print(f"[AVISO] Tabela '{table_name}' está vazia")
                continue
            
            # Obter metadados
            metadata = extractor.get_table_metadata(table_name)
            
            # Definir caminhos no GCS
            table_path = f"{BASE_PATH}/{run_id}/{table_name}"
            uploaded_files = []
            
            # Upload em múltiplos formatos
            for format in EXTRACT_FORMATS:
                format = format.strip().lower()
                if format in ['csv', 'json']:
                    file_path = f"{table_path}/{table_name}.{format}"
                    gcs_uri = uploader.upload_dataframe(df, file_path, format)
                    if gcs_uri:
                        uploaded_files.append({
                            'format': format,
                            'uri': gcs_uri,
                            'size_bytes': len(df)
                        })
            
            # Upload de metadados
            metadata_path = f"{table_path}/metadata.json"
            metadata_full = {
                'table_name': table_name,
                'source': {
                    'database': POSTGRES_DB,
                    'schema': 'public',
                    'host': POSTGRES_HOST,
                    'type': 'postgresql'
                },
                'extraction': {
                    'run_id': run_id,
                    'extracted_at_utc': run_timestamp.isoformat(),
                    'record_count': len(df),
                    'formats': EXTRACT_FORMATS
                },
                'schema': metadata.get('columns', []),
                'files': uploaded_files
            }
            uploader.upload_json(metadata_full, metadata_path)
            
            results.append({
                'table': table_name,
                'records': len(df),
                'files': uploaded_files
            })
            total_records += len(df)
        
        # Criar manifesto da execução
        manifest = {
            'run_id': run_id,
            'extracted_at_utc': run_timestamp.isoformat(),
            'source': {
                'type': 'postgresql',
                'database': POSTGRES_DB,
                'host': POSTGRES_HOST,
                'alias': 'vendas'
            },
            'destination': {
                'bucket': BUCKET_NAME,
                'base_path': f"{BASE_PATH}/{run_id}"
            },
            'summary': {
                'table_count': len(results),
                'total_records': total_records,
                'formats': EXTRACT_FORMATS
            },
            'tables': results
        }
        
        manifest_path = f"{BASE_PATH}/{run_id}/extraction_manifest.json"
        uploader.upload_json(manifest, manifest_path)
        
        return {
            'success': True,
            'run_id': run_id,
            'tables_extracted': len(results),
            'total_records': total_records,
            'manifest_uri': f"gs://{BUCKET_NAME}/{manifest_path}",
            'tables': results
        }
    
    except Exception as e:
        print(f"[ERRO] Erro durante extração: {e}")
        return {
            'success': False,
            'error': str(e),
            'run_id': run_id
        }
    
    finally:
        extractor.disconnect()


@functions_framework.http
def extract_vendas_to_gcs(request: Request):
    """
    Cloud Function HTTP endpoint para extrair dados do PostgreSQL (Vendas) para GCS.
    
    Request body (opcional):
    {
        "tables": ["produtos", "pedidos"]  // Lista de tabelas específicas
    }
    
    Returns:
        JSON com resultado da extração
    """
    print("=" * 60)
    print("CLOUD FUNCTION: EXTRACT VENDAS TO GCS")
    print("=" * 60)
    
    # Validar variáveis de ambiente
    required_vars = [
        'GCS_BUCKET_NAME', 'POSTGRES_HOST', 'POSTGRES_DB',
        'POSTGRES_USER', 'POSTGRES_PASSWORD'
    ]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        error_msg = f"Variáveis de ambiente faltando: {', '.join(missing_vars)}"
        print(f"[ERRO] {error_msg}")
        return {
            'success': False,
            'error': error_msg
        }, 500
    
    # Parse request body
    tables = None
    if request.is_json:
        request_json = request.get_json(silent=True)
        if request_json and 'tables' in request_json:
            tables = request_json['tables']
            print(f"[INFO] Tabelas solicitadas: {', '.join(tables)}")
    
    # Executar extração
    result = extract_and_upload(tables)
    
    # Retornar resultado
    status_code = 200 if result.get('success') else 500
    
    print("\n" + "=" * 60)
    print(f"EXTRAÇÃO {'CONCLUÍDA' if result.get('success') else 'FALHOU'}")
    print("=" * 60)
    
    return result, status_code


# Para testes locais
if __name__ == "__main__":
    # Simular request
    class MockRequest:
        is_json = False
        def get_json(self, silent=True):
            return None
    
    result, status = extract_vendas_to_gcs(MockRequest())
    print(json.dumps(result, indent=2))

# Made with Bob