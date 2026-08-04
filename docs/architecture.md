# Architecture — Real-Time Event Analytics Pipeline

```
Python producers
      ↓
Kafka / Redpanda topics
      ↓
PySpark micro-batch → RAW
      ↓
dbt staging → marts → metrics
      ↓
Power BI / HTML demo report
```

## Local analytics path

Use seeded RAW data in DuckDB — no broker required:

```
dbt seeds → raw.* → staging → marts/metrics
                → CSV export → Power BI
                → demo_report.html
```

## Streaming path

```
produce → Redpanda → Spark → Postgres raw.* → dbt (postgres) → BI
```

## Topics

| Topic | Partitions | Key |
|-------|------------|-----|
| `events.page_view` | 3 | `user_id` |
| `events.add_to_cart` | 3 | `user_id` |
| `events.order` | 3 | `user_id` |

## BI pages

1. **Sales trends** — daily orders + revenue  
2. **Product performance** — top products by revenue / orders  
3. **Engagement funnel** — view → cart → order + conversion rate  

Filters: date + category. Definitions: [`metrics.md`](./metrics.md).
