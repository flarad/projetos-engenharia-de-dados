# PySpark ETL Pipeline Pattern

> **Purpose**: Implementar pipeline ETL robusto com PySpark no Dataproc seguindo best practices
> **MCP Validated**: 2026-04-17

## When to Use

- Processar grandes volumes de dados (> 100 GB) com transformações complexas
- Executar ETL distribuído com Spark no Google Cloud
- Integrar dados de múltiplas fontes (GCS, BigQuery, APIs)
- Aplicar transformações que se beneficiam de processamento paralelo

## Implementation

```python
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType
from typing import Dict, Any
import logging

class DataprocETLPipeline:
    """
    Pipeline ETL com PySpark otimizado para Dataproc
    Segue padrão Extract → Transform → Load com validações
    """
    
    def __init__(self, app_name: str, config: Dict[str, Any]):
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        # Inicializar Spark Session com configurações otimizadas
        self.spark = (SparkSession.builder
            .appName(app_name)
            .config("spark.sql.adaptive.enabled", "true")  # Adaptive Query Execution
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
            .config("spark.sql.files.maxPartitionBytes", "128MB")
            .config("spark.sql.shuffle.partitions", "200")
            # BigQuery connector
            .config("spark.jars.packages", "com.google.cloud.spark:spark-bigquery-with-dependencies_2.12:0.32.0")
            # GCS connector (já incluído no Dataproc)
            .config("spark.hadoop.fs.gs.impl", "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFileSystem")
            .getOrCreate()
        )
        
        self.spark.sparkContext.setLogLevel("WARN")
        self.logger.info(f"Spark Session iniciada: {app_name}")
    
    def extract_from_gcs(self, path: str, format: str = "parquet") -> DataFrame:
        """
        EXTRACT: Ler dados do Google Cloud Storage
        
        Args:
            path: gs://bucket/path/to/data
            format: parquet, json, csv, avro
        """
        self.logger.info(f"Extraindo dados de {path} (formato: {format})")
        
        try:
            if format == "parquet":
                df = self.spark.read.parquet(path)
            elif format == "json":
                df = self.spark.read.json(path)
            elif format == "csv":
                df = self.spark.read.option("header", "true").csv(path)
            else:
                raise ValueError(f"Formato não suportado: {format}")
            
            self.logger.info(f"Extraídos {df.count():,} registros")
            return df
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair dados: {e}")
            raise
    
    def extract_from_bigquery(self, table: str, filter_clause: str = None) -> DataFrame:
        """
        EXTRACT: Ler dados do BigQuery com filtro opcional
        
        Args:
            table: project.dataset.table
            filter_clause: WHERE clause SQL (opcional)
        """
        self.logger.info(f"Extraindo dados do BigQuery: {table}")
        
        try:
            df = self.spark.read.format("bigquery") \
                .option("table", table) \
                .option("viewsEnabled", "true") \
                .option("materializationDataset", self.config.get("temp_dataset"))
            
            if filter_clause:
                df = df.option("filter", filter_clause)
            
            df = df.load()
            self.logger.info(f"Extraídos {df.count():,} registros do BigQuery")
            return df
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair do BigQuery: {e}")
            raise
    
    def transform_data(self, df: DataFrame) -> DataFrame:
        """
        TRANSFORM: Aplicar transformações de negócio
        - Limpeza de dados
        - Validações
        - Enriquecimento
        - Agregações
        """
        self.logger.info("Iniciando transformações")
        
        # 1. Remover duplicatas
        df = df.dropDuplicates(["order_id"])
        
        # 2. Validar e limpar dados
        df = df.filter(
            (F.col("quantity") > 0) & 
            (F.col("price") > 0) &
            (F.col("order_id").isNotNull())
        )
        
        # 3. Adicionar colunas calculadas
        df = df.withColumn(
            "total_amount",
            F.col("quantity") * F.col("price")
        )
        
        # 4. Adicionar metadados de processamento
        df = df.withColumn(
            "processed_at",
            F.current_timestamp()
        ).withColumn(
            "processing_date",
            F.current_date()
        )
        
        # 5. Categorizar clientes (exemplo de lógica de negócio)
        df = df.withColumn(
            "customer_segment",
            F.when(F.col("total_amount") > 1000, "Premium")
             .when(F.col("total_amount") > 500, "Gold")
             .otherwise("Standard")
        )
        
        # 6. Adicionar flags de qualidade
        df = df.withColumn(
            "is_valid",
            F.when(
                (F.col("customer_id").isNotNull()) &
                (F.col("product_id").isNotNull()) &
                (F.col("total_amount") > 0),
                True
            ).otherwise(False)
        )
        
        self.logger.info(f"Transformações concluídas: {df.count():,} registros válidos")
        return df
    
    def validate_data_quality(self, df: DataFrame) -> Dict[str, Any]:
        """
        Validar qualidade dos dados transformados
        """
        total_records = df.count()
        valid_records = df.filter(F.col("is_valid") == True).count()
        null_customer_ids = df.filter(F.col("customer_id").isNull()).count()
        
        quality_metrics = {
            "total_records": total_records,
            "valid_records": valid_records,
            "invalid_records": total_records - valid_records,
            "quality_score": valid_records / total_records if total_records > 0 else 0,
            "null_customer_ids": null_customer_ids
        }
        
        self.logger.info(f"Métricas de qualidade: {quality_metrics}")
        
        # Alertar se qualidade abaixo do threshold
        if quality_metrics["quality_score"] < 0.95:
            self.logger.warning(
                f"⚠️ Qualidade dos dados abaixo do esperado: "
                f"{quality_metrics['quality_score']:.2%}"
            )
        
        return quality_metrics
    
    def load_to_gcs(self, df: DataFrame, path: str, mode: str = "overwrite"):
        """
        LOAD: Gravar dados no Google Cloud Storage
        
        Args:
            df: DataFrame a ser gravado
            path: gs://bucket/path/to/output
            mode: overwrite, append
        """
        self.logger.info(f"Gravando dados em {path}")
        
        try:
            # Particionar por data para otimizar queries futuras
            df.write \
                .mode(mode) \
                .partitionBy("processing_date") \
                .parquet(path)
            
            self.logger.info(f"Dados gravados com sucesso em {path}")
            
        except Exception as e:
            self.logger.error(f"Erro ao gravar dados: {e}")
            raise
    
    def load_to_bigquery(
        self, 
        df: DataFrame, 
        table: str, 
        mode: str = "overwrite",
        partition_field: str = None
    ):
        """
        LOAD: Gravar dados no BigQuery
        
        Args:
            df: DataFrame a ser gravado
            table: project.dataset.table
            mode: overwrite, append
            partition_field: Campo para particionamento (opcional)
        """
        self.logger.info(f"Gravando dados no BigQuery: {table}")
        
        try:
            writer = df.write.format("bigquery") \
                .option("table", table) \
                .option("temporaryGcsBucket", self.config.get("temp_bucket")) \
                .mode(mode)
            
            if partition_field:
                writer = writer.option("partitionField", partition_field) \
                    .option("partitionType", "DAY")
            
            writer.save()
            
            self.logger.info(f"Dados gravados com sucesso no BigQuery: {table}")
            
        except Exception as e:
            self.logger.error(f"Erro ao gravar no BigQuery: {e}")
            raise
    
    def run_pipeline(self):
        """
        Executar pipeline ETL completo
        """
        try:
            self.logger.info("=== Iniciando Pipeline ETL ===")
            
            # EXTRACT
            raw_df = self.extract_from_gcs(
                path=self.config["input_path"],
                format=self.config.get("input_format", "parquet")
            )
            
            # TRANSFORM
            transformed_df = self.transform_data(raw_df)
            
            # VALIDATE
            quality_metrics = self.validate_data_quality(transformed_df)
            
            # LOAD
            if self.config.get("output_gcs"):
                self.load_to_gcs(
                    transformed_df,
                    path=self.config["output_gcs"],
                    mode=self.config.get("write_mode", "overwrite")
                )
            
            if self.config.get("output_bigquery"):
                self.load_to_bigquery(
                    transformed_df,
                    table=self.config["output_bigquery"],
                    mode=self.config.get("write_mode", "overwrite"),
                    partition_field="processing_date"
                )
            
            self.logger.info("=== Pipeline ETL Concluído com Sucesso ===")
            return quality_metrics
            
        except Exception as e:
            self.logger.error(f"Pipeline falhou: {e}")
            raise
        finally:
            self.spark.stop()


# Entry point para submissão no Dataproc
if __name__ == "__main__":
    import sys
    import json
    
    # Configuração via argumentos ou arquivo
    config = {
        "input_path": sys.argv[1] if len(sys.argv) > 1 else "gs://my-bucket/input/",
        "output_gcs": sys.argv[2] if len(sys.argv) > 2 else "gs://my-bucket/output/",
        "output_bigquery": sys.argv[3] if len(sys.argv) > 3 else "project.dataset.table",
        "temp_bucket": "my-temp-bucket",
        "temp_dataset": "temp_dataset"
    }
    
    pipeline = DataprocETLPipeline(
        app_name="ETL-Pipeline",
        config=config
    )
    
    metrics = pipeline.run_pipeline()
    print(json.dumps(metrics, indent=2))
```

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `spark.sql.adaptive.enabled` | `true` | Adaptive Query Execution para otimização dinâmica |
| `spark.sql.shuffle.partitions` | `200` | Número de partições para shuffle operations |
| `spark.sql.files.maxPartitionBytes` | `128MB` | Tamanho máximo de partição ao ler arquivos |
| `temporaryGcsBucket` | Required | Bucket GCS para dados temporários do BigQuery |

## Example Usage

```bash
# Submeter job para Dataproc
gcloud dataproc jobs submit pyspark \
    gs://my-bucket/scripts/etl_pipeline.py \
    --cluster=my-cluster \
    --region=us-central1 \
    -- \
    gs://my-bucket/input/ \
    gs://my-bucket/output/ \
    my-project.my_dataset.my_table
```

## See Also

- [patterns/ephemeral-clusters.md](ephemeral-clusters.md)
- [patterns/spark-bigquery-integration.md](spark-bigquery-integration.md)
- [concepts/spark-optimization.md](../concepts/spark-optimization.md)