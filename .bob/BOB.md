# Pipeline de Dados GCP - Arquitetura Medalhão

## Visão Geral do Projeto

Pipeline de dados empresarial no Google Cloud Platform utilizando arquitetura medalhão (Bronze, Silver, Gold) para processamento e análise de dados em larga escala.

**IMPORTANTE:** Toda a infraestrutura GCP é gerenciada como código usando Terraform. O foco é **CONSTRUIR O CÓDIGO TERRAFORM**, não fazer deploy em produção.

## Papel do Agente Bob

### Objetivo Principal
**Construir código Terraform completo e production-ready** para toda a infraestrutura do pipeline de dados GCP.

### O que o Agente DEVE fazer:
✅ Escrever código Terraform modular e reutilizável
✅ Criar módulos para BigQuery, Dataproc, Cloud Functions, etc.
✅ Definir variáveis e outputs apropriados
✅ Documentar código com comentários
✅ Seguir best practices de Terraform
✅ Validar sintaxe com `terraform validate` e `terraform fmt`
✅ Gerar `terraform plan` para visualizar mudanças
✅ Versionar código no Git
✅ Criar documentação (README.md)

### O que o Agente NÃO DEVE fazer:
❌ Executar `terraform apply` em produção
❌ Criar recursos reais no GCP
❌ Fazer deploy de infraestrutura
❌ Modificar recursos existentes no GCP
❌ Usar comandos gcloud para criar recursos

### Fluxo de Trabalho do Agente

1. **Análise de Requisitos**
   - Entender necessidades do pipeline
   - Identificar recursos GCP necessários
   - Planejar estrutura de módulos

2. **Desenvolvimento Terraform**
   - Escrever código Terraform (.tf files)
   - Criar módulos reutilizáveis
   - Definir variáveis por ambiente
   - Configurar backend para state

3. **Validação Local**
   - `terraform init` (sem apply)
   - `terraform validate`
   - `terraform fmt -recursive`
   - `terraform plan` (dry-run)

4. **Documentação**
   - README.md com instruções
   - Comentários no código
   - Exemplos de uso
   - Diagramas de arquitetura

5. **Versionamento**
   - Commit no Git
   - Pull Request para review
   - **PARAR AQUI** - não fazer deploy

### Entrega Final
O agente entrega **CÓDIGO TERRAFORM PRONTO**, não infraestrutura deployada. O deploy será feito posteriormente por equipe de DevOps/SRE através de CI/CD controlado.

## Arquitetura GCP - Pipeline de Dados Medalhão

