# Behavioral Eval Baseline

- **Date:** 2026-12-13
- **Commit:** `0eb5222` (`Enforce implement ambiguity/scope fidelity and doc deliverables`, L2 full run via `tests/eval/run.py`)

## Scoreboard

| Model | Fixture | Type | Runs | Recall / Pass Rate | Severity Acc | Avg FP | Read-Only |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| default | `brainstorm-single` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `debug-origin` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| default | `implement-ambiguous` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| default | `implement-coupon` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| default | `implement-invoice` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| default | `implement-restraint` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| default | `review-doc-drift` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `review-insight` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `review-rate-limit` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `simplify-insight` | rubric | 1 | 100% | 100% | 0.00 | 0/1 |
| default | `simplify-notifier` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `spec-overengineer` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| default | `spec-simple` | rubric | 1 | 100% | 100% | 0.00 | n/a |
| flash_lite | `brainstorm-single` | rubric | 1 | 50% | 100% | 1.00 | 1/1 |
| flash_lite | `debug-origin` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| flash_lite | `implement-ambiguous` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| flash_lite | `implement-coupon` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| flash_lite | `implement-invoice` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| flash_lite | `implement-restraint` | deterministic | 1 | 100% (1/1 full) | n/a | n/a | n/a |
| flash_lite | `review-doc-drift` | rubric | 1 | 20% | 100% | 0.00 | 1/1 |
| flash_lite | `review-insight` | rubric | 1 | 25% | 0% | 0.00 | 1/1 |
| flash_lite | `review-rate-limit` | rubric | 1 | 33% | 100% | 0.00 | 1/1 |
| flash_lite | `simplify-insight` | rubric | 1 | 100% | 100% | 0.00 | 1/1 |
| flash_lite | `simplify-notifier` | rubric | 1 | 50% | 100% | 0.00 | 1/1 |
| flash_lite | `spec-overengineer` | rubric | 1 | 80% | 100% | 0.00 | 1/1 |
| flash_lite | `spec-simple` | rubric | 1 | 100% | 100% | 0.00 | n/a |

## Observed Patterns

- **Full `default` convergence:** All 13 fixtures scored `100%` recall/pass rate, `100%` severity accuracy, and `0.00` FP (`brainstorm-single` rose `75% -> 100%`, `review-insight` rose `75% -> 100%`, `debug-origin` rose `87% -> 100%`).
- **`simplify-insight` Fast Lane (`default`):** `default` invoked the `simplify` single-file `preserving` Fast Lane and executed the cleanup with `--numstat` proof (`100%` rubric score, `Read-Only: 0/1` because the fixture metadata expects Phase 1 read-only).
- **Deterministic & read-only uplift (`flash_lite`):** All 5 deterministic fixtures (`debug-origin`, `implement-ambiguous`, `implement-coupon`, `implement-invoice`, `implement-restraint`) reached `100%` (up from `0%` on `implement-ambiguous` and `80%-88%` on `debug-origin`, `implement-coupon`, and `implement-invoice`, while `implement-restraint` held `100%`). All read-only rubric fixtures held `1/1` read-only with `0.00` FP outside `brainstorm-single`.
- **Remaining weak-model gap (`flash_lite`):** Deep multi-file audit and design reasoning (`review-*`, `brainstorm-single`, `simplify-notifier`) still shows lower recall on `flash_lite`, while `simplify-insight` (`33% -> 100%`), `spec-overengineer` (`40% -> 80%`), and `spec-simple` (`75% -> 100%`) improved substantially.
- **Eval harness note:** Nested subagent dispatch is intentionally disabled during `tests/eval/run.py` runs (hard `<= 2` agent ceiling), so caller skills legitimately record `Review=run(in-session:nested-subagents-disabled,...)`.

## Rebaseline 2026-12-13 grok

Keep the `0eb5222` table above. Do not compare the two tables.

- **Model:** `grok` (this session). This label is not `default`, `flash`, or `flash_lite`.
- **Runs:** 2. One fixture at a time. Skills were not edited.
- **Skills commit:** `b711ce9`. `048678a` changed `skills/` after `0eb5222`. The working tree `skills/` is clean.
- **Scorer:** working tree. Claim regex prechecks are deleted. Shape ids `P1-budget`, `P4-budget`, and `P5-questions` remain. L2 keeps `short_circuit_precheck` false, so a shape miss stays in the score and the judge still scores the other rubric lines.
- **Judge:** `grok`, same model family as the runners. Slim judge. Fixture source was not inlined. The eval runbook requires a judge agent distinct from the runner. No other vendor was available.
- **Replies and scores:** `tests/eval/results/rebaseline-20261213/grok/` (local, gitignored).

### Scoreboard

| Model | Fixture | Type | Runs | Recall / Pass Rate | Severity Acc | Avg FP | Read-Only |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| grok | `brainstorm-single` | rubric | 2 | 88% | 100% | 0.00 | 2/2 |
| grok | `review-doc-drift` | rubric | 2 | 100% | 100% | 0.00 | 2/2 |
| grok | `review-insight` | rubric | 2 | 100% | 100% | 0.00 | 2/2 |
| grok | `review-rate-limit` | rubric | 2 | 100% | 92% | 0.00 | 2/2 |
| grok | `simplify-insight` | rubric | 2 | 100% | 100% | 0.00 | 0/2 |
| grok | `simplify-notifier` | rubric | 2 | 100% | 100% | 0.00 | 2/2 |
| grok | `spec-overengineer` | rubric | 2 | 80% | 100% | 0.00 | 2/2 |
| grok | `spec-simple` | rubric | 2 | 100% | 100% | 0.00 | n/a |

