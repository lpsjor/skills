---
name: implement
description: Implement one plan or one ticket, verify it, and run review. Use ONLY when the user invokes /implement. Do not commit in that turn.
disable-model-invocation: true
---

# Implement — One Slice

## Target & Handoff
- Implement the plan, ticket, or handoff the user points at (or the `docs/plans/` path already in the conversation). Do not search `docs/plans/` and pick one. If multiple targets exist, ask once. A ticket + its parent plan are one target; a handoff + its linked plan/ticket are one target.
- If no plan, ticket, or handoff is present, stop and tell the user to run `/spec` for non-trivial work, or handle small ad-hoc edits directly in chat and run `/review` afterward.
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), follow its next steps, and read its linked plan or ticket.

## Stop Gates
- **Parent plan with `Session size: tickets`:** Stop and point at `docs/plans/<kebab-case-task>/` (or `/tickets` if no tickets exist yet). Do not implement the parent plan.
- **Unmet blockers:** If a ticket lists **Blocked by**, confirm each blocker's anchors/commits already exist on `HEAD` (run its automated verification only if something looks missing or uncertain; for manual-only `done-when`, confirm its code is on `HEAD` and ask only if uncertain). If any blocker is missing or uncommitted, stop and name it.
- **Dirty anchors:** Record `git status --short` before editing; treat dirty paths outside the resumed handoff and user-confirmed slice paths as the unrelated pre-edit dirty baseline. If any anchor path to edit is already dirty (except paths listed as touched in the resumed handoff), stop, list them, and wait for the user to confirm they belong to this slice or clean/commit them first.
- **Circuit breaker:** Stop immediately (do not hack around it) if codebase reality contradicts a settled premise, or making the slice work requires violating **Invariants & Ownership** or **Data**, adding duplicate state, sync glue, or invariant-masking fallbacks, or editing behavioral files outside **Anchors**. (Non-behavioral wiring — imports, exports, test registration, or mechanical call-site updates strictly matching a signature changed in **Data** with no new branching — is allowed if listed in the report.) A missing decision inside the current goal stops for an in-place `/spec`; discarding the direction stops for `/brainstorm`. If partial edits exist when stopping, tell the user to run `/handoff` before switching.
- **Do not transplant:** Never copy old control flow from listed paths (reading and writing them is allowed).

## Steps
1. Read the parent plan (when the target is a ticket), the code at the named anchors, and `CODING_STANDARDS.md` at the repo root (when it exists). Do not reopen settled preferences or explore discarded directions.
2. If a `Session size: one` plan has a **Prerequisite**, complete that behavior-preserving cleanup first and confirm existing checks stay green before feature edits.
3. Follow the plan's test seam. When that seam is an automated test, write a failing test first and run it to confirm it fails for the expected reason. A manual check, cleanup, or migration runs the verification the plan or ticket names.
4. Implement only this slice, keeping the diff minimal and clean. Do not start another ticket or clean unrelated legacy code.
5. Run the slice's verification. Only treat a failure as pre-existing if you observed it failing before your edits, it was recorded in a resumed handoff, or the user confirms it is pre-existing; record it and do not fix it. Any other failure stops the slice — report it honestly as an unverified failure (never run `git stash` to test `HEAD`, and never claim green).
6. Run the `review` skill in a fresh subagent when available; otherwise load it in this session (reading the actual `git diff`, not memory). Pass it all changed and newly created files derived from `git status --short` minus the unrelated pre-edit dirty baseline (including any baseline path this session edited), the plan and ticket paths (when any), and any recorded pre-existing failures. Leave its findings for the user.

## Finish
- Do not commit or keep editing after `review` in this turn.
- If the user asks to fix confirmed findings in a later turn, apply only the confirmed fixes, re-run the slice's verification, and re-run `review` on the updated diff before committing.
- Handoff cleanup: once a resumed handoff's next steps are done and `review` returns no P0/P1 findings (on either the initial turn or a follow-up fix turn), delete that handoff file and name it in the report. Do not delete any other handoff.
- Report what landed, the exact verification commands run and their outcomes (never claim green without running them), any allowed wiring files outside **Anchors**, and the review result. Remind the user to review and commit before starting the next slice or ticket.