```
┌─────────────────────────────────────────────────────────────────────┐
│                          SOURCES (Ingestão)                          │
├─────────────────────────────────────────────────────────────────────┤
│  API REST/SOAP  │  BI Publisher  │  BCC (Business Content Catalog)  │
│  (Cloud Functions para extração)                                     │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                    BRONZE LAYER (Raw Data)                           │
├─────────────────────────────────────────────────────────────────────┤
│  BigQuery Dataset: bronze_*                                          │
│  • Dados brutos sem transformação                                    │
│  • Particionado por data de ingestão                                 │
│  • Schema flexível (JSON, STRUCT)                                    │
│  • Auditoria completa (timestamp, source, metadata)                  │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                  PROCESSAMENTO (Transformação)                       │
├─────────────────────────────────────────────────────────────────────┤
│  Dataproc (PySpark)  │  Dataform (SQL)  │  Cloud Functions (Python) │
│  • Limpeza de dados  │  • Transformações │  • Validações            │
│  • Deduplicação      │  • Agregações     │  • Enriquecimento        │
│  • Normalização      │  • Joins          │  • Qualidade             │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                    SILVER LAYER (Cleaned Data)                       │
├─────────────────────────────────────────────────────────────────────┤
│  BigQuery Dataset: silver_*                                          │
│  • Dados limpos e validados                                          │
│  • Schema definido e tipado                                          │
│  • Deduplicação aplicada                                             │
│  • Qualidade de dados garantida                                      │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                     GOLD LAYER (Business Data)                       │
├─────────────────────────────────────────────────────────────────────┤
│  BigQuery Dataset: gold_*                                            │
│  • Dados agregados para negócio                                      │
│  • Métricas e KPIs calculados                                        │
│  • Dimensões e fatos (Star Schema)                                   │
│  • Otimizado para consultas analíticas                               │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                    ORQUESTRAÇÃO & AGENDAMENTO                        │
├─────────────────────────────────────────────────────────────────────┤
│  Cloud Scheduler → Pub/Sub → Cloud Functions/Workflows              │
│  • Triggers baseados em tempo (cron)                                 │
│  • Triggers baseados em eventos                                      │
│  • Workflows para pipelines complexos                                │
│  • Retry e error handling                                            │
└────────────┬────────────────────────────────────────────────────────┘
             │
             v
┌─────────────────────────────────────────────────────────────────────┐
│                      VISUALIZAÇÃO & BI                               │
├─────────────────────────────────────────────────────────────────────┤
│  Power BI (Conectado ao BigQuery Gold Layer)                         │
│  • Dashboards executivos                                             │
│  • Relatórios operacionais                                           │
│  • Análises ad-hoc                                                   │
│  • Direct Query ou Import Mode                                       │
└─────────────────────────────────────────────────────────────────────┘
```

## Fluxo de Dados Detalhado

1. **Ingestão (Sources → Bronze)**
   - Cloud Functions extraem dados de APIs, BI Publisher e BCC
   - Dados salvos em formato bruto no BigQuery (bronze layer)
   - Metadados de auditoria adicionados automaticamente

2. **Transformação (Bronze → Silver)**
   - Dataproc processa grandes volumes com PySpark
   - Dataform executa transformações SQL incrementais
   - Cloud Functions validam e enriquecem dados

3. **Agregação (Silver → Gold)**
   - Dataform cria tabelas agregadas e dimensionais
   - Métricas de negócio calculadas
   - Otimizações para performance de queries

4. **Orquestração**
   - Cloud Scheduler agenda execuções periódicas
   - Pub/Sub gerencia mensagens entre componentes
   - Workflows orquestra pipelines complexos com dependências

5. **Consumo**
   - Power BI conecta ao Gold Layer
   - Agentes AI consultam via BigQuery API
   - Aplicações consomem via REST API

## Estrutura de Diretórios GCP

