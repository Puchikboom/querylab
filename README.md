# QueryLab — PostgreSQL performance engineering

A reproducible SQL analysis lab using 200,000 synthetic orders and 10,000 customers. Compare a stable keyset-pagination query with and without a partial covering index; preserve the actual PostgreSQL execution plans, buffer counters and measured latency. Also includes regional aggregation and customer revenue ranking via window functions.

## Run

Python 3.10+, PostgreSQL 16 client/server. Create a **fresh disposable database**, set standard PostgreSQL environment variables (`PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`), then:

```bash
python benchmark.py --disposable --output benchmark.json
python -m unittest discover -s tests -v
```

The script refuses existing customer/order tables, creates and seeds its schema, runs EXPLAIN ANALYZE BUFFERS five times per phase after one warm-up, adds indexes, checks result equivalence and saves raw plans plus median timings. It does not drop data or contact external services. Only use a disposable database: there is no rollback of setup if a later phase fails.

## Engineering decisions

- Partial index matches the paid-order predicate; descending keys fit the stable ordering.
- Included amount supports potential index-only access, subject to planner and visibility map.
- Keyset pagination uses timestamp plus unique ID rather than an unstable offset.
- Result equality is checked independently from performance.
- Warm cache, synthetic distribution and unisolated runner make timings illustrative, not a production SLA.

CI creates disposable PostgreSQL, runs the SQL examples and uploads the measured report. No production metrics or real customer information.
