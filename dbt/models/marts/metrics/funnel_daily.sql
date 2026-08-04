-- Funnel: view → cart → order (session grain per day)
with views as (
    select event_date, count(distinct session_id) as view_sessions
    from {{ ref('stg_page_views') }}
    group by event_date
),
carts as (
    select event_date, count(distinct session_id) as cart_sessions
    from {{ ref('stg_cart_events') }}
    group by event_date
),
orders as (
    select event_date, count(distinct session_id) as order_sessions
    from {{ ref('stg_orders') }}
    group by event_date
)

select
    coalesce(v.event_date, c.event_date, o.event_date) as date_day,
    coalesce(v.view_sessions, 0) as view_sessions,
    coalesce(c.cart_sessions, 0) as cart_sessions,
    coalesce(o.order_sessions, 0) as order_sessions
from views v
full outer join carts c on v.event_date = c.event_date
full outer join orders o on coalesce(v.event_date, c.event_date) = o.event_date
order by 1
