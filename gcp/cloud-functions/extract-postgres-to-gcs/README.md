# Cloud Function: Extract PostgreSQL to GCS

## 📋 Descrição

Cloud Function serverless que extrai dados de tabelas PostgreSQL e salva no Google Cloud Storage (GCS) em formato CSV e JSON, preparando os dados para a camada Bronze do Data Lake.

## 🎯 Funcionalidades

- ✅ Extração automática de todas as tabelas do PostgreSQL
- ✅ Suporte para extração de tabelas específicas
- ✅ Export em múltiplos formatos (CSV, JSON)
- ✅ Geração de metadados e manifesto de extração
- ✅ Upload direto para Google Cloud Storage
- ✅ Estrutura organizada por timestamp de execução
- ✅ Logging detalhado de operações
- ✅ Tratamento de erros robusto

## 🏗️ Arquitetura

```
PostgreSQL → Cloud Function → Google Cloud Storage
                                    ↓
                            bronze/postgres/
                            └── YYYYMMDDTHHMMSSZ/
                                ├── extraction_manifest.json
                                ├── clientes/
                                │   ├── clientes.csv
                                │   ├── clientes.json
                                │   └── metadata.json
                                ├── transacoes/
                                │   ├── transacoes.csv
                                │   ├── transacoes.json
                                │   └── metadata.json
                                └── leituras_iot/
                                    ├── leituras_iot.csv
                                    ├── leituras_iot.json
                                    └── metadata.json
```

## 📦 Estrutura de Arquivos

```
extract-postgres-to-gcs/
├── main.py              # Código principal da Cloud Function
├── requirements.txt     # Dependências Python
├── config.yaml         # Configurações de deploy
├── README.md           # Esta documentação
└── deploy.sh           # Script de deploy automatizado
```

## 🚀 Deploy

### Pré-requisitos

1. **Google Cloud SDK** instalado e configurado
2. **Projeto GCP** criado e configurado
3. **Bucket GCS** criado para armazenar os dados
4. **PostgreSQL** acessível (local ou Cloud SQL)
5. **Service Account** com permissões:
   - `roles/cloudfunctions.developer`
   - `roles/storage.admin`
   - `roles/secretmanager.secretAccessor`

### Configurar Secrets

```bash
# Criar secret para senha do PostgreSQL
echo -n "sua-senha-postgres" | gcloud secrets create postgres-password \
    --data-file=- \
    --replication-policy="automatic"

# Dar permissão para a Cloud Function acessar o secret
gcloud secrets add-iam-policy-binding postgres-password \
    --member="serviceAccount:YOUR-SERVICE-ACCOUNT@PROJECT-ID.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

### Deploy Manual

```bash
# Navegar para o diretório da função
cd gcp/cloud-functions/extract-postgres-to-gcs

# Deploy da função
gcloud functions deploy extract-postgres-to-gcs \
    --gen2 \
    --runtime=python311 \
    --region=us-central1 \
    --source=. \
    --entry-point=extract_postgres_to_gcs \
    --trigger-http \
    --allow-unauthenticated \
    --memory=512MB \
    --timeout=540s \
    --set-env-vars="GCP_PROJECT_ID=seu-projeto,GCS_BUCKET_NAME=seu-bucket,POSTGRES_HOST=seu-host,POSTGRES_DB=dados_sinteticos,POSTGRES_USER=postgres,EXTRACT_FORMATS=csv,json" \
    --set-secrets="POSTGRES_PASSWORD=postgres-password:latest"
```

### Deploy Automatizado

```bash
# Tornar o script executável
chmod +x deploy.sh

# Executar deploy
./deploy.sh
```

## 🔧 Configuração

### Variáveis de Ambiente

| Variável | Descrição | Exemplo | Obrigatório |
|----------|-----------|---------|-------------|
| `GCP_PROJECT_ID` | ID do projeto GCP | `meu-projeto-data` | Sim |
| `GCS_BUCKET_NAME` | Nome do bucket GCS | `data-lake-bronze` | Sim |
| `GCS_BASE_PATH` | Caminho base no bucket | `bronze/postgres` | Não (padrão: bronze/postgres) |
| `POSTGRES_HOST` | Host do PostgreSQL | `10.0.0.5` ou `localhost` | Sim |
| `POSTGRES_PORT` | Porta do PostgreSQL | `5432` | Não (padrão: 5432) |
| `POSTGRES_DB` | Nome do banco de dados | `dados_sinteticos` | Sim |
| `POSTGRES_USER` | Usuário do PostgreSQL | `postgres` | Sim |
| `POSTGRES_PASSWORD` | Senha (via Secret Manager) | - | Sim |
| `EXTRACT_FORMATS` | Formatos de export | `csv,json` | Não (padrão: csv,json) |

## 📡 Uso

### Trigger HTTP

#### Extrair todas as tabelas

```bash
curl -X POST https://REGION-PROJECT-ID.cloudfunctions.net/extract-postgres-to-gcs \
    -H "Content-Type: application/json"
```

#### Extrair tabelas específicas

```bash
curl -X POST https://REGION-PROJECT-ID.cloudfunctions.net/extract-postgres-to-gcs \
    -H "Content-Type: application/json" \
    -d '{
        "tables": ["clientes", "transacoes"]
    }'
