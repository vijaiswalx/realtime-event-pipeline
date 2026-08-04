with products as (
    select product_id, category from {{ ref('stg_page_views') }}
    union
    select product_id, category from {{ ref('stg_cart_events') }}
    union
    select product_id, category from {{ ref('stg_orders') }}
)

select
    product_id,
    max(category) as category
from products
where product_id is not null
group by product_id
