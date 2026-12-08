---
name: retro
description: Extract durable post-task lessons and route mechanical ones to repo-local checks. Invoke ONLY via /retro.
disable-model-invocation: true
---

# Retro - Post-Task Retrospective

## Hard Rules
- Review the completed session (diff, errors, rework, user corrections) for durable lessons. In a fresh session with no context, you MUST ask for the friction or commits to review rather than guessing.
- You MUST NOT modify installed skill packages, or create or edit always-loaded instruction files.
- You MUST wait for user approval before editing any repo file. After applying an approved check edit, you MUST run it to confirm it passes on `HEAD`.

## 1. High-Signal Friction Only
- List only concrete friction that caused rework, slop, or risk (wrong assumptions, missed invariants, repeated corrections).
- Each item MUST cite its exact session moment. Group repeated friction by root cause.

## 2. Strict Filter (Default = Do Nothing)
You MUST reject lessons that are:
- One-off typos, transient tooling glitches, or single-task details.
- Generic engineering advice obvious to a senior developer.
- Already caught by a check that ran this session.

If a compiler, analyzer, linter, or test can catch the mistake, you MUST route it to a check in Section 3, not prose.

## 3. Routing (Strict Order)
Stop at the first fit. Read existing repo-local test, lint, and typecheck commands first. You SHOULD fix or tighten an existing check before adding a new one.

1. **Existing check:** Wire or fix a missing, skipped, or broken check.
2. **New deterministic check:** Propose the cheapest check in existing tooling for mechanical mistakes (banned API, import shape, file location, testable pattern).
3. **Judgement call:** Propose the smallest edit to repo-root `CODING_STANDARDS.md` (scoped by language or directory in polyglot repos).
   - Check for obsolete or tooling-enforced rules to delete first. Create the file only after user approval.
   - You MUST NOT assign P0/P1/P2 labels. Mark a rule `[blocking]` only when this session introduced a defect no check could catch (`review` scores it).
4. **Upstream skill suggestion:** Only if routing reaches here and a skill ran this session, name the skill and gap, and output proposed central-repo wording without editing installed copies.

## 4. Output
Omit empty sections:
1. **Friction Summary:** At most 3 bullets, or **No lesson.**
2. **Check updates:** **No check update needed**, or exact path and minimal diff.
3. **Standards:** `CODING_STANDARDS.md` diff, if any.
4. **Upstream Skill Suggestions.**
