# Demo runbook

## Local analytics demo

```bash
cd realtime-event-pipeline
source .venv/bin/activate
pip install -r requirements.txt   # first time

bash scripts/run_dbt_duckdb.sh
python scripts/dq_raw_vs_mart.py
python scripts/export_powerbi_csvs.py
python dashboards/generate_demo_report.py
# open dashboards/demo_report.html
```

Suggested walkthrough:

1. Architecture (`docs/architecture.md`)
2. Metric definitions (`docs/metrics.md`)
3. `dbt test` / DQ script results
4. Sales / Products / Funnel in the HTML report or Power BI

## Streaming demo (Docker)

```bash
docker compose up -d
python producers/produce_events.py --duration 20
python spark/consume_to_raw.py --mode once --reset-checkpoint
# dbt --target postgres (skip seeds if RAW is already loaded)
python scripts/export_powerbi_csvs.py
```

## Clean-machine checklist

- [ ] Clone repo
- [ ] Python 3.10+ venv + `pip install -r requirements.txt`
- [ ] `bash scripts/run_dbt_duckdb.sh`
- [ ] `python scripts/dq_raw_vs_mart.py` → PASS
- [ ] `python dashboards/generate_demo_report.py` → open HTML
