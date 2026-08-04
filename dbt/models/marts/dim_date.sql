with dates as (
    select event_date as date_day from {{ ref('stg_page_views') }}
    union
    select event_date as date_day from {{ ref('stg_cart_events') }}
    union
    select event_date as date_day from {{ ref('stg_orders') }}
)

select
    date_day,
    cast(extract(year from date_day) as integer) as year,
    cast(extract(month from date_day) as integer) as month,
    cast(extract(day from date_day) as integer) as day,
    cast(extract(dow from date_day) as integer) as day_of_week
from dates
where date_day is not null
