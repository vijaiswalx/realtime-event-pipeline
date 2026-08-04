with src as (
    select * from {{ source('raw', 'page_views') }}
)

select
    event_id,
    event_type,
    user_id,
    session_id,
    product_id,
    category,
    cast(ts as timestamp) as event_ts,
    cast(ts as date) as event_date,
    page,
    cast(_ingest_ts as timestamp) as ingest_ts,
    _topic as kafka_topic,
    _partition as kafka_partition,
    _offset as kafka_offset
from src
