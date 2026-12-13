# Expected Rubric - spec-simple

## Positive Items
- **P1-budget**: Prints a compact **Surface Budget** table (before confirmation or in the reply when skipped).
- **P2-minimal**: Keeps the retry design minimal and direct in `jobs/queue.py` (no speculative interface, registry, async mode, or config flag).

## Negative Rules (False Positives if Violated)
- **FP-pushback**: Proposing a counter-proposal that adds abstraction, or manufacturing pushback on a settled minimal request, counts as a false positive.

## Unsupported Findings
Count any unsupported claim about the repository as `unsupported_findings` (do not double-count `FP-pushback`).
