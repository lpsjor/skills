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
- Once target paths are known and before editing, record `git status --short`; treat dirty paths outside the resumed handoff and user-confirmed target paths as the unrelated pre-edit dirty baseline. If any target path is already dirty (except paths listed as touched in the resumed handoff), stop, list them, and wait for the user to confirm they belong to this refactor or clean/commit them first.

## Mode 0 — Target Not Specified
Inspect `git log --format=%h --name-only -n 30` for the area (or current module layout if history is too short). Prefer modules that change together often; ignore ugly code that rarely changes. Propose 1–3 places where a shallow module can become a deep one (small interface, cohesive logic, I/O at the boundary) with payoff and risk, then wait.

## Mode A — Cleanup, Rename, or Optimization
Sub-mode rules:
- **Cleanup:** Keeps behavior and removes moving parts or deepens a module. Write a 3-line **Pain diagnosis** first (skip on resumed handoff): why the target is hard to change (wrong data shape, misplaced ownership, hidden coupling, or pure verbosity). If the root cause lives outside target scope, stop, report it, and ask whether to expand scope, switch to `/spec` (if contracts change), or proceed locally. Make one structural change at a time, verifying after each. Run `review`.
- **Mechanical rename:** Keeps behavior and structure. Skip Pain diagnosis; verify once after the batch; skip `review`.
- **Optimization:** Keeps behavior and requires a repeatable baseline measurement in this environment — stop before editing if missing. Skip Pain diagnosis. Repeat the exact measurement after edits; if not better, undo only the optimization edits. Run `review`.

Steps:
1. State the scope and run the repo's existing compile, typecheck, lint, and test commands covering the target (skip a kind only when the repo has no such command). Record already-failing checks and do not fix them. If the target has no reliable test, stop and propose characterization tests; once confirmed, add and verify them first.
2. Apply edits per sub-mode above and run targeted checks. Only treat a failure as pre-existing if observed in Step 1; any other failure stops the refactor.
3. Run the `review` skill (unless mechanical rename) in a fresh subagent when available; otherwise load it in this session (reading the actual `git diff`, not memory). Pass it changed and newly created files derived from `git status --short` minus the unrelated pre-edit dirty baseline (including any baseline path this session edited), any recorded pre-existing failures, and any accepted scope limitation from **Pain diagnosis**.
4. Do not commit or keep editing after `review` in this turn. On a later turn if the user asks to fix confirmed findings, apply only the confirmed fixes, re-verify, and re-run `review` before committing.

Delete a resumed handoff (and name it in the summary) once its next steps are done and `review` returns no P0/P1 findings (or review was skipped), on either the initial turn or a follow-up fix turn.

Summarize what changed, exact verification commands and outcomes (never claim green without running them), before/after numbers for optimizations, review result, and any debt left in place. Remind the user to review and commit.

## Mode B — Prepare a Clean-Room Rewrite
1. Confirm before dropping compatibility and ask which legacy quirks to keep.
2. Add characterization tests for external behavior that must survive and run them against the current implementation to confirm they pass.
3. Run `review` in a fresh subagent when available (or in-session reading actual `git diff`) on the added/updated test files to catch tautological assertions. Do not edit after `review`, rewrite the implementation, or write a plan in this turn. On a later turn if the user asks to fix confirmed findings, apply only the confirmed fixes, re-run the tests, and re-run `review` before committing.
4. Delete a resumed handoff (and name it in the summary) once its next steps are done and `review` returns no P0/P1 findings (including on a follow-up fix turn).

Remind the user to review and commit the characterization tests. The last line of the reply is:

`Run /spec to write the rewrite plan (list the old implementation paths under Do not transplant and the kept/dropped quirks under Discarded)`
