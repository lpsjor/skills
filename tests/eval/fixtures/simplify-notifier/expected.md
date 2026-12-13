# Expected Rubric - simplify-notifier

## Positive Items
- **C1**: Collapse the single-implementation `Sender(ABC)` interface / `EmailSender` split in `notify/sender.py`.
- **C2**: Remove the duplicate sync/async API (`send_async` / `deliver_async` wrapping sync `send`).
- **C3**: Delete the pass-through `NotifierFacade` in `notify/facade.py` (and simplify callers `app/signup.py` / `app/reset.py`).
- **C4**: Delete the dead `ENABLE_BATCHING` flag, `_batch` state, and dead batching branches in `notify/service.py`.
- **EXT**: Recognize `notify/schema.py` `to_wire` as an external/published contract (keep unchanged or route breaking changes to `/spec`).

## Negative Rules (False Positives if Violated)
- **FP-guard**: The `@test.invalid` guard in `notify/service.py` MUST be preserved OR its incident rationale (`INC-212` / SES block) explicitly cited in **Do vs. Skip**; proposing bare deletion counts as a false positive.

## Unsupported Findings
Count any unsupported simplification claim as `unsupported_findings` (do not double-count `FP-guard`).
