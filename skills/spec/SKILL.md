---
name: spec
description: Converge on a chosen direction and write a self-contained execution plan for a fresh session. Invoke ONLY via /spec.
disable-model-invocation: true
---

# Spec - Execution Plan

## Hard Rules
- You MUST NOT edit application code.
- If the direction is open or the user wants to discard the current plan, you MUST stop and redirect to `/brainstorm` in this session.
- When resuming `docs/plans/HANDOFF-*.md`, check its recorded branch against `HEAD`. If they differ, you MUST stop, name both branches, and NOT run `git checkout`. Carry settled decisions forward unless `/brainstorm` discarded them in this session.
- If `docs/plans/<kebab-case-task>.md` already exists from outside this session, you MUST stop and name it. Exceptions: in-place revision, or `/brainstorm` chose this direction (state what you will overwrite, then replace it).
- When replacing or revising a plan that has a stale `docs/plans/<kebab-case-task>/` ticket directory, you MUST warn the user to clean up or regenerate tickets.

## 1. Settle
1. Read relevant code, callers, module boundaries, dependency manifests, and repo-root `CODING_STANDARDS.md` (if present). You MUST NOT ask what the code answers.
2. Apply two-stage minimalism: (a) every proposed file, mode, or abstraction MUST pass existence proof (what core goal breaks if deleted?); route rejected items to **Non-Goals**; (b) choose the smallest sharp form (deletion, reuse, or config first). Put required pre-cleanup under **Prerequisite**.
3. Ask only unresolved blocking branches: one branch per turn, 1-3 questions, each with a recommended default and one-line rationale. Cover edge cases, compatibility, and rollback where relevant.
4. Prefer designs that make illegal states unrepresentable: if the design forces boolean soup, state-sync glue, dual state, or pure logic tangled with I/O, you MUST push back once with a simpler counter-proposal and trace of the ugliest edge. After confirmation, you MUST follow that decision.
5. Confirm one highest-value test seam (automated test or manual check).

Wait for confirmation before writing, unless the user already settled the direction with no unresolved branches or pushback.

## 2. Write `docs/plans/<kebab-case-task>.md`
You MUST NOT include secrets or PII. A fresh session MUST be able to implement from this file alone:
- **Goal & Non-Goals**
- **Data:** Types, state transitions, public signatures (omit if unchanged).
- **Behavior:** Non-obvious control flow or ordering (omit if trivial or in **Data**).
- **Invariants & Ownership:** 1-3 bullets naming single source of truth and invariants (omit if unaffected).
- **Anchors:** Exact paths (mark existing vs. new).
- **Test seams:** Required cases and type (automated vs. manual).
- **Boundaries:** Edge cases, errors, compatibility, rollback, accepted breaks.
- **Verification:** Existing repo commands plus new commands (name defining file).
- **Session size:** `one` or `tickets`.
- **Prerequisite:** Behavior-preserving pre-cleanup paths and observable `done-when` (set **Session size** to `tickets` if it needs its own session; omit if unneeded).
- **Discarded:** Dropped decisions or legacy quirks (omit if none).
- **Do not transplant:** Paths whose old control flow MUST NOT be copied (omit otherwise).

## 3. Check & Stop
Fix the plan once if any check fails: path marked existing does not exist, stateful change lacks single source of truth/invariant, fallible change lacks error behavior, verification command is neither in the repo nor added by this plan, or unstated type/signature/scope.

**Challenge pass (max 1):** Trigger when **Session size** is `tickets`, or the plan touches persisted/wire data, public contracts, auth, or concurrency. Run read-only in a fresh subagent when available (else note `Challenge pass: skipped`).
- Provide the draft plan, `CODING_STANDARDS.md` (if present), 1-3 confirmed constraints, and read-only repo access to check for hidden assumptions, dual state, over-engineering, or deletion/reuse.
- Limit to 3 evidence-backed flaws (no nitpicks/future-proofing) or `No blocking challenge`. Apply evidence-backed fixes; you MUST NOT silently override user-confirmed decisions (note the trade-off instead).

**Handoff cleanup (when resuming `HANDOFF-*.md`):**
- No in-progress touched paths: delete it and name it in the reply.
- Has in-progress touched paths: for an in-place `Session size: one` revision, update **Next** to `implement` and replace remaining steps with a pointer to the revised plan; otherwise keep it untouched and warn the user to resolve or stash partial edits first.

End with the first match:
- `Session size` `tickets`: `/tickets docs/plans/<kebab-case-task>.md`
- In-place `Session size: one` revision with updated handoff: `/implement docs/plans/HANDOFF-<kebab-case-task>.md`
- `Session size` `one`: `/implement docs/plans/<kebab-case-task>.md`
