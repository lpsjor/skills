---
name: retro
description: Extract durable post-task lessons and route mechanical ones to repo-local checks. Invoke ONLY via /retro.
disable-model-invocation: true
---

# Retro - Post-Task Retrospective

## Hard Rules
- Review the completed session diff, caller-supplied commit SHAs, errors, rework, and user corrections for durable lessons.
- In a fresh session with neither session context nor caller-supplied commits/friction, you MUST ask for friction or commits instead of guessing.
- You MUST NOT modify installed skill packages or create or edit always-loaded instruction files.
- You MUST wait before editing `CODING_STANDARDS.md`, and before a check that cannot fail on the cited mistake.
- When this session has the completed diff or caller-supplied commits and friction, edit a mechanical check, prove `/tmp` fail then worktree pass, and commit without waiting for a second approval.
- If either proof fails, do not commit and ask.
- Never run `git checkout`, `git restore`, or mutating `git stash` to replay a past mistake.
- You MUST prove fail-then-pass via an isolated `/tmp` snippet or read-only `git show <sha>:<path>` written to `/tmp`.
  - The cited mistake fails in `/tmp`. The worktree passes. Then delete the `/tmp` file.

## 1. High-Signal Friction Only
- List only concrete friction that caused rework, slop, or risk.
- Cite the exact session moment or commit for each item and group repeated friction by root cause.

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

## 4. Finish & Output
After fail-then-pass passes, stage strictly the edited check or `CODING_STANDARDS.md` paths (never `git add -A`), commit on the current branch, and confirm zero task-owned dirt via `git status --short -uall`.

Omit empty sections and end with a concise **Summary**:
1. **Friction Summary:** At most 3 bullets, or **No lesson.**
2. **Check updates:** **No check update needed**, or exact path and minimal diff.
3. **Standards:** `CODING_STANDARDS.md` diff, if any.
4. **Upstream Skill Suggestions.**
5. **Result:** Cited friction count, kept vs dropped count, fail-then-pass verification result, and commit SHA if applied.
