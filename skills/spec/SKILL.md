---
name: spec
description: Challenge premises and direction, enforce Clean-Core anti-slop gates, and write a self-contained execution plan. Invoke ONLY via /spec.
disable-model-invocation: true
---

# Spec - Execution Plan

## Hard Rules
- You MUST NOT edit application code during Phase 1 `Settle` or Phase 2 plan writing.
- Redirect pure open-ended ideation or full plan discards to `/brainstorm` in this session.
- Keep and refine concrete proposals or directions inside `/spec`.
- If `docs/plans/<kebab-case-task>.md` already exists from outside this session, you MUST stop and name it.
  - Exceptions: in-place revision, or `/brainstorm` chose this direction (state target, then overwrite).
- On replacement or in-place revision, delete an uncompleted ticket only when its **Done when**, **Anchors**, or **Invariants touched** no longer match.
  - Then add or re-slice only for a parent `AE` or `I` that no remaining ticket covers.
  - Keep a ticket whose `done-when` and anchors hold on `HEAD`.

## 1. Settle (Grill & Red Team)
1. Read callers, contracts, boundaries, dependency manifests, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md`.
   - Read `../review/references/lenses.md` and run Blind Draft before reading implementation bodies; do not ask what the code answers.
2. **Premise & Direction Red Team:** Check XY problems, prior art, existing repo reuse, and 30-day pre-mortem failures.
   - Name any known algorithm, data structure, or installed library replacing custom code, or `none`.
   - Push back at most once per Settle, only when a premise or structural flaw exists, with a simpler counter-proposal and ugliest-edge trace.
3. Apply **Clean-Core First**: break internal legacy interfaces, behavior, and callers by default.
   - Preserve internal compatibility only on explicit opt-in; treat external or persisted breaks as blocking.
4. Enforce **Banned-by-default** from `../review/references/slop-catalog.md`:
   - Single-implementation interfaces, sync/async duplicates, pass-through wrappers, speculative flags, internal fallbacks, and compatibility shims require explicit approval.
5. Apply two-stage minimalism:
   - Require existence proof for every file, mode, or abstraction, routing cuts to **Non-Goals**.
   - Choose the smallest sharp form; put required pre-cleanup under **Prerequisite**.
6. Apply the recommended default and continue for every Settle branch except compatibility, persisted data, rollback of stored data, or an external contract.
   - Those four still ask, at most 1-3 questions, each with a recommended default.
   - An applied default is not an unresolved ambiguity.
7. Fix data shape first: eliminate boolean soup, dual state, state-sync glue, and pure logic tangled with I/O.
   - Align hot-path complexity and allocation limits early; follow confirmed user decisions.
8. Confirm one highest-value test seam (automated test or manual check).
9. Print a compact **Surface Budget** table matching `references/plan-template.md` before confirmation, or in the reply when auto-proceeding.
   - List every added, modified, or retained file, public type, method/mode, and fallback with its broken requirement.
   - Reject speculative "testability", "extensibility", or "symmetry" outside Step 8's seam.

**Auto-proceed rule:** Continue directly to Phase 2 only when all four hold: 0 premise pushbacks, 0 banned items, 0 external or persisted breaks, and 0 unresolved ambiguities.
Otherwise, stop for user confirmation and end with a brief **Summary** (2-3 lines: Blind Draft shape delta, prior art checked, and open decisions).

## 2. Write `docs/plans/<kebab-case-task>.md`
You MUST NOT include secrets or PII. Follow `references/plan-template.md` so a fresh session implements from this file alone.
- Include **Acceptance Examples** (1-3 concrete `input -> output` cases) and omit inapplicable optional sections.
- A plan MAY target docs: **Data** names audience and reader task, **Acceptance Examples** list reader tasks, and **Verification** runs documented commands plus doc-code drift checks.

## 3. Check & Execute
Fix the plan once if any check fails:
- Missing existing anchor, missing invariant or error behavior, unbacked verification command, or unstated scope.
- Any in-goal requirement leaving an observable output, error case, or tie-break unspecified; resolve or ask before finalizing.

Run a mandatory `review` in a fresh subagent reading `../review/SKILL.md`, max 1 round:
- Degrade to in-session `review` only if subagents are unavailable.
- Pass the **Payload** in `../review/SKILL.md`. Use `constraints: none` when none were accepted.
- Verify every returned `P1` `Trace` against disk (`confirmed` or `refuted`) before applying or surfacing findings.
- Fix confirmed `Defects (P1)`, mechanical `Advisory (P2)`, and simplifying `Challenges` that respect user choices directly.
- Surface contradicting `[vs. plan]` `Challenges` with **Flaw** / **Instead** / **Skip** without silently overriding user choices.

Handoff:
- If the user asked for `plan only`, or if unresolved confirmed `P1` or contradicting `[vs. plan]` `Challenges` remain, stop and print `/implement docs/plans/<kebab-case-task>.md`.
  - End with a brief **Summary** (2-4 lines): Blind Draft shape delta, prior art checked, Surface Budget verdict, and plan review result.
- Otherwise, read `../implement/SKILL.md` and execute `docs/plans/<kebab-case-task>.md` immediately in this workflow.
