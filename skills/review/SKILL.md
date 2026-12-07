---
name: review
description: Read-only review of a code diff for provable bugs, plan compliance, and CODING_STANDARDS.md. Use when the user invokes /review, asks to review a diff, or when implement or refactor runs it.
---

# Review — Diff Only

## Hard Rules
- Read-only. Do not edit files until the user confirms a finding in a later message.
- Always inspect the actual diff and files. When running in the same session that made the edits, run and read `git diff HEAD` (plus any untracked task files) rather than relying on session memory.
- An empty diff with no untracked task files is not `LGTM`. Say there is no diff and stop.

## Scope
Use the first scope that exists:
1. The file list (and plan/ticket paths, if any) the caller supplies, or the range the user names. Run `git status --short -uall`; if reviewing uncommitted work and additional task-related dirty paths exist outside the supplied list, note them explicitly instead of silently ignoring them.
2. Uncommitted changes matching this task, including untracked new files from `git status --short -uall` (exclude `docs/plans/` unless requested). In a fresh session with both uncommitted files and unmerged commits on `HEAD`: confirm which to review if dirty files look unrelated; otherwise review all uncommitted and untracked files.
3. Commits on `HEAD` not on the default branch. Resolve the default branch from `refs/remotes/origin/HEAD` (or `origin/main` / `origin/master` when absent and only one exists), only when it differs from `HEAD`; otherwise ask for the base.

List unrelated dirty paths and leave them out; skip lockfiles and generated or binary assets unless explicitly requested. Respect caller-supplied pre-existing failures and accepted scope limitations (do not report them as new findings). Ask only when no scope can be resolved.
When the caller passes confirmed prior findings on a re-review, verify each fix closes its original flaw AND still review the full updated diff for new regressions.

Read callers and immediate upstream producers/callees of changed state or contracts (and sibling implementations only when changing a shared pattern). Findings apply only to the diff or callers/invariants it breaks. Read a `docs/plans/` plan when it belongs to this work (never scan to pick one), and `CODING_STANDARDS.md` at repo root when present.

## Severity
- **P0:** Data corruption, crash, deadlock, security flaw (including leaked secrets or authz bypass), provable logic bug, or a compatibility or persistence break not accepted by **Boundaries**.
- **P1:** Fails under realistic adverse timing/inputs, resource or subscription leak, missing teardown/cancellation, or provable hot-path regression. Also missed/misimplemented plan requirement (P0 if P0 impact), missing or tautological test for a critical seam, or a `[blocking]` `CODING_STANDARDS.md` rule.
- **P2:** Works today, but weak/redundant tests, shallow wrappers, boolean soup, non-breaking dual state, unnecessary complexity, or any other `CODING_STANDARDS.md` rule.
- **Banned:** Style nitpicks, speculative future-proofing, hypothetical scale worries, and anything a linter or compiler already enforces (rules in `CODING_STANDARDS.md` are not banned).
- **Trace:** Required for P0/P1 and runtime bugs: `Initial state -> Trigger -> file:line -> Failure`. For a missed or excluded requirement, cite the plan heading. Do not invent a line.

## Passes
1. **Correctness:** Provable bugs across six angles: logic and edge cases, lifecycle and cancellation, concurrency and re-entrancy, hostile inputs and auth/secrets, resource and state integrity, and compatibility and persistence. A break **Boundaries** accepts is not a finding.
2. **Plan:** When a plan was found, check missed requirements, excluded behavior, violated invariants/ownership, and wrong implementation. When reviewing a ticket alongside its parent plan, scope requirement completeness to the ticket's **Done when** and check **Invariants & Ownership** and **Data** against the parent plan. Otherwise say no plan was found and skip.
3. **Standards:** Violations of `CODING_STANDARDS.md`, cited from that file. Skip anything tooling enforces.
4. **Tests & structure:**
   - Flag tautological tests, missing regression tests for critical logic, and unexplained edits to existing assertions.
   - Flag P2 for any new state variable, branch, helper, or abstraction whose deletion breaks no concrete input, failure mode, invariant, or documented performance budget.
   - Flag P2 for any new null/range guard, fallback flag, retry, or state-sync glue at an internal call site (not external I/O, deserialization, user input, public API, or framework boundary) with no justification — or elevate to P0/P1 with a `Trace` if an upstream invariant is broken.
   - Do not flag guards or budgets required by Pass 1, and do not recommend splitting cohesive logic into single-use helpers.

## Report
Silently drop any P0/P1 the code or plan does not support. Confirm Pass 1 covered all six angles.

Output surviving findings, or `LGTM` when the diff was non-empty and nothing survived. Format: `[P0/P1/P2 | pass] location — flaw and minimal fix.` Include the `Trace` on P0/P1 and runtime bugs. P2 findings are reported and left in place.
