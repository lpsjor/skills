---
name: refactor
description: Standalone cleanup, optimization, hotspot discovery, or characterization-test prep before a clean-room rewrite, without adding features. Use ONLY when the user invokes /refactor.
disable-model-invocation: true
---

# Refactor — Cleanup, Optimization, Rewrite Prep

Standalone tool only. Do not add features. Do not commit. Do not execute plans or tickets (those belong to `/implement`). Do not write `docs/plans/*.md` (that belongs to `/spec`).

If resuming a `docs/plans/HANDOFF-*.md` file, follow its next steps. If its recorded branch does not match `HEAD`, stop and name both. Do not checkout.

Read `CODING_STANDARDS.md` at the repo root when it exists. Once the target paths are known, and before editing them, record `git status --short`. If a target path is already dirty (except paths listed as touched in the handoff currently being resumed), stop, list those paths, and wait for the user to confirm they belong to this refactor or clean/commit them first.

## Mode 0 — Target not specified
Inspect `git log --stat -n 30` for the area (if history is too short, inspect the current module layout instead). Prefer modules that change together often. Ignore ugly code that rarely changes. Propose 1–3 places where a shallow module can become a deep one: a small interface, cohesive logic, and I/O at the boundary. Give payoff and risk, then wait.

## Mode A — Cleanup, rename, or optimization
Cleanup keeps behavior and removes moving parts. A rename the user asked for keeps behavior and may keep the same structure. Optimization keeps behavior. It requires a measurement that can be repeated in this environment. Cleanup and rename do not. If the work is an optimization and that measurement is missing, stop before editing.

1. State the scope. Run the compile, typecheck, lint, and test commands the repo actually has and that cover the target. Skip a kind only when the repo has no such command. Record failures that are already present and do not fix them. If the target has no reliable test, stop and propose characterization tests; once confirmed, add and verify them first before refactoring.
2. Make one structural change at a time, then run the targeted checks. A mechanical rename across files may be verified once after the batch.
3. A cleanup removes moving parts or deepens a module. A rename does not change behavior. After an optimization, repeat the same measurement. If the number is not better, undo only the optimization edits.
4. After checks pass with no new failures, run the `review` skill in a fresh subagent when available (otherwise load it in this session). Pass it the changed files (including newly created files) and any recorded pre-existing failures. Skip review for purely mechanical renames. Do not keep editing after review in this turn. If the user asks to fix confirmed findings in a later turn, apply only the confirmed fixes, re-run the targeted checks, and re-run `review` before committing.

If this session read a handoff, its next steps are done, and `review` returned no P0/P1 findings (or review was skipped), delete that file and name it in the summary.

Summarize what changed, the exact verification commands run and their outcomes (never claim green without running them), the before and after numbers when this was an optimization, the review result, and any debt left in place. Remind the user to review and commit.

## Mode B — Prepare a clean-room rewrite
Confirm before dropping compatibility. Ask which legacy quirks to keep.

Add characterization tests for the external behavior that must survive, and run them against the current implementation to confirm they pass. Do not rewrite the implementation and do not write a plan in this turn.

If this session read a handoff and its next steps are done, delete that file and name it in the summary.

Remind the user to review and commit the characterization tests. The last line of the reply is:

`Run /spec to write the rewrite plan (list the old implementation paths under Do not transplant and the kept/dropped quirks under Discarded)`
