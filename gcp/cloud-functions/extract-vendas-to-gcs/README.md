# Cloud Function: Extract Vendas to GCS

Extrai dados do banco PostgreSQL de Vendas e salva no Google Cloud Storage em formato CSV e JSON.

## 📋 Descrição

Esta Cloud Function conecta-se ao banco de dados `vendas_db` (PostgreSQL), extrai todas as tabelas ou tabelas específicas, e faz upload dos dados para o GCS organizados por execução (run_id).

## 🏗️ Arquitetura

```
PostgreSQL (Vendas) → Cloud Function → GCS (Bronze Layer)
    vendas_db              Python           bronze/vendas/
```

## 📦 Estrutura de Saída no GCS

```
bronze/vendas/
└── {run_id}/
    ├── extraction_manifest.json
    ├── produtos/
    │   ├── produtos.csv
    │   ├── produtos.json
    │   └── metadata.json
    ├── pedidos/
    │   ├── pedidos.csv
    │   ├── pedidos.json
    │   └── metadata.json
    └── ...
```

## 🚀 Deploy

### Pré-requisitos

1. **Google Cloud SDK** instalado
2. **Projeto GCP** configurado
3. **Secret Manager** com senha do PostgreSQL:
   ```bash
   echo -n "sua-senha" | gcloud secrets create postgres-vendas-password --data-file=-
   ```
4. **Bucket GCS** criado para bronze layer

### Deploy Automático

```bash
chmod +x deploy.sh
./deploy.sh
```

### Deploy Manual

```bash
gcloud functions deploy extract-vendas-to-gcs \
  --gen2 \
  --region=us-central1 \
  --runtime=python311 \
  --entry-point=extract_vendas_to_gcs \
  --trigger-http \
  --allow-unauthenticated \
  --memory=512MB \
  --timeout=540s \
  --set-env-vars="GCP_PROJECT_ID=seu-projeto,GCS_BUCKET_NAME=seu-bucket,POSTGRES_HOST=host,POSTGRES_PORT=5433,POSTGRES_DB=vendas_db,POSTGRES_USER=postgres" \
  --set-secrets="POSTGRES_PASSWORD=postgres-vendas-password:latest"
```

## 🔧 Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `GCP_PROJECT_ID` | ID do projeto GCP | - |
| `GCS_BUCKET_NAME` | Nome do bucket GCS | - |
| `GCS_BASE_PATH` | Caminho base no GCS | `bronze/vendas` |
| `POSTGRES_HOST` | Host do PostgreSQL | - |
| `POSTGRES_PORT` | Porta do PostgreSQL | `5433` |
| `POSTGRES_DB` | Nome do banco | `vendas_db` |
| `POSTGRES_USER` | Usuário do banco | - |
| `POSTGRES_PASSWORD` | Senha (via Secret Manager) | - |
| `EXTRACT_FORMATS` | Formatos de saída | `csv,json` |

## 📡 Uso

### Extrair Todas as Tabelas

```bash
curl -X POST https://REGION-PROJECT_ID.cloudfunctions.net/extract-vendas-to-gcs
```

### Extrair Tabelas Específicas

```bash
curl -X POST https://REGION-PROJECT_ID.cloudfunctions.net/extract-vendas-to-gcs \
  -H "Content-Type: application/json" \
  -d '{
    "tables": ["produtos", "pedidos", "vendedores"]
  }'
```

### Resposta de Sucesso

```json
{
  "success": true,
  "run_id": "20240422T143000Z",
  "tables_extracted": 4,
  "total_records": 1250,
  "manifest_uri": "gs://bucket/bronze/vendas/20240422T143000Z/extraction_manifest.json",
  "tables": [
    {
      "table": "produtos",
      "records": 150,
      "files": [...]
    }
  ]
}
```

## 🧪 Teste Local

1. Copie `.env.example` para `.env` e configure
2. Execute:
   ```bash
   python main.py
   ```

## 📊 Tabelas Extraídas

- `produtos` - Catálogo de produtos
- `vendedores` - Cadastro de vendedores
- `pedidos` - Pedidos realizados
- `itens_pedido` - Itens dos pedidos

## 🔐 Permissões Necessárias

A Service Account precisa de:
- `roles/storage.objectAdmin` - Para escrever no GCS
- `roles/secretmanager.secretAccessor` - Para acessar secrets

## 📝 Logs

Visualizar logs:
```bash
gcloud functions logs read extract-vendas-to-gcs --region=us-central1 --limit=50
```

## 🔄 Agendamento

Para execução automática, configure Cloud Scheduler:

```bash
gcloud scheduler jobs create http extract-vendas-daily \
  --schedule="0 2 * * *" \
  --uri="https://REGION-PROJECT_ID.cloudfunctions.net/extract-vendas-to-gcs" \
  --http-method=POST \
  --time-zone="America/Sao_Paulo"
```

## 🐛 Troubleshooting

### Erro de Conexão

- Verifique se o PostgreSQL está acessível
- Confirme VPC Connector se necessário
- Valide credenciais no Secret Manager

### Timeout

- Aumente o timeout da função (máx 540s)
- Extraia tabelas específicas em vez de todas

### Erro de Permissão GCS

- Verifique permissões da Service Account
- Confirme que o bucket existe

## 📚 Referências

- [Cloud Functions Documentation](https://cloud.google.com/functions/docs)
- [Secret Manager](https://cloud.google.com/secret-manager/docs)
- [Cloud Storage](https://cloud.google.com/storage/docs)

---

**Made with Bob** 🤖