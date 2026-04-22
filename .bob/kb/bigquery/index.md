# BigQuery Knowledge Base

> **Purpose**: Google BigQuery patterns for data warehousing, SQL optimization, partitioning, clustering, and cost management
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/bigquery-fundamentals.md](concepts/bigquery-fundamentals.md) | Serverless architecture, slots, storage vs compute separation |
| [concepts/partitioning-clustering.md](concepts/partitioning-clustering.md) | Table partitioning strategies and clustering for query optimization |
| [concepts/cost-optimization.md](concepts/cost-optimization.md) | Query cost analysis, slot management, and billing best practices |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/medallion-implementation.md](patterns/medallion-implementation.md) | Bronze/Silver/Gold layer implementation in BigQuery |
| [patterns/incremental-loading.md](patterns/incremental-loading.md) | Efficient incremental data loading with MERGE statements |
| [patterns/data-quality-checks.md](patterns/data-quality-checks.md) | SQL-based data quality validation patterns |
| [patterns/materialized-views.md](patterns/materialized-views.md) | Materialized views for query performance optimization |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/sql-functions.md](reference/sql-functions.md) | BigQuery SQL functions reference |
| [reference/best-practices.md](reference/best-practices.md) | Comprehensive best practices guide |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/bigquery-config.yaml](specs/bigquery-config.yaml) | BigQuery configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Serverless** | No infrastructure management, automatic scaling, pay-per-query model |
| **Partitioning** | Dividing tables into segments based on column values (date, integer range) |
| **Clustering** | Organizing data within partitions for faster queries on specific columns |
| **Slots** | Units of computational capacity for query execution |
| **Flat-rate vs On-demand** | Pricing models: predictable monthly cost vs pay-per-TB-scanned |
| **Federated Queries** | Query external data sources (Cloud Storage, Bigtable, Spanner) |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/bigquery-fundamentals.md, concepts/partitioning-clustering.md |
| **Intermediate** | patterns/incremental-loading.md, patterns/data-quality-checks.md |
| **Advanced** | patterns/medallion-implementation.md, patterns/materialized-views.md, reference/best-practices.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| gcp-data-engineer | All files in this KB | BigQuery data warehouse design, query optimization, cost management |
| medallion-architect | patterns/medallion-implementation.md | Implementing Bronze/Silver/Gold architecture |