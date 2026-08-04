-- Order volume by day (count of orders + revenue)
select
    event_date as date_day,
    count(*) as order_count,
    count(distinct user_id) as ordering_users,
    sum(amount) as revenue_usd,
    sum(quantity) as units_sold
from {{ ref('fct_orders') }}
group by event_date
order by event_date
