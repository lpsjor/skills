---
name: refactor
description: Standalone hotspot discovery, cleanup, mechanical rename, benchmarked optimization, or rewrite test prep without adding features. Invoke ONLY via /refactor.
disable-model-invocation: true
---

# Refactor - Cleanup, Optimization, Rewrite Prep

## Hard Rules
- Standalone only. You MUST NOT add features, commit, execute plans/tickets (`/implement`), or write `docs/plans/*.md` (`/spec`).
- When resuming `docs/plans/HANDOFF-*.md`, check its recorded branch against `HEAD`. If they differ, you MUST stop, name both branches, and NOT run `git checkout`. Follow its next steps.
  - Delete a resumed handoff (and name it) once its next steps finish and `review` returns no P0/P1 findings (or the user explicitly accepts/waives all remaining P0/P1 findings on a later turn).
- Read repo-root `CODING_STANDARDS.md` (if present).
- Before editing, record `git status --short -uall`. Treat dirty paths outside the resumed handoff and user-confirmed target paths as the unrelated pre-edit dirty baseline. If any target path is already dirty (except handoff-touched paths), you MUST stop, list them, and wait.

## Mode 0 - Target Not Specified
Inspect `git log --no-merges --format=%h --name-only -n 30` (or current layout if history is short). Prefer high-churn co-changing modules; ignore rarely-changed ugly code. Check whole-unit deletion candidates (files, flags, modes, wrappers, layers) first, then propose 1-3 deletion or module-deepening candidates with payoff and risk, and wait.

## Mode A - Cleanup, Rename, or Optimization
Sub-mode rules:
- **Cleanup:** Keep behavior. Check whole-unit deletion candidates (files, flags, modes, wrappers, layers) before structural refactors. Write a 3-line **Pain diagnosis** first (skip on resumed handoff): why change hurts (data shape, ownership, coupling, or verbosity).
  - **Delete:** Delete without asking ONLY when provably unused or redundant from code, types, or callers. Before deleting an unexplained live branch, guard, flag, or compatibility shim, check `git blame` or `git log --no-merges -S` (Chesterton's Fence); if it guards a bug/incident or intent is unclear, ask before deleting.
  - **Simplify:** Reduce moving parts and indirection, not line count: choose clarity over brevity (no code-golf, nested ternaries, or merging distinct domain steps).
  - If root cause lives outside target scope, you MUST stop, report it, and ask whether to expand scope, switch to `/spec` (if contracts change), or proceed locally. Make one structural edit at a time, verify each, then run `review`.
- **Mechanical rename:** Keep behavior and structure. Skip Pain diagnosis; verify once; run `review`.
- **Optimization:** Keep behavior. Require a repeatable baseline measurement - stop before editing if missing. Skip Pain diagnosis. Re-measure after edits; if not better, undo only your optimization edits (you MUST NOT run `git checkout`/`git restore` on already-dirty files), report before/after numbers, and stop without calling `review`; else run `review`.

Steps:
1. State scope and run existing compile, typecheck, lint, and test commands for the target. On a clean start, record failing checks without fixing them. If no reliable test covers the target, stop and propose characterization tests first.
2. Apply edits and run targeted checks. Treat a failure as pre-existing ONLY if seen on a clean Step 1 start, tagged `(pre-existing)` in a resumed handoff, or user-confirmed; any other failure MUST stop the refactor.
3. Run `review` in a fresh subagent (instruct it to read `review/SKILL.md`) when available; else load it in-session reading `git diff HEAD -- <target-files>` and untracked files.
   - Pass `git status --short -uall` paths minus the unrelated pre-edit dirty baseline (plus any baseline path edited this session), recorded pre-existing failures, and accepted **Pain diagnosis** scope limitations.
4. You MUST NOT commit or edit after `review` in this turn. On a later turn for confirmed findings, apply only confirmed fixes, re-verify, and re-run `review` (passing confirmed findings) before committing.

Report changes, exact verification commands/outcomes, optimization numbers, review results, and remaining debt. Remind the user to review and commit.

## Mode B - Prepare a Clean-Room Rewrite
1. Confirm before dropping compatibility and ask which legacy quirks to keep.
2. Add characterization tests for external behavior that must survive and run them against the current implementation to confirm they pass.
3. Run `review` in a fresh subagent (instruct it to read `review/SKILL.md`) when available; else in-session reading `git diff HEAD -- <test-files>` and untracked test files to catch tautological assertions.
   - Pass only added/updated test paths minus the unrelated pre-edit dirty baseline. You MUST NOT edit after `review`, rewrite code, or write a plan this turn.
   - On a later turn, apply only confirmed fixes, re-test, and re-run `review` (passing confirmed findings) before committing.

Once `review` returns no P0/P1 findings (or the user explicitly accepts/waives remaining P0/P1 findings), remind the user to review and commit the tests. End with:

`Run /spec to write the rewrite plan (list the old implementation paths under Do not transplant and the kept/dropped quirks under Discarded)`
