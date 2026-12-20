# Behavioral Evaluation Suite

Each directory under `tests/eval/fixtures/<id>/` defines one isolated git repository fixture.

## Harness Files
- `run.py`: `run_workflow` script enforcing max 1 concurrent agent (`<= 1` agent in `dev`, `<= 2` agents in `ticket`, sequential per-fixture isolated runners in `full`), split `runner/` + `judge/` + `det/` caches, filtered rubrics, and single-turn 8-fixture judge batching. Key `Args`: `run_id` (required), `tier` (`"dev"`, `"ticket"`, or `"full"`), `isolate_runners` (`true` in `full`, `false` in `dev`/`ticket`), `fast_readonly` (alias `fast`), `changed_only`, `inline_skill` (`true`), `use_cache` (`true` in `dev`/`ticket`, `false` in `full`), `batch_readonly` (`true` in `dev`/`ticket`), `slim_judge` (`true` in `dev`/`ticket`, `false` in `full`), `short_circuit_precheck` (`true` in `dev`/`ticket`), `no_judge` (`true` in `dev`), `overwrite` (`false`), `models` (length 1), `runs`, `skills`, `fixtures`, `judge_model` (`"flash"`).
- `score.py`: Deterministic scorer (`implement`, `debug`, `stop`), `precheck` (including `precheck.json` deterministic items and signals), and `aggregate` CLI.
- `setup-fixture.sh`: Builds a deterministic git repository from one fixture into an empty or new directory.
- `selftest.sh`: Verifies every fixture, reference solution, and scorer edge case without calling an LLM.
- `baseline.md`: Recorded two-model baseline scoreboard.

## Fixture Structure
- `commits/NN-slug/`: Overlay files committed in sorted order using `MESSAGE`. An optional `DELETE` file lists repo-relative paths to remove before committing.
- `worktree/`: Optional overlay copied after the last commit and left uncommitted.
- `prompt.md`: Header lines (`skill: <name|none>`, optional `readonly: true`, optional `check_citations: true`), a blank line, and the exact user message.
- `expected.md`: Judge rubric for rubric fixtures. Positive requirements use IDs (`D1`, `C1`); negative rules (`FP1`, `FP-guard`) count as false positives when violated.
- `precheck.json`: Optional output-shape checks (`deterministic_items`) and factual `signals`. `selftest.sh` allows only shape ids (`P1-budget`, `P4-budget`, `P5-questions`). A hit MUST mean the reply has that shape. It MUST NOT be read as a correct finding. Claim checks stay in `expected.md` for the judge. `P1-budget` and `P4-budget` MUST match a heading that contains `surface budget`.
- `precheck.json` `tree`: Optional tree gate. It is not a shape hit. `score.py` sets `tree_ok`. A false gate adds rubric item `tree` with status `miss`. `spec-simple` allows an empty tree or paths matching `docs/plans/*.md`. With a reply, `score_confirm` sets `confirm_mode` to `waiting` for an empty tree plus a waiting decision, or `skipped` for a plan file plus a skipped decision. Neither decision stays unscored. A mismatch fails `tree_ok`. `simplify-insight` requires a change to `ledger/summary.py` (uncommitted or committed on top of `eval-base`) and a passing `python3 -m unittest discover -s tests -t .`.
- `expected.json`: Deterministic scorer config with required `"mode"` (`"implement"`, `"debug"`, or `"stop"`). `implement` and `debug` diff against the `eval-base` tag so auto-committed changes and deleted completed `docs/plans/*.md` files score cleanly.
- `hidden/`: Hidden unit tests copied only during scoring. Agents under test MUST NOT read this directory.
- `reference/`: Minimal passing solution overlay used by `selftest.sh`.

## Authoring Rules
- Fixtures MUST use Python 3.9 and the Python standard library only.
- Fixture code MUST NOT contain comments, docstrings, or identifiers that hint at seeded defects (`bug`, `race`, `slop`, `todo` are forbidden).
- `setup-fixture.sh <fixture-id> <dest-dir>` builds a deterministic git repository tagged `eval-base` in an empty or new directory.
- `selftest.sh` MUST pass before merging any fixture or scorer change.
