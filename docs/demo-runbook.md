# Demo runbook

## A. Low RAM (default) — ~5 minutes

No Docker, no Spark, no Power BI Desktop required.

```bash
cd realtime-event-pipeline
source .venv/bin/activate
pip install -r requirements.txt   # first time

# 1) Rebuild marts
bash scripts/run_dbt_duckdb.sh

# 2) DQ: raw vs mart counts
python scripts/dq_raw_vs_mart.py

# 3) Export CSVs for Power BI
python scripts/export_powerbi_csvs.py

# 4) HTML dashboard (Power BI alternate)
python dashboards/generate_demo_report.py
# open dashboards/demo_report.html in a browser
```

Talk track:

1. Architecture diagram (`docs/architecture.md`)
2. Metric definitions (`docs/metrics.md`) — especially conversion
3. Show `dbt test` green / DQ script PASS
4. Walk Sales / Products / Funnel in the HTML report (or Power BI)

## B. Full stack (when RAM allows)

```bash
docker compose up -d
python producers/produce_events.py --duration 20
python spark/consume_to_raw.py --mode once --reset-checkpoint
# dbt --target postgres (skip seeds)
python scripts/export_powerbi_csvs.py   # or connect PBI to Postgres
```

## Friend / clean-machine checklist

- [ ] Clone repo
- [ ] Python 3.10+ venv + `pip install dbt-core dbt-duckdb plotly duckdb python-dotenv`
- [ ] `bash scripts/run_dbt_duckdb.sh`
- [ ] `python scripts/dq_raw_vs_mart.py` → PASS
- [ ] `python dashboards/generate_demo_report.py` → open HTML
