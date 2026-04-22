# BigQuery Fundamentals

> **Purpose**: Core BigQuery architecture concepts and serverless data warehouse principles
> **Confidence**: HIGH
> **MCP Validated**: 2026-04-17

## Overview

BigQuery é um data warehouse serverless e altamente escalável do Google Cloud que separa armazenamento de computação, permitindo análise de petabytes de dados com SQL padrão. Utiliza arquitetura colunar e processamento distribuído massivamente paralelo (MPP).

## The Pattern

```python
from google.cloud import bigquery
from typing import List, Dict, Any

class BigQueryClient:
    """Cliente BigQuery com boas práticas de configuração"""
    
    def __init__(self, project_id: str, location: str = "US"):
        self.client = bigquery.Client(project=project_id, location=location)
        self.project_id = project_id
        self.location = location
    
    def execute_query(
        self, 
        query: str, 
        use_cache: bool = True,
        max_bytes_billed: int = None
    ) -> List[Dict[str, Any]]:
        """
        Executa query com controle de custo e cache
        
        Args:
            query: SQL query
            use_cache: Usar cache de resultados (padrão: True)
            max_bytes_billed: Limite de bytes processados (None = sem limite)
        """
        job_config = bigquery.QueryJobConfig(
            use_query_cache=use_cache,
            use_legacy_sql=False,  # Sempre usar Standard SQL
        )
        
        if max_bytes_billed:
            job_config.maximum_bytes_billed = max_bytes_billed
        
        query_job = self.client.query(query, job_config=job_config)
        results = query_job.result()
        
        # Log de métricas importantes
        print(f"Bytes processados: {query_job.total_bytes_processed:,}")
        print(f"Bytes faturados: {query_job.total_bytes_billed:,}")
        print(f"Slot time: {query_job.slot_millis / 1000:.2f}s")
        
        return [dict(row) for row in results]
```

## Quick Reference

| Conceito | Descrição | Exemplo |
|----------|-----------|---------|
| **Dataset** | Container lógico para tabelas | `project.dataset.table` |
| **Slot** | Unidade de capacidade computacional | 1 slot = 1 CPU virtual |
| **On-demand** | Paga por TB escaneado | $6.25/TB (US) |
| **Flat-rate** | Paga por slots reservados | $2,000/mês por 100 slots |
| **Cache** | Resultados armazenados 24h | Grátis, mesmo query = 0 custo |

## Common Mistakes

### Wrong

```sql
-- ❌ SELECT * escaneia todas as colunas
SELECT * 
FROM `project.dataset.large_table`
WHERE date = '2026-04-17';

-- ❌ Sem particionamento na cláusula WHERE
SELECT customer_id, SUM(amount)
FROM `project.dataset.orders`
GROUP BY customer_id;
```

### Correct

```sql
-- ✅ Seleciona apenas colunas necessárias
SELECT customer_id, order_id, amount
FROM `project.dataset.large_table`
WHERE date = '2026-04-17';

-- ✅ Filtra por coluna de particionamento
SELECT customer_id, SUM(amount)
FROM `project.dataset.orders`
WHERE _PARTITIONTIME = TIMESTAMP('2026-04-17')
GROUP BY customer_id;
```

## Architecture Components

| Componente | Função |
|------------|--------|
| **Dremel** | Query execution engine (MPP) |
| **Colossus** | Distributed storage system |
| **Borg** | Cluster management |
| **Jupiter** | Network fabric (1 Petabit/sec) |

## Pricing Models

### On-Demand
- **Custo**: $6.25 por TB escaneado (região US)
- **Quando usar**: Cargas de trabalho imprevisíveis, desenvolvimento
- **Primeiro TB/mês**: Grátis

### Flat-Rate
- **Custo**: $2,000/mês por 100 slots (baseline)
- **Quando usar**: Cargas previsíveis, >400 TB/mês
- **Vantagem**: Custo fixo, sem surpresas

## Related

- [concepts/partitioning-clustering.md](partitioning-clustering.md)
- [concepts/cost-optimization.md](cost-optimization.md)
- [patterns/incremental-loading.md](../patterns/incremental-loading.md)