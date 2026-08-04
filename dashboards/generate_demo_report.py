#!/usr/bin/env python3
"""Generate an interactive HTML demo dashboard from DuckDB marts (no Power BI needed).

Mirrors the three Power BI pages:
  1. Sales trends
  2. Product performance
  3. Engagement funnel

Usage:
  python dashboards/generate_demo_report.py
"""

from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "dashboards" / "demo_report.html"


def main() -> int:
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
    except ImportError as exc:
        raise SystemExit("install plotly: pip install plotly") from exc

    if not DB.exists():
        raise SystemExit(f"missing {DB} — run bash scripts/run_dbt_duckdb.sh first")

    con = duckdb.connect(str(DB), read_only=True)
    volume = con.execute("select * from marts.order_volume_daily order by date_day").fetchdf()
    conv = con.execute("select * from marts.conversion_rate_daily order by date_day").fetchdf()
    products = con.execute("select * from marts.top_products order by revenue_usd desc").fetchdf()
    funnel = con.execute("select * from marts.funnel_daily order by date_day").fetchdf()
    con.close()

    fig = make_subplots(
        rows=3,
        cols=2,
        subplot_titles=(
            "Sales trends — order count",
            "Sales trends — revenue (USD)",
            "Product performance — revenue",
            "Conversion rate (order sess / view sess)",
            "Engagement funnel — sessions by stage",
            "Top products — order count",
        ),
        specs=[
            [{"type": "scatter"}, {"type": "scatter"}],
            [{"type": "bar"}, {"type": "scatter"}],
            [{"type": "bar"}, {"type": "bar"}],
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.10,
    )

    fig.add_trace(
        go.Scatter(x=volume["date_day"], y=volume["order_count"], mode="lines+markers", name="orders"),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(x=volume["date_day"], y=volume["revenue_usd"], mode="lines+markers", name="revenue"),
        row=1,
        col=2,
    )
    fig.add_trace(
        go.Bar(x=products["product_id"], y=products["revenue_usd"], name="revenue"),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=conv["date_day"],
            y=conv["conversion_rate"],
            mode="lines+markers",
            name="conversion",
        ),
        row=2,
        col=2,
    )

    # Funnel: latest day stacked as grouped bars across stages
    if not funnel.empty:
        latest = funnel.iloc[-1]
        fig.add_trace(
            go.Bar(
                x=["view", "cart", "order"],
                y=[latest["view_sessions"], latest["cart_sessions"], latest["order_sessions"]],
                name=f"funnel {latest['date_day']}",
            ),
            row=3,
            col=1,
        )
    fig.add_trace(
        go.Bar(x=products["product_id"], y=products["order_count"], name="order_count"),
        row=3,
        col=2,
    )

    fig.update_layout(
        title_text="RTP demo dashboard — Sales · Products · Funnel",
        height=1100,
        showlegend=False,
        template="plotly_white",
    )
    fig.update_yaxes(tickformat=".0%", row=2, col=2)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(OUT), include_plotlyjs="cdn", full_html=True)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print("open in browser for the Phase 4 visual demo (Power BI alternate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
