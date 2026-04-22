# 🔄 Extração Multi-Fonte de Dados

Documentação completa para extração de dados de múltiplas fontes (PostgreSQL, MySQL, etc.) para o pipeline de dados GCP.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Fontes de Dados Suportadas](#fontes-de-dados-suportadas)
- [Como Adicionar Nova Fonte](#como-adicionar-nova-fonte)
- [Scripts Locais](#scripts-locais)
- [Cloud Functions](#cloud-functions)
- [Configuração](#configuração)
- [Exemplos de Uso](#exemplos-de-uso)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

Este projeto suporta extração de dados de múltiplas fontes de dados relacionais, com suporte nativo para:

- **PostgreSQL** (múltiplas instâncias)
- **MySQL**
- Configuração dinâmica via API

### Características

✅ Extração paralela de múltiplos bancos  
✅ Suporte a múltiplos formatos (CSV, JSON)  
✅ Metadados automáticos  
✅ Manifesto de execução  
✅ Configuração flexível (env vars ou API)  
✅ Deploy automatizado no GCP  

---

## 🏗️ Arquitetura

```mermaid
graph LR
    A[PostgreSQL 1<br/>dados_sinteticos] --> D[Scripts Locais]
    B[PostgreSQL 2<br/>vendas_db] --> D
    C[MySQL<br/>crm_db] --> D
    
    A --> E[Cloud Functions]
    B --> E
    C --> E
    
    D --> F[Extracted Data<br/>Local]
    E --> G[GCS Bronze Layer]
    
    G --> H[BigQuery<br/>Silver/Gold]
```

### Fluxo de Dados

1. **Extração**: Scripts ou Cloud Functions conectam às fontes
2. **Transformação**: Dados convertidos para CSV/JSON
3. **Metadados**: Esquema e estatísticas capturados
4. **Armazenamento**: Local (desenvolvimento) ou GCS (produção)
5. **Manifesto**: Registro completo da execução

---

## 💾 Fontes de Dados Suportadas

### PostgreSQL

#### Banco 1: dados_sinteticos
- **Porta**: 5432
- **Tabelas**: clientes, transacoes, leituras_iot
- **Script**: `gcp/scripts/extract_postgres_data.py`
- **Cloud Function**: `extract-postgres-to-gcs`

#### Banco 2: vendas_db
- **Porta**: 5433
- **Tabelas**: produtos, vendedores, pedidos, itens_pedido
- **Script**: Incluído em `extract_multi_databases.py`
- **Cloud Function**: `extract-vendas-to-gcs`

### MySQL

#### Banco: crm_db
- **Porta**: 3306
- **Tabelas**: leads, campanhas, interacoes, oportunidades
- **Script**: `gcp/scripts/extract_mysql_data.py`
- **Cloud Function**: A ser criada

---

## ➕ Como Adicionar Nova Fonte

### Passo 1: Adicionar ao Docker Compose

```yaml
# docker-compose.yml
services:
  novo-banco:
    image: postgres:15-alpine  # ou mysql:8.0
    container_name: novo-banco
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: novo_db
    ports:
      - "5434:5432"  # Porta única
    volumes:
      - novo_banco_data:/var/lib/postgresql/data
      - ./gcp/insert-sql-novo:/docker-entrypoint-initdb.d

volumes:
  novo_banco_data:
```

### Passo 2: Criar Scripts SQL

```bash
mkdir -p gcp/insert-sql-novo
# Criar arquivo init_novo.sql com DDL e dados
```

### Passo 3: Adicionar ao Script Multi-Database

```python
# gcp/scripts/extract_multi_databases.py
DB_CONFIGS = {
    # ... bancos existentes ...
    'novo_banco': {
        'host': os.getenv('POSTGRES_HOST_3', 'localhost'),
        'port': int(os.getenv('POSTGRES_PORT_3', '5434')),
        'database': os.getenv('POSTGRES_DB_3', 'novo_db'),
        'user': os.getenv('POSTGRES_USER_3', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD_3', 'postgres'),
        'enabled': os.getenv('ENABLE_DB_3', 'true').lower() == 'true'
    }
}
```

### Passo 4: Criar Cloud Function (Opcional)

```bash
# Copiar estrutura existente
cp -r gcp/cloud-functions/extract-postgres-to-gcs gcp/cloud-functions/extract-novo-to-gcs

# Atualizar configurações
# - main.py: ajustar variáveis de ambiente
# - config.yaml: nome da função e descrição
# - .env.example: configurações específicas
# - deploy.sh: parâmetros de deploy
```

---

## 💻 Scripts Locais

### Script Single Database (PostgreSQL)

```bash
# Configurar ambiente
cd gcp/scripts
cp .env.example .env
# Editar .env com suas configurações

# Instalar dependências
pip install -r requirements.txt

# Executar
python extract_postgres_data.py
```

### Script Multi-Database (PostgreSQL)

```bash
# Configurar ambiente
cp .env.example.multi .env
# Editar .env com configurações de múltiplos bancos

# Executar
python extract_multi_databases.py
```

**Variáveis de Ambiente:**

```bash
# Banco 1
ENABLE_DB_1=true
POSTGRES_HOST_1=localhost
POSTGRES_PORT_1=5432
POSTGRES_DB_1=dados_sinteticos
POSTGRES_USER_1=postgres
POSTGRES_PASSWORD_1=postgres

# Banco 2
ENABLE_DB_2=true
POSTGRES_HOST_2=localhost
POSTGRES_PORT_2=5433
POSTGRES_DB_2=vendas_db
POSTGRES_USER_2=postgres
POSTGRES_PASSWORD_2=postgres

# Configurações gerais
PARALLEL_EXTRACTION=true
MAX_WORKERS=3
EXTRACT_FORMATS=csv,json
```

### Script MySQL

```bash
# Configurar ambiente
cp .env.example.mysql .env
# Editar .env

# Instalar dependências
pip install -r requirements-mysql.txt

# Executar
python extract_mysql_data.py
```

---

## ☁️ Cloud Functions

### Deploy Padrão (Variáveis de Ambiente)

```bash
cd gcp/cloud-functions/extract-postgres-to-gcs
chmod +x deploy.sh
./deploy.sh
```

### Deploy com Configuração Customizada

As Cloud Functions agora suportam configuração dinâmica via request body:

```bash
curl -X POST https://REGION-PROJECT.cloudfunctions.net/extract-postgres-to-gcs \
  -H "Content-Type: application/json" \
  -d '{
    "db_config": {
      "host": "custom-host.com",
      "port": 5432,
      "database": "custom_db",
      "user": "custom_user",
      "password": "custom_password"
    },
    "gcs_config": {
      "bucket_name": "custom-bucket",
      "base_path": "bronze/custom"
    },
    "tables": ["table1", "table2"]
  }'
```

### Agendamento com Cloud Scheduler

```bash
# Execução diária às 2h
gcloud scheduler jobs create http extract-daily \
  --schedule="0 2 * * *" \
  --uri="https://REGION-PROJECT.cloudfunctions.net/extract-postgres-to-gcs" \
  --http-method=POST \
  --time-zone="America/Sao_Paulo"
```

---

## ⚙️ Configuração

### Estrutura de Saída Local

```
extracted_data/
└── {run_id}/
    ├── extraction_manifest.json
    ├── database_statistics.json
    ├── {database_name}/
    │   └── {table_name}/
    │       ├── {table_name}.csv
    │       ├── {table_name}.json
    │       └── metadata.json
```

### Estrutura de Saída GCS

```
gs://bucket/bronze/
├── postgres/{run_id}/
├── vendas/{run_id}/
└── mysql/{run_id}/
```

### Manifesto de Execução

```json
{
  "run_id": "20240422T143000Z",
  "extracted_at_utc": "2024-04-22T14:30:00Z",
  "source": {
    "type": "postgresql",
    "database": "dados_sinteticos",
    "host": "localhost"
  },
  "summary": {
    "table_count": 3,
    "total_records": 15000
  },
  "tables": [...]
}
```

---

## 📚 Exemplos de Uso

### Exemplo 1: Extração Local de Todos os Bancos

```bash
# Iniciar bancos
docker-compose up -d

# Aguardar inicialização
sleep 10

# Extrair dados
cd gcp/scripts
python extract_multi_databases.py
```

### Exemplo 2: Extração Seletiva

```python
# Modificar DB_CONFIGS para desabilitar bancos
'vendas': {
    # ...
    'enabled': False  # Desabilitar este banco
}
```

### Exemplo 3: Cloud Function com Tabelas Específicas

```bash
curl -X POST $FUNCTION_URL \
  -H "Content-Type: application/json" \
  -d '{"tables": ["clientes", "transacoes"]}'
```

### Exemplo 4: Extração de Banco Externo

```bash
curl -X POST $FUNCTION_URL \
  -H "Content-Type: application/json" \
  -d '{
    "db_config": {
      "host": "external-db.example.com",
      "port": 5432,
      "database": "production_db",
      "user": "readonly_user",
      "password": "secure_password"
    },
    "gcs_config": {
      "bucket_name": "data-lake-bronze",
      "base_path": "bronze/external"
    }
  }'
```

---

## 🔧 Troubleshooting

### Erro: Conexão Recusada

**Problema**: `Connection refused` ao conectar ao banco

**Solução**:
```bash
# Verificar se containers estão rodando
docker-compose ps

# Verificar logs
docker-compose logs postgres

# Reiniciar se necessário
docker-compose restart postgres
```

### Erro: Tabelas Não Encontradas

**Problema**: Script não encontra tabelas

**Solução**:
```bash
# Verificar se scripts SQL foram executados
docker-compose exec postgres psql -U postgres -d dados_sinteticos -c "\dt"

# Recriar banco se necessário
docker-compose down -v
docker-compose up -d
```

### Erro: Timeout na Cloud Function

**Problema**: Função excede tempo limite

**Solução**:
- Aumentar timeout (máx 540s)
- Extrair tabelas específicas em vez de todas
- Usar extração paralela local para grandes volumes

### Erro: Permissão Negada no GCS

**Problema**: Cloud Function não consegue escrever no GCS

**Solução**:
```bash
# Verificar permissões da Service Account
gcloud projects get-iam-policy PROJECT_ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:serviceAccount:*"

# Adicionar permissão se necessário
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:SA_EMAIL" \
  --role="roles/storage.objectAdmin"
```

### Erro: Secret Manager

**Problema**: Não consegue acessar senha

**Solução**:
```bash
# Criar secret
echo -n "senha" | gcloud secrets create db-password --data-file=-

# Dar permissão à Service Account
gcloud secrets add-iam-policy-binding db-password \
  --member="serviceAccount:SA_EMAIL" \
  --role="roles/secretmanager.secretAccessor"
```

---

## 📊 Monitoramento

### Logs das Cloud Functions

```bash
# Ver logs em tempo real
gcloud functions logs read extract-postgres-to-gcs \
  --region=us-central1 \
  --limit=50 \
  --format="table(time,message)"
```

### Métricas

- **Execuções**: Cloud Console > Cloud Functions > Metrics
- **Erros**: Filtrar por status code 500
- **Duração**: Monitorar tempo de execução
- **Custos**: Billing > Cost breakdown

---

## 🚀 Próximos Passos

1. ✅ Adicionar suporte a Oracle Database
2. ✅ Implementar CDC (Change Data Capture)
3. ✅ Criar dashboard de monitoramento
4. ✅ Adicionar testes automatizados
5. ✅ Implementar retry logic
6. ✅ Adicionar notificações (email/Slack)

---

## 📞 Suporte

Para dúvidas ou problemas:
- Abra uma issue no repositório
- Consulte a documentação do GCP
- Verifique os logs de execução

---

**Made with Bob** 🤖 | Última atualização: 2024-04-22