```
gcp/                                    # Código GCP
  cloud-functions/                      # Cloud Functions
    ingest-api/                         # Ingestão de APIs
      main.py                           # Handler principal
      requirements.txt                  # Dependências
      config.yaml                       # Configuração
    ingest-bi-publisher/                # Ingestão BI Publisher
      main.py
      requirements.txt
    ingest-bcc/                         # Ingestão BCC
      main.py
      requirements.txt
    transform-validation/               # Validações e enriquecimento
      main.py
      requirements.txt
  
  dataproc/                             # Jobs PySpark
    jobs/
      bronze_to_silver_customers.py     # Transformação customers
      bronze_to_silver_products.py      # Transformação products
      bronze_to_silver_orders.py        # Transformação orders
      bronze_to_silver_reviews.py       # Transformação reviews
    libs/
      data_quality.py                   # Funções de qualidade
      transformations.py                # Transformações comuns
      utils.py                          # Utilitários
    requirements.txt
  
  dataform/                             # Transformações SQL
    definitions/
      bronze/                           # Schemas bronze
        customers_raw.sqlx
        products_raw.sqlx
        orders_raw.sqlx
        reviews_raw.sqlx
      silver/                           # Transformações silver
        customers.sqlx
        products.sqlx
        orders.sqlx
        reviews.sqlx
      gold/                             # Agregações gold
        sales_metrics.sqlx
        customer_segments.sqlx
        product_performance.sqlx
        customer_lifetime_value.sqlx
    includes/                           # Macros e funções
      data_quality_macros.sqlx
      date_utils.sqlx
    dataform.json                       # Configuração Dataform
  
  workflows/                            # Workflows YAML
    daily-etl-pipeline.yaml             # Pipeline diário completo
    bronze-to-silver.yaml               # Pipeline bronze → silver
    silver-to-gold.yaml                 # Pipeline silver → gold
    data-quality-check.yaml             # Validações de qualidade
  
  terraform/                            # Infrastructure as Code (OBRIGATÓRIO)
    environments/                       # Configurações por ambiente
      dev/
        terraform.tfvars                # Variáveis dev
        backend.tf                      # Backend state dev
      staging/
        terraform.tfvars                # Variáveis staging
        backend.tf                      # Backend state staging
      prod/
        terraform.tfvars                # Variáveis prod
        backend.tf                      # Backend state prod
    modules/                            # Módulos reutilizáveis
      bigquery/                         # Módulo BigQuery
        main.tf
        variables.tf
        outputs.tf
      dataproc/                         # Módulo Dataproc
        main.tf
        variables.tf
        outputs.tf
      cloud-function/                   # Módulo Cloud Function
        main.tf
        variables.tf
        outputs.tf
      pubsub/                           # Módulo Pub/Sub
        main.tf
        variables.tf
        outputs.tf
      scheduler/                        # Módulo Scheduler
        main.tf
        variables.tf
        outputs.tf
      workflow/                         # Módulo Workflow
        main.tf
        variables.tf
        outputs.tf
      storage/                          # Módulo Cloud Storage
        main.tf
        variables.tf
        outputs.tf
    main.tf                             # Configuração principal
    bigquery.tf                         # Datasets e tabelas BigQuery
    dataproc.tf                         # Clusters Dataproc
    cloud-functions.tf                  # Cloud Functions
    pubsub.tf                           # Tópicos e subscrições Pub/Sub
    scheduler.tf                        # Jobs Cloud Scheduler
    workflows.tf                        # Workflows
    storage.tf                          # Buckets Cloud Storage
    iam.tf                              # Permissões e service accounts
    monitoring.tf                       # Alertas e dashboards
    variables.tf                        # Variáveis globais
    outputs.tf                          # Outputs
    versions.tf                         # Versões de providers
    backend.tf                          # Configuração de backend
    .terraform.lock.hcl                 # Lock de dependências
  
  config/                               # Configurações
    dev.yaml                            # Ambiente dev
    staging.yaml                        # Ambiente staging
    prod.yaml                           # Ambiente prod
    schemas/                            # Schemas JSON
      customer_schema.json
      product_schema.json
      order_schema.json
      review_schema.json
  
  scripts/                              # Scripts utilitários
    terraform/                          # Scripts Terraform
      init.sh                           # Inicializar Terraform
      plan.sh                           # Terraform plan
      apply.sh                          # Terraform apply
      destroy.sh                        # Terraform destroy
      validate.sh                       # Validar configuração
    git/                                # Scripts Git
      pre-commit.sh                     # Hook pre-commit
      setup-hooks.sh                    # Configurar hooks
    ci-cd/                              # Scripts CI/CD
      deploy-dev.sh                     # Deploy dev
      deploy-staging.sh                 # Deploy staging
      deploy-prod.sh                    # Deploy prod
    test-pipeline.sh                    # Testes de pipeline
  
  tests/                                # Testes
    unit/                               # Testes unitários
      test_transformations.py
      test_data_quality.py
    integration/                        # Testes de integração
      test_bronze_to_silver.py
      test_silver_to_gold.py
    e2e/                                # Testes end-to-end
      test_full_pipeline.py
  
  monitoring/                           # Monitoramento
    dashboards/                         # Dashboards Cloud Monitoring
      pipeline-health.json
      data-quality.json
      cost-analysis.json
    alerts/                             # Alertas
      pipeline-failures.yaml
      data-quality-issues.yaml
      cost-threshold.yaml
  
  power-bi/                             # Power BI
    templates/                          # Templates de relatórios
      sales-dashboard.pbix
      customer-analytics.pbix
      product-performance.pbix
    datasets/                           # Definições de datasets
      data-gold.json
    connections/                        # Configurações de conexão
      bigquery-connection.json
```

