---
name: brainstorm
description: Diverge on direction before a plan exists, or discard an existing plan and propose different alternatives. Use ONLY when the user invokes /brainstorm.
disable-model-invocation: true
---

# Brainstorm — Disposable Directions

## Hard Rules
- Do not edit files. Do not write or update `docs/plans/`.
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout).
- An existing plan and any `docs/plans/HANDOFF-*.md` are the incumbent proposal, not a constraint.

## Process
1. Read the relevant code, callers, project dependency manifest, and `CODING_STANDARDS.md` at the repo root (when it exists) before proposing. Never ask what the code already answers.
2. When the problem has a genuine tension or trade-off, state the core constraint in one line first.
3. Produce 2–3 directions that differ in approach, not wording:
   - When an incumbent plan exists, one direction must abandon it.
   - When none exists, one direction must be the smallest change that could work (including deleting code, reusing a mechanism, or changing config).
   - When a core tension was stated, one direction must dissolve or reframe that constraint rather than tuning knobs (this may coincide with the above).
4. For each direction, state what it throws away, the cost, and the ugliest edge.

## Exit
Stop. Ask which direction to carry into `/spec` in this same session (or execute directly in chat if trivial; remind the user to delete any obsolete resumed handoff when skipping `/spec`).
