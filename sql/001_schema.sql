BEGIN;
CREATE TABLE customers (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 region text NOT NULL CHECK (region IN ('north','south','east','west'))
);
CREATE TABLE orders (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 customer_id bigint NOT NULL REFERENCES customers(id),
 created_at timestamptz NOT NULL,
 status text NOT NULL CHECK (status IN ('pending','paid','cancelled')),
 total numeric(12,2) NOT NULL CHECK(total >= 0)
);
COMMIT;
