---
name: implement
description: Execute one plan or ticket, run verification, and invoke read-only review without committing. Invoke ONLY via /implement.
disable-model-invocation: true
---

# Implement - One Slice

## Target
- Implement the named plan or ticket, or the `docs/plans/` path in this session.
- You MUST NOT scan `docs/plans/` to guess; ask once if multiple targets exist.
- If no target exists, stop and direct non-trivial work to `/spec`.

## Stop Gates
- **Parent plan with `Session size: tickets`:** Stop and point to `docs/plans/<kebab-case-task>/` or `/tickets`.
  - You MUST NOT implement the parent plan directly.
- **Unmet blockers:** Verify each **Blocked by** ticket's `done-when` and anchors hold on `HEAD`.
  - Confirm automated checks if uncertain, or confirm manual code on `HEAD`; stop and name unmet blockers.
- **Dirty anchors:**
  - Dirty baseline: Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
  - If any anchor to edit is already dirty, stop, list it, and wait.
- **Circuit breaker:**
  - You MUST stop on behavioral premise contradictions, violated **Invariants & Ownership** or **Data**, duplicate state or behavior, or behavioral edits outside **Anchors**.
  - Allow non-behavioral wiring outside **Anchors** only for imports, exports, test registration, or signature updates without new branching.
  - Stop and ask before editing any non-anchor wiring file that is dirty in the pre-edit baseline; list allowed edits.
  - **Erratum lane:** Continue on unambiguous non-behavioral plan discrepancies and tag `erratum(<plan> -> <actual>)` in **Plan Conformance**.
  - Stop with zero code edits and route to in-place `/spec` if any in-goal behavior, boundary tie-break, or decision is underspecified; discarding the direction stops for `/brainstorm`.
- **Do not transplant:** You MUST NOT copy old control flow from listed paths.

## Steps
1. Read the parent plan, anchor code, `CODING_STANDARDS.md`, `review/references/slop-catalog.md`, and `review/references/gold-examples.md`.
   - Do not reopen settled design decisions.
   - Before editing, verify every in-goal output, error case, and boundary tie-break is specified; if ambiguous, stop with zero edits and route to `/spec`.
2. For `Session size: one` plans with **Prerequisite**, finish that behavior-preserving cleanup first and verify green.
3. Follow the test seam: write a failing test first when automated, else run named verification.
   - For doc targets, the test seam is runnable documented commands plus the doc-code drift probe from `review/references/lenses.md`.
4. Implement only this slice with minimal moving parts, avoiding helpers, wrappers, flags, internal fallbacks, and `review/references/slop-catalog.md` slop.
   - Reuse existing code, prefer clarity over brevity, and never touch unrelated code or start another ticket; note unrelated neighbor defects in the reply without editing them.
5. Run slice verification; treat a failure as pre-existing only if confirmed by the user.
   - Any other failure MUST stop the slice as unverified; never run `git stash` to test `HEAD` or claim green.
   - After one failed fix attempt on an unexpected failure, stop guessing and switch to `/debug`.
6. Run `git status --short -uall`, subtract the pre-edit dirty baseline, and compare remaining paths against **Anchors** plus allowed wiring.
   - Record exact mismatches in `Unplanned additions:`; revert nothing via git.
7. Run `review` in a fresh subagent reading `review/SKILL.md`; use in-session `review` only when subagents are unavailable.
   - Pass the **Payload** in `review/SKILL.md`.
   - Verify each returned `P1` `Trace` against disk (`confirmed` or `refuted`), moving refuted items to a brief footnote.

## Finish
- You MUST NOT commit or edit after `review` in this turn.
- On later confirmation, apply only confirmed in-plan fixes, re-verify, and re-run `review` passing confirmed prior findings.
- Route user-accepted `[vs. plan]` Challenges to in-place `/spec` or `/brainstorm` instead of mutating plan contracts here.
- Output **Plan Conformance** covering Data, Behavior, Invariants, Test seams, and Non-Goals.
  - For a plan, add one row per Acceptance Example with its test id or manual check.
  - For a ticket, add one row for the Acceptance Example id in **Done when**. Omit the row when that id is `none`.
  - Use `| Plan item | Satisfied at | Status |` with `done`, `respected`, or `erratum(...)`.
  - Follow with `Unplanned additions: none` or the exact unplanned list.
- Report changes, verification outcomes, allowed wiring, review results, commit reminder, and:
  `Gates: Blockers=<ok|none> | Dirty=<clean|baseline> | TestFirst=<failed-then-pass(<test-id>)|manual> | Conformance=<printed(errata:N,unplanned:N)> | Review=<run(<subagent|in-session:reason>,P1=<n>,P2=<n>)|skipped(<reason>)>`
