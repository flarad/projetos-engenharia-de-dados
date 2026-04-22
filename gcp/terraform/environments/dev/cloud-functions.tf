# ============================================================================
# Cloud Functions - Development Environment
# ============================================================================
# Configuração das Cloud Functions para o ambiente de desenvolvimento
# ============================================================================

# ============================================================================
# Data Sources
# ============================================================================

data "google_project" "project" {
  project_id = var.project_id
}

# ============================================================================
# Service Account para Cloud Functions
# ============================================================================

resource "google_service_account" "cloud_function_sa" {
  account_id   = "cloud-function-sa"
  display_name = "Cloud Functions Service Account"
  description  = "Service Account para executar Cloud Functions"
  project      = var.project_id
}

# Permissões para o Service Account
resource "google_project_iam_member" "cloud_function_storage_admin" {
  project = var.project_id
  role    = "roles/storage.admin"
  member  = "serviceAccount:${google_service_account.cloud_function_sa.email}"
}

resource "google_project_iam_member" "cloud_function_secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${google_service_account.cloud_function_sa.email}"
}

# ============================================================================
# Bucket para código fonte das Cloud Functions
# ============================================================================

resource "google_storage_bucket" "cloud_functions_source" {
  name          = "${var.project_id}-cloud-functions-source"
  location      = var.region
  project       = var.project_id
  force_destroy = true

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      num_newer_versions = 3
    }
    action {
      type = "Delete"
    }
  }

  labels = {
    environment = "dev"
    purpose     = "cloud-functions-source"
    managed_by  = "terraform"
  }
}

# ============================================================================
# Upload do código fonte - Extract PostgreSQL to GCS
# ============================================================================

# Criar arquivo zip do código fonte
data "archive_file" "extract_postgres_source" {
  type        = "zip"
  source_dir  = "${path.module}/../../cloud-functions/extract-postgres-to-gcs"
  output_path = "${path.module}/.terraform/tmp/extract-postgres-to-gcs.zip"
  excludes = [
    "README.md",
    "deploy.sh",
    "test_local.py",
    ".env.example",
    ".gitignore",
    "config.yaml",
    "__pycache__",
    "*.pyc"
  ]
}

# Upload do código para o bucket
resource "google_storage_bucket_object" "extract_postgres_source" {
  name   = "extract-postgres-to-gcs-${data.archive_file.extract_postgres_source.output_md5}.zip"
  bucket = google_storage_bucket.cloud_functions_source.name
  source = data.archive_file.extract_postgres_source.output_path
}

# ============================================================================
# Secret Manager - PostgreSQL Password
# ============================================================================

resource "google_secret_manager_secret" "postgres_password" {
  secret_id = "postgres-password"
  project   = var.project_id

  replication {
    auto {}
  }

  labels = {
    environment = "dev"
    purpose     = "database-credentials"
  }
}

# Versão do secret (deve ser configurada manualmente ou via variável)
resource "google_secret_manager_secret_version" "postgres_password" {
  secret      = google_secret_manager_secret.postgres_password.id
  secret_data = var.postgres_password # Definir em terraform.tfvars ou via variável de ambiente
}

# ============================================================================
# Cloud Function: Extract PostgreSQL to GCS
# ============================================================================

module "extract_postgres_to_gcs" {
  source = "../../modules/cloud-function"

  # Configurações básicas
  project_id    = var.project_id
  function_name = "extract-postgres-to-gcs"
  region        = var.region
  environment   = "dev"
  description   = "Extrai dados do PostgreSQL e salva no Google Cloud Storage"

  # Runtime e código
  runtime     = "python311"
  entry_point = "extract_postgres_to_gcs"

  # Source code
  source_bucket = google_storage_bucket.cloud_functions_source.name
  source_object = google_storage_bucket_object.extract_postgres_source.name

  # Recursos
  memory        = "512M"
  cpu           = "1"
  timeout       = 540 # 9 minutos
  max_instances = 5
  min_instances = 0

  # Service Account
  service_account_email = google_service_account.cloud_function_sa.email

  # Ingress (permitir acesso público para testes em dev)
  ingress_settings = "ALLOW_ALL"

  # Variáveis de ambiente
  environment_variables = {
    GCP_PROJECT_ID  = var.project_id
    GCS_BUCKET_NAME = var.bronze_bucket_name
    GCS_BASE_PATH   = "bronze/postgres"
    POSTGRES_HOST   = var.postgres_host
    POSTGRES_PORT   = var.postgres_port
    POSTGRES_DB     = var.postgres_db
    POSTGRES_USER   = var.postgres_user
    EXTRACT_FORMATS = "csv,json"
  }

  # Secrets
  secret_environment_variables = [
    {
      key     = "POSTGRES_PASSWORD"
      secret  = google_secret_manager_secret.postgres_password.secret_id
      version = "latest"
    }
  ]

  # Permitir invocação pública (apenas para dev)
  invoker_members = ["allUsers"]

  # Schedule (executar diariamente às 2h da manhã)
  schedule          = "0 2 * * *"
  schedule_timezone = "America/Sao_Paulo"
  schedule_payload  = {}

  # Labels
  labels = {
    team       = "data-engineering"
    component  = "data-extraction"
    source     = "postgresql"
    destination = "gcs"
  }

  depends_on = [
    google_storage_bucket_object.extract_postgres_source,
    google_secret_manager_secret_version.postgres_password,
    google_project_iam_member.cloud_function_storage_admin,
    google_project_iam_member.cloud_function_secret_accessor
  ]
}

# ============================================================================
# Outputs
# ============================================================================

output "extract_postgres_function_url" {
  description = "URL da Cloud Function Extract PostgreSQL to GCS"
  value       = module.extract_postgres_to_gcs.function_uri
}

output "extract_postgres_function_name" {
  description = "Nome da Cloud Function"
  value       = module.extract_postgres_to_gcs.function_name
}

output "extract_postgres_scheduler_name" {
  description = "Nome do Cloud Scheduler job"
  value       = module.extract_postgres_to_gcs.scheduler_job_name
}

output "cloud_function_service_account" {
  description = "Service Account usado pelas Cloud Functions"
  value       = google_service_account.cloud_function_sa.email
}