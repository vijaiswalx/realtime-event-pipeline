-- Conversion rate = distinct order sessions / distinct page_view sessions (per day)
with views as (
    select event_date, count(distinct session_id) as view_sessions
    from {{ ref('stg_page_views') }}
    group by event_date
),
orders as (
    select event_date, count(distinct session_id) as order_sessions
    from {{ ref('stg_orders') }}
    group by event_date
)

select
    coalesce(v.event_date, o.event_date) as date_day,
    coalesce(v.view_sessions, 0) as view_sessions,
    coalesce(o.order_sessions, 0) as order_sessions,
    case
        when coalesce(v.view_sessions, 0) = 0 then 0.0
        else 1.0 * coalesce(o.order_sessions, 0) / v.view_sessions
    end as conversion_rate
from views v
full outer join orders o on v.event_date = o.event_date
order by 1
