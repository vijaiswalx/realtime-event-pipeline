# Architecture — Real-Time Event Analytics Pipeline

```
Python producers
      ↓
Kafka / Redpanda topics                 ← Phase 1 (Docker optional)
      ↓
PySpark micro-batch → RAW               ← Phase 2 (Docker optional)
      ↓
dbt staging → marts → metrics           ← Phase 3 (DuckDB seeds offline)
      ↓
Power BI / HTML demo report             ← Phase 4
```

## Low-RAM path (default)

```
dbt seeds → raw.* → staging → marts/metrics
                → CSV export → Power BI
                → demo_report.html
```

## Full path

```
produce → Redpanda → Spark → Postgres raw.* → dbt (postgres) → BI
```

## Topics

| Topic | Partitions | Key |
|-------|------------|-----|
| `events.page_view` | 3 | `user_id` |
| `events.add_to_cart` | 3 | `user_id` |
| `events.order` | 3 | `user_id` |

## BI pages (Phase 4)

1. **Sales trends** — daily orders + revenue  
2. **Product performance** — top products by revenue / orders  
3. **Engagement funnel** — view → cart → order + conversion rate  

Filters: date + category. Definitions: [`metrics.md`](./metrics.md).
