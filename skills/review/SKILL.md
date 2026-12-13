---
name: review
description: Read-only audit for Defects, Advisory, and Challenges. Invoke via /review, spec, implement, simplify, or debug.
---

# Review - Universal Read-Only Audit

## Hard Rules
- Read-only. You MUST NOT edit files until the user confirms a finding in a later turn.
- Inspect actual files and `git diff HEAD` plus untracked task files from disk, never session memory.
- Empty input is NEVER `LGTM`; ask for a target and stop.
- **Single-level isolation:** When invoked directly in a parent session, dispatch at most one zero-context read-only fresh subagent reading `review/SKILL.md`.
  - Pass the **Payload** only.
  - Inside a subagent, execute directly without re-dispatching; degrade to in-session if subagents are unavailable.
  - Never fan out parallel subagents for large diffs; review the full diff in that single read-only subagent.

## Scope
**Payload** only. Omit an empty field. Do not invent a constraint.
- `paths`: files under review.
- `diff`: `git diff HEAD -- <paths>`, a snapshot diff, untracked contents, plus any session proposal.
- `constraints`: accepted breaks, or `none`.
- `limits`: scope limits, including Pain diagnosis.
- `prior`: confirmed `P1` traces.
- `baseline`: pre-edit `git status --short -uall`.
- `failures`: pre-existing failures.
- `conformance`: **Plan Conformance**.

Use the first scope that exists:
1. Caller **Payload**.
   - Run `git status --short -uall` and note dirty paths outside `paths`.
2. User-named target: read full files from disk plus `git diff HEAD -- <path>` if dirty, or read the named commit/range diff.
3. No argument: review the active session proposal, decision, or output plus `git diff HEAD` and untracked task files.
   - Exclude `docs/plans/` unless it is part of the session artifact; stop only when both session artifact and task diff are empty.

List unrelated dirty paths and leave them out; skip lockfiles and generated/binary assets unless requested.
You MUST NOT report caller-supplied accepted constraints/breaks, scope limitations, or pre-existing failures as new findings.
On re-review with confirmed prior findings, verify each fix closes its flaw AND check the full diff for regressions.
Read `references/lenses.md`, `references/slop-catalog.md`, and `references/gold-examples.md` for probes and output calibration.
For code reviews, read callers, callees, linked `docs/plans/` plans, and `CODING_STANDARDS.md`.
Cross-check any caller **Plan Conformance** `erratum` or `Unplanned additions` against `git diff HEAD`.

## Passes
Run all applicable probes from `references/lenses.md` silently; run **Pass 0** always:
- **Pass 0 - Premise, Reuse & Minimalism:** Run Blind Draft, delete test, prior-art probe, and `references/slop-catalog.md` scan.
  - Route mechanical slop to **Advisory (`P2`)** and architectural or simplification flaws to **Challenges**.
  - Tag challenges questioning settled plan decisions `[vs. plan]`.
  - You MUST NOT recommend deleting an unexplained live guard or shim without checking intent via Chesterton's Fence.
- **Proposal / Doc Track:** Run doc-code drift, audience fit, delete-paragraph, runnable example, single-source, and Red Team probes.
  - Route fatal premise flaws or broken doc claims to **Defects (`P1`)** and better designs to **Challenges**.
- **Code / Diff Track:**
  1. **Correctness & Red Team (`P1`):** Edge cases, lifecycle, concurrency, security/secrets, state integrity, and unaccepted compatibility breaks.
  2. **Data Shape & Coupling:** Data shape first, illegal states unrepresentable, single source of truth, deep modules, Functional Core.
  3. **Concrete Performance:** Provable `O(N^2)`, N+1, hot-path allocations, redundant I/O, or lock contention (`P1` for severe realistic traps).
  4. **Plan & Standards:** Missed requirements or violated invariants score `P1`.
     - For tickets, check **Done when** and **Invariants touched** against the parent **Data** and **Invariants & Ownership**.
     - Check `CODING_STANDARDS.md`: `[blocking]` -> `P1`, others -> `P2`.
  5. **Tests & Guards:** Run mutation probe; tautological or missing critical tests score `P1`; weak assertion edits score `P2`.
     - Validate external/public/framework boundaries without flagging legitimate boundary guards as slop; fail fast internally.

## Output Contract
Drop unsupported findings, style nitpicks, speculative future-proofing, hypothetical scale, tooling-enforced checks, single-use splits, code-golf, filler, and vague advice.
Follow `P1` calibration in `references/lenses.md`; you MUST NOT soften high-leverage rewrites or concrete perf flaws into `P2`.
Open design choices with a 2-3 line **Recommendation**. Always emit **Coverage**; omit other empty sections.
Output `LGTM` below **Coverage** ONLY when input is non-empty and `Defects`, `Advisory`, and `Challenges` are all empty.
1. **Coverage:** One line per checked risk area naming inspected files and outcome.
2. **Defects (`P1`):** `[P1 | pass] location - flaw and minimal fix.`
   - You MUST include `Trace`: `Initial state -> Trigger -> file:line -> Failure` or `Premise/State -> Trigger/Scenario -> Failure`.
   - Attach a compact `Repro` snippet when cheaply reproducible.
3. **Advisory (`P2`):** Concise one-liners formatted as `[P2 | pass] location - issue.`, left in place.
4. **Challenges (max 3):** Ranked insights, tagged `[vs. plan]` when questioning plan decisions:
   - State **Flaw**, **Instead** (concrete replacement, benefit, and blast radius), and **Skip** for ongoing cost or risk.
   - Follow Challenge rules in `references/lenses.md` (`Sketch:`, distinct lenses, `Verify:`, no padding).
5. **Gate Ledger:** `Gates: Scope=<diff|files|session> | Isolation=<subagent|direct|in-session> | Tracks=<list> | Unsupported=<dropped>`
