# Medallion Architecture Knowledge Base

> **Purpose**: Medallion (Bronze/Silver/Gold) architecture patterns for data lakehouse implementation across platforms
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/medallion-fundamentals.md](concepts/medallion-fundamentals.md) | Bronze/Silver/Gold layers, data maturity, lakehouse principles |
| [concepts/data-quality-layers.md](concepts/data-quality-layers.md) | Quality gates and validation at each layer |
| [concepts/schema-evolution.md](concepts/schema-evolution.md) | Handle schema changes across layers |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/bronze-ingestion.md](patterns/bronze-ingestion.md) | Raw data ingestion patterns for Bronze layer |
| [patterns/silver-transformation.md](patterns/silver-transformation.md) | Data cleaning and validation for Silver layer |
| [patterns/gold-aggregation.md](patterns/gold-aggregation.md) | Business metrics and aggregations for Gold layer |
| [patterns/cross-platform-medallion.md](patterns/cross-platform-medallion.md) | Implement medallion across BigQuery, Databricks, Snowflake |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/layer-responsibilities.md](reference/layer-responsibilities.md) | Complete layer responsibilities matrix |
| [reference/naming-conventions.md](reference/naming-conventions.md) | Naming standards for medallion architecture |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/medallion-config.yaml](specs/medallion-config.yaml) | Medallion architecture configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Bronze Layer** | Raw data ingestion - exact copy from source, no transformations |
| **Silver Layer** | Cleaned and validated data - deduplication, type casting, quality checks |
| **Gold Layer** | Business-ready data - aggregations, KPIs, denormalized for consumption |
| **Data Lakehouse** | Combines data lake flexibility with data warehouse structure |
| **Schema-on-Read** | Bronze layer flexibility - schema applied during read |
| **Schema-on-Write** | Silver/Gold enforcement - schema validated during write |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/medallion-fundamentals.md, concepts/data-quality-layers.md |
| **Intermediate** | patterns/bronze-ingestion.md, patterns/silver-transformation.md, patterns/gold-aggregation.md |
| **Advanced** | patterns/cross-platform-medallion.md, concepts/schema-evolution.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| medallion-architect | All files in this KB | Design and implement medallion architecture |
| gcp-data-engineer | patterns/cross-platform-medallion.md | Implement medallion in BigQuery |
| bi-specialist | patterns/gold-aggregation.md | Consume Gold layer for reporting |