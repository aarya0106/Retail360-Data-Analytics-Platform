USE retail360;

-- 1. Month-over-Month (MoM) Revenue Growth & Running Cumulative Revenue
WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS month_key,
        ROUND(SUM(revenue), 2) AS revenue,
        ROUND(SUM(profit), 2) AS profit
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY month_key
)
SELECT
    month_key,
    revenue,
    LAG(revenue) OVER (ORDER BY month_key) AS prev_month_revenue,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY month_key)) /
        NULLIF(LAG(revenue) OVER (ORDER BY month_key), 0),
        2
    ) AS mom_growth_pct,
    ROUND(SUM(revenue) OVER (ORDER BY month_key), 2) AS cumulative_revenue
FROM monthly_sales
ORDER BY month_key;

-- 2. Product Ranking Within Each Category & Category Revenue Share
WITH product_metrics AS (
    SELECT
        category,
        product,
        ROUND(SUM(revenue), 2) AS revenue,
        ROUND(SUM(profit), 2) AS profit
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY category, product
)
SELECT
    category,
    product,
    revenue,
    profit,
    DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS category_rank,
    ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY category), 2) AS pct_of_category_revenue
FROM product_metrics
ORDER BY category, category_rank;

-- 3. Customer Lifetime Value (CLV) & Repeat Purchase Cohort Summary
WITH customer_clv AS (
    SELECT
        c.customer_id,
        c.city,
        c.customer_segment,
        COUNT(DISTINCT o.order_id) AS order_count,
        ROUND(SUM(o.revenue), 2) AS lifetime_revenue,
        ROUND(SUM(o.profit), 2) AS lifetime_profit,
        DATEDIFF((SELECT MAX(order_date) FROM orders), MAX(o.order_date)) AS recency_days
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Delivered'
    GROUP BY c.customer_id, c.city, c.customer_segment
)
SELECT
    CASE
        WHEN order_count = 1 THEN 'One-Time Buyer (1 Order)'
        WHEN order_count BETWEEN 2 AND 3 THEN 'Repeat Buyer (2-3 Orders)'
        ELSE 'Frequent Buyer (4+ Orders)'
    END AS purchase_tier,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_customers,
    ROUND(AVG(lifetime_revenue), 2) AS avg_clv_revenue,
    ROUND(SUM(lifetime_revenue), 2) AS tier_total_revenue
FROM customer_clv
GROUP BY purchase_tier
ORDER BY avg_clv_revenue DESC;
