# Ticket Slicing for Multi-Slice Plans

Use this reference when `/spec` writes or revises a parent plan with `Session size: tickets`.

## 1. Slice New Tickets
- Write vertical DAG ticket files `01-<slug>.md` through `NN-<slug>.md` under `docs/plans/<kebab-case-task>/` alongside the parent plan.
- Each ticket MUST deliver one vertical, observable behavior verifiable in one fresh `/implement` session.
- Do not split by horizontal layer; split oversized work into smaller vertical behaviors.
- Include migration plus one caller in a single ticket's `done-when`.
- If the parent plan has a **Prerequisite**, make it ticket `01` blocking all later tickets.

## 2. Ticket Format
Format each ticket with only these sections:
- **Done when:** Observable result citing parent Acceptance Example id `AE#`, or `none`.
- **Blocked by:** Ticket numbers, or `none`.
- **Invariants touched:** Parent invariant ids `I#`, or `none`.
- **Anchors:** Files this slice edits, marking new paths.
- **Verification:** Commands and cases for this slice.
- **Plan:** Parent plan path.

## 3. DAG Check & Revisions
- Verify dependencies form a DAG with no cycles, missing blockers, or uncovered parent `AE#` or `I#`.
- When revising an existing `docs/plans/<kebab-case-task>/` folder:
  - Keep tickets untouched when their `done-when` and anchors already hold on `HEAD`.
  - For manual-only `done-when`, confirm code is on `HEAD` and stop if uncertain.
  - Delete an uncompleted ticket as `obsolete` only when its **Done when**, **Anchors**, or **Invariants touched** no longer match the revised parent plan.
  - Add or re-slice tickets only for uncovered parent `AE#` or `I#`, then re-run the DAG check.
