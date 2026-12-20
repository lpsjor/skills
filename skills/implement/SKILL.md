---
name: implement
description: Execute one slice or a multi-slice DAG on impl/<task>, with inline debug, two-stage review auto-fix, auto-commit, and plan cleanup. Invoke ONLY via /implement.
disable-model-invocation: true
---

# Implement - One Slice

## Target
- Implement the named plan or ticket, or the `docs/plans/` path in this session.
- You MUST NOT scan `docs/plans/` to guess; ask once if multiple targets exist.
- If no target exists, stop and direct non-trivial work to `/spec`.

## Stop Gates
- **Parent plan with `Session size: tickets`:** Read `references/multi-slice.md` and run the DAG slicing and Level-1 sibling loop on `impl/<kebab-case-task>`.
  - You MUST NOT implement a `tickets` parent plan as one uncommitted slice.
- **Unmet blockers:** Verify each **Blocked by** ticket's `done-when` and anchors hold on `HEAD`; stop and name unmet blockers.
- **Dirty anchors:** Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
  - Stop, list, and wait if any anchor to edit is already dirty.
- **Circuit breaker:**
  - You MUST stop on behavioral premise contradictions, violated **Invariants & Ownership** or **Data**, duplicate state or behavior, or behavioral edits outside **Anchors**.
  - Allow non-behavioral wiring outside **Anchors** only for imports, exports, test registration, or signature updates without new branching; stop if a wiring file is dirty.
  - **Erratum lane:** Continue on unambiguous non-behavioral discrepancies and tag `erratum(<plan> -> <actual>)` in **Plan Conformance**.
  - Stop with zero edits and route to `/spec` if any in-goal output, error case, or tie-break is underspecified; discarding the direction stops for `/brainstorm`.
- **Do not transplant:** You MUST NOT copy old control flow from listed paths.

## Steps
1. Read the parent plan, anchor code, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md` (plus `../review/references/lenses.md` for doc plans).
   - Do not reopen settled design decisions; check underspecified behavior before editing.
   - Before any edit, run verification commands that already exist. Record that pre-edit result as pre-existing and pass it to `review`. Do not ask.
2. For `Session size: one` plans with **Prerequisite**, finish that behavior-preserving cleanup first and verify green.
3. Follow the test seam: write a failing test first when automated, else run named verification.
   - For doc targets, run documented commands plus the doc-code drift probe from `../review/references/lenses.md`.
4. Implement only this slice with minimal moving parts, avoiding `../review/references/slop-catalog.md` slop.
   - Reuse existing code, prefer clarity over brevity, and never touch unrelated code; note neighbor defects without editing them.
5. Run slice verification.
   - A failure absent from the pre-edit record and outside the slice MUST stop the slice as unverified.
   - Never run `git stash` to test `HEAD`, fix unrelated code, or claim green.
   - One in-scope failure gets one fix attempt. If it still fails, read `../debug/SKILL.md` and run its loop. Claim green only after that loop verifies.
6. Run `git status --short -uall`, subtract the pre-edit dirty baseline, and compare remaining paths against **Anchors** plus allowed wiring.
   - Record exact mismatches in `Unplanned additions:`; revert nothing via git.
7. Run `review` in a fresh subagent reading `../review/SKILL.md`; use in-session `review` only when subagents are unavailable.
   - Skip Step 7 in caller-orchestrated single-slice mode from parent `/implement`.
   - Pass the **Payload** in `../review/SKILL.md`; verify each returned `P1` `Trace` against disk (`confirmed` or `refuted`), moving refuted items to a brief footnote.
   - Run the two-stage auto-fix loop (max 2 fix rounds) in `references/fix-loop.md`.

## Finish
- Route user-accepted `[vs. plan]` Challenges to `/spec` or `/brainstorm` instead of mutating plan contracts here.
- **Auto-commit & plan cleanup (standalone single-slice):** When verified green with `P1 == 0` and no blocking Challenge:
  - Delete completed `docs/plans/<kebab-case-task>.md` (`git rm` if tracked, `rm` if untracked).
  - Stage strictly **Anchors**, allowed wiring, and any tracked plan removal; never run `git add -A` or stage baseline dirt.
  - Commit on the current branch and verify zero task-owned dirt via `git status --short -uall`.
  - After that commit, run `../retro/SKILL.md` once. Skip retro when the slice stops unverified, or when a parent multi-slice loop owns the commit.
- Output **Plan Conformance** (`| Plan item | Satisfied at | Status |`) covering Data, Behavior, Invariants, Test seams, Non-Goals, and Acceptance Examples, plus `Unplanned additions:`.
  - Map each plan Acceptance Example to one row. Map a ticket only to the Acceptance Example id in **Done when**, and omit that row when the id is `none`.
- End with a concise **Summary** (3-5 lines): commit SHA, deleted plan, verification result, review rounds and fixes applied, and untouched baseline dirt.