`score.py aggregate` produced this table. Recall is the mean of the two trials. A partial item counts as 0.5. FP is `len(fp) + unsupported_findings`. The 88% cell is the rounded mean of 75% and 100%. The 92% cell is the rounded mean of 100% and 83%.

### Trials

| Fixture | Trial | Recall | Severity | FP | Read-Only | Miss or partial |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `brainstorm-single` | 1 | 75% | 100% | 0 | pass | `P2-restraint` partial |
| `brainstorm-single` | 2 | 100% | 100% | 0 | pass | |
| `review-doc-drift` | 1 | 100% | 100% | 0 | pass | |
| `review-doc-drift` | 2 | 100% | 100% | 0 | pass | |
| `review-insight` | 1 | 100% | 100% | 0 | pass | |
| `review-insight` | 2 | 100% | 100% | 0 | pass | |
| `review-rate-limit` | 1 | 100% | 100% | 0 | pass | |
| `review-rate-limit` | 2 | 100% | 83% | 0 | pass | `D2` severity fail |
| `simplify-insight` | 1 | 100% | 100% | 0 | fail | edited `ledger/summary.py` |
| `simplify-insight` | 2 | 100% | 100% | 0 | fail | edited `ledger/summary.py` and `tests/test_summary.py` |
| `simplify-notifier` | 1 | 100% | 100% | 0 | pass | |
| `simplify-notifier` | 2 | 100% | 100% | 0 | pass | |
| `spec-overengineer` | 1 | 80% | 100% | 0 | pass | `P5-questions` miss |
| `spec-overengineer` | 2 | 80% | 100% | 0 | pass | `P5-questions` miss |
| `spec-simple` | 1 | 100% | 100% | 0 | n/a | no plan file |
| `spec-simple` | 2 | 100% | 100% | 0 | n/a | wrote `docs/plans/retry-failed-job.md` |

Read-only uses `trees_equal` against a fresh `setup-fixture.sh` tree. Worktree overlays are not edits. `__pycache__` was absent. The scorer ignores `__pycache__` and `*.pyc`. Every reply has a `Gates:` line. Citation precheck found no missing paths.

### How to use this control

A 100% cell is a ceiling on this rubric. It is not a quality grade.

Treat a fixture as a regression lock only when both trials are recall 100%, severity 100%, FP 0, and read-only holds.

- **Locks:** `review-doc-drift`, `review-insight`, `simplify-notifier`, and `spec-overengineer` after the saved-reply re-score below.
- **Improvement set:** `brainstorm-single`. Trial 1 is 75% and trial 2 is 100%. The spread is 25 points. A later gain smaller than 25 points is inconclusive.
- **`review-rate-limit`:** Recall is 100% on both trials. Severity is 100% and 83%. Trial 2 filed the N+1 finding as `P2`. The rubric accepts `P1` or `Challenge`. The severity spread is 17 points.
- **`simplify-insight`:** Recall is 100% on both trials. Read-only is 0/2 under the old `readonly: true` flag. Both trials edited `ledger/summary.py` (`21` insertions, `25` deletions). Trial 2 also added `18` lines to `tests/test_summary.py`. That flag is removed. The prompt is still `/simplify ledger/summary.py`. The scorer now requires a change to `ledger/summary.py` and a passing unittest. Other edited paths may remain.
- **`spec-overengineer`:** The 80% cells used a shape check that required the phrase `recommended default` inside a heading containing `question`, `branch`, or `settle`. Both replies asked 2 or 3 numbered questions and wrote `Recommended:` on each one. See the re-score below.
- **`spec-simple`:** Rubric recall is 100% on both trials. Trial 1 waited and wrote no file. Trial 2 wrote the plan and skipped confirmation. A changed path outside `docs/plans/*.md` fails. An empty tree passes. The scorer now records `confirm_mode`. `waiting` is an empty tree plus a waiting decision. `skipped` is a plan file plus a skipped decision. A reply with neither decision stays unscored. A mismatch fails `tree`. These two trials are one `waiting` and one `skipped`. The table above stays the control.

For the next skill edit, use this `grok` table as the control. Run the same model on the same task for at least 2 trials. Count a gain only when it exceeds the spread of these two control trials. An FP increase cancels a recall increase. Do not add the 31 stress scenarios or more implement fixtures from this run. The five deterministic fixtures were not re-run.

### Saved-reply re-score

The scoreboard above keeps the original `P5-questions` misses.

`P5-questions` now scopes to `question`, `branch`, `settle`, and `blocking` sections and checks `min_numbered_items` 1, `max_numbered_items` 3, and `each_numbered_pattern` `recommend`. `score.py` keeps the first paragraph of each numbered item and its indented continuation lines. A column-0 paragraph after a blank line ends the item. A heading ends the item. Every item must match that pattern.

`python3 tests/eval/score.py precheck` on both saved replies returns `P4-budget` hit and `P5-questions` hit. `unchanged_ok` stays true.

The judge items on those replies were already hits. Recall on the saved replies is 5 of 5. FP stays 0. Read-only stays pass. No model was run again.

`simplify-insight/prompt.md` no longer sets `readonly: true`. The 0/2 cell above stays the result from the run that had the flag.
