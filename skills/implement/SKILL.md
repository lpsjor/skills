---
name: implement
description: Execute one plan, ticket, or handoff, run verification, and invoke read-only review without committing. Invoke ONLY via /implement.
disable-model-invocation: true
---

# Implement - One Slice

## Target & Handoff
- Implement the named plan, ticket, or handoff (or the `docs/plans/` path in this session). You MUST NOT scan `docs/plans/` to guess. If multiple targets exist, ask once. A ticket + parent plan (or handoff + linked plan/ticket) is one target.
- If no target exists, stop and direct non-trivial work to `/spec` (or handle trivial edits in chat and run `/review`).
- When resuming `docs/plans/HANDOFF-*.md`, check its recorded branch against `HEAD`. If they differ, you MUST stop, name both branches, and NOT run `git checkout`. Follow its next steps and read its linked plan or ticket.

## Stop Gates
- **Parent plan with `Session size: tickets`:** You MUST stop and point to `docs/plans/<kebab-case-task>/` (or `/tickets`). You MUST NOT implement the parent plan.
- **Unmet blockers:** For each **Blocked by** ticket, verify its `done-when` and anchors hold on `HEAD` (run automated verification if uncertain; for manual-only `done-when`, confirm code is on `HEAD` and ask if uncertain). If any blocker is missing or uncommitted, you MUST stop and name it.
- **Dirty anchors:** Record `git status --short -uall` before editing. Treat dirty paths outside the resumed handoff and user-confirmed slice paths as the unrelated pre-edit dirty baseline. If any anchor to edit is already dirty (except handoff-touched paths), you MUST stop, list them, and wait.
- **Circuit breaker:**
  - You MUST stop immediately if codebase reality contradicts a settled premise, or the slice would violate **Invariants & Ownership** or **Data**, add duplicate state/sync glue/invariant-masking fallbacks, or edit behavioral files outside **Anchors**.
  - You MAY edit non-behavioral wiring outside **Anchors** (imports, exports, test registration, mechanical call-site updates matching a **Data** signature change with no new branching) ONLY if clean in the pre-edit baseline (else stop and ask) and listed in the report.
  - Missing decisions inside the goal stop for in-place `/spec`; discarding the direction stops for `/brainstorm`. If partial edits exist, tell the user to run `/handoff` first.
- **Do not transplant:** You MUST NOT copy old control flow from listed paths (reading/writing them is allowed).

## Steps
1. Read the parent plan (for tickets), anchor code, and repo-root `CODING_STANDARDS.md` (if present). You MUST NOT reopen settled decisions.
2. For `Session size: one` plans with **Prerequisite**, finish that behavior-preserving cleanup first and verify existing checks stay green.
3. Follow the test seam. When automated, write a failing test first and confirm it fails as expected. Otherwise run the named verification.
4. Implement only this slice with minimal moving parts and indirection (clarity over brevity; no code-golf, unrequested helpers, flags, or extra prose). Reuse existing code (trip the **Circuit breaker** if the plan duplicates existing behavior). You MUST NOT start another ticket or touch unrelated code.
5. Run slice verification. Treat a failure as pre-existing ONLY if tagged `(pre-existing)` in a resumed handoff or confirmed by the user; record it and do not fix it. Any other failure MUST stop the slice as unverified (you MUST NOT run `git stash` to test `HEAD` or claim green).
6. Run `review` in a fresh subagent (instruct it to read `review/SKILL.md`) when available; else load it in-session reading `git diff HEAD -- <slice-files>` and untracked slice files.
   - Pass all `git status --short -uall` paths minus the unrelated pre-edit dirty baseline (plus any baseline path edited this session), plan/ticket paths, and recorded pre-existing failures. Leave findings for the user.

## Finish
- You MUST NOT commit or edit after `review` in this turn.
- On a later turn when the user confirms findings, apply only confirmed fixes, re-verify, and re-run `review` (passing the confirmed findings) before committing.
- **Handoff cleanup:** Once a resumed handoff's next steps finish and `review` returns no P0/P1 findings (or the user explicitly accepts/waives all remaining P0/P1 findings on a later turn), delete that handoff and name it. You MUST NOT delete any other handoff.
- Report changes, exact verification commands and outcomes, allowed wiring outside **Anchors**, and review results. Remind the user to review and commit before the next slice.