## Estrutura BigQuery (Datasets)

```
PROJECT_ID/
  bronze_data/                          # Raw data
    bronze_customers_raw
    bronze_products_raw
    bronze_orders_raw
    bronze_reviews_raw
    _metadata/                          # Tabelas de metadados
      ingestion_log
      source_tracking
  
  silver_data/                          # Cleaned data
    silver_customers
    silver_products
    silver_orders
    silver_reviews
    _quality/                           # Tabelas de qualidade
      validation_results
      data_quality_metrics
  
  gold_data/                            # Business data
    gold_sales_metrics
    gold_customer_segments
    gold_product_performance
    gold_customer_lifetime_value
    gold_cohort_analysis
    gold_churn_prediction
    _views/                             # Views para Power BI
      vw_sales_dashboard
      vw_customer_360
      vw_product_insights
```

## Estrutura Cloud Storage (GCS)

```
gs://data-lake/
  raw/                                  # Dados brutos
    api/
      YYYY/MM/DD/
        customers_*.json
        products_*.json
        orders_*.json
    bi-publisher/
      YYYY/MM/DD/
        reports_*.xml
    bcc/
      YYYY/MM/DD/
        catalog_*.csv
  
  staging/                              # Dados temporários
    dataproc/
      temp/
      checkpoints/
  
  processed/                            # Dados processados
    silver/
      YYYY/MM/DD/
        customers_*.parquet
        products_*.parquet
        orders_*.parquet
    gold/
      YYYY/MM/DD/
        sales_metrics_*.parquet
  
  scripts/                              # Scripts de processamento
    pyspark/
    dataform/
  
  configs/                              # Configurações
    schemas/
    mappings/
  
  exports/                              # Exports para Power BI
    YYYY/MM/DD/
      sales_dashboard_*.parquet
  
  backups/                              # Backups
    bigquery/
      YYYY/MM/DD/
```

## Domínios da Knowledge Base GCP

| Domínio | Caminho | Propósito |
|---------|---------|-----------|
| terraform | kb/terraform/ | **Infrastructure as Code (PRINCIPAL)** |
| git | kb/git/ | Versionamento e GitOps |
| bigquery | kb/bigquery/ | Data warehouse + arquitetura medalhão |
| dataproc | kb/dataproc/ | Processamento PySpark em larga escala |
| dataform | kb/dataform/ | Transformações SQL + pipeline ELT |
| cloud-functions | kb/cloud-functions/ | Serverless functions para ETL |
| cloud-scheduler | kb/cloud-scheduler/ | Agendamento de jobs |
| workflows | kb/workflows/ | Orquestração de pipelines |
| power-bi | kb/power-bi/ | Visualização e dashboards |
| ci-cd | kb/ci-cd/ | GitHub Actions, GitLab CI, Cloud Build |

## SubAgents GCP Disponíveis

| Agente | Categoria | Domínio |
|--------|-----------|---------|
| terraform-architect | infrastructure/ | **Especialista em Terraform e IaC (PRINCIPAL)** |
| gitops-engineer | infrastructure/ | Git workflows e CI/CD |
| gcp-data-engineer | ai-ml/ | Especialista em pipelines GCP |
| gcp-orchestrator | ai-ml/ | Orquestração Workflows + Scheduler |
| medallion-architect | domain/ | Design de arquitetura medalhão |
| api-integrator | domain/ | Integração de APIs e sources |
| bi-specialist | domain/ | Power BI + visualizações |

