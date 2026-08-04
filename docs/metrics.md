# Metric definitions (Phase 3)

These definitions are authoritative for dashboards (Phase 4). Do not redefine in Power BI without updating this file.

## Order volume (daily)

| Field | Definition |
|-------|------------|
| `order_count` | Count of order events (`fct_orders` rows) per `event_date` |
| `ordering_users` | Distinct `user_id` with ≥1 order that day |
| `revenue_usd` | Sum of `amount` |
| `units_sold` | Sum of `quantity` |

Model: `marts.order_volume_daily` · SQL view: `reporting.v_order_volume_daily`

## Conversion rate (daily)

**Definition:**  
`conversion_rate = distinct sessions with an order / distinct sessions with a page_view`  
(on the same calendar day)

- Numerator: `count(distinct session_id)` from orders  
- Denominator: `count(distinct session_id)` from page views  
- If denominator = 0 → `0.0`

Model: `marts.conversion_rate_daily` · SQL view: `reporting.v_conversion_rate_daily`

## Top products

All-time (within loaded demo window):

- Rank by `revenue_usd` (primary)
- Also expose `order_count` and `units_sold`

Model: `marts.top_products` · SQL view: `reporting.v_top_products`

## Funnel (daily)

Session counts per day:

1. `view_sessions` — page_view  
2. `cart_sessions` — add_to_cart  
3. `order_sessions` — order  

Model: `marts.funnel_daily`
