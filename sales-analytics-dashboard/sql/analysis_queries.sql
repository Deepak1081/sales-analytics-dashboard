-- =========================================================
-- analysis_queries.sql
-- Business-intelligence queries run against sales_analytics.db
-- (star schema: fact_sales + dim_customer/dim_product/dim_region/dim_date)
-- =========================================================

-- 1) HEADLINE KPIs: Total Revenue, Total Profit, Orders, Avg Order Value, Margin %
SELECT
    ROUND(SUM(revenue), 2)                         AS total_revenue,
    ROUND(SUM(profit), 2)                          AS total_profit,
    COUNT(DISTINCT order_id)                       AS total_orders,
    ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    ROUND(SUM(profit) * 1.0 / NULLIF(SUM(revenue), 0) * 100, 2) AS profit_margin_pct
FROM fact_sales;


-- 2) MONTHLY SALES TREND
SELECT
    d.year_month,
    ROUND(SUM(f.revenue), 2) AS revenue,
    ROUND(SUM(f.profit), 2)  AS profit,
    COUNT(DISTINCT f.order_id) AS orders
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year_month
ORDER BY d.year_month;


-- 3) TOP 10 PRODUCTS BY REVENUE
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2)  AS total_profit,
    SUM(f.quantity)          AS units_sold
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;


-- 4) SALES & PROFIT BY REGION
SELECT
    r.region,
    r.country,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2)  AS total_profit,
    COUNT(DISTINCT f.order_id) AS orders
FROM fact_sales f
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.region, r.country
ORDER BY total_revenue DESC;


-- 5) CUSTOMER SEGMENTATION (Revenue & order count by segment)
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(DISTINCT f.order_id)    AS orders,
    ROUND(SUM(f.revenue), 2)      AS total_revenue,
    ROUND(AVG(f.revenue), 2)      AS avg_order_revenue
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY total_revenue DESC;


-- 6) TOP 10 CUSTOMERS BY LIFETIME REVENUE
SELECT
    c.customer_name,
    c.segment,
    ROUND(SUM(f.revenue), 2) AS lifetime_revenue,
    COUNT(DISTINCT f.order_id) AS total_orders
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_name, c.segment
ORDER BY lifetime_revenue DESC
LIMIT 10;


-- 7) CATEGORY PERFORMANCE (Revenue, Profit Margin %)
SELECT
    p.category,
    ROUND(SUM(f.revenue), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2)  AS total_profit,
    ROUND(SUM(f.profit) * 1.0 / NULLIF(SUM(f.revenue), 0) * 100, 2) AS profit_margin_pct
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;


-- 8) YEAR-OVER-YEAR REVENUE GROWTH
WITH yearly AS (
    SELECT d.year, SUM(f.revenue) AS revenue
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.year
)
SELECT
    year,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY year)) * 1.0
        / NULLIF(LAG(revenue) OVER (ORDER BY year), 0) * 100, 2
    ) AS yoy_growth_pct
FROM yearly
ORDER BY year;


-- 9) SALES REP LEADERBOARD
SELECT
    sales_rep,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(profit), 2)  AS total_profit,
    COUNT(DISTINCT order_id) AS orders
FROM fact_sales
GROUP BY sales_rep
ORDER BY total_revenue DESC;


-- 10) DISCOUNT IMPACT ON PROFIT MARGIN (bucketed)
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.1 THEN '1-10%'
        WHEN discount <= 0.2 THEN '11-20%'
        ELSE '20%+'
    END AS discount_band,
    ROUND(AVG(profit_margin) * 100, 2) AS avg_profit_margin_pct,
    ROUND(SUM(revenue), 2) AS total_revenue
FROM fact_sales
GROUP BY discount_band
ORDER BY avg_profit_margin_pct DESC;