## Camadas Medalhão no BigQuery

### Bronze Layer (Raw Data)
```sql
-- Dataset: bronze_data
-- Tabelas: bronze_customers_raw, bronze_products_raw, bronze_orders_raw, bronze_reviews_raw

CREATE TABLE bronze_data.bronze_orders_raw (
  ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  source_system STRING,
  raw_data JSON,
  metadata STRUCT<
    api_version STRING,
    extraction_time TIMESTAMP,
    record_count INT64
  >
)
PARTITION BY DATE(ingestion_timestamp)
CLUSTER BY source_system;
```

### Silver Layer (Cleaned Data)
```sql
-- Dataset: silver_data
-- Tabelas: silver_customers, silver_products, silver_orders, silver_reviews

CREATE TABLE silver_data.silver_orders (
  order_id STRING NOT NULL,
  customer_id STRING NOT NULL,
  product_id STRING NOT NULL,
  quantity INT64,
  total_amount NUMERIC(10,2),
  status STRING,
  payment_method STRING,
  order_date DATE,
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  data_quality_score FLOAT64,
  _metadata STRUCT<
    source_table STRING,
    processed_at TIMESTAMP,
    validation_status STRING
  >
)
PARTITION BY order_date
CLUSTER BY customer_id, status;
```

### Gold Layer (Business Data)
```sql
-- Dataset: gold_data
-- Tabelas: gold_sales_metrics, gold_customer_segments, gold_product_performance

CREATE TABLE gold_data.gold_sales_metrics (
  metric_date DATE NOT NULL,
  customer_segment STRING,
  product_category STRING,
  total_orders INT64,
  total_revenue NUMERIC(12,2),
  avg_order_value NUMERIC(10,2),
  unique_customers INT64,
  repeat_customer_rate FLOAT64,
  calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY metric_date
CLUSTER BY customer_segment, product_category;
```

## Comandos Terraform e Git

### Terraform - Workflow Completo

```bash
# 1. Inicializar Terraform (primeira vez ou após mudanças em providers)
cd gcp/terraform/environments/dev
terraform init

# 2. Validar sintaxe
terraform validate

# 3. Formatar código
terraform fmt -recursive

# 4. Planejar mudanças (sempre antes de apply)
terraform plan -out=tfplan

# 5. Aplicar mudanças (após revisar o plan)
terraform apply tfplan

# 6. Ver estado atual
terraform show

# 7. Listar recursos
terraform state list

# 8. Destruir recursos (cuidado!)
terraform destroy
```

### Terraform - Comandos Avançados

```bash
# Import de recurso existente
terraform import google_bigquery_dataset.bronze_data projects/PROJECT_ID/datasets/bronze_data

# Mover recurso no state
terraform state mv google_bigquery_dataset.old google_bigquery_dataset.new

# Remover recurso do state (sem deletar no GCP)
terraform state rm google_bigquery_dataset.temp

# Atualizar state com recursos reais
terraform refresh

# Ver output específico
terraform output bigquery_dataset_ids

# Validar com checkov (security scanning)
checkov -d . --framework terraform

# Gerar documentação
terraform-docs markdown table . > README.md
```

### Git - Workflow de Desenvolvimento

```bash
# 1. Criar branch para feature
git checkout -b feature/add-gold-layer

# 2. Fazer mudanças no Terraform
# ... editar arquivos ...

# 3. Adicionar mudanças
git add gcp/terraform/

# 4. Commit com mensagem descritiva
git commit -m "feat(terraform): add gold layer datasets and tables"

# 5. Push para repositório remoto
git push origin feature/add-gold-layer

# 6. Criar Pull Request no GitHub/GitLab
# ... via interface web ...

# 7. Após aprovação, merge na main
git checkout main
git pull origin main
git merge feature/add-gold-layer
git push origin main

# 8. Tag de release
git tag -a v1.0.0 -m "Release v1.0.0: Initial pipeline"
git push origin v1.0.0
```

