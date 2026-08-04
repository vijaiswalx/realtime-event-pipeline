-- Top products by revenue and by order count (all time in demo window)
select
    product_id,
    category,
    count(*) as order_count,
    sum(quantity) as units_sold,
    sum(amount) as revenue_usd
from {{ ref('fct_orders') }}
group by product_id, category
order by revenue_usd desc
