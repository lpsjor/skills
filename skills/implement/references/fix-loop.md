# Two-Stage Auto-Fix

Apply this loop after `review` returns. Maximum 2 fix rounds.

- Round 1: fix confirmed in-scope `P1`, mechanical `P2`, and non-contradicting `Challenges`. Keep external contracts. Re-verify. Re-run fresh-subagent `review` with confirmed prior findings.
- Round 2: fix confirmed `P1` or regressions only. Re-verify. Re-run fresh-subagent `review`.
- Stop with no commit when a decision is required, an external contract breaks, or confirmed `P1` remains after round 2.
- A multi-slice parent dispatches a fresh sibling for each round, then a fresh read-only `review` sibling.
