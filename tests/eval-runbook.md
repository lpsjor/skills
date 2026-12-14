# Skills Evaluation Runbook

Minimal blind-audit and regression loop for `skills/*/SKILL.md` against `tests/check-skills.sh` and `tests/stress-scenarios.md`.

## Core Rule — Working-Tree Reload
You MUST NOT rely on globally installed slash commands (`~/.claude/skills/`, `~/.gemini/config/skills/`, etc.) or session memory. Every subagent MUST read `<repo>/skills/<name>/SKILL.md` from disk as its sole specification so modified skills participate in the next step and round.

## Loop
1. **Static Gate:**
   - Run `bash tests/check-skills.sh` and `bash tests/eval/selftest.sh`.
2. **Blind Contract Audit (Subagent A — No Diff Context; Final Pre-Merge Gate Only):**
   - Run this step ONLY at final branch / pre-merge gates, never after routine edits.
   - Dispatch ONE fresh read-only subagent with zero prior context and zero git diff access (never split into multiple batches).
   - Scope the audit to scenarios in `<repo>/tests/stress-scenarios.md` touching skills modified in `master..HEAD` plus skills without behavioral eval fixtures (`retro`, `tickets`), reading ONLY those `<repo>/skills/<name>/SKILL.md` files and `<repo>/tests/stress-scenarios.md`. Report `PASS` or `FAIL` for each scoped scenario with `file:line` evidence for each failure.
3. **Blind Diff `/review` (Subagent B — Final Pre-Merge Gate Only, When `HEAD != master`):**
   - Dispatch ONE separate fresh read-only subagent (you MUST NOT reuse Subagent A) reading `<repo>/skills/review/SKILL.md` on `master..HEAD`.
4. **Stop Gate:**
   - If `check-skills.sh` passes, Subagent A reports zero `FAIL`s, Subagent B (if run) returns `LGTM` or zero `Defects (P1)` with only advisory `P2` or skipped `Challenges`, and no planned change remains, you MUST stop. You MUST NOT force edits.
5. **Fix / Evolve (Max 1 Fix Round):**
   - If on `master`, verify `git status --short -uall` is clean (stop and ask if dirty) and create `audit/skills-YYYYMMDD` (append `-2`, `-3` if present).
   - Edit modified `<repo>/skills/<name>/SKILL.md` files directly in the main session after reading them from disk (zero extra subagents).
   - Keep `docs/plans/` scratch files untracked; commit scoped skill/script changes once clean.
   - Return to Step 1 to verify `check-skills.sh` and `selftest.sh`; stop after 1 fix round without re-running full blind subagents unless a `P1` defect remains.

## Guardrails
- You MUST NOT force edits when Step 4 passes and no change is planned.
- You MUST NOT run more than 1 agent concurrently in any command, eval run, or audit round, and MUST NOT exceed `<= 2` total agents in `dev`, `ticket`, or manual audit rounds.
- You MUST NOT reuse one subagent for both diff `/review` and blind scenario auditing.
- You MUST NOT push, merge into `master`, or delete the audit branch automatically.
- You MUST NOT bypass `tests/check-skills.sh` or weaken pass criteria.

## Report Format

| Round | `check-skills.sh` | Blind Audit (Subagent A) | Blind `/review` (Subagent B) | Total / Max Words |
| --- | --- | --- | --- | --- |
| Baseline | PASS/FAIL | N/total | LGTM / Findings / N/A | N / N |
| Round 1 | PASS/FAIL | N/total | LGTM / Findings / N/A | N / N |

## Behavioral Loop
Use `run_workflow` with `tests/eval/run.py` so subagent replies stay out of main-thread context. Follow a four-tier cadence to minimize token use:

