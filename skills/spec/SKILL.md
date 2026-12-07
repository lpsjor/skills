---
name: spec
description: Converge on a chosen direction and write an execution plan for a fresh session. Use ONLY when the user invokes /spec. Open-ended ideation, or a request to discard the current plan, belongs to /brainstorm.
disable-model-invocation: true
---

# Spec — Execution Plan

## Hard Rules
- Do not edit application code.
- If the direction is still open or the user wants to discard the current plan, stop and direct them to `/brainstorm` in this session.
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), read it, and carry its settled decisions forward (unless `/brainstorm` discarded them in this session).
- If `docs/plans/<kebab-case-task>.md` already exists and this session did not create it, stop and name it. Exceptions: in-place revision (edit it), or `/brainstorm` chose this direction (state what will be overwritten, then replace it).
- When replacing or revising a plan with a stale `docs/plans/<kebab-case-task>/` ticket directory, warn the user to clean up or regenerate outdated tickets.

## 1. Settle
1. Read relevant code, callers, module boundaries, dependency manifest, and repo-root `CODING_STANDARDS.md` (when present) before asking. Never ask what the code already answers.
2. Check if deleting complexity, reusing an existing mechanism, or changing config solves the goal. Name any required behavior-preserving pre-cleanup, its paths, and observable `done-when` under **Prerequisite** (outside feature steps).
3. Ask only about unresolved blocking branches: one branch at a time, 1–3 questions per turn, each with a recommended default and one-line rationale. Cover edge cases, compatibility, and rollback where they affect the plan.
4. If the design forces boolean soup, state-sync glue, dual state, or pure logic tangled with I/O, push back once with a simpler counter-proposal and trace of the ugliest edge. After confirmation, follow that decision.
5. Confirm the test seam: the highest existing (or new) seam proving the change. Prefer one seam and state whether it is an automated test or manual check.

Wait for confirmation before writing, unless the user already settled the direction and asked to write the plan directly with no unresolved branches or pushback.

## 2. Write `docs/plans/<kebab-case-task>.md`
No secrets or PII. A fresh session must be able to implement from this file alone.

- **Goal & Non-Goals**
- **Data:** types, state transitions, and public signatures (omit if unchanged).
- **Behavior:** key control flow, ordering, or transition rules a fresh session would otherwise guess (omit if trivial or captured by **Data**).
- **Invariants & Ownership:** 1–3 bullets naming the single source of truth and invariants that must hold (omit if unaffected).
- **Anchors:** exact paths, marked already present or to be created.
- **Test seams:** required cases and whether each is an automated test or manual check.
- **Boundaries:** edge cases, error behavior, compatibility, rollback, and any accepted break.
- **Verification:** existing repo commands plus any command this change adds (name the file introducing it).
- **Session size:** `one` (fresh session can finish, including any **Prerequisite**) or `tickets`.
- **Prerequisite:** paths, behavior-preserving cleanup, and observable `done-when` needed first. If it needs its own session, set **Session size** to `tickets` (`tickets` makes it ticket `01`). Omit if unneeded.
- **Discarded:** decisions dropped when replacing a plan, or legacy quirks kept/dropped in a rewrite. Omit if none.
- **Do not transplant:** paths whose old control flow must not be copied (reading/writing allowed). Omit otherwise.

## 3. Check & Stop
Fix the plan once if any fail:
- A path marked already present does not exist.
- A stateful change lacks a single source of truth or invariant.
- A fallible change has no error behavior.
- A verification command is neither in the repo nor added by this plan.
- A fresh session must guess a type, signature, or scope decision.

Challenge pass (max 1):
- Trigger when **Session size** is `tickets`, or the plan touches persisted/wire data, public contracts, auth, or concurrency. Run read-only in a fresh subagent when available (otherwise note `Challenge pass: skipped`).
- Give it the draft plan, `CODING_STANDARDS.md` (when present), 1–3 user-confirmed constraints, and read-only repo access to check for hidden assumptions, dual state, over-engineering, or simpler deletion/reuse.
- Limit it to at most 3 evidence-backed flaws (no nitpicks or future-proofing), or `No blocking challenge`. Apply only evidence-backed fixes; if a finding contradicts a user-confirmed decision, keep the plan and note the trade-off.

Handoff cleanup (when resuming a `HANDOFF-*.md`):
- No in-progress touched paths: delete it once written and name it in the reply.
- Has in-progress touched paths: for an in-place `Session size: one` revision, update `Next:` to `implement` and replace remaining steps with a pointer to the revised plan; otherwise keep it untouched and warn the user to resolve or stash partial edits first.

Last line of the reply (first match):
- Session size `tickets`: `/tickets docs/plans/<kebab-case-task>.md`
- In-place `Session size: one` revision with an updated resumed handoff: `/implement docs/plans/HANDOFF-<kebab-case-task>.md`
- Session size `one`: `/implement docs/plans/<kebab-case-task>.md`
