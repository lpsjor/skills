---
name: brainstorm
description: Diverge on direction before a plan exists, or discard an existing plan and propose different alternatives. Use ONLY when the user invokes /brainstorm.
disable-model-invocation: true
---

# Brainstorm — Disposable Directions

Do not edit files. Do not write or update `docs/plans/`. An existing plan and any `docs/plans/HANDOFF-*.md` are the incumbent proposal, not a constraint.

Read the relevant code, callers, and installed package versions before proposing. Never ask what the code already answers.

Produce 2–3 directions that differ in approach, not wording. When an incumbent plan exists, one direction must abandon it. When none exists, one direction must be the smallest change that could work, including deleting code, reusing a mechanism, or changing config. For each direction state what it throws away, the cost, and the ugliest edge.

Stop. Ask which direction to carry into `/spec` in this same session.
