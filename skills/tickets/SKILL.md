---
name: tickets
description: Split a plan that does not fit one session into tracer-bullet tickets with blocking edges. Use ONLY when the user invokes /tickets.
disable-model-invocation: true
---

# Tickets — One Session per Slice

## Hard Rules
- Read the plan the user names. If none is named, read the `docs/plans/*.md` path from the conversation. Do not search the directory and pick a file.
- If the plan's **Session size** is `one`, say so and stop.
- If `docs/plans/<kebab-case-task>/` already contains tickets, stop and list them. Ask whether to replace all tickets or update only remaining incomplete tickets (leave tickets whose `done-when` and anchors already hold on `HEAD` untouched; delete obsolete uncompleted ticket files). Do not overwrite without explicit confirmation.
- Do not copy the plan into the tickets. Do not edit application code.

## Slicing
1. Make each ticket one observable behavior (or caller-visible capability): a narrow vertical path through every layer it touches, verifiable on its own, and small enough for one fresh session.
2. When a vertical path cannot fit, split it into smaller behaviors. Do not split by layer.
3. A migration that must land first is one ticket whose `done-when` is the migration plus one caller.
4. If one behavior still cannot fit in a session, keep it as one ticket, mark it multi-session (use `/handoff` mid-way), and say so.
5. If the plan has a **Prerequisite**, ticket `01` is that behavior-preserving cleanup (verified by existing checks), and every later ticket lists `01` under **Blocked by**.

## Format
Write files under `docs/plans/<kebab-case-task>/`, numbered from `01` in dependency order (blockers first): `01-<slug>.md`. Each file contains only:
- **Done when:** the observable result.
- **Blocked by:** ticket numbers, or none.
- **Anchors:** files this slice touches (mark paths to be created).
- **Verification:** commands and cases for this slice.
- **Plan:** path to the parent plan.
- **Multi-session:** `yes` (omit for single-session tickets).

## Check & Stop
Before replying, verify that the ticket dependency graph is a DAG (no cycles, no missing blocker numbers), that each ticket leaves parent-plan invariants intact on `HEAD`, and that the tickets together cover every goal, invariant, and test seam in the parent plan.

The last line names the first unblocked remaining ticket:

`/implement docs/plans/<kebab-case-task>/<nn>-<slug>.md`
