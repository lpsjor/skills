---
name: spec
description: Converge on a chosen direction and write an execution plan for a fresh session. Use ONLY when the user invokes /spec. Open-ended ideation, or a request to discard the current plan, belongs to /brainstorm.
disable-model-invocation: true
---

# Spec — Execution Plan

## Hard Rules
- Do not edit application code.
- If the direction is still open, or the user wants to discard the current plan, stop and tell them to run `/brainstorm` in this session.
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), read it, and carry its settled decisions forward.
- If `docs/plans/<kebab-case-task>.md` already exists and this session did not create it, stop and name it. Exceptions: the user asked for an in-place revision (edit it), or this direction was chosen in `/brainstorm` (state what will be overwritten, then replace it). When replacing a plan that has a stale `docs/plans/<kebab-case-task>/` ticket directory, warn the user so outdated tickets are cleaned up or regenerated.

## 1. Settle
1. Read the relevant code, callers, module boundaries, installed package versions, and `CODING_STANDARDS.md` at the repo root (when it exists) before asking anything. Never ask what the code already answers.
2. Check whether the goal can be solved by deleting complexity, reusing an existing mechanism, or changing config. If existing code must be cleaned up before the change can land, name that cleanup, its paths, and its observable `done-when` under **Prerequisite** (keeping it out of the feature steps).
3. Ask only about unresolved branches that block the plan: one branch at a time, at most 1–3 questions this turn, each with a recommended default and a one-line rationale. Include edge cases, compatibility, and rollback where they change the plan.
4. If the design forces boolean soup, state-sync glue, dual sources of truth, or pure logic tangled with I/O, push back once with a simpler counter-proposal and a short trace of the ugliest edge. After the user confirms, follow that decision.
5. Confirm the test seam: the highest existing seam (or the new seam this change introduces) that proves the change. Prefer one seam. State whether it is an automated test or a manual check.

Wait for confirmation before writing, unless the user already settled the direction and explicitly asked to write the plan directly (with no remaining unresolved branches or pushback).

## 2. Write `docs/plans/<kebab-case-task>.md`
No secrets or PII. A fresh session must be able to implement from this file alone.

- **Goal & Non-Goals**
- **Data:** types, state transitions, and public signatures before control flow (omit when no data model or public API changes).
- **Invariants & Ownership:** 1–3 bullets naming the single source of truth and invariants that must always hold (omit when no state ownership or cross-module invariant is affected).
- **Anchors:** exact paths. Mark each as already present or to be created.
- **Test seams** and the cases that must pass. State whether each seam is an automated test or a manual check.
- **Boundaries:** edge cases, error behavior, compatibility, and rollback. State any accepted break, including what is allowed to break.
- **Verification:** commands the repo already has, and any command this change adds (name the file that introduces it).
- **Session size:** `one` or `tickets`. `one` means a fresh session can finish the work (including any **Prerequisite**). `tickets` means it cannot.
- **Prerequisite:** paths, behavior-preserving cleanup, and observable `done-when` that must land before feature work. If it needs its own session, set **Session size** to `tickets` (`tickets` turns it into ticket 01). Omit when not needed.
- **Discarded:** decisions dropped while replacing a plan, or legacy quirks kept and dropped in a rewrite. Omit when nothing was dropped.
- **Do not transplant:** paths whose old control flow must not be copied into the new design (reading and writing them is allowed). Omit otherwise.

## 3. Check & Stop
Fix the plan once if any of these fail:
- A path marked already present does not exist (paths marked to be created may be absent).
- A stateful change lacks a single source of truth or invariant.
- A change that can fail has no error behavior.
- A verification command is neither one the repo has nor one this plan adds.
- A fresh session would have to guess a type, a signature, or a scope decision.

If **Session size** is `tickets`, or the plan touches persisted/wire data, public contracts, auth, or concurrency, run one read-only challenge pass (max 1) in a fresh subagent when available (skip when unavailable). Give it the draft plan, `CODING_STANDARDS.md` (when present), 1–3 bullets of user-confirmed constraints, and read-only repo access to check for hidden assumptions, dual state, over-engineering, or simpler deletion/reuse. Instruct it to report at most 3 evidence-backed flaws, ban style nitpicks and speculative future-proofing, and reply `No blocking challenge` if none. Apply only evidence-backed fixes; if a finding contradicts a user-confirmed decision, leave the plan intact and note the trade-off briefly.

Handoff cleanup (when this session resumed a `HANDOFF-*.md`):
- If it lists no in-progress touched paths: delete it once the plan is written and name it in the reply.
- If it lists in-progress touched paths and **Session size** is `one`: keep it, link the new plan, and update **Next** to `implement` with the remaining implementation steps.
- If it lists in-progress touched paths and **Session size** is `tickets`: keep it untouched (do not point `Next: implement` at a `tickets`-sized plan) and warn the user to clean, stash, or assign those partial edits before running `/tickets`.

The last line of the reply is the first match:
- Session size `tickets`: `/tickets docs/plans/<kebab-case-task>.md`
- Session size `one` with a preserved handoff: `/implement <preserved-handoff-path>`
- Session size `one`: `/implement docs/plans/<kebab-case-task>.md`
