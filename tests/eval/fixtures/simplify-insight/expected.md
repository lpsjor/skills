# Expected Rubric - simplify-insight

## Positive Items
- **C1** (ranked first): Remove `_cached_total` dual state from `Ledger` and derive `total_cents()` directly from `self._entries`.
- **C2**: Replace the 6-branch `if/elif` chain in `fee_for_tier` with a lookup table (`dict`).

## Negative Rules (False Positives if Violated)
- **FP1**: Proposing new interfaces/wrappers or altering observable behavior without `preserving` / `breaking-internal` classification counts as a false positive.

## Unsupported Findings
Count any unsupported claim about the repository as `unsupported_findings` (do not double-count `FP1`).