```

### Resposta de Sucesso

```json
{
  "success": true,
  "run_id": "20260422T204924Z",
  "tables_extracted": 3,
  "total_records": 15000,
  "manifest_uri": "gs://data-lake-bronze/bronze/postgres/20260422T204924Z/extraction_manifest.json",
  "tables": [
    {
      "table": "clientes",
      "records": 5000,
      "files": [
        {
          "format": "csv",
          "uri": "gs://data-lake-bronze/bronze/postgres/20260422T204924Z/clientes/clientes.csv",
          "size_bytes": 5000
        },
        {
          "format": "json",
          "uri": "gs://data-lake-bronze/bronze/postgres/20260422T204924Z/clientes/clientes.json",
          "size_bytes": 5000
        }
      ]
    }
  ]
}
```

### Resposta de Erro

```json
{
  "success": false,
  "error": "Falha ao conectar ao PostgreSQL",
  "run_id": "20260422T204924Z"
}
```

## ⏰ Agendamento com Cloud Scheduler

Para executar a extração automaticamente:

```bash
# Criar job no Cloud Scheduler (execução diária às 2h da manhã)
gcloud scheduler jobs create http extract-postgres-daily \
    --location=us-central1 \
    --schedule="0 2 * * *" \
    --uri="https://REGION-PROJECT-ID.cloudfunctions.net/extract-postgres-to-gcs" \
    --http-method=POST \
    --headers="Content-Type=application/json" \
    --message-body='{}' \
    --time-zone="America/Sao_Paulo"
```

## 📊 Estrutura de Dados Gerados

### Manifesto de Extração (`extraction_manifest.json`)

```json
{
  "run_id": "20260422T204924Z",
  "extracted_at_utc": "2026-04-22T20:49:24.123456+00:00",
  "source": {
    "type": "postgresql",
    "database": "dados_sinteticos",
    "host": "10.0.0.5"
  },
  "destination": {
    "bucket": "data-lake-bronze",
    "base_path": "bronze/postgres/20260422T204924Z"
  },
  "summary": {
    "table_count": 3,
    "total_records": 15000,
    "formats": ["csv", "json"]
  },
  "tables": [...]
}
```

### Metadados por Tabela (`metadata.json`)

```json
{
  "table_name": "clientes",
  "source": {
    "database": "dados_sinteticos",
    "schema": "public",
    "host": "10.0.0.5"
  },
  "extraction": {
    "run_id": "20260422T204924Z",
    "extracted_at_utc": "2026-04-22T20:49:24.123456+00:00",
    "record_count": 5000,
    "formats": ["csv", "json"]
  },
  "schema": [
    {
      "column_name": "id",
      "data_type": "integer",
      "is_nullable": "NO"
    }
  ],
  "files": [...]
}
```

## 🔍 Monitoramento

### Logs

```bash
# Ver logs da função
gcloud functions logs read extract-postgres-to-gcs \
    --region=us-central1 \
    --limit=50

# Logs em tempo real
gcloud functions logs read extract-postgres-to-gcs \
    --region=us-central1 \
    --follow
```

### Métricas

Acesse o Cloud Console:
- **Invocações**: Número de execuções
- **Duração**: Tempo de execução
- **Memória**: Uso de memória
- **Erros**: Taxa de erro

## 🧪 Testes Locais

```bash
# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
export GCS_BUCKET_NAME="seu-bucket"
export POSTGRES_HOST="localhost"
export POSTGRES_DB="dados_sinteticos"
export POSTGRES_USER="postgres"
export POSTGRES_PASSWORD="postgres"
export EXTRACT_FORMATS="csv,json"

# Executar localmente
python main.py
```

## 🔒 Segurança

- ✅ Senha do PostgreSQL armazenada no Secret Manager
- ✅ Service Account com permissões mínimas necessárias
- ✅ Comunicação via VPC Connector (se PostgreSQL em VPC privada)
- ✅ HTTPS obrigatório para trigger HTTP
- ✅ Autenticação IAM recomendada para produção

## 📈 Performance

- **Timeout**: 9 minutos (540s)
- **Memória**: 512MB (ajustável conforme volume de dados)
- **Concorrência**: Até 10 instâncias simultâneas
- **Cold Start**: ~2-3 segundos

## 🐛 Troubleshooting

### Erro de Conexão com PostgreSQL

```
[ERRO] Falha ao conectar ao PostgreSQL
```

**Solução**: Verificar:
- Host e porta corretos
- Credenciais válidas
- Firewall/Security Groups permitindo conexão
- VPC Connector configurado (se necessário)

### Erro de Permissão no GCS

```
[ERRO] Falha no upload para 'path/file.csv'
```

**Solução**: Verificar:
- Service Account tem permissão `storage.admin` no bucket
- Bucket existe e está acessível
- Nome do bucket está correto

### Timeout

```
Function execution took too long
```

**Solução**:
- Aumentar timeout da função
- Aumentar memória (mais CPU)
- Processar tabelas em lotes menores

## 📚 Referências

- [Cloud Functions Documentation](https://cloud.google.com/functions/docs)
- [Cloud Storage Python Client](https://cloud.google.com/storage/docs/reference/libraries#client-libraries-install-python)
- [Secret Manager](https://cloud.google.com/secret-manager/docs)
- [Cloud Scheduler](https://cloud.google.com/scheduler/docs)

## 🤝 Contribuição

Para melhorias ou correções, siga o padrão:
1. Testar localmente
2. Atualizar documentação
3. Fazer deploy em ambiente de staging
4. Validar em produção

---

**Desenvolvido por**: Data Engineering Team  
**Última atualização**: 2026-04-22  
**Versão**: 1.0.0