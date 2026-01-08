--Query 1: Monthly Sales Drill-Down
-- Business Scenario: [Copy scenario]
-- Demonstrates: Drill-down from Year to Quarter to Month
SELECT
    YEAR(d.date) AS year,
    CONCAT('Q', QUARTER(d.date)) AS quarter,
    MONTHNAME(d.date) AS month_name,
    SUM(f.sales_amount) AS total_sales,
    SUM(f.quantity) AS total_quantity
FROM
    fact_sales f
JOIN
    dim_date d ON f.date_id = d.date_id
WHERE
    YEAR(d.date) = 2024
GROUP BY
    YEAR(d.date),
    QUARTER(d.date),
    MONTH(d.date)
ORDER BY
    YEAR(d.date),
    QUARTER(d.date),
    MONTH(d.date);

-- Query 2: Top 10 Products by Revenue
-- Business Scenario: [Copy scenario]
-- Includes: Revenue percentage calculation

SELECT
    p.product_name,
    p.category,
    SUM(f.quantity) AS units_sold,
    SUM(f.sales_amount) AS revenue,
    ROUND(SUM(f.sales_amount) * 100.0 / total.total_revenue, 2) AS revenue_percentage
FROM
    fact_sales f
JOIN
    dim_product p ON f.product_id = p.product_id
CROSS JOIN
    (SELECT SUM(sales_amount) AS total_revenue FROM fact_sales) total
GROUP BY
    p.product_name,
    p.category,
    total.total_revenue
ORDER BY
    revenue DESC
LIMIT 10;

-- Query 3: Customer Segmentation
-- Business Scenario: [Copy scenario]
-- Segments: High/Medium/Low value customers

WITH customer_spending AS (
    SELECT
        c.customer_id,
        c.customer_name,
        SUM(f.sales_amount) AS total_spent
    FROM
        fact_sales f
    JOIN
        dim_customer c ON f.customer_id = c.customer_id
    GROUP BY
        c.customer_id, c.customer_name
)
SELECT
    CASE
        WHEN total_spent > 50000 THEN 'High Value'
        WHEN total_spent BETWEEN 20000 AND 50000 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS customer_segment,
    COUNT(*) AS customer_count,
    SUM(total_spent) AS total_revenue,
    ROUND(AVG(total_spent), 2) AS avg_revenue
FROM
    customer_spending
GROUP BY
    customer_segment
ORDER BY
    FIELD(customer_segment, 'High Value', 'Medium Value', 'Low Value');  -- MySQL
