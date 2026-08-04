#!/usr/bin/env python3
"""Row-count check: raw vs mart for the demo window."""

from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"


def main() -> int:
    if not DB.exists():
        raise SystemExit(f"missing {DB}")
    con = duckdb.connect(str(DB), read_only=True)
    rows = con.execute(
        """
        select
          (select count(*) from raw.orders) as raw_orders,
          (select count(*) from marts.fct_orders) as fct_orders,
          (select count(*) from raw.page_views) as raw_page_views,
          (select count(*) from staging.stg_page_views) as stg_page_views,
          (select count(*) from raw.cart_events) as raw_cart_events,
          (select count(*) from staging.stg_cart_events) as stg_cart_events
        """
    ).fetchone()
    labels = [
        "raw_orders",
        "fct_orders",
        "raw_page_views",
        "stg_page_views",
        "raw_cart_events",
        "stg_cart_events",
    ]
    result = dict(zip(labels, rows))
    for k, v in result.items():
        print(f"{k}={v}")

    ok = (
        result["raw_orders"] == result["fct_orders"]
        and result["raw_page_views"] == result["stg_page_views"]
        and result["raw_cart_events"] == result["stg_cart_events"]
    )
    print("status=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
