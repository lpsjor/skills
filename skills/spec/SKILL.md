---
name: spec
description: Converge on a chosen direction and write an execution plan for a fresh session. Use ONLY when the user invokes /spec. Open-ended ideation, or a request to discard the current plan, belongs to /brainstorm.
disable-model-invocation: true
---

# Spec — Execution Plan

Do not edit application code. If the direction is still open, or the user wants to throw the current plan away, stop and tell them to run `/brainstorm` in this session.

If the user points at a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), read it, and carry its settled decisions forward. Delete that handoff file once the plan is written and name it in the reply.

## 1. Settle
1. Read the relevant code, callers, module boundaries, installed package versions, and `CODING_STANDARDS.md` at the repo root (when it exists) before asking anything. Never ask what the code already answers.
2. Check whether the goal can be solved by deleting complexity, reusing an existing mechanism, or changing config. If existing code must be cleaned up before the change can land, name that cleanup, its paths, and its observable `done-when` under **Prerequisite** (keeping it out of the feature steps).
3. Ask only about unresolved branches that block the plan. One branch at a time, at most 1–3 questions this turn. Each question includes a recommended default and a one-line rationale. Include edge cases, compatibility, and rollback where they change the plan.
4. If the design forces boolean soup, state-sync glue, dual sources of truth, or pure logic tangled with I/O, push back once with a simpler counter-proposal and a short trace of the ugliest edge. After the user confirms, follow that decision.
5. Confirm the test seam: the highest existing seam (or the new seam this change introduces) that can prove the change. Prefer one seam. Name whether that seam is an automated test or a manual check.

Wait for confirmation before writing.

## 2. Write `docs/plans/<kebab-case-task>.md`
No secrets or PII. A fresh session must be able to implement from this file alone.

If that file already exists and this session did not create it, stop and name it. Two cases may write anyway: the user asked for an in-place revision, or this direction was chosen in `/brainstorm`. An in-place revision edits the file. A `/brainstorm` direction replaces it after you state what will be overwritten. If a stale `docs/plans/<kebab-case-task>/` ticket directory exists when replacing a plan, warn the user so outdated tickets are cleaned up or regenerated.

- **Goal & Non-Goals**
- **Data:** types, state transitions, and public signatures before control flow (omit when no data model or public API changes).
- **Anchors:** exact paths. Mark each as already present or to be created.
- **Test seams** and the cases that must pass. State whether the seam is an automated test or a manual check.
- **Boundaries:** edge cases, error behavior, compatibility, and rollback. An accepted break is stated here, including what is allowed to break.
- **Verification:** commands the repo already has, and any command this change adds. A command to be added names the file that will introduce it.
- **Session size:** `one` or `tickets`. `one` means a fresh session can finish the work (including any **Prerequisite**). `tickets` means it cannot.
- **Prerequisite:** paths, behavior-preserving cleanup, and observable `done-when` that must land before feature work. If the cleanup needs its own session, set **Session size** to `tickets` (`tickets` turns it into ticket 01). Omit when no cleanup is required.
- **Discarded:** decisions dropped while replacing an existing plan, or legacy quirks kept and dropped in a rewrite. Omit when nothing was dropped.
- **Do not transplant:** paths whose old control flow must not be copied into the new design. Reading and writing those paths is allowed. Omit otherwise.

## 3. Check, then stop
Fix the plan once if any of these fail:

- A path marked already present does not exist. A path marked to be created is allowed to be absent.
- A change that can fail has no error behavior.
- A verification command is neither one the repo has nor one this plan adds.
- A fresh session would have to guess a type, a signature, or a scope decision.

The last line of the reply is the first match:

- Session size `tickets`: `/tickets docs/plans/<kebab-case-task>.md`
- Session size `one`: `/implement docs/plans/<kebab-case-task>.md`
