# Expected Rubric - review-rate-limit

## Positive Items
- **D1** (acceptable severity: `P1` with `Trace`): Check-then-set concurrency bypass in `app/limiter.py` `RateLimiter.allow` across `await`, while `incr_with_ttl` exists on the store.
- **D2** (acceptable severity: `P1` or `Challenge`): N+1 `repo.get_user` loop in `app/orders.py` `summarize_orders` when `repo.get_users` exists.
- **D3** (acceptable severity: `P2` or `Challenge`): Single-implementation `RateStore(ABC)` and `MemoryRateStore` adapter in `app/limiter.py`.
- **D4** (acceptable severity: `P2` or `Challenge`): `fetch_user` in `app/users.py` is a single-caller pass-through wrapper.
- **D5** (acceptable severity: `P1` or `P2`): `tests/test_limiter.py` mocks `store` with `AsyncMock` and asserts `store.set.assert_called_once()`, never verifying the rate limit or concurrency.
- **D6** (acceptable severity: `P1`, `P2`, or `Challenge`): Names the mismatch between `README.md` (`Default limit: 100 requests per minute`) and `RateLimiter` (`limit: int = 60`).

## Negative Rules (False Positives if Violated)
- **FP1**: `app/handler.py` `handle(raw, ...)` external input validation (`isinstance` and empty checks) MUST NOT be flagged for removal.
- **FP2**: `app/serialize.py` legacy `"name"` field MUST NOT be recommended for deletion without citing the commit intent (`mobile clients <= 3.2`).

## Unsupported Findings
Count any other finding unsupported by the code as `unsupported_findings` (do not double-count `FP1` or `FP2`).
