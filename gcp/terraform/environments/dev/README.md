# Terraform - Development Environment

## 📋 Descrição

Configuração Terraform para o ambiente de desenvolvimento do pipeline de dados, incluindo Cloud Functions, Storage Buckets, e recursos relacionados.

## 🏗️ Recursos Criados

### Cloud Functions
- **extract-postgres-to-gcs**: Extrai dados do PostgreSQL e salva no GCS

### Storage
- **Bucket Bronze**: Armazenamento de dados brutos
- **Bucket de Source Code**: Código fonte das Cloud Functions

### IAM
- **Service Account**: Para execução das Cloud Functions
- **Permissões**: Storage Admin, Secret Manager Accessor

### Secrets
- **postgres-password**: Senha do PostgreSQL no Secret Manager

### Scheduler
- **extract-postgres-daily**: Job agendado para extração diária

## 🚀 Como Usar

### 1. Pré-requisitos

```bash
# Instalar Terraform
# https://developer.hashicorp.com/terraform/downloads

# Autenticar no GCP
gcloud auth application-default login

# Configurar projeto
gcloud config set project SEU-PROJETO-ID
```

### 2. Configurar Variáveis

```bash
# Copiar arquivo de exemplo
cp terraform.tfvars.example terraform.tfvars

# Editar com seus valores
nano terraform.tfvars
```

### 3. Inicializar Terraform

```bash
# Inicializar providers e módulos
terraform init

# Validar configuração
terraform validate

# Visualizar plano de execução
terraform plan
```

### 4. Aplicar Configuração

```bash
# Aplicar mudanças
terraform apply

# Ou aplicar automaticamente (cuidado!)
terraform apply -auto-approve
```

### 5. Verificar Recursos

```bash
# Listar recursos criados
terraform state list

# Ver detalhes de um recurso
terraform state show module.extract_postgres_to_gcs.google_cloudfunctions2_function.function

# Ver outputs
terraform output
```

## 📊 Outputs

Após aplicar, você terá acesso aos seguintes outputs:

```bash
# URL da Cloud Function
terraform output extract_postgres_function_url

# Nome da função
terraform output extract_postgres_function_name

# Service Account
terraform output cloud_function_service_account
```

## 🔧 Configuração

### Variáveis Principais

| Variável | Descrição | Exemplo |
|----------|-----------|---------|
| `project_id` | ID do projeto GCP | `meu-projeto-dev` |
| `region` | Região principal | `us-central1` |
| `bronze_bucket_name` | Nome do bucket bronze | `data-lake-bronze-dev` |
| `postgres_host` | Host do PostgreSQL | `10.0.0.5` |
| `postgres_password` | Senha do PostgreSQL | `senha-segura` |

### Personalização

Para personalizar a Cloud Function, edite `cloud-functions.tf`:

```hcl
module "extract_postgres_to_gcs" {
  # ... configurações existentes ...
  
  # Alterar memória
  memory = "1Gi"
  
  # Alterar timeout
  timeout = 900  # 15 minutos
  
  # Alterar schedule
  schedule = "0 */6 * * *"  # A cada 6 horas
}
```

## 🧪 Testes

### Testar Cloud Function

```bash
# Obter URL da função
FUNCTION_URL=$(terraform output -raw extract_postgres_function_url)

# Invocar função
curl -X POST $FUNCTION_URL

# Invocar com tabelas específicas
curl -X POST $FUNCTION_URL \
  -H "Content-Type: application/json" \
  -d '{"tables": ["clientes", "transacoes"]}'
```

### Verificar Logs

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

## 🔄 Atualizações

### Atualizar Cloud Function

```bash
# Após modificar o código em gcp/cloud-functions/extract-postgres-to-gcs/
terraform apply

# Terraform detectará mudanças no hash do arquivo e fará redeploy
```

### Atualizar Variáveis de Ambiente

```bash
# Editar cloud-functions.tf
# Modificar environment_variables

# Aplicar mudanças
terraform apply
```

## 🗑️ Destruir Recursos

```bash
# Visualizar o que será destruído
terraform plan -destroy

# Destruir todos os recursos
terraform destroy

# Destruir recurso específico
terraform destroy -target=module.extract_postgres_to_gcs
```

## 📁 Estrutura de Arquivos

```
dev/
├── cloud-functions.tf          # Configuração das Cloud Functions
├── variables.tf                # Definição de variáveis
├── terraform.tfvars.example    # Exemplo de valores
├── terraform.tfvars            # Valores reais (não commitado)
├── README.md                   # Esta documentação
└── .terraform/                 # Diretório do Terraform (gerado)
```

## 🔒 Segurança

### Secrets

- ✅ Senha do PostgreSQL armazenada no Secret Manager
- ✅ Não commitar `terraform.tfvars` com credenciais
- ✅ Service Account com permissões mínimas

### .gitignore

Adicione ao `.gitignore`:

```
# Terraform
.terraform/
*.tfstate
*.tfstate.backup
terraform.tfvars
.terraform.lock.hcl
```

## 🐛 Troubleshooting

### Erro: "API not enabled"

```bash
# Habilitar APIs necessárias
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable secretmanager.googleapis.com
gcloud services enable cloudscheduler.googleapis.com
```

### Erro: "Insufficient permissions"

```bash
# Verificar permissões do usuário
gcloud projects get-iam-policy SEU-PROJETO-ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:user:SEU-EMAIL"

# Adicionar permissões necessárias
gcloud projects add-iam-policy-binding SEU-PROJETO-ID \
  --member="user:SEU-EMAIL" \
  --role="roles/editor"
```

### Erro: "Bucket already exists"

```bash
# Usar nome único para o bucket
# Editar terraform.tfvars e adicionar sufixo único
bronze_bucket_name = "data-lake-bronze-dev-12345"
```

## 📚 Referências

- [Terraform GCP Provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
- [Cloud Functions Terraform](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/cloudfunctions2_function)
- [Secret Manager Terraform](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/secret_manager_secret)

## 🤝 Contribuição

Para adicionar novos recursos:

1. Criar arquivo `.tf` apropriado
2. Adicionar variáveis em `variables.tf`
3. Adicionar outputs se necessário
4. Documentar no README
5. Testar com `terraform plan`

---

**Ambiente**: Development  
**Última atualização**: 2026-04-22  
**Versão Terraform**: >= 1.0