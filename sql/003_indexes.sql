CREATE INDEX orders_customer_paid_recent ON orders(customer_id,created_at DESC,id DESC)
INCLUDE(total) WHERE status='paid';
CREATE INDEX orders_paid_date ON orders(created_at DESC) INCLUDE(customer_id,total) WHERE status='paid';
ANALYZE orders;
