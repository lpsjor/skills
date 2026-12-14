---
name: retro
description: Extract durable post-task lessons and route mechanical ones to repo-local checks. Invoke ONLY via /retro.
disable-model-invocation: true
---

# Retro - Post-Task Retrospective

## Hard Rules
- Review the completed session diff, errors, rework, and user corrections for durable lessons.
- In a fresh session with no context, you MUST ask for friction or commits instead of guessing.
- You MUST NOT modify installed skill packages or create or edit always-loaded instruction files.
- You MUST wait for user approval before editing any repo file, and you MUST NOT commit.
- After an approved check edit, you MUST show that check failing on the cited past mistake, then passing on the fixed tree.

## 1. High-Signal Friction Only
- List only concrete friction that caused rework, slop, or risk.
- Cite the exact session moment for each item and group repeated friction by root cause.

## 2. Strict Filter (Default = Do Nothing)
Reject lessons that are:
- One-off typos, transient tooling glitches, or single-task details.
- Generic engineering advice obvious to a senior developer.
- Already caught by a check that ran this session.

Route any mistake catchable by a compiler, analyzer, linter, or test to Section 3, not prose.

## 3. Routing (Strict Order)
Read existing repo-local test, lint, and typecheck commands first, and stop at the first fit.
Fix or tighten an existing check before adding a new one.

1. **Existing check:** Wire or fix a missing, skipped, or broken check.
2. **New deterministic check:** Propose the cheapest check in existing tooling for mechanical mistakes.
3. **Judgement call:** Propose the smallest edit to repo-root `CODING_STANDARDS.md`, scoped by language or directory.
   - Check for obsolete or tooling-enforced rules to delete first; create the file only after approval.
   - Omit P1/P2 labels; mark `[blocking]` ONLY for uncaught session defects (`review` scores them).
4. **Upstream skill suggestion:** Name the skill, gap, and central-repo wording without editing installed copies.

## 4. Output
Omit empty sections and end with the Gate Ledger:
1. **Friction Summary:** At most 3 bullets, or **No lesson.**
2. **Check updates:** **No check update needed**, or exact path and minimal diff.
3. **Standards:** `CODING_STANDARDS.md` diff, if any.
4. **Upstream Skill Suggestions.**
`Gates: Evidence=<cited(<N>)|none> | Filter=<N kept,M dropped> | Route=<check|standard|upstream|none> | CheckRun=<fail-then-pass|n/a>`
