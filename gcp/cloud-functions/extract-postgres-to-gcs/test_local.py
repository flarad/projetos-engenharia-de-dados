"""
Script de teste local para a Cloud Function extract-postgres-to-gcs

Uso:
    python test_local.py
"""

import os
import sys
from unittest.mock import Mock

# Configurar variáveis de ambiente para teste
os.environ['GCP_PROJECT_ID'] = 'test-project'
os.environ['GCS_BUCKET_NAME'] = 'test-bucket'
os.environ['GCS_BASE_PATH'] = 'bronze/postgres'
os.environ['POSTGRES_HOST'] = 'localhost'
os.environ['POSTGRES_PORT'] = '5432'
os.environ['POSTGRES_DB'] = 'dados_sinteticos'
os.environ['POSTGRES_USER'] = 'postgres'
os.environ['POSTGRES_PASSWORD'] = 'postgres'
os.environ['EXTRACT_FORMATS'] = 'csv,json'

# Importar a função
from main import extract_postgres_to_gcs


def test_extract_all_tables():
    """Testa extração de todas as tabelas."""
    print("=" * 60)
    print("TESTE: Extrair todas as tabelas")
    print("=" * 60)
    
    # Mock request
    request = Mock()
    request.is_json = False
    request.get_json = Mock(return_value=None)
    
    # Executar função
    result, status_code = extract_postgres_to_gcs(request)
    
    # Verificar resultado
    print("\nResultado:")
    print(f"Status Code: {status_code}")
    print(f"Success: {result.get('success')}")
    
    if result.get('success'):
        print(f"Run ID: {result.get('run_id')}")
        print(f"Tabelas extraídas: {result.get('tables_extracted')}")
        print(f"Total de registros: {result.get('total_records')}")
        print(f"Manifesto: {result.get('manifest_uri')}")
    else:
        print(f"Erro: {result.get('error')}")
    
    return result.get('success')


def test_extract_specific_tables():
    """Testa extração de tabelas específicas."""
    print("\n" + "=" * 60)
    print("TESTE: Extrair tabelas específicas")
    print("=" * 60)
    
    # Mock request com tabelas específicas
    request = Mock()
    request.is_json = True
    request.get_json = Mock(return_value={'tables': ['clientes', 'transacoes']})
    
    # Executar função
    result, status_code = extract_postgres_to_gcs(request)
    
    # Verificar resultado
    print("\nResultado:")
    print(f"Status Code: {status_code}")
    print(f"Success: {result.get('success')}")
    
    if result.get('success'):
        print(f"Run ID: {result.get('run_id')}")
        print(f"Tabelas extraídas: {result.get('tables_extracted')}")
        print(f"Total de registros: {result.get('total_records')}")
    else:
        print(f"Erro: {result.get('error')}")
    
    return result.get('success')


def main():
    """Executa todos os testes."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "TESTES LOCAIS - CLOUD FUNCTION" + " " * 17 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    # Verificar se PostgreSQL está acessível
    print("Verificando conexão com PostgreSQL...")
    try:
        import psycopg2
        conn = psycopg2.connect(
            host=os.getenv('POSTGRES_HOST'),
            port=int(os.getenv('POSTGRES_PORT')),
            database=os.getenv('POSTGRES_DB'),
            user=os.getenv('POSTGRES_USER'),
            password=os.getenv('POSTGRES_PASSWORD')
        )
        conn.close()
        print("✓ PostgreSQL acessível\n")
    except Exception as e:
        print(f"✗ Erro ao conectar ao PostgreSQL: {e}")
        print("\nCertifique-se de que:")
        print("1. O PostgreSQL está rodando (docker-compose up -d)")
        print("2. As variáveis de ambiente estão corretas")
        print("3. As credenciais estão corretas\n")
        sys.exit(1)
    
    # Executar testes
    results = []
    
    # Teste 1: Extrair todas as tabelas
    try:
        success = test_extract_all_tables()
        results.append(("Extrair todas as tabelas", success))
    except Exception as e:
        print(f"\n✗ Erro no teste: {e}")
        results.append(("Extrair todas as tabelas", False))
    
    # Teste 2: Extrair tabelas específicas
    try:
        success = test_extract_specific_tables()
        results.append(("Extrair tabelas específicas", success))
    except Exception as e:
        print(f"\n✗ Erro no teste: {e}")
        results.append(("Extrair tabelas específicas", False))
    
    # Resumo dos testes
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for test_name, success in results:
        status = "✓ PASSOU" if success else "✗ FALHOU"
        print(f"{status} - {test_name}")
    
    # Resultado final
    total_tests = len(results)
    passed_tests = sum(1 for _, success in results if success)
    
    print("\n" + "=" * 60)
    print(f"Total: {passed_tests}/{total_tests} testes passaram")
    print("=" * 60 + "\n")
    
    # Exit code
    sys.exit(0 if passed_tests == total_tests else 1)


if __name__ == "__main__":
    main()

# Made with Bob
