---
name: implement
description: Execute one plan or ticket slice on the current branch with verification, Plan Conformance, and scoped commit. Invoke only via /implement.
disable-model-invocation: true
---

# Implement - One Slice

## Target
- Implement one named plan or ticket, or the single `docs/plans/` path named in this session.
- You MUST NOT scan `docs/plans/` to guess; ask once if multiple targets exist.
- If no target exists, stop and direct non-trivial work to `/spec`.

## Stop Gates
- **Unsliced `tickets` parent plan:** If targeting a parent plan with `Session size: tickets`, require `docs/plans/<kebab-case-task>/NN-*.md` tickets to exist.
  - Stop and route to `/spec` if tickets are missing; otherwise execute only the named ticket or first unblocked incomplete ticket.
- **Unmet blockers:** Verify each **Blocked by** ticket's `done-when` and anchors hold on `HEAD`; stop and name unmet blockers.
- **Dirty anchors:** Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
  - Stop, list, and wait if any anchor to edit is already dirty, or if a `(new)` anchor already exists on disk.
- **Circuit breaker:**
  - You MUST stop on behavioral premise contradictions, violated **Invariants & Ownership** or **Data**, duplicate state or behavior, or behavioral edits outside **Anchors**.
  - You MUST NOT weaken architecture, lint, or CI rules outside **Anchors** to make verification pass.
  - Allow non-behavioral wiring outside **Anchors** only for imports, exports, test registration, or signature updates without new branching; stop if a wiring file is dirty.
  - **Erratum lane:** Continue on unambiguous non-behavioral discrepancies and tag `erratum(<plan> -> <actual>)` in **Plan Conformance**.
  - Stop with zero edits and route to `/spec` if any in-goal output, error case, or tie-break is underspecified; discarding the direction stops for `/brainstorm`.
- **Do not transplant:** You MUST NOT copy old control flow from listed paths.

## Steps
1. Read the target plan or ticket, parent plan if any, anchor code, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md`.
   - Read `../review/references/lenses.md` as well for doc plans.
   - Do not reopen settled design decisions; check underspecified behavior before editing.
   - Before any edit, run existing verification commands and record pre-existing failures without asking.
2. For `Session size: one` plans with **Prerequisite**, finish that behavior-preserving cleanup first and verify green.
3. Follow the test seam: write a failing test first when automated, else run named verification.
   - For doc targets, run documented commands plus the doc-code drift probe from `../review/references/lenses.md`.
4. Implement only this slice, or caller-supplied confirmed `P1` fixes for this slice, with minimal moving parts and zero `../review/references/slop-catalog.md` slop.
   - Reuse existing code, prefer clarity over brevity, and never touch unrelated code; note neighbor defects without editing them.
5. Run slice verification.
   - A failure absent from the pre-edit record and outside the slice MUST stop the slice as unverified.
   - Never run `git stash` to test `HEAD`, fix unrelated code, or claim green.
   - One in-scope failure gets one fix attempt. If it still fails, stop as unverified and report the failing command and output so the caller can dispatch `/debug`.
6. Run `git status --short -uall`, subtract the pre-edit dirty baseline, and compare remaining paths against **Anchors** plus allowed wiring.
   - Record exact mismatches in `Unplanned additions:`; revert nothing via git.

## Finish
- Never invoke `/review`, `/debug`, or `/retro` automatically, and never create a new branch or worktree unless explicitly instructed.
- Route user-accepted `[vs. plan]` Challenges to `/spec` or `/brainstorm` instead of mutating plan contracts here.
- **Scoped commit:** When verified green, stage strictly **Anchors** and allowed wiring (never `git add -A`, baseline dirt, or `docs/plans/`).
  - Commit on the current branch and verify zero task-owned code dirt via `git status --short -uall`.
  - Keep `docs/plans/` files intact for external `/review` and any follow-up `P1` fix round; delete them only when explicitly instructed.
- Output **Plan Conformance** (`| Plan item | Satisfied at | Status |`) covering Data, Behavior, Invariants, Test seams, Non-Goals, and Acceptance Examples, plus `Unplanned additions:`.
  - Map each plan Acceptance Example to one row. Map a ticket only to the Acceptance Example id in **Done when**, and omit that row when the id is `none`.
- End with a concise **Summary** (3-5 lines): commit SHA, target plan or ticket, verification result, `Unplanned additions`, and untouched baseline dirt.
