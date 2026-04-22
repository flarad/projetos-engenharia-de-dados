# Cloud Functions Knowledge Base

> **Purpose**: Google Cloud Functions patterns for serverless event-driven data processing and API endpoints
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/cloud-functions-fundamentals.md](concepts/cloud-functions-fundamentals.md) | Serverless architecture, triggers, cold starts, execution environment |
| [concepts/event-driven-patterns.md](concepts/event-driven-patterns.md) | Pub/Sub, Cloud Storage, Firestore triggers for data pipelines |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/data-ingestion-trigger.md](patterns/data-ingestion-trigger.md) | Trigger ETL pipeline on file upload to GCS |
| [patterns/api-data-endpoint.md](patterns/api-data-endpoint.md) | HTTP endpoint for data queries and transformations |
| [patterns/pubsub-data-processor.md](patterns/pubsub-data-processor.md) | Process streaming data from Pub/Sub messages |
| [patterns/bigquery-to-gcs-export.md](patterns/bigquery-to-gcs-export.md) | Scheduled BigQuery exports via Cloud Functions |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/triggers-reference.md](reference/triggers-reference.md) | Complete trigger types and configurations |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/function-config.yaml](specs/function-config.yaml) | Cloud Functions configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Serverless** | No server management, auto-scaling, pay-per-invocation |
| **Cold Start** | Initial latency when function instance starts (1-3s) |
| **Triggers** | Events that invoke functions (HTTP, Pub/Sub, Storage, etc.) |
| **Concurrency** | Multiple instances handle parallel requests automatically |
| **Timeout** | Max execution time: 60s (1st gen), 3600s (2nd gen) |
| **Memory** | 128MB to 32GB, affects CPU allocation |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/cloud-functions-fundamentals.md, concepts/event-driven-patterns.md |
| **Intermediate** | patterns/data-ingestion-trigger.md, patterns/pubsub-data-processor.md |
| **Advanced** | patterns/api-data-endpoint.md, patterns/bigquery-to-gcs-export.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| gcp-data-engineer | All files in this KB | Serverless data processing, event-driven pipelines |
| gcp-orchestrator | patterns/data-ingestion-trigger.md | Trigger-based pipeline orchestration |
| api-integrator | patterns/api-data-endpoint.md | Building data APIs with Cloud Functions |