# Warehouse

| Mode | Engine | Notes |
|------|--------|-------|
| **Local** | DuckDB (`data/warehouse.duckdb`) | dbt seeds → models; default for local runs |
| **Docker** | PostgreSQL (`event_analytics`) | Spark lands RAW tables |
| **Production target** | Snowflake `RAW` | Same logical table names; connector not configured in this repo |

Models and metrics: `dbt/` · [`metrics.md`](./metrics.md)
