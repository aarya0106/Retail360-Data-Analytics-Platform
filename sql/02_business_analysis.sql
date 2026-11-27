USE retail360;

-- 1. Executive KPI Summary
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT CASE WHEN order_status = 'Delivered' THEN order_id END) AS delivered_orders,
    COUNT(DISTINCT CASE WHEN order_status = 'Delivered' THEN customer_id END) AS active_customers,
    ROUND(SUM(CASE WHEN order_status = 'Delivered' THEN revenue ELSE 0 END), 2) AS total_revenue,
    ROUND(SUM(CASE WHEN order_status = 'Delivered' THEN profit ELSE 0 END), 2) AS total_profit,
    ROUND(
        100.0 * SUM(CASE WHEN order_status = 'Delivered' THEN profit ELSE 0 END) /
        NULLIF(SUM(CASE WHEN order_status = 'Delivered' THEN revenue ELSE 0 END), 0),
        2
    ) AS profit_margin_pct,
    ROUND(
        SUM(CASE WHEN order_status = 'Delivered' THEN revenue ELSE 0 END) /
        NULLIF(COUNT(DISTINCT CASE WHEN order_status = 'Delivered' THEN order_id END), 0),
        2
    ) AS average_order_value,
    ROUND(100.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM orders;

-- 2. Monthly Revenue, Profit & Order Trend
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS order_month,
    COUNT(DISTINCT order_id) AS delivered_orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct
FROM orders
WHERE order_status = 'Delivered'
GROUP BY order_month
ORDER BY order_month;

-- 3. Product & Category Performance
SELECT
    category,
    product,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct
FROM orders
WHERE order_status = 'Delivered'
GROUP BY category, product
ORDER BY revenue DESC;

-- 4. Regional Performance (Filtering High-Volume Regions via HAVING)
SELECT
    region,
    COUNT(DISTINCT order_id) AS delivered_orders,
    COUNT(DISTINCT customer_id) AS unique_customers,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct
FROM orders
WHERE order_status = 'Delivered'
GROUP BY region
HAVING SUM(revenue) > 25000
ORDER BY revenue DESC;

-- 5. Customer City & Segment Revenue Breakdown (INNER JOIN)
SELECT
    c.city,
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(o.revenue), 2) AS total_revenue,
    ROUND(AVG(o.revenue), 2) AS avg_order_value
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_status = 'Delivered'
GROUP BY c.city, c.customer_segment
ORDER BY total_revenue DESC;