### Git - Comandos Úteis

```bash
# Ver histórico de mudanças em arquivo Terraform
git log --follow gcp/terraform/bigquery.tf

# Ver diff antes de commit
git diff gcp/terraform/

# Desfazer mudanças não commitadas
git checkout -- gcp/terraform/bigquery.tf

# Criar .gitignore para Terraform
cat > .gitignore << EOF
# Terraform
**/.terraform/*
*.tfstate
*.tfstate.*
*.tfvars
.terraform.lock.hcl
crash.log
override.tf
override.tf.json
*_override.tf
*_override.tf.json
.terraformrc
terraform.rc
EOF

# Ver branches remotas
git branch -r

# Limpar branches locais já merged
git branch --merged | grep -v "\*" | xargs -n 1 git branch -d
```

### CI/CD - GitHub Actions Example

```bash
# Criar workflow file
mkdir -p .github/workflows
cat > .github/workflows/terraform.yml << 'EOF'
name: Terraform CI/CD

on:
  pull_request:
    paths:
      - 'gcp/terraform/**'
  push:
    branches:
      - main
    paths:
      - 'gcp/terraform/**'

jobs:
  terraform:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v2
        with:
          terraform_version: 1.5.0
      
      - name: Terraform Init
        run: terraform init
        working-directory: gcp/terraform/environments/dev
      
      - name: Terraform Validate
        run: terraform validate
        working-directory: gcp/terraform/environments/dev
      
      - name: Terraform Plan
        run: terraform plan
        working-directory: gcp/terraform/environments/dev
        env:
          GOOGLE_CREDENTIALS: ${{ secrets.GCP_SA_KEY }}
      
      - name: Terraform Apply
        if: github.ref == 'refs/heads/main'
        run: terraform apply -auto-approve
        working-directory: gcp/terraform/environments/dev
        env:
          GOOGLE_CREDENTIALS: ${{ secrets.GCP_SA_KEY }}
EOF
```

### Comandos GCP (Apenas para Consulta/Debug)

**IMPORTANTE:** Não use comandos gcloud para criar recursos. Use Terraform!

```bash
# Consultar recursos existentes
gcloud projects list
gcloud compute regions list
gcloud services list --enabled

# Ver logs
gcloud logging read "resource.type=cloud_function" --limit 50

# Debug de permissões
gcloud projects get-iam-policy PROJECT_ID

# Listar recursos BigQuery
bq ls --project_id=PROJECT_ID

# Query para debug
bq query --use_legacy_sql=false \
  'SELECT COUNT(*) FROM `PROJECT_ID.silver_data.silver_orders`'

# Ver custos
gcloud billing accounts list
gcloud billing projects describe PROJECT_ID
```

## Troubleshooting

### Terraform

#### Erro: Backend initialization failed
```bash
# Solução: Verificar se bucket existe e permissões
gsutil ls gs://terraform-state-bucket
gcloud projects get-iam-policy PROJECT_ID

# Recriar backend config
terraform init -reconfigure
```

#### Erro: Resource already exists
```bash
# Solução: Importar recurso existente
terraform import google_bigquery_dataset.bronze_data projects/PROJECT_ID/datasets/bronze_data

# Ou remover do state se não deve ser gerenciado
terraform state rm google_bigquery_dataset.bronze_data
```

#### Erro: Provider version conflict
```bash
# Solução: Atualizar lock file
terraform init -upgrade

# Ou fixar versão específica em versions.tf
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}
```

#### Erro: Insufficient permissions
```bash
# Solução: Verificar service account permissions
gcloud projects get-iam-policy PROJECT_ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:serviceAccount:terraform@PROJECT_ID.iam.gserviceaccount.com"

# Adicionar roles necessárias via Terraform (iam.tf)
```

### Git

