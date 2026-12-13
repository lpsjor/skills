---
name: spec
description: Challenge premises and direction, enforce Clean-Core anti-slop gates, and write a self-contained execution plan. Invoke ONLY via /spec.
disable-model-invocation: true
---

# Spec - Execution Plan

## Hard Rules
- You MUST NOT edit application code.
- Redirect pure open-ended ideation or full plan discards to `/brainstorm` in this session.
- Keep and refine concrete proposals or directions inside `/spec`.
- If `docs/plans/<kebab-case-task>.md` already exists from outside this session, you MUST stop and name it.
  - Exceptions: in-place revision, or `/brainstorm` chose this direction (state target, then overwrite).
- Warn to clean up or regenerate `docs/plans/<kebab-case-task>/` tickets when replacing or revising a ticketed plan.
- End EVERY reply, including `Settle` confirmation stops, with the `Gates:` ledger line.

## 1. Settle (Grill & Red Team)
1. Read callers, contracts, boundaries, dependency manifests, `CODING_STANDARDS.md`, `review/references/slop-catalog.md`, and `review/references/gold-examples.md`.
   - Run Blind Draft from `review/references/lenses.md`, then read implementation bodies; do not ask what the code answers.
2. **Premise & Direction Red Team:** Check XY problems, prior art, existing repo reuse, and 30-day pre-mortem failures.
   - Name any known algorithm, data structure, or installed library replacing custom code, or `none`.
   - Push back at most once per Settle, only when a premise or structural flaw exists, with a simpler counter-proposal and ugliest-edge trace.
3. Apply **Clean-Core First**: break internal legacy interfaces, behavior, and callers by default.
   - Preserve internal compatibility only on explicit opt-in; treat external or persisted breaks as blocking.
4. Enforce **Banned-by-default** from `review/references/slop-catalog.md`:
   - Single-implementation interfaces, sync/async duplicates, pass-through wrappers, speculative flags, internal fallbacks, and compatibility shims require explicit approval.
5. Apply two-stage minimalism:
   - Require existence proof for every file, mode, or abstraction, routing cuts to **Non-Goals**.
   - Choose the smallest sharp form; put required pre-cleanup under **Prerequisite**.
6. Ask only unresolved blocking branches: 1-3 questions per turn, each with an explicit recommended default and rationale.
   - Cover edge cases, compatibility, and rollback where relevant.
7. Fix data shape first: eliminate boolean soup, dual state, state-sync glue, and pure logic tangled with I/O.
   - Align hot-path complexity and allocation limits early; follow confirmed user decisions.
8. Confirm one highest-value test seam (automated test or manual check).
9. Print a compact **Surface Budget** table matching `references/plan-template.md` before confirmation, or in the reply when skipped.
   - List every added, modified, or retained file, public type, method/mode, and fallback with its broken requirement.
   - Reject speculative "testability", "extensibility", or "symmetry" outside Step 8's seam.

Wait for confirmation unless the direction is already settled with zero challenges, branches, or banned items.
When skipping confirmation, print `Confirm skipped: <reason>`.

## 2. Write `docs/plans/<kebab-case-task>.md`
You MUST NOT include secrets or PII. Follow `references/plan-template.md` so a fresh session implements from this file alone.
- Include **Acceptance Examples** (1-3 concrete `input -> output` cases) and omit inapplicable optional sections.
- A plan MAY target docs: **Data** names audience and reader task, **Acceptance Examples** list reader tasks, and **Verification** runs documented commands plus doc-code drift checks.
- Cover **Goal & Non-Goals**, **Data**, **Behavior**, **Invariants & Ownership**, **Anchors**, **Test seams**, **Boundaries**, **Verification**, **Session size**, **Prerequisite**, **Discarded**, and **Do not transplant**.

## 3. Check & Stop
Fix the plan once if any check fails:
- Missing existing anchor, missing invariant or error behavior, unbacked verification command, or unstated scope.
- Any in-goal requirement leaving an observable output, error case, or tie-break unspecified; resolve or ask before finalizing.

Run a mandatory `review` in a fresh subagent reading `review/SKILL.md`, max 1 round:
- Note `Review pass: skipped` only if subagents are unavailable.
- Pass the **Payload** in `review/SKILL.md`. Use `constraints: none` when none were accepted.
- Verify every returned `P1` `Trace` against disk (`confirmed` or `refuted`) before applying or surfacing findings.
- Fix confirmed `Defects (P1)` directly; apply simplifying `Challenges` that respect user choices.
- Surface contradicting `Challenges` with **Flaw** / **Instead** / **Skip** without silently overriding user choices.

End with the next command and Gate Ledger:
- When **Session size** is `tickets`, the next command is `/tickets docs/plans/<kebab-case-task>.md`.
- Otherwise the next command is `/implement docs/plans/<kebab-case-task>.md`.
- `Gates: Premise=<challenged(<what>)|clear> | PriorArt=<named(<lib|algorithm>)|none> | Banned=<rejected|approved|none> | Budget=<printed> | Confirm=<waiting|skipped(<reason>)> | Review=<pending|run(subagent,P1=<n>,P2=<n>)|skipped(<reason>)>`
