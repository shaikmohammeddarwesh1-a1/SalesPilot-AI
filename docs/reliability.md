# Phase 2 — Reliability and security

## Controls
- Model calls run outside write transactions. A critical-state comparison rejects stale proposals after reacquiring the write lock.
- Optional request_id is scoped to a lead. A receipt and the sales changes commit atomically. Repeated identical requests return the original result; reuse with different content is rejected.
- SQLite WAL, busy timeout and booking uniqueness support concurrent local demo traffic.
- Explicit opt-out takes priority. Ambiguous action and known instruction-override patterns are rejected; unsupported currency and numeric ranges require clarification.
- Escalation requires an explicit supported request, rather than any occurrence of the word human.
- Model output guard rejects numeric prices, links, unsupported plan names in plan claims and common false action confirmations.
- HTTP responses include frame, content-type, referrer and content security headers. The demo uses a shared password, not per-user authorization.

## Tests
Run python tests/test_reliability.py. The suite uses isolated SQLite data and mocked model proposals, including concurrency, stale state, idempotency and injection examples.

## Residual risks
Heuristics cannot establish comprehensive semantic safety or detect every prompt injection. Model calls can still incur duplicate cost if retries race before receipt creation, even though database effects are deduplicated. The browser currently generates a new ID for each send; clients must reuse the same ID for transport retries. Shared credentials are inappropriate for real customer data. No distributed worker, full rate limiting, TLS termination or production security assessment is implemented. Live model accuracy and hosting are still unverified.