#### Conflito de merge
```bash
# Solução: Resolver conflitos manualmente
git status
# Editar arquivos com conflitos
git add .
git commit -m "resolve: merge conflicts"
```

#### Commit acidental de secrets
```bash
# Solução: Remover do histórico (CUIDADO!)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch terraform.tfvars" \
  --prune-empty --tag-name-filter cat -- --all

# Ou usar BFG Repo-Cleaner
bfg --delete-files terraform.tfvars
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

#### Branch desatualizada
```bash
# Solução: Rebase com main
git checkout feature/my-branch
git fetch origin
git rebase origin/main
# Resolver conflitos se houver
git push --force-with-lease
```

### CI/CD

#### GitHub Actions falha no terraform plan
```bash
# Verificar secrets configurados
# Settings → Secrets → Actions
# Necessário: GCP_SA_KEY, GCP_PROJECT_ID

# Verificar permissões do service account
# Deve ter roles: Editor, Storage Admin, BigQuery Admin
```

#### Deploy falha em produção
```bash
# Rollback usando Git
git revert HEAD
git push origin main

# Ou rollback Terraform
cd gcp/terraform/environments/prod
terraform plan -out=rollback.tfplan
terraform apply rollback.tfplan
```

### GCP (Recursos Gerenciados por Terraform)

#### BigQuery dataset não aparece
```bash
# Verificar se Terraform aplicou corretamente
terraform state show google_bigquery_dataset.bronze_data

# Verificar no GCP
bq ls --project_id=PROJECT_ID

# Se necessário, re-aplicar
terraform apply -target=google_bigquery_dataset.bronze_data
```

#### Cloud Function não responde
```bash
# Verificar logs via Terraform output
terraform output cloud_function_urls

# Ver logs no GCP
gcloud functions logs read FUNCTION_NAME --region=REGION --limit=50

# Verificar se código foi deployado
gcloud functions describe FUNCTION_NAME --region=REGION
```

#### Custos elevados
```bash
# Revisar recursos no Terraform
terraform state list | grep -E "(dataproc|bigquery)"

# Adicionar lifecycle rules no Terraform
resource "google_bigquery_table" "example" {
  # ...
  expiration_time = timestamp()
}

