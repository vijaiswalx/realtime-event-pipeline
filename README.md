# Real-Time Event Analytics Pipeline

Commerce events → Kafka → PySpark → warehouse → dbt → Power BI (~2 YOE DE portfolio).

| Phase | Status | Deliverable |
|-------|--------|-------------|
| 1 | Done | Producers + schemas + peek + Redpanda compose |
| 2 | Done | PySpark → Postgres RAW (+ quarantine) |
| 3 | Done | dbt staging / marts / metrics (DuckDB, no Docker) |
| 4 | **Done** | Power BI CSVs + HTML demo + runbook / limitations |

Docs: [architecture](./docs/architecture.md) · [metrics](./docs/metrics.md) · [demo runbook](./docs/demo-runbook.md) · [limitations](./docs/known-limitations.md) · [Power BI guide](./dashboards/POWERBI_BUILD.md)

---

## Quick demo (low RAM — no Docker)

```bash
cd realtime-event-pipeline
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
cp -n dbt/profiles.yml.example dbt/profiles.yml

bash scripts/run_dbt_duckdb.sh
python scripts/dq_raw_vs_mart.py
python scripts/export_powerbi_csvs.py
python dashboards/generate_demo_report.py
```

Open `dashboards/demo_report.html` in a browser.

Power BI Desktop: import CSVs from `dashboards/powerbi/data/` — follow [`dashboards/POWERBI_BUILD.md`](./dashboards/POWERBI_BUILD.md).

---

## Stack

| Layer | Tech |
|-------|------|
| Events | Python producer |
| Broker | Redpanda (Kafka API) — optional Docker |
| Stream | PySpark micro-batch — optional |
| Warehouse | DuckDB (default) / Postgres (Docker) |
| Transform | dbt |
| BI | Power BI CSVs + Plotly HTML demo |

---

## Metrics (locked)

| Metric | Definition |
|--------|------------|
| Order volume | Daily order count + revenue |
| Conversion rate | `order_sessions / view_sessions` per day |
| Top products | Revenue + order count |
| Funnel | view → cart → order sessions |

Details: [`docs/metrics.md`](./docs/metrics.md)

---

## Capstone checklist

- [x] Architecture documented end-to-end
- [x] dbt tests green on demo load (`dbt test`)
- [x] Conversion definition matches dashboard/docs
- [x] Low-RAM demo runs without Docker
- [x] Known limitations written (no overclaim)
- [x] Raw vs mart row-count DQ script
- [x] Power BI page specs + CSV dataset export
- [x] HTML demo report as PBIX alternate

---

## Full Docker path (when RAM allows)

```bash
docker compose up -d
python producers/produce_events.py --duration 20
python spark/consume_to_raw.py --mode once --reset-checkpoint
# dbt --target postgres, then export / connect Power BI
```

---

## Repo layout

```
producers/   consumers/   spark/
dbt/         sql/         docs/
scripts/     dashboards/  # Power BI CSVs + HTML demo
```
