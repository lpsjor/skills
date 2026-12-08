---
name: brainstorm
description: Propose distinct directions before planning, or discard an existing plan. Invoke ONLY via /brainstorm.
disable-model-invocation: true
---

# Brainstorm - Disposable Directions

## Hard Rules
- You MUST NOT edit files or write to `docs/plans/`.
- When resuming `docs/plans/HANDOFF-*.md`, check its recorded branch against `HEAD`. If they differ, you MUST stop, name both branches, and NOT run `git checkout`.
- You MUST treat any existing plan or `docs/plans/HANDOFF-*.md` as a disposable proposal, not a constraint.

## Process
1. Read relevant code, callers, dependency manifests, and repo-root `CODING_STANDARDS.md` (if present). You MUST NOT ask what the code answers.
2. If a real trade-off exists, state the core constraint in one line.
3. Propose 2-3 distinct directions (different approaches, not rewordings):
   - If a plan exists, one direction MUST abandon it.
   - If no plan exists, one direction MUST be **Delete-First / Minimal MVP**: name what to delete, reuse, or omit, and state the smallest sharp form for the rest.
   - If you stated a core constraint, one direction MUST dissolve or reframe it.
4. For each direction, state what it discards, its cost, and its ugliest edge case.

## Exit
Stop and ask which direction to send to `/spec` in this session (or apply directly in chat if trivial). If the user skips `/spec` while resuming a handoff, you MUST remind them to delete the obsolete handoff.