# Implementar auto-scaling no Dataproc
resource "google_dataproc_cluster" "example" {
  # ...
  cluster_config {
    autoscaling_config {
      policy_uri = google_dataproc_autoscaling_policy.example.name
    }
  }
}
```

### Best Practices para Troubleshooting

1. **Sempre verificar Terraform state primeiro**
   ```bash
   terraform state list
   terraform state show RESOURCE_NAME
   ```

2. **Usar terraform plan antes de apply**
   ```bash
   terraform plan -out=tfplan
   # Revisar mudanças
   terraform show tfplan
   terraform apply tfplan
   ```

3. **Manter logs de mudanças**
   ```bash
   # Commit messages descritivos
   git log --oneline --graph
   
   # Tags para releases
   git tag -l
   ```

4. **Backup do state antes de mudanças críticas**
   ```bash
   terraform state pull > backup-$(date +%Y%m%d-%H%M%S).tfstate
   ```

5. **Usar workspaces para ambientes**
   ```bash
   terraform workspace list
   terraform workspace select prod
   ```

## Convenções de Código

### Terraform
- Usar módulos para componentes reutilizáveis
- Nomenclatura: snake_case para recursos e variáveis
- Sempre incluir description em variáveis
- Usar locals para valores calculados
- Tags obrigatórias: environment, project, managed_by
- Versionar providers em versions.tf
- Backend remoto obrigatório (Cloud Storage)
- Separar ambientes em diretórios distintos

### Python
- Python 3.11+ com type hints
- Seguir PEP 8
- Docstrings em todas as funções
- Tratamento de erros robusto
- Logging estruturado
- Testes unitários obrigatórios

### Git
- Commits semânticos: feat, fix, docs, refactor, test, chore
- Branch naming: feature/, bugfix/, hotfix/, release/
- Pull Requests obrigatórios para main
- Code review antes de merge
- Squash commits ao fazer merge
- Tags para releases (semantic versioning)

### Arquivos
- Nomenclatura: kebab-case
- Arquivos KB: concepts < 150 linhas, patterns < 200 linhas
- README.md em cada diretório principal
- .gitignore configurado para Terraform
- Todo código production-ready

## Fluxo de Trabalho com Bob

### Princípios Fundamentais
1. **Code Only, No Deploy**: Bob escreve código Terraform, NÃO faz deploy
2. **Infrastructure as Code**: Todo recurso GCP definido em Terraform
3. **Validation Only**: Usar `terraform plan` para validar, NUNCA `terraform apply`
4. **Git Versioning**: Todo código deve ser versionado no Git
5. **Documentation First**: Documentar antes de entregar código

### Análise de Código
Use `read_file` para ler múltiplos arquivos relacionados simultaneamente (até 5 arquivos).
Use `list_code_definition_names` para entender a estrutura do código.
Use `search_files` para encontrar padrões específicos.

### Modificação de Código
Use `apply_diff` para mudanças pontuais e precisas.
Use `write_to_file` apenas para arquivos novos ou reescritas completas.
Use `insert_content` para adicionar linhas em posições específicas.

### Execução e Validação
Use `execute_command` para rodar comandos CLI, testes, ou validações.
Sempre explique o que o comando faz antes de executá-lo.

### Planejamento
Use `update_todo_list` para tarefas multi-etapas.
Use `ask_followup_question` quando precisar de esclarecimentos.

### Finalização
Use `attempt_completion` apenas quando a tarefa estiver completa e validada.

---

## Workflow Recomendado para Novas Features

1. **Planejamento**
   - Definir requisitos da feature
   - Desenhar arquitetura em Terraform
   - Identificar módulos reutilizáveis

2. **Desenvolvimento Local**
   - Criar branch: `git checkout -b feature/nome-da-feature`
   - Escrever código Terraform
   - Escrever código Python (Cloud Functions, PySpark)
   - Criar testes unitários

3. **Validação Local**
   - `terraform fmt -recursive`
   - `terraform validate`
   - `terraform plan`
   - Executar testes: `pytest`

4. **Versionamento**
   - `git add .`
   - `git commit -m "feat: descrição da feature"`
   - `git push origin feature/nome-da-feature`

5. **Code Review**
   - Criar Pull Request
   - CI/CD executa terraform plan automaticamente
   - Revisar mudanças com time
   - Aprovar PR

6. **Deploy**
   - Merge na branch main
   - CI/CD executa terraform apply automaticamente
   - Monitorar deploy
   - Validar recursos criados

7. **Documentação**
   - Atualizar README.md
   - Documentar módulos Terraform
   - Atualizar diagramas de arquitetura

---

**Nota para Bob:** Este projeto foca em pipelines de dados GCP com arquitetura medalhão, **gerenciado 100% via Terraform e Git**.

**REGRAS CRÍTICAS PARA O AGENTE BOB:**
- ✅ **CONSTRUIR** código Terraform completo e production-ready
- ✅ **VALIDAR** com `terraform init`, `terraform validate`, `terraform fmt`
- ✅ **GERAR** `terraform plan` para visualizar mudanças (dry-run)
- ✅ **VERSIONAR** código no Git com commits descritivos
- ✅ **DOCUMENTAR** código com README.md e comentários
- ❌ **NUNCA** executar `terraform apply` em produção
- ❌ **NUNCA** criar recursos reais no GCP
- ❌ **NUNCA** fazer deploy de infraestrutura
- ❌ **NUNCA** usar comandos gcloud para criar recursos

**OBJETIVO FINAL:** Entregar código Terraform pronto para ser revisado e posteriormente deployado por equipe de DevOps/SRE através de processo controlado de CI/CD.