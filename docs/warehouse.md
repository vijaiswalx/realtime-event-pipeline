# Warehouse

| Mode | Engine | When |
|------|--------|------|
| **Low RAM (default)** | DuckDB file `data/warehouse.duckdb` | No Docker — dbt seeds → models |
| **Full stack** | PostgreSQL `event_analytics` | Docker available — Spark lands RAW |
| **Production target** | Snowflake `RAW` | Same table names when credentials exist |

See Phase 3: `dbt/` + [`metrics.md`](./metrics.md).
