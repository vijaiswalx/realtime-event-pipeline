-- Row-count sanity: RAW orders vs fct_orders (run after dbt)
-- DuckDB example:
--   SELECT (SELECT COUNT(*) FROM raw.orders) AS raw_orders,
--          (SELECT COUNT(*) FROM marts.fct_orders) AS fct_orders;

SELECT
    (SELECT COUNT(*) FROM raw.orders) AS raw_orders,
    (SELECT COUNT(*) FROM marts.fct_orders) AS fct_orders,
    (SELECT COUNT(*) FROM raw.orders) - (SELECT COUNT(*) FROM marts.fct_orders) AS delta;
