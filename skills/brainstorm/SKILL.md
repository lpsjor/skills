---
name: brainstorm
description: Propose distinct directions before planning, or discard an existing plan. Invoke ONLY via /brainstorm.
disable-model-invocation: true
---

# Brainstorm - Disposable Directions

## Hard Rules
- You MUST NOT edit files or write to `docs/plans/`.
- You MUST treat any existing plan as a disposable proposal, not a constraint.
- Apply **Clean-Core First**: break internal legacy interfaces, behavior, or callers when it simplifies the core.
- Flag any external or persisted contract break explicitly.

## Process
1. Read callers, contracts, dependency manifests, and repo-root `CODING_STANDARDS.md` if present.
   - Read `../review/references/lenses.md` and run Blind Draft before reading implementation bodies; do not ask what the code answers.
2. If a real trade-off exists, state the core constraint in one line.
3. Apply at least two reframe operators when diverging:
   - `Invert`, `Move in time`, `Change representation`, `Push to boundary`, or `10x smaller`.
4. Propose 2-3 distinct directions, or state the single surviving direction and show why each other direction dies:
   - If a plan exists, one direction MUST abandon it.
   - One direction MUST be **Delete-First / Minimal MVP**: name deletions, reuse, omissions, and smallest sharp form.
   - At least one direction checks prior art (standard algorithm, data structure, or installed library), or states `none`.
   - If you stated a core constraint, one direction MUST dissolve or reframe it.
5. For each direction, state its core data shape, `Kills` (illegal states removed), `Reversibility`, discards, cost, and ugliest edge case.
6. State your recommended pick with a one-line rationale.

## Exit
- When one direction survives and it breaks no external or persisted contract, continue in this session.
  - Read `../simplify/SKILL.md` when that direction only deletes or cleans existing code.
  - Otherwise read `../spec/SKILL.md`.
- When two or more directions survive, ask which direction to send to `/spec`, `/simplify`, or apply in chat.
- End with a brief **Summary** (2-4 lines): files inspected, Blind Draft shape delta, prior art checked, and recommended pick.
