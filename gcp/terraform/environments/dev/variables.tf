# ============================================================================
# Development Environment - Variables
# ============================================================================

# ============================================================================
# GCP Configuration
# ============================================================================

variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "Região principal do GCP"
  type        = string
  default     = "us-central1"
}

variable "zone" {
  description = "Zona do GCP"
  type        = string
  default     = "us-central1-a"
}

# ============================================================================
# Storage Configuration
# ============================================================================

variable "bronze_bucket_name" {
  description = "Nome do bucket para camada Bronze"
  type        = string
}

variable "silver_bucket_name" {
  description = "Nome do bucket para camada Silver"
  type        = string
  default     = ""
}

variable "gold_bucket_name" {
  description = "Nome do bucket para camada Gold"
  type        = string
  default     = ""
}

# ============================================================================
# PostgreSQL Configuration
# ============================================================================

variable "postgres_host" {
  description = "Host do PostgreSQL"
  type        = string
  default     = "localhost"
}

variable "postgres_port" {
  description = "Porta do PostgreSQL"
  type        = string
  default     = "5432"
}

variable "postgres_db" {
  description = "Nome do banco de dados PostgreSQL"
  type        = string
  default     = "dados_sinteticos"
}

variable "postgres_user" {
  description = "Usuário do PostgreSQL"
  type        = string
  default     = "postgres"
}

variable "postgres_password" {
  description = "Senha do PostgreSQL (será armazenada no Secret Manager)"
  type        = string
  sensitive   = true
}

# ============================================================================
# Network Configuration
# ============================================================================

variable "vpc_connector_name" {
  description = "Nome do VPC Connector (se necessário)"
  type        = string
  default     = ""
}

variable "vpc_network" {
  description = "Nome da VPC network"
  type        = string
  default     = "default"
}

# ============================================================================
# Labels
# ============================================================================

variable "labels" {
  description = "Labels padrão para todos os recursos"
  type        = map(string)
  default = {
    environment = "dev"
    managed_by  = "terraform"
    team        = "data-engineering"
  }
}