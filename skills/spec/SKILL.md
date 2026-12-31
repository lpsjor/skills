---
name: spec
description: Challenge premises and direction, enforce Clean-Core anti-slop gates, write a self-contained execution plan, and slice tickets when needed. Invoke only via /spec.
disable-model-invocation: true
---

# Spec - Execution Plan

## Hard Rules
- You MUST NOT edit application code.
- Stop and recommend `/brainstorm` for open-ended ideation or full plan discards; refine concrete proposals here.
- If `docs/plans/<kebab-case-task>.md` exists from outside this session, you MUST stop and name it.
  - Exceptions: in-place revision, or `/brainstorm` selected this direction (name target, then overwrite).
- When replacing or revising a `tickets` plan in place, follow `references/ticket-slicing.md` to preserve valid tickets on `HEAD`.

## 1. Settle (Challenge & Red Team)
1. Read callers, contracts, boundaries, manifests, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md`.
   - Treat task-relevant first-party packages (embedded or workspace) as editable code.
   - You MUST check external release and consumer boundaries before proposing breaking edits to a shared package.
   - Read `../review/references/lenses.md` and run `Blind Draft` before reading implementation bodies.
   - Do not ask questions the code answers.
2. **Premise & Direction Red Team:** Check XY problems, prior art, repo reuse, and 30-day pre-mortem failures.
   - Name each standard algorithm, data structure, or installed library replacing custom code, or state `none`.
   - Present all premise or structural flaws in one direct objection with simpler counter-proposals and worst edge-case traces.
3. Apply **Clean-Core First**: break internal legacy interfaces, behavior, and callers by default.
   - Preserve internal compatibility only on explicit opt-in; treat external or persisted breaks as blocking.
4. Enforce **Banned-by-default** rules from `../review/references/slop-catalog.md`:
   - You MUST get explicit user approval to keep any banned pattern.
   - Banned: single-implementation interfaces, sync/async duplicates, pass-through wrappers, speculative flags, internal fallbacks, compatibility shims.
5. Apply two-stage minimalism: demand existence proof per file, mode, or abstraction and route cuts to **Non-Goals**; pick the smallest sharp form and place needed pre-cleanup in **Prerequisite**.
6. Apply recommended defaults and continue except on four blocking topics: compatibility, persisted data, stored-data rollback, and external contracts.
   - For those four, ask 1 to 3 questions with recommended defaults; applied defaults are not unresolved ambiguities.
7. Fix data shape first: remove multiple boolean flags encoding one state, dual state, state-sync code, and pure logic mixed with I/O.
   - Align hot-path complexity and allocation limits early; follow confirmed user decisions.
8. Confirm one highest-value test seam (automated or manual).
9. Print a compact **Surface Budget** table matching `references/plan-template.md` before confirmation, or in the reply when auto-proceeding.
   - List each added, modified, or retained file, public type, method, mode, and fallback with its requirement; reject speculative seams outside Step 8.

**Auto-proceed rule:** Continue to Section 2 only when premise objections, banned items, external/persisted breaks, and unresolved ambiguities are zero.
Otherwise, you MUST stop for confirmation and end with a brief **Summary** (2 to 3 lines: `Blind Draft` delta, prior art, open decisions).

## 2. Write `docs/plans/<kebab-case-task>.md`
You MUST NOT include secrets or PII.
Follow `references/plan-template.md` so a fresh session can implement from this file alone.
- **Ground facts before writing:**
  - Verify non-obvious CLI flags and filters in **Verification** via `--help` or read-only run; mark planned flags `(new)` and unreachable tools `unverified`.
  - Verify referenced paths, contract keys, and enum values against owning source or schema files; mark planned items `(new)`.
  - Check architecture tests, lint rules, and CI limits when adding/moving modules, changing dependencies/exports, or editing size limits.
  - Record rule impact (or `none`) in **Boundaries**; list edited rule files in **Anchors** only when justified; you MUST NOT weaken rules to hide structural flaws.
- Include **Acceptance Examples** (1 to 3 concrete `input -> output` cases) and omit non-applicable sections.
- A plan MAY target docs: **Data** names audience and task, **Acceptance Examples** list reader tasks, and **Verification** runs documented commands plus drift checks.
- When `Session size` is `tickets`, read `references/ticket-slicing.md` and write `docs/plans/<kebab-case-task>/01-*.md` through `NN-*.md` now.

## 3. Self-Check & Exit
Check plan and tickets once; fix failures before exit:
- Every `modify` or `delete` path in **Anchors** exists on disk.
- Every CLI flag, contract key, path, enum value, and architecture rule impact passed grounding.
- No invariant, scope limit, observable output, error behavior, or tie-break stays unspecified; resolve or ask before finalizing.
- For `tickets` plans, the DAG check and **Parallel Conflict Check** in `references/ticket-slicing.md` pass.

Exit:
- You MUST stop after finalizing the plan and tickets; do not invoke `/review`, `/implement`, or `/simplify` automatically.
- Print the written plan path (`docs/plans/<kebab-case-task>.md` or first unblocked ticket) for external `/review` or `/implement`.
- End with a brief **Summary** (2 to 4 lines): `Blind Draft` delta, prior art, Surface Budget verdict, and chosen defaults.
