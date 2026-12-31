# Ticket Slicing for Multi-Slice Plans

Use this reference when `/spec` writes or revises a parent plan with `Session size: tickets`.

## 1. Slice New Tickets
- Write vertical DAG ticket files `01-<slug>.md` through `NN-<slug>.md` under `docs/plans/<kebab-case-task>/` beside the parent plan.
- Each ticket MUST deliver one vertical, observable behavior that one fresh `/implement` session can verify.
- You MUST NOT split work by horizontal layer.
- Split oversized work into smaller vertical behaviors.
- Put a migration and one caller in the same ticket's **Done when**.
- If the parent plan has a **Prerequisite**, make it ticket `01` and block all later tickets on it.
- If a shared hotspot file (index barrel, route registry, dependency manifest, or shared contract) blocks parallel work, isolate it in ticket `01` or a final integration ticket.
  - This exception applies only to shared registration or wiring hotspots, not to feature layers.

## 2. Ticket Format
Format each ticket with only these sections:
- **Done when:** Observable result that cites parent Acceptance Example id `AE#`, or `none`.
- **Blocked by:** Ticket numbers, or `none`.
- **Invariants touched:** Parent invariant ids `I#`, or `none`.
- **Anchors:** Every write path that this slice touches, with shared barrels, registries, manifests, snapshots, and justified architecture rule files. Mark each path `(modify)`, `(new)`, or `(delete)`.
- **Verification:** Verified commands and cases for this slice.
- **Plan:** Parent plan path.

## 3. DAG Check & Revisions
- Verify that dependencies form a DAG with no cycles, no missing blockers, and no uncovered parent `AE#` or `I#`.
- **Parallel Conflict Check:**
  - Parallel tickets MUST share zero write files in **Anchors**.
  - Check whether ticket B reads a file, interface, or shared fixture that ticket A adds or edits.
  - If so, you MUST list A in B's **Blocked by**, or move the shared change to a prerequisite ticket.
- When you revise an existing `docs/plans/<kebab-case-task>/` folder:
  - Keep a ticket unchanged when its `done-when` and **Anchors** already hold on `HEAD`.
  - For manual-only `done-when`, confirm that the code is on `HEAD`, and stop if uncertain.
  - Delete an uncompleted ticket as `obsolete` only when its **Done when**, **Anchors**, or **Invariants touched** no longer match the revised parent plan.
  - Add or re-slice tickets only for uncovered parent `AE#` or `I#`.
  - Run the DAG check and parallel conflict check again after revisions.
