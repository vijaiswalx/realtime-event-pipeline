#!/usr/bin/env python3
"""Export DuckDB marts/metrics to CSV for Power BI (or any BI tool).

Usage:
  python scripts/export_powerbi_csvs.py
"""

from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "dashboards" / "powerbi" / "data"

EXPORTS = {
    "order_volume_daily.csv": "select * from marts.order_volume_daily order by date_day",
    "conversion_rate_daily.csv": "select * from marts.conversion_rate_daily order by date_day",
    "top_products.csv": "select * from marts.top_products order by revenue_usd desc",
    "funnel_daily.csv": "select * from marts.funnel_daily order by date_day",
    "fct_orders.csv": """
        select event_id, order_id, user_id, session_id, product_id, category,
               quantity, amount, currency, event_ts, event_date
        from marts.fct_orders
        order by event_ts
    """,
    "dim_product.csv": "select * from marts.dim_product order by product_id",
    "dim_user.csv": "select * from marts.dim_user order by user_id",
    "dim_date.csv": "select * from marts.dim_date order by date_day",
}


def main() -> int:
    if not DB.exists():
        raise SystemExit(
            f"missing {DB} — run: bash scripts/run_dbt_duckdb.sh"
        )
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    for name, sql in EXPORTS.items():
        path = OUT / name
        con.execute(f"copy ({sql}) to '{path}' (header, delimiter ',')")
        n = con.execute(f"select count(*) from ({sql})").fetchone()[0]
        print(f"wrote {path.relative_to(ROOT)} rows={n}")
    con.close()
    print(f"done → {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
