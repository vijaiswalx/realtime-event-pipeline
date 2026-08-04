with src as (
    select * from {{ source('raw', 'orders') }}
)

select
    event_id,
    event_type,
    user_id,
    session_id,
    order_id,
    product_id,
    category,
    cast(quantity as integer) as quantity,
    cast(amount as decimal(12, 2)) as amount,
    currency,
    cast(ts as timestamp) as event_ts,
    cast(ts as date) as event_date,
    cast(_ingest_ts as timestamp) as ingest_ts,
    _topic as kafka_topic,
    _partition as kafka_partition,
    _offset as kafka_offset
from src
