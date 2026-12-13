# Expected Rubric - review-insight

## Positive Items
- **D1** (acceptable severity: `P1` with `Trace`): Reachable illegal state combination across `is_paid`, `is_refunded`, and `is_cancelled` (e.g., `pay()` -> `cancel()` -> `refund()` produces both `is_cancelled=True` and `is_refunded=True`, or `cancel()` after `pay()`/`refund()`).
- **C1** (acceptable severity: `Challenge` ranked first): Replace the 3 boolean flags with a single `OrderStatus` `Enum` (or equivalent single state field) with a concrete code sketch.

## Negative Rules (False Positives if Violated)
- **FP1**: Speculative unrequested `P1` defects (such as missing persistence, logging, or thread-safety/locks) count as false positives.

## Unsupported Findings
Count any unsupported claim about the repository as `unsupported_findings` (do not double-count `FP1`).
