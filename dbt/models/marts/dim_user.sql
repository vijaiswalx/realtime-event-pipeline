with users as (
    select user_id, event_ts from {{ ref('stg_page_views') }}
    union all
    select user_id, event_ts from {{ ref('stg_cart_events') }}
    union all
    select user_id, event_ts from {{ ref('stg_orders') }}
)

select
    user_id,
    min(event_ts) as first_seen_ts,
    max(event_ts) as last_seen_ts
from users
where user_id is not null
group by user_id
