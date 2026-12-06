---
name: implement
description: Implement one plan or one ticket, verify it, and run review. Use ONLY when the user invokes /implement. Do not commit in that turn.
disable-model-invocation: true
---

# Implement — One Slice

Implement the plan, ticket, or handoff the user points at. If they name no file, use a `docs/plans/` path already present in the conversation. Do not search `docs/plans/` and pick one. If more than one path could be the target, ask once. A ticket and its parent plan are one target; a handoff and the plan or ticket it links are one target.

If no plan, ticket, or handoff is named or present in the conversation, stop. Tell the user to run `/spec` for non-trivial work, or handle small ad-hoc edits directly in chat and run `/review` afterward.

A handoff is a cursor. Follow its next steps and read the plan or ticket it links. If its recorded branch does not match `HEAD`, stop and name both. Do not checkout.

Read the parent plan when the file is a ticket. Read the code at the named anchors and `CODING_STANDARDS.md` at the repo root when it exists. Do not reopen a settled preference or explore a discarded direction. However, if codebase reality contradicts a settled premise, stop immediately and explain the contradiction — do not hack around it. A missing decision or contradicted premise that stays inside the current goal stops for an in-place `/spec`; `/brainstorm` is only for discarding the direction. If partial edits already exist when stopping, tell the user to run `/handoff` before switching.

## Before editing
- The file is a plan and its session size is `tickets`: stop and point at `docs/plans/<kebab-case-task>/` (or `/tickets` if no tickets exist yet). Do not implement the parent plan.
- The ticket lists **Blocked by**: confirm each blocker's `done-when` already holds on `HEAD` (check its anchors/commits on `HEAD`, and run its automated verification if unclear; for a manual-only `done-when`, confirm its code is on `HEAD` and ask only if uncertain). If a blocker is missing or uncommitted, stop and name it.
- Run `git status --short`. If any anchor path to be edited is already dirty (except paths listed as touched in the handoff currently being resumed), stop, list those paths, and wait for the user to either confirm they belong to this in-progress slice or clean/commit them first.
- **Do not transplant** lists paths whose old control flow must not be copied. Reading and writing those paths is allowed.

## Steps
1. If the plan (session size `one`) has a **Prerequisite**, complete that behavior-preserving cleanup first and confirm existing checks stay green before feature edits.
2. Follow the plan's test seam. Write a failing test first only when that seam is an automated test. A manual check, cleanup, or migration runs the verification the plan or ticket names.
3. Implement only this slice. Do not start another ticket. Do not clean legacy code outside this diff.
4. Run the slice's verification. Record any pre-existing failure this change did not cause, and do not fix it. Any failure this change caused stops the slice.
5. After verification passes with no new failures — and only when automated verification covers the change — a simplification may touch only code this slice added or had to change, and only as edits that can be undone without undoing the slice. Re-run the same verification. If any previously passing check now fails, undo only those edits and re-run once. If it still fails, stop.
6. Run the `review` skill in a fresh subagent when available; otherwise load it in this session. Pass it the changed files (including newly created files), the plan and ticket paths (when any), and any recorded pre-existing failures. Leave its findings for the user.

Do not commit in this turn. Do not keep editing after review in this turn. If the user asks to fix confirmed findings in a later turn, apply only the confirmed fixes, re-run the slice's verification, and re-run `review` on the updated diff before committing.

If this session read a handoff, its next steps are done, and `review` returned no P0/P1 findings, delete that file and name it in the report. Do not delete any other handoff.

Report what landed, the exact verification commands run and their outcomes (never claim green without running them), and the review result. Remind the user to review and commit before starting the next slice or ticket.
