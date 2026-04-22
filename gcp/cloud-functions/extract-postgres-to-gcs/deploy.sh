#!/bin/bash

##############################################################################
# Script de Deploy - Cloud Function: Extract PostgreSQL to GCS
# 
# Descrição: Automatiza o deploy da Cloud Function que extrai dados do 
#            PostgreSQL e salva no Google Cloud Storage
#
# Uso: ./deploy.sh [environment]
#      environment: dev, staging, prod (padrão: dev)
##############################################################################

set -e  # Exit on error

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para print colorido
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Banner
echo "============================================================"
echo "  Cloud Function Deploy: Extract PostgreSQL to GCS"
echo "============================================================"
echo ""

# Verificar ambiente
ENVIRONMENT=${1:-dev}
print_info "Ambiente: $ENVIRONMENT"

# Configurações por ambiente
case $ENVIRONMENT in
    dev)
        PROJECT_ID="seu-projeto-dev"
        REGION="us-central1"
        BUCKET_NAME="data-lake-bronze-dev"
        POSTGRES_HOST="localhost"
        POSTGRES_DB="dados_sinteticos"
        MEMORY="512MB"
        TIMEOUT="540s"
        MAX_INSTANCES="5"
        ;;
    staging)
        PROJECT_ID="seu-projeto-staging"
        REGION="us-central1"
        BUCKET_NAME="data-lake-bronze-staging"
        POSTGRES_HOST="10.0.0.5"
        POSTGRES_DB="dados_sinteticos"
        MEMORY="512MB"
        TIMEOUT="540s"
        MAX_INSTANCES="10"
        ;;
    prod)
        PROJECT_ID="seu-projeto-prod"
        REGION="us-central1"
        BUCKET_NAME="data-lake-bronze-prod"
        POSTGRES_HOST="10.0.0.10"
        POSTGRES_DB="dados_sinteticos"
        MEMORY="1GB"
        TIMEOUT="540s"
        MAX_INSTANCES="20"
        ;;
    *)
        print_error "Ambiente inválido: $ENVIRONMENT"
        print_info "Ambientes válidos: dev, staging, prod"
        exit 1
        ;;
esac

# Variáveis da função
FUNCTION_NAME="extract-postgres-to-gcs"
RUNTIME="python311"
ENTRY_POINT="extract_postgres_to_gcs"
SERVICE_ACCOUNT="cloud-function-sa@${PROJECT_ID}.iam.gserviceaccount.com"

# Verificar se gcloud está instalado
if ! command -v gcloud &> /dev/null; then
    print_error "gcloud CLI não encontrado. Instale: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

print_success "gcloud CLI encontrado"

# Verificar autenticação
print_info "Verificando autenticação..."
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    print_error "Não autenticado no gcloud. Execute: gcloud auth login"
    exit 1
fi

ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)")
print_success "Autenticado como: $ACTIVE_ACCOUNT"

# Configurar projeto
print_info "Configurando projeto: $PROJECT_ID"
gcloud config set project "$PROJECT_ID"

# Verificar se o projeto existe
if ! gcloud projects describe "$PROJECT_ID" &> /dev/null; then
    print_error "Projeto $PROJECT_ID não encontrado"
    exit 1
fi

print_success "Projeto configurado"

# Verificar APIs necessárias
print_info "Verificando APIs necessárias..."
REQUIRED_APIS=(
    "cloudfunctions.googleapis.com"
    "cloudbuild.googleapis.com"
    "storage.googleapis.com"
    "secretmanager.googleapis.com"
)

for api in "${REQUIRED_APIS[@]}"; do
    if gcloud services list --enabled --filter="name:$api" --format="value(name)" | grep -q "$api"; then
        print_success "API habilitada: $api"
    else
        print_warning "API não habilitada: $api"
        print_info "Habilitando $api..."
        gcloud services enable "$api"
        print_success "API habilitada: $api"
    fi
done

# Verificar se o bucket existe
print_info "Verificando bucket: $BUCKET_NAME"
if gsutil ls -b "gs://$BUCKET_NAME" &> /dev/null; then
    print_success "Bucket existe: $BUCKET_NAME"
else
    print_warning "Bucket não encontrado: $BUCKET_NAME"
    read -p "Deseja criar o bucket? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        gsutil mb -p "$PROJECT_ID" -l "$REGION" "gs://$BUCKET_NAME"
        print_success "Bucket criado: $BUCKET_NAME"
    else
        print_error "Bucket necessário para continuar"
        exit 1
    fi
fi

