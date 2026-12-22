-- Stable keyset pagination by timestamp and unique tie breaker.
SELECT id,created_at,total FROM orders
WHERE customer_id=42 AND status='paid'
AND (created_at,id) < ('2026-01-01 00:00:00+00'::timestamptz,9223372036854775807)
ORDER BY created_at DESC,id DESC LIMIT 20;

-- Regional revenue report using a real join and date range.
SELECT c.region,count(*) AS order_count,sum(o.total) AS revenue
FROM orders o JOIN customers c ON c.id=o.customer_id
WHERE o.status='paid' AND o.created_at >= '2025-12-01'::timestamptz
GROUP BY c.region ORDER BY c.region;

-- Window function: rank customers by revenue within each region.
WITH revenue AS (
 SELECT c.region,c.id,sum(o.total) AS total
 FROM customers c JOIN orders o ON c.id=o.customer_id WHERE o.status='paid'
 GROUP BY c.region,c.id
)
SELECT region,id,total,dense_rank() OVER(PARTITION BY region ORDER BY total DESC) AS rank
FROM revenue ORDER BY region,rank,id LIMIT 30;
