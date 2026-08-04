CREATE OR REPLACE VIEW reporting.v_top_products AS
SELECT
    product_id,
    category,
    COUNT(*) AS order_count,
    SUM(quantity) AS units_sold,
    SUM(amount) AS revenue_usd
FROM raw.orders
GROUP BY product_id, category
ORDER BY revenue_usd DESC;
