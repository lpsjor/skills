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
