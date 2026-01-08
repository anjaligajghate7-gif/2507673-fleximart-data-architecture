
USE fleximart
--Query 1: Customer Purchase History
--Business Question
--Generate a detailed report showing each customer's name, email, total number of orders placed, and total amount spent.
--Include only customers who have placed at least 2 orders AND spent more than ₹5,000.
--Order the result by total amount spent (descending).

SELECT 
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.email,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.subtotal) AS total_spent
FROM customers c
JOIN orders o 
    ON c.customer_id = o.customer_id
JOIN order_items oi 
    ON o.order_id = oi.order_id
GROUP BY 
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email
HAVING 
    COUNT(DISTINCT o.order_id) >= 2
    AND SUM(oi.subtotal) > 5000
ORDER BY 
    total_spent DESC;

--Query 2: Product Sales Analysis
--Business Question
--For each product category, show the category name, number of different products sold, total quantity sold, and total revenue generated.
--Include only categories that have generated more than ₹10,000 in revenue, ordered by total revenue (descending).

SELECT
    p.category AS category,
    COUNT(DISTINCT p.product_id) AS num_products,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS total_revenue
FROM products p
JOIN order_items oi
    ON p.product_id = oi.product_id
GROUP BY
    p.category
HAVING
    SUM(oi.subtotal) > 10000
ORDER BY
    total_revenue DESC;

--Query 3: Monthly Sales Trend
--Business Question: "Show monthly sales trends for the year 2024. 
--For each month, display the month name, total number of orders, total revenue, and the running total of revenue 
--(cumulative revenue from January to that month).
--" Requirements: Use window function (SUM() OVER) for running total OR use subquery Extract month from order_date Group by month Order chronologically Expected Output Columns:

SELECT
    MONTHNAME(order_month) AS month_name,
    total_orders,
    monthly_revenue,
    SUM(monthly_revenue) OVER (
        ORDER BY order_month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_revenue
FROM (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m-01') AS order_month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.subtotal) AS monthly_revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE YEAR(o.order_date) = 2024
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m-01')
) monthly_summary
ORDER BY order_month;
