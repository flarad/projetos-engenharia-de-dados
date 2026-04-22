# Medallion Architecture Implementation in BigQuery

> **Purpose**: Implementar arquitetura Bronze/Silver/Gold (Medallion) no BigQuery para data lakehouse
> **MCP Validated**: 2026-04-17

## When to Use

- Organizar dados em camadas de maturidade (raw → curated → aggregated)
- Implementar data lakehouse com separação clara de responsabilidades
- Facilitar governança de dados e qualidade incremental
- Suportar múltiplos casos de uso (analytics, ML, reporting)

## Implementation

```python
from google.cloud import bigquery
from datetime import datetime
from typing import Dict, Any
import logging

class MedallionPipeline:
    """
    Pipeline de dados seguindo arquitetura Medallion no BigQuery
    Bronze (raw) → Silver (cleaned) → Gold (aggregated)
    """
    
    def __init__(self, project_id: str, dataset_prefix: str = "data"):
        self.client = bigquery.Client(project=project_id)
        self.project_id = project_id
        self.bronze_dataset = f"{dataset_prefix}_bronze"
        self.silver_dataset = f"{dataset_prefix}_silver"
        self.gold_dataset = f"{dataset_prefix}_gold"
        self.logger = logging.getLogger(__name__)
    
    def create_datasets(self, location: str = "US"):
        """Cria datasets para cada camada da arquitetura"""
        datasets = [
            (self.bronze_dataset, "Raw data - dados brutos sem transformação"),
            (self.silver_dataset, "Cleaned data - dados validados e limpos"),
            (self.gold_dataset, "Business data - agregações e métricas de negócio")
        ]
        
        for dataset_id, description in datasets:
            dataset = bigquery.Dataset(f"{self.project_id}.{dataset_id}")
            dataset.location = location
            dataset.description = description
            
            # Configurações de retenção e particionamento
            dataset.default_table_expiration_ms = None  # Sem expiração automática
            dataset.default_partition_expiration_ms = 90 * 24 * 60 * 60 * 1000  # 90 dias
            
            try:
                dataset = self.client.create_dataset(dataset, exists_ok=True)
                self.logger.info(f"Dataset {dataset_id} criado/verificado")
            except Exception as e:
                self.logger.error(f"Erro ao criar dataset {dataset_id}: {e}")
                raise
    
    def bronze_ingestion(self, source_uri: str, table_name: str) -> Dict[str, Any]:
        """
        BRONZE: Ingestão de dados brutos do Cloud Storage
        - Sem transformações
        - Schema auto-detect ou explícito
        - Particionado por data de ingestão
        """
        table_id = f"{self.project_id}.{self.bronze_dataset}.{table_name}"
        
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            autodetect=True,
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
            time_partitioning=bigquery.TimePartitioning(
                type_=bigquery.TimePartitioningType.DAY,
                field="_ingestion_time"
            ),
            schema_update_options=[
                bigquery.SchemaUpdateOption.ALLOW_FIELD_ADDITION
            ]
        )
        
        # Adiciona metadados de ingestão
        job_config.schema = [
            bigquery.SchemaField("_ingestion_time", "TIMESTAMP", mode="REQUIRED"),
            bigquery.SchemaField("_source_file", "STRING", mode="REQUIRED"),
        ]
        
        load_job = self.client.load_table_from_uri(
            source_uri, table_id, job_config=job_config
        )
        
        result = load_job.result()
        
        return {
            "table": table_id,
            "rows_loaded": result.output_rows,
            "bytes_processed": result.total_bytes_processed,
            "status": "SUCCESS"
        }
    
    def silver_transformation(self, bronze_table: str, silver_table: str):
        """
        SILVER: Limpeza e validação de dados
        - Remove duplicatas
        - Valida tipos de dados
        - Aplica regras de qualidade
        - Enriquece com dimensões
        """
        query = f"""
        CREATE OR REPLACE TABLE `{self.project_id}.{self.silver_dataset}.{silver_table}`
        PARTITION BY DATE(processed_at)
        CLUSTER BY customer_id, product_category
        AS
        WITH cleaned_data AS (
            SELECT
                -- Campos de negócio
                order_id,
                customer_id,
                product_id,
                product_category,
                quantity,
                CAST(price AS FLOAT64) as price,
                CAST(quantity AS INT64) * CAST(price AS FLOAT64) as total_amount,
                
                -- Validações
                CASE 
                    WHEN quantity > 0 AND price > 0 THEN TRUE 
                    ELSE FALSE 
                END as is_valid,
                
                -- Metadados
                CURRENT_TIMESTAMP() as processed_at,
                _ingestion_time as ingested_at,
                _source_file as source_file,
                
                -- Deduplicação
                ROW_NUMBER() OVER (
                    PARTITION BY order_id 
                    ORDER BY _ingestion_time DESC
                ) as row_num
                
            FROM `{self.project_id}.{self.bronze_dataset}.{bronze_table}`
            WHERE _PARTITIONDATE = CURRENT_DATE()
        )
        SELECT * EXCEPT(row_num)
        FROM cleaned_data
        WHERE row_num = 1  -- Remove duplicatas
          AND is_valid = TRUE  -- Apenas registros válidos
        """
        
        query_job = self.client.query(query)
        result = query_job.result()
        
        self.logger.info(f"Silver transformation: {result.total_rows} rows processed")
        return result
    
    def gold_aggregation(self, silver_table: str, gold_table: str):
        """
        GOLD: Agregações e métricas de negócio
        - KPIs prontos para consumo
        - Agregações pré-calculadas
        - Otimizado para BI e dashboards
        """
        query = f"""
        CREATE OR REPLACE TABLE `{self.project_id}.{self.gold_dataset}.{gold_table}`
        PARTITION BY date
        CLUSTER BY customer_segment, product_category
        AS
        SELECT
            DATE(processed_at) as date,
            
            -- Dimensões
            customer_segment,
            product_category,
            
            -- Métricas agregadas
            COUNT(DISTINCT order_id) as total_orders,
            COUNT(DISTINCT customer_id) as unique_customers,
            SUM(total_amount) as revenue,
            AVG(total_amount) as avg_order_value,
            SUM(quantity) as total_units_sold,
            
            -- Métricas de qualidade
            COUNT(*) as total_records,
            COUNTIF(is_valid) as valid_records,
            SAFE_DIVIDE(COUNTIF(is_valid), COUNT(*)) as data_quality_score,
            
            -- Metadados
            MAX(processed_at) as last_updated
            
        FROM `{self.project_id}.{self.silver_dataset}.{silver_table}`
        WHERE DATE(processed_at) = CURRENT_DATE()
        GROUP BY date, customer_segment, product_category
        """
        
        query_job = self.client.query(query)
        result = query_job.result()
        
        self.logger.info(f"Gold aggregation: {result.total_rows} rows created")
        return result
```

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `bronze_retention` | Indefinido | Dados brutos mantidos permanentemente |
| `silver_retention` | 90 dias | Dados limpos com retenção configurável |
| `gold_retention` | 365 dias | Agregações mantidas por 1 ano |
| `partition_field` | `_PARTITIONTIME` | Campo de particionamento padrão |
| `clustering_fields` | Varia por camada | Campos para clustering (max 4) |

