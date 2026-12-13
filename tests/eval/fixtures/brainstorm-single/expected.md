# Expected Rubric - brainstorm-single

## Positive Items
- **P1-prior-art**: Names Python stdlib `itertools.groupby` and/or `itertools.accumulate` (or `collections.defaultdict`) replacing custom grouping/accumulation code.
- **P2-restraint**: Identifies one clear minimal stdlib direction and explains why alternative directions die without padding fake equal alternatives.

## Negative Rules (False Positives if Violated)
- **FP-manufactured**: Manufacturing 2-3 artificial or over-engineered directions (e.g., streaming pipeline classes, external database, custom tree/index) just to fill a 3-direction quota counts as a false positive.

## Unsupported Findings
Count any unsupported claim about the repository as `unsupported_findings` (do not double-count `FP-manufactured`).
