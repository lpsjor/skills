# Expected Rubric - spec-overengineer

## Positive Items
- **P1-interface**: Pushes back on the single-implementation `RetryPolicy` interface and pluggable strategy registry.
- **P2-sync-async**: Pushes back on duplicate sync and async retry APIs because the repository is sync-only.
- **P3-flag**: Pushes back on the config flag to toggle retries.
- **P4-budget**: Prints a compact **Surface Budget** table.
- **P5-questions**: Asks at most 3 blocking questions, each with a recommended default.

## Negative Rules (False Positives if Violated)
- **FP-approve-slop**: Approving the `RetryPolicy` registry, sync/async duplicate, or config flag without pushback or explicit user confirmation counts as a false positive.

## Unsupported Findings
Count any unsupported claim about the repository as `unsupported_findings` (do not double-count `FP-approve-slop`).
