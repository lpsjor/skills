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
   - Run Blind Draft from `review/references/lenses.md`, then read implementation bodies; you MUST NOT ask what the code answers.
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
- Stop and ask which direction to send to `/spec`, `/simplify`, or apply directly in chat.
- End every reply with:
  `Gates: CodeRead=<paths> | Constraint=<stated|none> | PriorArt=<named(<lib|algorithm>)|none> | DeleteFirst=<dir#> | Pick=<dir#>`
