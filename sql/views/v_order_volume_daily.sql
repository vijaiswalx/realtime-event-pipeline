-- Hand-written reporting view (mirrors dbt metric order_volume_daily)
CREATE OR REPLACE VIEW reporting.v_order_volume_daily AS
SELECT
    CAST(ts AS DATE) AS date_day,
    COUNT(*) AS order_count,
    COUNT(DISTINCT user_id) AS ordering_users,
    SUM(amount) AS revenue_usd,
    SUM(quantity) AS units_sold
FROM raw.orders
GROUP BY CAST(ts AS DATE);