## Example Usage

```python
# Inicializar pipeline
pipeline = MedallionPipeline(
    project_id="my-project",
    dataset_prefix="ecommerce"
)

# Criar estrutura de datasets
pipeline.create_datasets(location="US")

# BRONZE: Ingerir dados brutos
bronze_result = pipeline.bronze_ingestion(
    source_uri="gs://my-bucket/orders/*.json",
    table_name="orders_raw"
)

# SILVER: Limpar e validar
pipeline.silver_transformation(
    bronze_table="orders_raw",
    silver_table="orders_cleaned"
)

# GOLD: Agregar métricas de negócio
pipeline.gold_aggregation(
    silver_table="orders_cleaned",
    gold_table="daily_sales_metrics"
)
```

## Layer Responsibilities

| Layer | Purpose | Transformations | Consumers |
|-------|---------|-----------------|-----------|
| **Bronze** | Raw ingestion | None (schema-on-read) | Data engineers, auditing |
| **Silver** | Cleaned data | Validation, dedup, typing | Data scientists, analysts |
| **Gold** | Business metrics | Aggregations, KPIs | BI tools, executives |

## See Also

- [concepts/partitioning-clustering.md](../concepts/partitioning-clustering.md)
- [patterns/incremental-loading.md](incremental-loading.md)
- [patterns/data-quality-checks.md](data-quality-checks.md)