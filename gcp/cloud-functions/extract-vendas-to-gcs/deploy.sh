#!/bin/bash

# Script de deploy da Cloud Function - Extract Vendas to GCS
# Extrai dados do PostgreSQL (Vendas) e salva no Google Cloud Storage

set -e

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configurações
FUNCTION_NAME="extract-vendas-to-gcs"
REGION="us-central1"
RUNTIME="python311"
ENTRY_POINT="extract_vendas_to_gcs"
MEMORY="512MB"
TIMEOUT="540s"
MAX_INSTANCES="10"

# Variáveis de ambiente (substituir pelos valores reais)
GCP_PROJECT_ID="${GCP_PROJECT_ID:-seu-projeto-gcp}"
GCS_BUCKET_NAME="${GCS_BUCKET_NAME:-data-lake-bronze}"
POSTGRES_HOST="${POSTGRES_HOST:-seu-host-postgres}"
POSTGRES_PORT="${POSTGRES_PORT:-5433}"
POSTGRES_DB="${POSTGRES_DB:-vendas_db}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
SECRET_NAME="${SECRET_NAME:-postgres-vendas-password}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deploy Cloud Function: ${FUNCTION_NAME}${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Validar se gcloud está instalado
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}[ERRO] gcloud CLI não encontrado. Instale: https://cloud.google.com/sdk/docs/install${NC}"
    exit 1
fi

# Validar projeto
echo -e "${YELLOW}[INFO] Validando projeto GCP...${NC}"
CURRENT_PROJECT=$(gcloud config get-value project 2>/dev/null)
if [ -z "$CURRENT_PROJECT" ]; then
    echo -e "${RED}[ERRO] Nenhum projeto GCP configurado${NC}"
    echo "Execute: gcloud config set project PROJECT_ID"
    exit 1
fi
echo -e "${GREEN}[OK] Projeto: ${CURRENT_PROJECT}${NC}"

# Confirmar deploy
echo ""
echo -e "${YELLOW}Configurações do deploy:${NC}"
echo "  Função: ${FUNCTION_NAME}"
echo "  Região: ${REGION}"
echo "  Runtime: ${RUNTIME}"
echo "  Memória: ${MEMORY}"
echo "  Timeout: ${TIMEOUT}"
echo "  Bucket GCS: ${GCS_BUCKET_NAME}"
echo "  PostgreSQL: ${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}"
echo ""

read -p "Continuar com o deploy? (s/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Ss]$ ]]; then
    echo -e "${YELLOW}[INFO] Deploy cancelado${NC}"
    exit 0
fi

# Deploy da função
echo ""
echo -e "${YELLOW}[INFO] Iniciando deploy...${NC}"

gcloud functions deploy ${FUNCTION_NAME} \
    --gen2 \
    --region=${REGION} \
    --runtime=${RUNTIME} \
    --entry-point=${ENTRY_POINT} \
    --trigger-http \
    --allow-unauthenticated \
    --memory=${MEMORY} \
    --timeout=${TIMEOUT} \
    --max-instances=${MAX_INSTANCES} \
    --set-env-vars="GCP_PROJECT_ID=${GCP_PROJECT_ID},GCS_BUCKET_NAME=${GCS_BUCKET_NAME},GCS_BASE_PATH=bronze/vendas,POSTGRES_HOST=${POSTGRES_HOST},POSTGRES_PORT=${POSTGRES_PORT},POSTGRES_DB=${POSTGRES_DB},POSTGRES_USER=${POSTGRES_USER},EXTRACT_FORMATS=csv,json" \
    --set-secrets="POSTGRES_PASSWORD=${SECRET_NAME}:latest"

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}[OK] Deploy concluído com sucesso!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    
    # Obter URL da função
    FUNCTION_URL=$(gcloud functions describe ${FUNCTION_NAME} --region=${REGION} --gen2 --format='value(serviceConfig.uri)' 2>/dev/null)
    
    if [ -n "$FUNCTION_URL" ]; then
        echo -e "${GREEN}URL da função:${NC}"
        echo "${FUNCTION_URL}"
        echo ""
        echo -e "${YELLOW}Teste a função:${NC}"
        echo "curl -X POST ${FUNCTION_URL}"
        echo ""
        echo -e "${YELLOW}Ou com tabelas específicas:${NC}"
        echo "curl -X POST ${FUNCTION_URL} -H 'Content-Type: application/json' -d '{\"tables\": [\"produtos\", \"pedidos\"]}'"
    fi
else
    echo ""
    echo -e "${RED}========================================${NC}"
    echo -e "${RED}[ERRO] Falha no deploy${NC}"
    echo -e "${RED}========================================${NC}"
    exit 1
fi

# Made with Bob