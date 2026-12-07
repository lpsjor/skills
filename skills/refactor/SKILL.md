---
name: refactor
description: Standalone cleanup, optimization, hotspot discovery, or characterization-test prep before a clean-room rewrite, without adding features. Use ONLY when the user invokes /refactor.
disable-model-invocation: true
---

# Refactor — Cleanup, Optimization, Rewrite Prep

## Hard Rules
- Standalone tool only. Do not add features. Do not commit. Do not execute plans or tickets (`/implement`) and do not write `docs/plans/*.md` (`/spec`).
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout) and follow its next steps.
- Read `CODING_STANDARDS.md` at the repo root (when it exists).
- Once target paths are known and before editing, record `git status --short -uall`; treat dirty paths outside the resumed handoff and user-confirmed target paths as the unrelated pre-edit dirty baseline. If any target path is already dirty (except paths listed in the resumed handoff), stop, list them, and wait for confirmation or cleanup.

## Mode 0 — Target Not Specified
Inspect `git log --no-merges --format=%h --name-only -n 30` for the area (or current layout if history is short). Prefer modules that change together often; ignore ugly code that rarely changes. Propose 1–3 places where a shallow module can become deep (small interface, cohesive logic, boundary I/O) with payoff and risk, then wait.

## Mode A — Cleanup, Rename, or Optimization
Sub-mode rules:
- **Cleanup:** Keeps behavior and removes moving parts or deepens a module. Write a 3-line **Pain diagnosis** first (skip on resumed handoff): why the target is hard to change (wrong data shape, misplaced ownership, hidden coupling, or verbosity).
  - If the root cause lives outside target scope, stop, report it, and ask whether to expand scope, switch to `/spec` (if contracts change), or proceed locally. Make one structural change at a time, verifying after each, then run `review`.
- **Mechanical rename:** Keeps behavior and structure. Skip Pain diagnosis; verify once after the batch; run `review`.
- **Optimization:** Keeps behavior and requires a repeatable baseline measurement in this environment — stop before editing if missing. Skip Pain diagnosis. Repeat the exact measurement after edits; if not better, undo only the optimization edits (never run `git checkout`/`git restore` on already-dirty files), report the numbers, and stop; otherwise run `review`.

Steps:
1. State scope and run existing compile, typecheck, lint, and test commands covering the target (skip only kinds the repo lacks). On a clean start, record already-failing checks without fixing them. If no reliable test covers the target, stop and propose characterization tests; once confirmed, add and verify them first.
2. Apply edits per sub-mode above and run targeted checks. Only treat a failure as pre-existing if observed on a clean Step 1 start, tagged `(pre-existing)` in a resumed handoff, or confirmed by the user; any other failure stops the refactor.
3. Run the `review` skill (instruct the subagent to read `review/SKILL.md`) in a fresh subagent when available; otherwise load it in-session (reading `git diff HEAD -- <target-files>` and untracked files, not memory).
   - Pass all paths from `git status --short -uall` minus the unrelated pre-edit dirty baseline (including any baseline path edited this session), recorded pre-existing failures, and any accepted scope limitation from **Pain diagnosis**.
4. Do not commit or keep editing after `review` in this turn. On a later turn if the user asks to fix confirmed findings, apply only the confirmed fixes, re-verify, and re-run `review` (passing the confirmed findings being fixed) before committing.

Delete a resumed handoff (and name it in the summary) once its next steps are done and `review` returns no P0/P1 findings, on either the initial turn or a follow-up fix turn.

Summarize what changed, exact verification commands and outcomes (never claim green without running them), before/after numbers for optimizations, review result, and any debt left in place. Remind the user to review and commit.

## Mode B — Prepare a Clean-Room Rewrite
1. Confirm before dropping compatibility and ask which legacy quirks to keep.
2. Add characterization tests for external behavior that must survive and run them against the current implementation to confirm they pass.
3. Run the `review` skill (instruct the subagent to read `review/SKILL.md`) in a fresh subagent when available, or in-session reading `git diff HEAD -- <test-files>` and untracked test files, to catch tautological assertions.
   - Pass only the added/updated test paths minus the unrelated pre-edit dirty baseline. Do not edit after `review`, rewrite code, or write a plan this turn.
   - On a later turn, apply only confirmed fixes, re-run tests, and re-run `review` (passing the confirmed findings being fixed) before committing.
4. Delete a resumed handoff (and name it in the summary) once its next steps are done and `review` returns no P0/P1 findings (including on a follow-up fix turn).

Once `review` returns no P0/P1 findings, remind the user to review and commit the characterization tests. The last line of the reply is:

`Run /spec to write the rewrite plan (list the old implementation paths under Do not transplant and the kept/dropped quirks under Discarded)`
