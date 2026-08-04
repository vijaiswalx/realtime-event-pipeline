# Real-Time Event Analytics Pipeline

End-to-end streaming analytics for commerce events:

```
Python producers → Kafka (Redpanda) → PySpark → Warehouse RAW
        → dbt (staging / marts / metrics) → Power BI
```

## Architecture

```
page_view / add_to_cart / order events
        ↓
Kafka topics (keyed by user_id)
        ↓
PySpark micro-batch consumer (validate + quarantine)
        ↓
Warehouse RAW tables
        ↓
dbt staging → dims / fct_orders → metric views
        ↓
Power BI (or HTML demo report)
```

Details: [`docs/architecture.md`](./docs/architecture.md)

## Stack

| Layer | Technology |
|-------|------------|
| Event simulation | Python |
| Messaging | Redpanda (Kafka API) |
| Stream processing | PySpark (structured streaming, micro-batch) |
| Warehouse | DuckDB (local) / PostgreSQL |
| Modeling | dbt |
| BI | Power BI · Plotly HTML report |

## Metrics

| Metric | Definition |
|--------|------------|
| Order volume | Daily order count and revenue |
| Conversion rate | `order_sessions / view_sessions` per day |
| Top products | Revenue and order count by product |
| Funnel | view → cart → order (session counts) |

Full definitions: [`docs/metrics.md`](./docs/metrics.md)

## Quickstart (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
cp -n dbt/profiles.yml.example dbt/profiles.yml

bash scripts/run_dbt_duckdb.sh
python scripts/dq_raw_vs_mart.py
python scripts/export_powerbi_csvs.py
python dashboards/generate_demo_report.py
```

- HTML report: `dashboards/demo_report.html`
- Power BI CSVs: `dashboards/powerbi/data/` — see [`dashboards/POWERBI_BUILD.md`](./dashboards/POWERBI_BUILD.md)

## Streaming path (Docker)

```bash
docker compose up -d
python producers/produce_events.py --duration 20
python spark/consume_to_raw.py --mode once --reset-checkpoint
```

Then run dbt against the Postgres target and refresh BI exports.

## Project layout

```
producers/     Event simulators
consumers/     Kafka debug utilities
spark/         Kafka → RAW streaming job
dbt/           Staging, marts, metrics, tests
sql/           DDL, reporting views, DQ checks
dashboards/    Power BI assets + HTML demo
docs/          Architecture, metrics, runbooks
scripts/       Demo and export helpers
```

## Documentation

- [Architecture](./docs/architecture.md)
- [Metrics](./docs/metrics.md)
- [Warehouse notes](./docs/warehouse.md)
- [Demo runbook](./docs/demo-runbook.md)
- [Known limitations](./docs/known-limitations.md)
- [Power BI guide](./dashboards/POWERBI_BUILD.md)
