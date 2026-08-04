-- Conversion = order sessions / page_view sessions (same definition as dbt)
CREATE OR REPLACE VIEW reporting.v_conversion_rate_daily AS
WITH views AS (
    SELECT CAST(ts AS DATE) AS date_day, COUNT(DISTINCT session_id) AS view_sessions
    FROM raw.page_views
    GROUP BY 1
),
orders AS (
    SELECT CAST(ts AS DATE) AS date_day, COUNT(DISTINCT session_id) AS order_sessions
    FROM raw.orders
    GROUP BY 1
)
SELECT
    COALESCE(v.date_day, o.date_day) AS date_day,
    COALESCE(v.view_sessions, 0) AS view_sessions,
    COALESCE(o.order_sessions, 0) AS order_sessions,
    CASE
        WHEN COALESCE(v.view_sessions, 0) = 0 THEN 0.0
        ELSE 1.0 * COALESCE(o.order_sessions, 0) / v.view_sessions
    END AS conversion_rate
FROM views v
FULL OUTER JOIN orders o ON v.date_day = o.date_day;
