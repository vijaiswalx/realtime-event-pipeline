#!/usr/bin/env bash
# Local dbt run against DuckDB (seeds → models → tests).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p data
cp -n dbt/profiles.yml.example dbt/profiles.yml 2>/dev/null || true
export DBT_PROFILES_DIR="$ROOT/dbt"
cd dbt
dbt seed --target duckdb
dbt run --target duckdb
dbt test --target duckdb
echo "OK — warehouse at $ROOT/data/warehouse.duckdb"
