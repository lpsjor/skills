---
name: tickets
description: Split a plan that does not fit one session into tracer-bullet tickets with blocking edges. Use ONLY when the user invokes /tickets.
disable-model-invocation: true
---

# Tickets — One Session per Slice

Read the plan the user names. If they name none, read the `docs/plans/*.md` path from the conversation. Do not search the directory and pick a file. Do not copy the plan into the tickets. If its session size is `one`, say so and stop.

If `docs/plans/<kebab-case-task>/` already contains tickets, stop and list them. Ask whether to replace all tickets or update only remaining unstarted tickets (leaving completed tickets on `HEAD` untouched). Do not overwrite without explicit confirmation.

Each ticket is one observable behavior (or caller-visible capability): a narrow path through every layer that behavior touches, verifiable on its own, and small enough for one fresh session. When a vertical path cannot fit, split it into smaller behaviors. Do not split by layer. A migration that must land first is one ticket whose done-when is the migration plus one caller. If one behavior still cannot fit in a session, leave it as one ticket, mark it as multi-session (use `/handoff` mid-way), and say so.

If the plan has a **Prerequisite**, ticket 01 is that behavior-preserving cleanup (verified by existing checks). Every later ticket lists `01` under **Blocked by**.

Write the files under `docs/plans/<kebab-case-task>/`, numbered from `01` in dependency order, blockers first: `01-<slug>.md`.

Each file contains only:

- **Done when:** the observable result.
- **Blocked by:** ticket numbers, or none.
- **Anchors:** files this slice touches. Mark paths to be created.
- **Verification:** commands and cases for this slice.
- **Plan:** path to the parent plan.

Do not edit application code. The last line names the first unblocked remaining ticket:

`/implement docs/plans/<kebab-case-task>/<nn>-<slug>.md`
