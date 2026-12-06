---
name: review
description: Read-only review of a code diff for provable bugs, plan compliance, and CODING_STANDARDS.md. Use when the user invokes /review, asks to review a diff, or when implement or refactor runs it.
---

# Review — Diff Only

Read-only. Do not edit files until the user confirms a finding in a later message.

## Scope
Use the first scope that exists:

1. The file list (and plan/ticket paths, if any) the caller supplies, or the range the user names.
2. Uncommitted changes that match this task, including untracked new files reported by `git status` (exclude `docs/plans/` unless explicitly requested). In a fresh session with no prior task context, all uncommitted changes and untracked files (excluding `docs/plans/`) are the scope unless the user narrows it; otherwise, unrelated dirty paths do not count as a scope.
3. Otherwise, the commits on `HEAD` that are not on the default branch. Resolve the default branch from `refs/remotes/origin/HEAD`. If that ref or the merge-base cannot be resolved, ask for the base. Do not guess another branch.

Run `git status`. List unrelated dirty paths and leave them out. Ask only when no list, no named range, and no diff or untracked task files can be found. An empty diff with no untracked task files is not `LGTM`. Say there is no diff and stop.

Read callers of the changed code. A finding may cite a caller the diff breaks. Read a `docs/plans/` plan when one belongs to this work. Do not pick a plan by scanning the directory. Read `CODING_STANDARDS.md` at the repo root when it exists. A missing standards file means there is no extra standard.

## Severity
- **P0:** Data corruption, crash, deadlock, security flaw, provable logic bug, or a compatibility or persistence break that **Boundaries** does not accept. A break **Boundaries** describes is not a finding by itself.
- **P1:** Fails under realistic adverse timing or inputs, resource or subscription leak, missing teardown or cancellation, or a verified hot-path performance regression. Also a missed, excluded, or misimplemented plan requirement (P0 if it causes a P0 impact), or a `CODING_STANDARDS.md` rule marked `[blocking]`.
- **P2:** Works today, but tautological tests, shallow wrappers, boolean soup, dual sources of truth, unnecessary complexity, or any other `CODING_STANDARDS.md` rule.
- **Banned:** Style nitpicks, speculative future-proofing, hypothetical scale worries, and anything a linter or compiler already enforces. A rule in `CODING_STANDARDS.md` is not banned by this list.
- **Trace:** Required for P0/P1 and runtime bugs: `Initial state -> Trigger -> file:line -> Failure`. For a missed or excluded requirement, cite the plan heading. Do not invent a line.

## Passes
1. **Correctness.** Provable bugs across lifecycle and cancellation, concurrency and re-entrancy, hostile inputs, resource and state integrity, and compatibility and persistence. A break **Boundaries** accepts is not a correctness finding.
2. **Plan.** When a plan was found: requirements the diff misses, behavior the plan excludes, and requirements implemented wrong. When no plan was found, say so and skip this pass.
3. **Standards.** Violations of `CODING_STANDARDS.md`, cited from that file. Skip anything tooling enforces.
4. **Tests and structure.** Tautological tests, missing regression tests for critical logic, and unexplained edits to existing assertions. For each new state variable, branch, helper, or abstraction, flag P2 when deleting it breaks no concrete input, failure mode, invariant, or documented performance budget. Do not flag a guard or budget that Pass 1 needs. Do not recommend splitting cohesive logic into single-use helpers.

## Report
Silently drop any P0/P1 the code or the plan does not support. Confirm Pass 1 covered all five angles.

Output the surviving findings, or `LGTM` when the diff was non-empty and nothing survived. Format: `[P0/P1/P2 | pass] location — flaw and minimal fix.` Include the Trace on P0/P1 and runtime bugs. P2 findings are reported and left in place.
