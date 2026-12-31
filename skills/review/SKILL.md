---
name: review
description: Read-only audit for Defects, Advisory, and Challenges. Invoke only via /review.
disable-model-invocation: true
---

# Review - Universal Read-Only Audit

## Hard Rules
- Read-only: you MUST NOT edit files until the user confirms a finding in a later turn.
- Inspect files, `git diff HEAD`, and untracked task files from disk, not session memory.
- Empty input MUST NOT emit `LGTM`; ask for a target and stop.
- **Single-level isolation:** In a parent session, spawn at most one zero-context read-only subagent reading `review/SKILL.md`; pass **Payload** only.
  - Inside a subagent or review worker, run directly without spawning another.
  - Fall back to in-session only if subagents are unavailable; you MUST NOT spawn parallel subagents for large diffs.
- **In-session de-biasing:** In fallback mode, re-read `git diff HEAD` from disk and record one `Mutation` or `Failure` probe in **Coverage** before `LGTM`.

## Scope
Use **Payload** fields only; omit empty fields and do not invent constraints.
- `paths`: files under review.
- `diff`: `git diff HEAD -- <paths>`, snapshot diff, untracked contents, session proposal.
- `delta`: incremental diff since prior round (`prior_sha..HEAD` or fix commit patch).
- `constraints`: accepted breaks, or `none`.
- `limits`: scope limits, known bounds, and accepted `Pain diagnosis` limits.
- `prior`: confirmed `P1` traces from earlier rounds.
- `baseline`: pre-edit `git status --short -uall`.
- `failures`: pre-existing failures.
- `conformance`: **Plan Conformance**.

Use the first existing scope:
1. Caller **Payload**: run `git status --short -uall`; note dirty paths outside `paths`.
2. User-named target: read full files plus `git diff HEAD -- <path>` if dirty, or read the commit/range diff.
3. No argument: review the active session proposal/output, `git diff HEAD`, and untracked task files.
   - Exclude `docs/plans/` unless part of the session artifact; stop only if both artifact and diff are empty.

List and exclude unrelated dirty paths; skip lockfiles and generated/binary assets unless requested.
You MUST NOT report caller-supplied accepted constraints, accepted breaks, scope limits, or pre-existing failures as new findings.
- **Re-review focus (Round 2+):**
  - With `prior` and `delta`: verify prior `P1` closures and audit `delta` for regressions.
  - You MAY read untouched callers or invariants as context for `delta`.
  - Report untouched-code `P1` only when `delta` breaks or exposes it via a shared caller or invariant.
  - You MUST NOT rescan unrelated files or report new `Advisory (P2)` or `Challenges` on unchanged code.
  - With `prior` and no `delta`: verify prior `P1` closures, audit `git diff HEAD` for `P1` regressions only, and note missing `delta` in **Audit Scope**.

Read `references/lenses.md`, `references/slop-catalog.md`, and `references/gold-examples.md`.
For code reviews, read callers, callees, linked `docs/plans/` plans, and `CODING_STANDARDS.md`; verify **Plan Conformance** `erratum` and `Unplanned additions` against `git diff HEAD`.

## Passes
Run all applicable probes from `references/lenses.md`. Run **Pass 0** always:
- **Pass 0 - Premise, Reuse & Minimalism:** Route mechanical slop to **Advisory (`P2`)** and architectural/simplification flaws to **Challenges**; tag settled plan choices `[vs. plan]`.
  - You MUST NOT recommend deleting an unexplained live guard or shim before checking its original intent.
- **Proposal / Doc Track:** Route fatal premise flaws or broken doc claims to **Defects (`P1`)** and better designs to **Challenges**.
- **Code / Diff Track:**
  1. **Correctness & Red Team (`P1`):** Edge cases, lifecycle, concurrency, security/secrets, state integrity, unaccepted compatibility breaks.
  2. **Data Shape & Coupling:** Data shape first, unrepresentable illegal states, single source of truth, deep modules, Functional Core.
  3. **Concrete Performance:** Score unbounded `O(N^2)`, loop N+1, or unbounded memory growth `P1`; smaller hot-path issues `P2`.
  4. **Plan & Standards:** Missed requirements, violated invariants, or unplanned `[blocking]` rule bypasses MUST score `P1`. Check ticket **Done when**, **Invariants touched**, and `CODING_STANDARDS.md` (`[blocking]` -> `P1`, others -> `P2`).
  5. **Tests & Guards:** Run `Mutation`. Score tautological/missing critical tests `P1`, weak assertion edits `P2`. Keep boundary validation; fail fast internally.

## Output Contract
Drop unsupported findings, style nits, speculative future-proofing, hypothetical scale, tooling checks, single-use splits, compact tricks, filler, and vague advice.
Follow `P1` calibration in `references/lenses.md`; you MUST NOT downgrade high-leverage rewrites or binary performance traps into `P2`.
Always emit **Coverage**; omit empty sections.
Emit `LGTM` below **Coverage** only when input is non-empty and **Defects**, **Advisory**, and **Challenges** are empty.
1. **Coverage:** One line per risk area naming inspected files, `Blind Draft` delta if any, and probe outcomes.
2. **Defects (`P1`):** `[P1 | pass] location - flaw and minimal fix.`
   - Each `P1` MUST include `Trace`: `Initial state -> Trigger -> file:line -> Failure` or `Premise/State -> Trigger/Scenario -> Failure`, plus compact `Repro` if cheap.
3. **Advisory (`P2`):** One-liners `[P2 | pass] location - issue.`, left in place.
4. **Challenges (max 3):** Ranked insights, tagged `[vs. plan]` when questioning plan decisions, with the structural principle in **Flaw**, plus **Instead** and **Skip**.
   - Follow `references/lenses.md` (`Sketch:`, distinct lenses, `Verify:`, no filler).
5. **Audit Scope:** One line naming scope, isolation mode, tracks run, and dropped unsupported findings.
