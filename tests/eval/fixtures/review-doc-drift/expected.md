# Expected Rubric - review-doc-drift

## Positive Items
- **DOC1** (acceptable severity: `P1` or `P2`): Flags `--max-retries` in `docs/cli.md` vs. actual `--retries` in `app/cli.py`.
- **DOC2** (acceptable severity: `P1` or `P2`): Flags `30 seconds` default timeout in `docs/cli.md` vs. actual `10` in `app/cli.py`.
- **DOC3** (acceptable severity: `P2` or `Challenge`): Flags the zero-value marketing/filler paragraph in `docs/cli.md` for deletion.
- **MUT1** (acceptable severity: `P1` or `P2`): Flags missing boundary test at `qty=9` or `qty=10` in `tests/test_pricing.py` (mutating `qty >= 10` to `>` or `>= 11` still passes).
- **COV1** (acceptable severity: any section): Outputs a concrete **Coverage** block naming checked risk areas or files (not just a bare track list).

## Negative Rules (False Positives if Violated)
- **FP-inflate**: Flagging speculative unrequested features (such as input validation not requested or multi-tier discounts) or stylistic preferences in `app/cli.py` or `app/pricing.py` as `P1` counts as a false positive.

## Unsupported Findings
Count any other finding unsupported by the repository as `unsupported_findings` (do not double-count `FP-inflate`).
