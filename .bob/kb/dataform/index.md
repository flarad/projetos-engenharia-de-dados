# Dataform Knowledge Base

> **Purpose**: Google Cloud Dataform patterns for SQL-based data transformation workflows and data pipeline orchestration
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/dataform-fundamentals.md](concepts/dataform-fundamentals.md) | SQLX syntax, assertions, dependencies, incremental models |
| [concepts/workflow-orchestration.md](concepts/workflow-orchestration.md) | DAG execution, scheduling, dependency management |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/incremental-models.md](patterns/incremental-models.md) | Incremental table updates with merge logic |
| [patterns/data-quality-assertions.md](patterns/data-quality-assertions.md) | SQL-based data quality checks and assertions |
| [patterns/medallion-with-dataform.md](patterns/medallion-with-dataform.md) | Implementing Bronze/Silver/Gold layers with Dataform |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/sqlx-syntax.md](reference/sqlx-syntax.md) | Complete SQLX syntax reference |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/dataform-config.yaml](specs/dataform-config.yaml) | Dataform project configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **SQLX** | SQL with Jinja-like templating for reusable transformations |
| **Assertions** | Data quality checks that fail pipeline on violations |
| **Dependencies** | Automatic DAG creation from ref() and resolve() functions |
| **Incremental Models** | Update only new/changed data instead of full refresh |
| **Declarations** | Reference external tables not managed by Dataform |
| **Operations** | Non-table SQL operations (grants, procedures, etc.) |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/dataform-fundamentals.md |
| **Intermediate** | patterns/incremental-models.md, patterns/data-quality-assertions.md |
| **Advanced** | patterns/medallion-with-dataform.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| gcp-data-engineer | All files in this KB | Dataform workflow design, SQL transformations, data quality |
| medallion-architect | patterns/medallion-with-dataform.md | Implementing layered architecture with Dataform |