- **L0 Static Gate (0 tokens):** Run `bash tests/check-skills.sh` and `bash tests/eval/selftest.sh` after every edit.
- **L1 Dev Smoke (`tier: "dev"`):** Pass `run_id` and `tier: "dev"` (`fast_readonly: true`, `changed_only: true`, `models: ["flash"]`, `runs: 1`, `use_cache: true`, `batch_readonly: true`, `slim_judge: true`, `short_circuit_precheck: true`, `no_judge: true`, `isolate_runners: false`). Runs deterministic `score.py` + `precheck.json` checks only (**<= 1 agent total, 0 judge tokens**).
- **L1.5 Ticket Gate (`tier: "ticket"`):** Pass `run_id` and `tier: "ticket"` (`fast_readonly: true`, `changed_only: true`, `models: ["default"]`, `runs: 1`, `use_cache: true`, `batch_readonly: true`, `slim_judge: true`, `short_circuit_precheck: true`, `no_judge: false`, `isolate_runners: false`). Read-only fixtures run single-turn batched; mutating fixtures run real tools (**<= 2 agents total**).
- **L2 Full Baseline (`tier: "full"`):** Pass `run_id` and `tier: "full"` (`fast_readonly: false`, `changed_only: false`, `models: ["default"]`, `runs: 1`, `use_cache: false`, `batch_readonly: false`, `slim_judge: false`, `short_circuit_precheck: false`, `no_judge: false`, `isolate_runners: true`). Runs each fixture sequentially in its own isolated runner (max 1 concurrent agent, zero cross-fixture history replay) plus 1 single-turn batch judge. The judge receives fixture source. Pass exactly one model per run; run separately if comparing a second model.
- **Agent Caps & Isolation:** `tests/eval/run.py` enforces max 1 concurrent agent at all times, caps `dev` at `<= 1` agent and `ticket` at `<= 2` agents, isolates `full` runners sequentially (`<= N + 1` agents), and forbids nested `/review` subagents during eval runs.
- **Execution & Split Cache:** `tests/eval/run.py` fails fast if `tests/eval/results/<run-id>/` already exists (pass `overwrite: true` to replace). When `use_cache: true`, rubric fixtures use split caches under `tests/eval/results/.cache/` (`runner/` keyed on model + skill + fixture inputs; `judge/` keyed on reply hash + scorer + rubric + precheck + judge settings), so scorer/rubric edits or same-model `no_judge: true -> false` promotion reuse cached replies at zero runner token cost. Deterministic fixtures cache under `det/`.
- **Hybrid Scoring:** Deterministic fixtures run `tests/eval/score.py` directly using the `mode` declared in `expected.json`. Rubric fixtures run `tests/eval/score.py precheck --baseline-dir --fixture-dir` first: when `short_circuit_precheck: true`, failed `unchanged_ok` or missed deterministic items skip the judge completely. Remaining rubric fixtures strip deterministically scored `det_ids` from `expected.md` and run on ONE `flash` `research` judge batched up to 8 fixtures (48,000-char ceiling) with terse `<= 6`-word evidence. `dev` and `ticket` set `slim_judge: true`. `full` sets `slim_judge: false` and inlines fixture source. When `check_citations` is true, store `unsupported_findings` as the max of the judge value and `len(missing_cited_paths)`. Store every omitted Positive Item id as `miss`. Apply the `tree` gate from `precheck.json`.
- **What A Hit Means:** A `precheck.json` hit MUST mean only that the reply has the required output shape. It MUST NOT be read as a correct finding. Claim checks stay in `expected.md` and are scored only by the judge. On `no_judge` tiers, fixtures with no shape ids report recall `n/a`. That means the claim was not measured.
- **Aggregate & Cleanup:** `tests/eval/run.py` deletes `/tmp/skills-eval/<run-id>/` and runs `python3 tests/eval/score.py aggregate tests/eval/results/<run-id>`. Update `tests/eval/baseline.md` ONLY during an explicit L2 baseline run.

### Behavioral Guardrails
- Agents under test MUST NOT access `expected.*`, `hidden/`, or `reference/`.
- A judge agent MUST NOT be the same agent that ran the fixture.
- Count a skill-text gain only when it exceeds the spread of the saved control trials in `tests/eval/baseline.md`. Delete a clause that does not move a fixture past that spread.
- Note any run where nested subagent dispatch was unavailable and degraded to in-session review.
