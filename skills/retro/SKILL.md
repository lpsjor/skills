---
name: retro
description: Post-task retrospective to extract durable engineering lessons and route mechanical ones to repo-local checks, without modifying installed skills. Use ONLY when the user invokes /retro after completing a task or debugging a tricky issue.
disable-model-invocation: true
---

# Retro — Post-Task Retrospective

Review the completed session (diff, errors, wasted turns, and user corrections) to extract durable lessons. Do not modify installed skill packages. Do not create or edit an always-loaded instruction file.

## 1. High-Signal Friction Only
List only concrete friction that caused rework, slop, or risk:
- Wrong assumptions, missed codebase invariants, or repeated user corrections.
- Every item must name the session moment it came from.
- Group repeated friction by shared root cause before proposing fixes.

## 2. Strict Filter (Default = Do Nothing)
Reject any lesson that is:
- A one-off typo, transient tooling issue, or single-task detail.
- General engineering knowledge obvious to a senior developer.
- Already caught by a check that ran this session.

A lesson a compiler, analyzer, linter, or test *could* catch is not a prose rule. Route it to a check in Section 3.

## 3. Routing (Strict Order)
Stop at the first fit. Read the repo's existing test, lint, typecheck, and CI commands before proposing a new check.
1. **Existing check:** It would have caught the mistake, but it is missing, skipped, or broken. Propose wiring or fixing that check.
2. **New deterministic check:** The mistake is mechanical (banned API, import shape, file location, or any pattern a linter or test can fail). Propose the cheapest check in the repo's existing tooling.
3. **Judgement call:** No check could enforce it. Propose the smallest edit to `CODING_STANDARDS.md` at the repo root (scope the rule by language or directory in polyglot repos). The diff may add, tighten, or delete a line. Create that file only after the user approves the first rule. Do not assign a severity. Mark a newly added rule with `[blocking]` only when this session introduced a defect that no check could catch. `review` scores the rule.
4. **Upstream skill suggestion:** The gap is in `brainstorm`, `spec`, `tickets`, `implement`, `review`, `refactor`, `debug`, `handoff`, or `retro`. Do not edit installed `SKILL.md` copies. Output the proposed wording for the central skills repository.

Prefer fixing or tightening an existing check over adding a new one.

## 4. Output & Approval
Wait for user approval before editing any repo file. Omit empty sections.
1. **Friction Summary:** At most 3 bullets, or **No lesson.**
2. **Check updates:** **No check update needed**, or the exact repo path and a minimal diff.
3. **Standards:** The `CODING_STANDARDS.md` diff, when a judgement call survived.
4. **Upstream Skill Suggestions.**
