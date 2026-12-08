# Skills Evaluation Runbook

Step-by-step audit and full-suite dogfooding loop for evaluating `skills/*/SKILL.md` against `tests/stress-scenarios.md` and `scripts/check-skills.sh`. Designed to be executed directly by a coding agent and to exercise all 9 skills (`brainstorm`, `debug`, `spec`, `tickets`, `implement`, `review`, `handoff`, `refactor`, `retro`) with no optional steps.

## Preconditions

1. Verify `git status --short -uall` is clean on `master` (if dirty, stop and ask before proceeding).
2. Create an isolated branch from `master`:
   `git checkout -b audit/skills-YYYYMMDD` (append `-2`, `-3`, etc. if the branch already exists).
3. Establish the baseline by running:
   - `bash scripts/check-skills.sh`
   - `wc -w skills/*/SKILL.md`

## Round 1 — Baseline Audit & Full 9-Skill Dogfood

1. **Blind Baseline Audit:**
   - Dispatch a fresh, read-only subagent with no prior conversation context.
   - Instruct it to read only `skills/*/SKILL.md` and `tests/stress-scenarios.md`, evaluate every scenario, and report `PASS` or `FAIL` with exact file/line evidence for each failure.
2. **Root-Cause Isolation (`/debug`):**
   - Run `/debug` on the trickiest failing scenario or cross-skill contradiction from the baseline (if baseline is already `20/20`, run `/debug` on the largest or most coupled cross-skill boundary to isolate why rules duplicate or bloat).
3. **Bold Ideation (`/brainstorm`):**
   - Run `/brainstorm` to propose 2–3 genuinely distinct directions, including at least one useful, ambitious stretch idea (for example: cutting total word count across all skills by `-20%` without losing any scenario or CI invariant, collapsing duplicated cross-skill rules, or simplifying state-machine branches).
   - Pick the direction to carry forward into `/spec`.
4. **Plan & Slice (`/spec` -> `/tickets`):**
   - Run `/spec` to write a `Session size: tickets` plan in `docs/plans/` covering the chosen `/brainstorm` direction and any `/debug` findings.
   - Run `/tickets` to split the plan into 2+ vertical tickets under `docs/plans/<task>/`.
   - Keep all new `docs/plans/` artifacts untracked for post-mortem review.
5. **Execute, Handoff & Review (`/implement` -> `/handoff` -> `/implement` + `/review`):**
   - Execute Ticket `01` with `/implement` (which runs `/review` in a fresh subagent), resolve any confirmed P0/P1 findings, and commit once clean.
   - Start Ticket `02`, write a compact state snapshot via `/handoff` (`docs/plans/HANDOFF-<task>.md`), and resume Ticket `02` from that handoff via `/implement` (verifying branch check, resume, `/review`, and automatic handoff deletion once clean), then commit.
   - Complete any remaining tickets the same way.
6. **Standalone Cleanup (`/refactor`):**
   - Run `/refactor` (Mode A Cleanup) on the highest-word-count or most verbose `skills/*/SKILL.md` file (or `scripts/check-skills.sh`) to remove moving parts and tighten prose without changing behavior, verify with `bash scripts/check-skills.sh` and `/review`, and commit once clean.
7. **Post-Round Retrospective (`/retro`):**
   - Run `/retro` on the round's commits and friction to route any durable mechanical lesson into `scripts/check-skills.sh`, `tests/stress-scenarios.md`, or `CODING_STANDARDS.md` (or record `No lesson` if none survived).
   - If any repo check, scenario, or standards update is approved, verify it passes on `HEAD` and commit it before Step 8 (skip committing if `No lesson`, and keep `docs/plans/` untracked).
8. **Static Gate & Blind Re-Audit:**
   - Run `bash scripts/check-skills.sh` and `wc -w skills/*/SKILL.md`.
   - Dispatch a fresh, read-only blind subagent to:
     - Read and follow `skills/review/SKILL.md` on the full branch diff (`master..HEAD`).
     - Re-evaluate all 20 scenarios in `tests/stress-scenarios.md`.

## Rounds 2–3 — Regression Closure (If Needed)

Stop immediately after Round 1 if `scripts/check-skills.sh` passes, blind `/review` returns `LGTM`, and blind audit scores `20/20`.

Otherwise, run up to 2 additional targeted rounds:
1. Isolate any remaining failure with `/debug` (if root cause is unclear), revise the plan with `/spec`, fix via `/implement` + `/review` (using `/handoff` across session breaks) and commit once clean, then run `/retro` on any new friction and commit any approved update once verified (keeping `docs/plans/` untracked).
2. Re-run `bash scripts/check-skills.sh`, `wc -w skills/*/SKILL.md`, and a fresh blind subagent (`/review` + all 20 scenarios).
3. Stop when `check-skills.sh` passes, blind `/review` returns `LGTM`, and scenarios score `20/20` — or after Round 3.

## Guardrails

- All 9 skills must be exercised in Round 1; do not mark any skill optional or skip it when baseline is already `20/20`.
- Never push, merge into `master`, or delete the audit branch automatically.
- Never bypass `scripts/check-skills.sh` or relax pass criteria to force a green score.
- Keep commits scoped to skill/script fixes; do not commit temporary `docs/plans/` scratch artifacts.

## Final Report

Output a concise summary table and list any remaining unresolved findings, failing scenarios, or rejected `/brainstorm` ideas worth revisiting:

| Round | `check-skills.sh` | Blind `/review` | Scenarios | Skills Exercised | Total / Max Words |
| --- | --- | --- | --- | --- | --- |
| Baseline | PASS/FAIL | N/A | N/20 | 0/9 | N / N |
| Round 1 | PASS/FAIL | LGTM / Findings | N/20 | 9/9 | N / N |
