select
    o.event_id,
    o.order_id,
    o.user_id,
    o.session_id,
    o.product_id,
    o.category,
    o.quantity,
    o.amount,
    o.currency,
    o.event_ts,
    o.event_date,
    o.ingest_ts
from {{ ref('stg_orders') }} o
