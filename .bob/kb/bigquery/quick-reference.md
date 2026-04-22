# BigQuery Quick Reference

## SQL Syntax Essentials

| Operation | Syntax | Example |
|-----------|--------|---------|
| **Select with partition** | `WHERE _PARTITIONDATE = 'YYYY-MM-DD'` | `WHERE _PARTITIONDATE = '2026-04-17'` |
| **Table wildcard** | `FROM 'project.dataset.table_*'` | `FROM 'myproject.sales.orders_*'` |
| **Array unnest** | `UNNEST(array_column) AS item` | `UNNEST(tags) AS tag` |
| **Struct access** | `struct_column.field_name` | `address.city` |
| **Window function** | `OVER (PARTITION BY ... ORDER BY ...)` | `ROW_NUMBER() OVER (PARTITION BY id ORDER BY date DESC)` |

## Cost Optimization

| Technique | Savings | Implementation |
|-----------|---------|----------------|
| **Select specific columns** | ~90% | `SELECT col1, col2` instead of `SELECT *` |
| **Partition pruning** | ~95% | `WHERE _PARTITIONDATE = '2026-04-17'` |
| **Clustering** | 30-50% | `CLUSTER BY customer_id, date` |
| **Materialized views** | 80-95% | `CREATE MATERIALIZED VIEW ...` |
| **Query cache** | 100% | Enabled by default (24h) |
| **Approximate aggregation** | 50-80% | `APPROX_COUNT_DISTINCT()` |

## Partitioning Strategies

| Type | Use Case | Syntax |
|------|----------|--------|
| **Time-unit** | Time-series data | `PARTITION BY DATE(timestamp_column)` |
| **Integer range** | Sequential IDs | `PARTITION BY RANGE_BUCKET(id, GENERATE_ARRAY(0, 1000000, 10000))` |
| **Ingestion time** | No time column | `PARTITION BY _PARTITIONTIME` |

## Data Types

| BigQuery Type | Python Type | SQL Example |
|---------------|-------------|-------------|
| `INT64` | `int` | `CAST(value AS INT64)` |
| `FLOAT64` | `float` | `CAST(value AS FLOAT64)` |
| `STRING` | `str` | `CAST(value AS STRING)` |
| `BOOL` | `bool` | `CAST(value AS BOOL)` |
| `TIMESTAMP` | `datetime` | `TIMESTAMP('2026-04-17 10:00:00')` |
| `DATE` | `date` | `DATE('2026-04-17')` |
| `ARRAY<T>` | `list` | `[1, 2, 3]` |
| `STRUCT<...>` | `dict` | `STRUCT(1 AS id, 'name' AS name)` |
| `GEOGRAPHY` | - | `ST_GEOGPOINT(-73.9, 40.7)` |

## Common Functions

### Aggregation
```sql
COUNT(*), COUNT(DISTINCT col)
SUM(col), AVG(col), MIN(col), MAX(col)
APPROX_COUNT_DISTINCT(col)  -- Faster, ~98% accurate
APPROX_QUANTILES(col, 100)  -- Percentiles
```

### String
```sql
CONCAT(str1, str2)
SPLIT(str, delimiter)
REGEXP_EXTRACT(str, pattern)
LOWER(str), UPPER(str)
TRIM(str), LTRIM(str), RTRIM(str)
```

### Date/Time
```sql
CURRENT_DATE(), CURRENT_TIMESTAMP()
DATE_ADD(date, INTERVAL 1 DAY)
DATE_DIFF(date1, date2, DAY)
EXTRACT(YEAR FROM date)
FORMAT_TIMESTAMP('%Y-%m-%d', timestamp)
```

### Array
```sql
ARRAY_LENGTH(array)
ARRAY_CONCAT(array1, array2)
ARRAY_AGG(col)  -- Aggregate to array
UNNEST(array)   -- Expand array to rows
```

## Performance Patterns

### Efficient JOIN
```sql
-- ✅ Filter before JOIN
WITH filtered_orders AS (
  SELECT * FROM orders WHERE date = '2026-04-17'
)
SELECT o.*, c.name
FROM filtered_orders o
JOIN customers c ON o.customer_id = c.id
```

### Deduplication
```sql
-- ✅ Using ROW_NUMBER()
SELECT * EXCEPT(row_num)
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) as row_num
  FROM table
)
WHERE row_num = 1
```

### Incremental Load
```sql
-- ✅ MERGE for upsert
MERGE target T
USING source S
ON T.id = S.id
WHEN MATCHED THEN
  UPDATE SET T.value = S.value, T.updated_at = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN
  INSERT (id, value, created_at) VALUES (S.id, S.value, CURRENT_TIMESTAMP())
```

## Pricing (US Region)

| Service | Cost |
|---------|------|
| **Storage** | $0.02/GB/month (active), $0.01/GB/month (long-term) |
| **On-demand queries** | $6.25/TB scanned |
| **Flat-rate** | $2,000/month per 100 slots |
| **Streaming inserts** | $0.01 per 200 MB |
| **Storage API** | $1.10 per TB read |

## Limits

| Resource | Limit |
|----------|-------|
| **Max query size** | 1 MB |
| **Max result size** | 10 GB (compressed) |
| **Max columns** | 10,000 per table |
| **Max partitions** | 4,000 per table |
| **Max concurrent queries** | 100 (on-demand), unlimited (flat-rate) |
| **Max table size** | Unlimited |

## Best Practices Checklist

```text
[ ] Use partitioning for tables > 1 GB
[ ] Add clustering for common filter columns
[ ] Select only needed columns (avoid SELECT *)
[ ] Filter on partition column in WHERE clause
[ ] Use APPROX functions for large aggregations
[ ] Enable query cache (default)
[ ] Set maximum_bytes_billed for cost control
[ ] Use materialized views for repeated queries
[ ] Denormalize for read-heavy workloads
[ ] Monitor with INFORMATION_SCHEMA queries