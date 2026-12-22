INSERT INTO customers(region)
SELECT (ARRAY['north','south','east','west'])[1+(n%4)]
FROM generate_series(1,10000) n;
INSERT INTO orders(customer_id,created_at,status,total)
SELECT 1 + (n%10000),
  '2025-01-01 00:00:00+00'::timestamptz + (n%365)*interval '1 day',
  CASE WHEN n%13=0 THEN 'pending' WHEN n%5=0 THEN 'cancelled' ELSE 'paid' END,
  (n%20000+1)::numeric/100
FROM generate_series(1,200000) n;
ANALYZE customers;
ANALYZE orders;
