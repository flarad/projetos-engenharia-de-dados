# Power BI Knowledge Base

> **Purpose**: Microsoft Power BI patterns for data visualization, DAX formulas, data modeling, and enterprise BI solutions
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/powerbi-fundamentals.md](concepts/powerbi-fundamentals.md) | Power BI architecture, datasets, reports, dashboards |
| [concepts/data-modeling.md](concepts/data-modeling.md) | Star schema, relationships, cardinality, cross-filtering |
| [concepts/dax-fundamentals.md](concepts/dax-fundamentals.md) | DAX syntax, context, calculated columns vs measures |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/bigquery-powerbi-integration.md](patterns/bigquery-powerbi-integration.md) | Connect Power BI to BigQuery with DirectQuery or Import |
| [patterns/incremental-refresh.md](patterns/incremental-refresh.md) | Optimize large datasets with incremental refresh policies |
| [patterns/row-level-security.md](patterns/row-level-security.md) | Implement RLS for multi-tenant data access control |
| [patterns/performance-optimization.md](patterns/performance-optimization.md) | Query folding, aggregations, and performance tuning |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/dax-functions.md](reference/dax-functions.md) | Complete DAX function reference |
| [reference/best-practices.md](reference/best-practices.md) | Power BI development best practices |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/powerbi-config.yaml](specs/powerbi-config.yaml) | Power BI configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Dataset** | Data model containing tables, relationships, and measures |
| **Report** | Interactive visualizations built on top of datasets |
| **Dashboard** | Collection of pinned visuals from multiple reports |
| **DAX** | Data Analysis Expressions - formula language for calculations |
| **DirectQuery** | Live connection to data source (no data import) |
| **Import Mode** | Data cached in Power BI for faster queries |
| **Composite Model** | Mix of Import and DirectQuery tables |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/powerbi-fundamentals.md, concepts/data-modeling.md |
| **Intermediate** | concepts/dax-fundamentals.md, patterns/bigquery-powerbi-integration.md |
| **Advanced** | patterns/incremental-refresh.md, patterns/row-level-security.md, patterns/performance-optimization.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| bi-specialist | All files in this KB | Power BI report development, DAX optimization, data modeling |
| gcp-data-engineer | patterns/bigquery-powerbi-integration.md | Integrate BigQuery with Power BI |