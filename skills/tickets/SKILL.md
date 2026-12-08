---
name: tickets
description: Split a multi-session plan into vertical tracer-bullet tickets with blocking edges. Invoke ONLY via /tickets.
disable-model-invocation: true
---

# Tickets - One Session per Slice

## Hard Rules
- Read the named plan (or the `docs/plans/*.md` path in this session). You MUST NOT scan `docs/plans/` to guess a plan.
- If **Session size** is `one`, state this and stop.
- If `docs/plans/<kebab-case-task>/` already has tickets, you MUST stop, list them, and ask whether to replace all or update only incomplete tickets. You MUST NOT overwrite without confirmation.
  - When updating remaining tickets, leave tickets whose `done-when` and anchors hold on `HEAD` untouched, and delete obsolete uncompleted ticket files.
- You MUST NOT copy the plan text or edit application code.

## Slicing
1. Each ticket MUST deliver one vertical, observable behavior verifiable on its own in one fresh session.
2. You MUST NOT split by horizontal layer; split oversized work into smaller behaviors.
3. A required migration MUST be one ticket whose `done-when` includes the migration plus one caller.
4. If one behavior still exceeds one session, keep one ticket, set **Multi-session:** `yes`, and note `/handoff`.
5. If the plan has a **Prerequisite**, ticket `01` MUST be that behavior-preserving cleanup, and all later tickets MUST list `01` under **Blocked by**.

## Format
Write `docs/plans/<kebab-case-task>/01-<slug>.md` (numbered in dependency order, blockers first) with only:
- **Done when:** Observable result.
- **Blocked by:** Ticket numbers, or `none`.
- **Anchors:** Files this slice edits (mark new paths).
- **Verification:** Commands and cases for this slice.
- **Plan:** Parent plan path.
- **Multi-session:** `yes` (omit if single-session).

## Check & Stop
Before replying, verify that dependencies form a DAG (no cycles, no missing blockers), each ticket keeps parent-plan invariants intact on `HEAD`, and all parent goals, invariants, and test seams are covered.

End with the first unblocked remaining ticket:

`/implement docs/plans/<kebab-case-task>/<nn>-<slug>.md`
