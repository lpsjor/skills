---
name: review
description: Universal read-only review of session proposals, docs, files, or code diffs for necessity, Red Team flaws, provable bugs, plan compliance, and standards. Invoke via /review, review requests, implement, or refactor.
---

# Review - Universal Read-Only Audit

## Hard Rules
- Read-only. You MUST NOT edit files until the user confirms a finding in a later turn.
- You MUST inspect actual files and diffs from disk. For edits made in this session, read `git diff HEAD` (plus untracked task files) rather than session memory.
- Empty input (empty session with no uncommitted task files, or empty diff with no untracked task files) is NEVER `LGTM`. Ask for a target and stop.
- **Single-level isolation:** When invoked directly in a parent session and subagents are available, you MUST dispatch one zero-context read-only fresh subagent reading `review/SKILL.md` (for session proposals, pass only objective facts and confirmed constraints, never persuasive rationale).
  - If already running as a caller- or review-dispatched subagent, execute directly without re-dispatching. Degrade to in-session if subagents are unavailable.

## Scope
Use the first scope that exists:
1. Caller-supplied file list (plus plan/ticket paths, pre-existing failures, accepted scope limitations, confirmed prior findings). Run `git status --short -uall` and note extra task-related dirty paths outside the list.
2. User-named target: for file(s), doc(s), or a directory, read full target file(s) from disk (plus `git diff HEAD -- <path>` if dirty); for a named commit or git range, read that commit/range diff.
3. No argument (Session-first):
   - If this session has a proposal, decision, plan, or output, review it (plus `git diff HEAD` and untracked task files if this session edited files, excluding `docs/plans/` unless part of the session artifact).
   - Else (empty session), if `git status --short -uall` shows uncommitted or untracked task files (excluding `docs/plans/` unless requested), review those. Stop and ask only when both session and uncommitted task files are empty.

List unrelated dirty paths and leave them out. Skip lockfiles and generated/binary assets unless requested. You MUST NOT report caller-supplied pre-existing failures or accepted scope limitations as new findings.
On re-review with confirmed prior findings, verify each fix closes its flaw AND review the full updated diff for new regressions.
For code reviews, read callers and immediate upstream producers/callees of changed state or contracts (and sibling implementations for shared patterns). Read a `docs/plans/` plan when linked (never scan to pick one) and repo-root `CODING_STANDARDS.md` (if present).

## Severity
- **P0:** Data corruption, crash, deadlock, security flaw (leaked secrets, authz bypass), provable logic bug, or unaccepted compatibility/persistence break.
- **P1:** Adverse timing/input failure, resource/subscription leak, missing teardown/cancellation, provable hot-path regression, missed/wrong plan requirement (P0 if P0 impact), missing/tautological test for a critical seam, `[blocking]` `CODING_STANDARDS.md` rule, or fatal proposal premise/incentive flaw.
- **P2:** Works today, but non-fatal Pass 0 deletion/simplification findings, weak/redundant tests, shallow wrappers, boolean soup, non-breaking dual state, unnecessary complexity, or non-blocking `CODING_STANDARDS.md` rules.
- **Banned:** Style nitpicks, speculative future-proofing, hypothetical scale worries, tooling-enforced checks (`CODING_STANDARDS.md` rules are not banned), splitting cohesive logic into single-use helpers, and code-golf that trades clarity for fewer lines.
- **Trace:** Required for P0/P1 and runtime bugs: `Initial state -> Trigger -> file:line -> Failure` (code), or `Premise/State -> Trigger/Scenario -> Failure` citing doc heading or session claim (proposals/docs). Cite plan heading for missed requirements. You MUST NOT invent a line.

## Passes
Run **Pass 0** always, then apply Proposal/Doc and/or Code/Diff tracks additively (mixed targets run both sequentially):
- **Pass 0 - Necessity & Minimalism (Always):** Check every artifact, mode, layer, file, state variable, branch, helper, or abstraction: (a) *Existence:* what core goal breaks if deleted? List provably removable items; (b) *Simplify:* reduce moving parts and indirection (clarity over brevity; no code-golf).
  - Cap Pass 0 findings at **P2** on code diffs (respecting settled plan requirements on caller-supplied diffs) unless a bug or broken invariant warrants P0/P1. You MUST NOT flag Correctness guards/budgets or recommend deleting an unexplained live guard/shim without checking its intent.
- **Proposal / Doc Track (proposals, plans, docs, session ideas):** Red Team the target - attack hidden assumptions, perverse incentives, 30-day pre-mortem failures, caller misuse, and hidden coupling; offer one simpler counter-framing if the premise is flawed.
- **Code / Diff Track (code files or git diffs):**
  1. **Correctness & Red Team:** Provable bugs and boundary/misuse attacks across six angles: logic/edge cases, lifecycle/cancellation, concurrency/re-entrancy, hostile inputs/auth/secrets, resource/state integrity, and compatibility/persistence (skip breaks accepted by **Boundaries**).
  2. **Plan:** Check missed requirements, excluded behavior, violated invariants/ownership, and wrong implementation (for tickets with parent plans, scope completeness to ticket **Done when** and check **Invariants & Ownership** and **Data** against the parent plan). Skip if no plan applies.
  3. **Standards:** Violations of `CODING_STANDARDS.md`, cited from that file (skip tooling-enforced rules).
  4. **Tests & guards:** Flag tautological tests, missing regression tests for critical logic, and unexplained assertion edits.
     - Validate at boundaries (parse, don't validate) and fail fast internally: flag unjustified internal null/range guards, fallback flags, retries, or state-sync glue at non-boundary call sites (not external I/O, deserialization, user input, public API, or framework boundary) as P2 - or P0/P1 with `Trace` if an upstream invariant is broken.

## Report
Silently drop any P0/P1 unsupported by code, plan, or trace. Omit any pass/angle with no concrete `Trace` or deletion/simplification proof; no filler or praise. Confirm applicable tracks ran.

Output surviving findings, or `LGTM` when input was non-empty and nothing survived. Format: `[P0/P1/P2 | pass] location - flaw and minimal fix.` Include `Trace` on P0/P1 and runtime bugs. Report P2 findings and leave them in place.
