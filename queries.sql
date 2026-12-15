-- name: monthly_revenue
SELECT CAST(strftime('%m',order_date) AS INT) AS month,
       ROUND(SUM(quantity*unit_price*(1-discount_pct/100.0)),0) AS revenue,
       COUNT(*) AS orders
FROM orders WHERE returned=0 GROUP BY month ORDER BY month;

-- name: margin_by_discount
SELECT discount_pct,
       ROUND(SUM(quantity*unit_price*(1-discount_pct/100.0)),0) AS revenue,
       ROUND(100.0*(SUM(quantity*unit_price*(1-discount_pct/100.0)) - SUM(quantity*unit_price*cost_ratio))
             / SUM(quantity*unit_price*(1-discount_pct/100.0)),1) AS margin_pct
FROM orders WHERE returned=0 GROUP BY discount_pct ORDER BY discount_pct;

-- name: return_rate_by_category
SELECT category, COUNT(*) AS orders, ROUND(100.0*AVG(returned),1) AS return_rate_pct
FROM orders GROUP BY category ORDER BY return_rate_pct DESC;

-- name: top_customers_per_region
SELECT * FROM (
  SELECT region, customer_id,
         ROUND(SUM(quantity*unit_price*(1-discount_pct/100.0)),0) AS spend,
         RANK() OVER (PARTITION BY region ORDER BY SUM(quantity*unit_price*(1-discount_pct/100.0)) DESC) AS rnk
  FROM orders WHERE returned=0 GROUP BY region, customer_id
) WHERE rnk<=3 ORDER BY region, rnk;

-- name: repeat_customers
SELECT CASE WHEN n>1 THEN 'Repeat' ELSE 'One-time' END AS customer_type, COUNT(*) AS customers
FROM (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id) GROUP BY customer_type;
