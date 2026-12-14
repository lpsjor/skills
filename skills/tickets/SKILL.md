---
name: tickets
description: Split a multi-session plan into vertical tracer-bullet tickets with blocking edges. Invoke ONLY via /tickets.
disable-model-invocation: true
---

# Tickets - One Session per Slice

## Hard Rules
- Read the named plan or the `docs/plans/*.md` path in this session.
- You MUST NOT scan `docs/plans/` to guess a plan.
- If **Session size** is `one`, state this and stop.
- If `docs/plans/<kebab-case-task>/` already has tickets, stop, list them, and ask whether to replace or update.
- You MUST NOT overwrite existing tickets without confirmation.
- When updating remaining tickets:
  - Leave tickets untouched when `done-when` and anchors hold on `HEAD`.
  - For manual-only `done-when`, confirm code is on `HEAD` and ask if uncertain.
  - Delete obsolete uncompleted ticket files.
- You MUST NOT copy the plan text or edit application code.

## Slicing
1. Each ticket MUST deliver one vertical, observable behavior verifiable on its own in one fresh session.
2. You MUST NOT split by horizontal layer; split oversized work into smaller behaviors.
3. Include the migration plus one caller in a single migration ticket's `done-when`.
4. Split an oversized behavior at a clean vertical seam, or flag it to re-scope in `/spec`.
5. If the plan has a **Prerequisite**, make it ticket `01` blocking all later tickets.

## Format
Write `docs/plans/<kebab-case-task>/01-<slug>.md` in dependency order with only:
- **Done when:** Observable result. Name the parent Acceptance Example id (`AE1`) this slice completes, or `none`.
- **Blocked by:** Ticket numbers, or `none`.
- **Invariants touched:** Parent-plan invariant ids (`I1`), or `none`.
- **Anchors:** Files this slice edits (mark new paths).
- **Verification:** Commands and cases for this slice.
- **Plan:** Parent plan path.

## Check & Stop
- Verify dependencies form a DAG with no cycles or missing blockers.
- Verify each ticket keeps parent-plan invariants intact on `HEAD` and covers all goals and test seams.
- End with the first unblocked remaining ticket and Gate Ledger:
  `/implement docs/plans/<kebab-case-task>/<nn>-<slug>.md`
  `Gates: Size=<tickets|one-stop> | Existing=<none|confirmed> | DAG=<verified(N)> | Coverage=<goals+invariants>`
