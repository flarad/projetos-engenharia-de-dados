# GCP Orchestration Knowledge Base

> **Purpose**: Google Cloud orchestration patterns with Cloud Scheduler, Workflows, and Pub/Sub for data pipeline automation
> **MCP Validated**: 2026-04-17

## Quick Navigation

### Concepts (< 150 lines each)

| File | Purpose |
|------|---------|
| [concepts/cloud-scheduler-fundamentals.md](concepts/cloud-scheduler-fundamentals.md) | Cron-based job scheduling, time zones, retry policies |
| [concepts/cloud-workflows-fundamentals.md](concepts/cloud-workflows-fundamentals.md) | YAML-based workflow orchestration, state management, error handling |
| [concepts/pubsub-orchestration.md](concepts/pubsub-orchestration.md) | Event-driven orchestration with Pub/Sub topics and subscriptions |

### Patterns (< 200 lines each)

| File | Purpose |
|------|---------|
| [patterns/scheduler-triggered-pipeline.md](patterns/scheduler-triggered-pipeline.md) | Schedule data pipelines with Cloud Scheduler + Pub/Sub |
| [patterns/workflow-etl-orchestration.md](patterns/workflow-etl-orchestration.md) | Multi-step ETL orchestration with Cloud Workflows |
| [patterns/event-driven-pipeline.md](patterns/event-driven-pipeline.md) | Trigger pipelines on data arrival events |
| [patterns/error-handling-retry.md](patterns/error-handling-retry.md) | Robust error handling and retry strategies |

### Reference (Comprehensive)

| File | Purpose |
|------|---------|
| [reference/cron-expressions.md](reference/cron-expressions.md) | Cron syntax reference for Cloud Scheduler |
| [reference/workflow-syntax.md](reference/workflow-syntax.md) | Complete Workflows YAML syntax |

### Specs (Machine-Readable)

| File | Purpose |
|------|---------|
| [specs/orchestration-config.yaml](specs/orchestration-config.yaml) | Orchestration configuration specifications |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Fast lookup tables

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Cloud Scheduler** | Fully managed cron job service for triggering tasks on schedule |
| **Cloud Workflows** | Orchestrate GCP services with YAML-defined workflows |
| **Pub/Sub** | Asynchronous messaging for decoupled event-driven architectures |
| **Dead Letter Queue** | Handle failed messages after retry exhaustion |
| **Idempotency** | Ensure operations can be safely retried without side effects |
| **Backoff Strategy** | Exponential backoff for retry attempts |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/cloud-scheduler-fundamentals.md, concepts/pubsub-orchestration.md |
| **Intermediate** | patterns/scheduler-triggered-pipeline.md, patterns/event-driven-pipeline.md |
| **Advanced** | patterns/workflow-etl-orchestration.md, patterns/error-handling-retry.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| gcp-orchestrator | All files in this KB | Pipeline scheduling, workflow orchestration, event-driven automation |
| gcp-data-engineer | patterns/workflow-etl-orchestration.md | ETL pipeline orchestration |