# Dataproc Knowledge Base

> **Purpose**: Google Cloud Dataproc patterns for managed Spark/Hadoop clusters, job orchestration, and big data processing
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/dataproc-fundamentals.md](concepts/dataproc-fundamentals.md) | Managed Spark/Hadoop architecture, cluster types, autoscaling |
| [concepts/spark-optimization.md](concepts/spark-optimization.md) | Spark job optimization, memory tuning, partition strategies |
| [concepts/serverless-spark.md](concepts/serverless-spark.md) | Dataproc Serverless for batch workloads without cluster management |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/ephemeral-clusters.md](patterns/ephemeral-clusters.md) | Create-process-delete cluster pattern for cost optimization |
| [patterns/pyspark-etl.md](patterns/pyspark-etl.md) | PySpark ETL pipeline with best practices |
| [patterns/spark-bigquery-integration.md](patterns/spark-bigquery-integration.md) | Read/write data between Spark and BigQuery efficiently |
| [patterns/workflow-orchestration.md](patterns/workflow-orchestration.md) | Orchestrate Dataproc jobs with Cloud Workflows |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/cluster-configurations.md](reference/cluster-configurations.md) | Cluster sizing and configuration reference |
| [reference/spark-connectors.md](reference/spark-connectors.md) | GCS, BigQuery, and other connector configurations |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/dataproc-config.yaml](specs/dataproc-config.yaml) | Dataproc cluster configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Managed Clusters** | Fully managed Spark/Hadoop clusters with auto-scaling and monitoring |
| **Ephemeral Clusters** | Short-lived clusters created per job for cost optimization |
| **Serverless Spark** | Run Spark jobs without managing clusters (Dataproc Serverless) |
| **Autoscaling** | Automatic cluster scaling based on YARN metrics |
| **Component Gateway** | Web interfaces for Spark UI, YARN, HDFS without SSH |
| **Initialization Actions** | Scripts to customize cluster at creation time |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/dataproc-fundamentals.md, concepts/serverless-spark.md |
| **Intermediate** | patterns/pyspark-etl.md, patterns/spark-bigquery-integration.md |
| **Advanced** | patterns/ephemeral-clusters.md, patterns/workflow-orchestration.md, concepts/spark-optimization.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| gcp-data-engineer | All files in this KB | Dataproc cluster design, Spark job optimization, ETL pipelines |
| gcp-orchestrator | patterns/workflow-orchestration.md | Orchestrating Dataproc jobs with Workflows |