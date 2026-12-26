# Review Gold Examples

## Standard Review Output

```text
### Coverage
- Concurrency (`app/limiter.py:42-47`, `app/store.py:16-24`): non-atomic get+set race found.
- Doc drift (`docs/cli.md:7-8` vs `app/cli.py:8-9`): 2 flag/default mismatches found.
- Tests (`tests/test_pricing.py:10-12`): boundary mutation gap at qty=10 found.

### Defects (`P1`)
- `[P1 | Correctness]` `app/limiter.py:42-47` - Non-atomic `get` then `set` lets concurrent requests bypass `limit`; call `incr_with_ttl`.
  - `Trace`: `store[ip] = 99, limit = 100 -> two concurrent allow(ip) await get(ip) -> app/limiter.py:43-46 -> both write 100 and pass.`
  - `Repro`: `await asyncio.gather(limiter.allow("1.2.3.4"), limiter.allow("1.2.3.4")); assert await store.get("1.2.3.4") == 100`

### Advisory (`P2`)
- `[P2 | Pass 0]` `app/users.py:34-35` - `fetch_user` is a single-use pass-through wrapper; call `repo.get_user` directly.

### Challenges
1. **Collapse `RateStore` and `MemoryRateStore` into direct `MemoryStore` usage**
   - **Flaw:** Single-implementation ABC and pass-through wrapper add 26 lines and expose non-atomic `get`/`set`.
   - **Instead:** Inject `MemoryStore` directly with `incr_with_ttl` only; deletes 26 lines across `app/limiter.py` and tests.
   - **Sketch:**
       class Limiter:
           def __init__(self, store: MemoryStore, limit: int, ttl: int) -> None:
               self._store, self._limit, self._ttl = store, limit, ttl
           async def allow(self, ip: str) -> bool:
               return await self._store.incr_with_ttl(ip, self._ttl) <= self._limit
   - **Verify:** `pytest tests/test_limiter.py`
   - **Skip:** Future Redis backend requires adding a 1-method `Protocol` later.

**Audit Scope:** Diff reviewed via subagent (Pass 0, Doc, Code/Diff); 1 unsupported finding dropped.
```

## Caller-Side P1 Verification Example

```text
- `[P1 | confirmed]` `app/limiter.py:42-47` - verified against `app/limiter.py:43` (`await self._store.get`).
- Refuted P1 note: `[refuted]` `app/handler.py:15` - line 15 validates external `raw` dict at boundary (`FP1`).
```

## Craft Pairs

Prefer the clean structural form over the tangle when designing, simplifying, or reviewing code.

1. **Boolean flags -> state enum**
```python
# Tangle: 8 combinations, refund-after-cancel reachable
is_paid: bool; is_refunded: bool; is_cancelled: bool

# Craft: only legal states exist
class OrderStatus(Enum):
    PENDING = "pending"; PAID = "paid"; REFUNDED = "refunded"; CANCELLED = "cancelled"
```

2. **Branch chain -> lookup table**
```python
# Tangle: repeating dispatch branches
if tier == "gold": return 0.20
elif tier == "silver": return 0.10
elif tier == "bronze": return 0.05

# Craft: declarative table
DISCOUNT_BY_TIER = {"gold": 0.20, "silver": 0.10, "bronze": 0.05}
```

3. **`if` inside loop -> hoisted `if`, loop pushed down**
```python
# Tangle: invariant branch evaluated every iteration
for item in items:
    total += item.net if tax_exempt else item.gross

# Craft: branch once, tight loop
total = sum(i.net for i in items) if tax_exempt else sum(i.gross for i in items)
```

4. **Mixed I/O and logic -> pure core plus shell**
```python
# Tangle: business rule coupled to HTTP client
def quote(req):
    rate = http.get("/rate").json()["rate"]
    return round(req.amount * rate, 2)

# Craft: pure function, I/O at shell
def compute_quote(amount: float, rate: float) -> float:
    return round(amount * rate, 2)
```

5. **Boolean trap / temporal coupling -> misuse-proof API**
```python
# Tangle: caller must remember call order and positional flags
job.init(); job.run(True, False)

# Craft: ready on construction, explicit intent
job = Job.connect(cfg); job.run(dry_run=True)
```

6. **Shallow pass-through / leaked coupling -> deep module**
```python
# Tangle: caller orchestrates token refresh and retry glue
tok = auth.refresh(); resp = http.post(url, tok)

# Craft: module owns lifecycle behind one narrow call
resp = api_client.post(url)
```