# Verificar secret do PostgreSQL
print_info "Verificando secret: postgres-password"
if gcloud secrets describe postgres-password &> /dev/null; then
    print_success "Secret existe: postgres-password"
else
    print_warning "Secret não encontrado: postgres-password"
    read -p "Deseja criar o secret? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -sp "Digite a senha do PostgreSQL: " POSTGRES_PASSWORD
        echo
        echo -n "$POSTGRES_PASSWORD" | gcloud secrets create postgres-password \
            --data-file=- \
            --replication-policy="automatic"
        print_success "Secret criado: postgres-password"
    else
        print_error "Secret necessário para continuar"
        exit 1
    fi
fi

# Verificar Service Account
print_info "Verificando Service Account: $SERVICE_ACCOUNT"
if gcloud iam service-accounts describe "$SERVICE_ACCOUNT" &> /dev/null; then
    print_success "Service Account existe"
else
    print_warning "Service Account não encontrado"
    read -p "Deseja criar o Service Account? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        gcloud iam service-accounts create cloud-function-sa \
            --display-name="Cloud Function Service Account" \
            --description="Service Account para Cloud Functions"
        
        # Adicionar permissões
        gcloud projects add-iam-policy-binding "$PROJECT_ID" \
            --member="serviceAccount:$SERVICE_ACCOUNT" \
            --role="roles/storage.admin"
        
        gcloud secrets add-iam-policy-binding postgres-password \
            --member="serviceAccount:$SERVICE_ACCOUNT" \
            --role="roles/secretmanager.secretAccessor"
        
        print_success "Service Account criado e configurado"
    else
        print_error "Service Account necessário para continuar"
        exit 1
    fi
fi

# Confirmar deploy
echo ""
print_warning "Configurações do Deploy:"
echo "  Projeto: $PROJECT_ID"
echo "  Região: $REGION"
echo "  Função: $FUNCTION_NAME"
echo "  Runtime: $RUNTIME"
echo "  Memória: $MEMORY"
echo "  Timeout: $TIMEOUT"
echo "  Max Instances: $MAX_INSTANCES"
echo "  Bucket: $BUCKET_NAME"
echo "  PostgreSQL Host: $POSTGRES_HOST"
echo ""

read -p "Confirmar deploy? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_warning "Deploy cancelado"
    exit 0
fi

# Deploy da função
print_info "Iniciando deploy da Cloud Function..."
echo ""

gcloud functions deploy "$FUNCTION_NAME" \
    --gen2 \
    --runtime="$RUNTIME" \
    --region="$REGION" \
    --source=. \
    --entry-point="$ENTRY_POINT" \
    --trigger-http \
    --allow-unauthenticated \
    --memory="$MEMORY" \
    --timeout="$TIMEOUT" \
    --max-instances="$MAX_INSTANCES" \
    --service-account="$SERVICE_ACCOUNT" \
    --set-env-vars="GCP_PROJECT_ID=$PROJECT_ID,GCS_BUCKET_NAME=$BUCKET_NAME,GCS_BASE_PATH=bronze/postgres,POSTGRES_HOST=$POSTGRES_HOST,POSTGRES_PORT=5432,POSTGRES_DB=$POSTGRES_DB,POSTGRES_USER=postgres,EXTRACT_FORMATS=csv,json" \
    --set-secrets="POSTGRES_PASSWORD=postgres-password:latest"

# Verificar se o deploy foi bem-sucedido
if [ $? -eq 0 ]; then
    echo ""
    print_success "Deploy concluído com sucesso!"
    echo ""
    
    # Obter URL da função
    FUNCTION_URL=$(gcloud functions describe "$FUNCTION_NAME" \
        --region="$REGION" \
        --gen2 \
        --format="value(serviceConfig.uri)")
    
    print_info "URL da função: $FUNCTION_URL"
    echo ""
    
    # Instruções de teste
    print_info "Para testar a função, execute:"
    echo ""
    echo "  # Extrair todas as tabelas"
    echo "  curl -X POST $FUNCTION_URL"
    echo ""
    echo "  # Extrair tabelas específicas"
    echo "  curl -X POST $FUNCTION_URL \\"
    echo "    -H 'Content-Type: application/json' \\"
    echo "    -d '{\"tables\": [\"clientes\", \"transacoes\"]}'"
    echo ""
    
    # Instruções de logs
    print_info "Para ver os logs:"
    echo "  gcloud functions logs read $FUNCTION_NAME --region=$REGION --limit=50"
    echo ""
    
else
    print_error "Falha no deploy"
    exit 1
fi

echo "============================================================"
print_success "Deploy finalizado!"
echo "============================================================"

# Made with Bob
