---
name: simplify
description: Hotspot discovery and Clean-Core simplification planning into docs/plans/ without editing application code. Invoke only via /simplify.
disable-model-invocation: true
---

# Simplify - Clean-Core Simplification Plan

## Hard Rules
- Plan producer only. You MUST NOT edit application code, add features, or commit to git.
- Supports both code modules and documentation targets.
- Apply **Clean-Core First**: break internal APIs, modes, callers, and tests when it yields a leaner, faster core.
- Treat external or persisted contract breaks as blocking until explicitly approved.
- If `docs/plans/<kebab-case-task>.md` already exists from outside this session, you MUST stop and name it.
  - Exceptions: in-place revision, or `/brainstorm` chose this direction (state target, then overwrite).
- Read `CODING_STANDARDS.md` and `../review/references/slop-catalog.md`; read `../review/references/lenses.md` for Blind Draft or doc targets, and `../review/references/gold-examples.md` for Craft Pair redesigns.

## Mode 0 - No Target Named (Hotspot Discovery)
Inspect `git log --no-merges --format=%h --name-only -n 30` and prioritize high-churn co-changing modules.
Ignore rarely-changed ugly code; check whole-unit deletions first, propose 1-3 simplification candidates, and wait without writing `docs/plans/`.

## 1. First-Principles Diagnosis
1. Read callers, contracts, tests, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md`.
   - Treat task-relevant first-party packages (embedded or workspace) as editable code.
   - You MUST check external release and consumer boundaries before proposing breaking edits to a shared package.
   - Read `../review/references/lenses.md` and run Blind Draft before reading target bodies; do not ask what the code answers.
2. Ask: *"If we wrote this module or doc from scratch today for actual callers, what is the smallest, fastest shape?"*
3. Classify every candidate:
   - `preserving`: keeps observable behavior and public interfaces. Write a 3-line **Pain diagnosis** for local cleanup.
   - `breaking-internal`: Clean-Core redesign breaking internal APIs, modes, callers, or tests.
   - `breaking-external`: external or persisted contract break requiring explicit approval.
4. Scan Data & Control Redesign, `../review/references/slop-catalog.md` cuts, and Concrete Performance (`O(N^2)`, N+1, allocations).
   - For micro-optimization plans, put repeatable baseline, alternating sides, error counts, named `limiter`, and `inconclusive` stop criteria into **Verification**.
   - For doc targets, plan two-stage minimalism cuts and doc-code drift checks while preserving published external contract docs.
5. Check `git blame` or `git log --no-merges -S` before proposing deletion of unexplained live guards or shims.
   - State uncovered incident risks with exact commit SHAs under **Do vs. Skip** and ask if unclear.
6. If 0 candidates exist, output `Nothing to simplify` and stop without writing `docs/plans/`.

**Auto-write gate:** Proceed to Section 2 only when >= 1 candidate exists, target is named, all items are `preserving`, and there are 0 unexplained Chesterton's Fence cuts, 0 out-of-scope causes, and 0 external breaks.
Otherwise, output a ranked **Simplification Plan** and stop without writing `docs/plans/`:
- **Class:** `preserving`, `breaking-internal`, or `breaking-external`.
- **Change:** Exact redesign or cut, plus **Old vs. New** API or data shape.
- **Payoff:** Concrete state, indirection, code, or perf waste removed.
- **Blast radius:** Affected internal callers, tests, and external or persisted contract risk.
- **Do vs. Skip:** Migration cost vs. ongoing drag of keeping.
- End with a brief **Summary** (2-3 lines): Blind Draft shape delta, candidate classes, Chesterton's Fence SHAs, and open decisions.

## 2. Write `docs/plans/<kebab-case-task>.md` & Exit
You MUST NOT include secrets or PII. Follow `../spec/references/plan-template.md` so a fresh session implements from this file alone.
- Include **Acceptance Examples** and omit inapplicable optional sections; list legacy control flow under **Discarded / Do not transplant**.
- When `Session size` is `tickets`, read `../spec/references/ticket-slicing.md` and write `docs/plans/<kebab-case-task>/01-*.md` through `NN-*.md` now.
- Ground facts before writing: verify non-obvious CLI flags via `--help` or read-only run; mark planned flags `(new)` and unreachable tools `unverified`.
- Confirm every `modify` or `delete` anchor exists on disk, and record architecture/lint/CI rule impact (or `none`) in **Boundaries**.
- Verify no missing anchor, missing invariant, unbacked verification command, or unspecified observable behavior before finalizing.
- Always stop after writing the plan; print the plan path (or first unblocked ticket path) for external `/review` or `/implement`.

End with a brief **Summary** (2-4 lines): Blind Draft shape delta, candidate classes, Chesterton's Fence SHAs, and written plan path.
