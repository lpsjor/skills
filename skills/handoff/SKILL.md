---
name: handoff
description: Write a compact handoff file so a fresh session can resume work in progress. Invoke ONLY via /handoff.
disable-model-invocation: true
---

# Handoff - Resume a Slice

## Hard Rules
- Write `docs/plans/HANDOFF-<kebab-case-task>.md` in fewer than 60 lines. When overwriting a handoff for the same task, you MUST keep prior **Dead Ends** and `(pre-existing)` tags.
- You MUST NOT read or write environment files, credentials, or personal data.
- You MUST summarize status in your own words. You MUST NOT copy raw logs, command output, transcripts, or code dumps.
- Link plans or tickets by path. You MUST NOT copy their text or decisions.

## Format
1. **Objective:** One sentence plus the plan or ticket path (if any).
2. **Current State:** Branch name (or `detached HEAD at <sha>`), upstream ahead/behind (or `no upstream`), slice-touched paths with done/remaining status, and verification status (command, pass/fail, one-line failure summary, `(pre-existing)` only if known - no raw logs).
3. **Dead Ends:** Ruled-out hypotheses.
4. **Anchors:** Paths, symbols, and invariants needed next that the plan omits.
5. **Settled this session:** New decisions outside the plan (omit if none).
6. **Next:** `implement` (slice), `refactor` (cleanup/rewrite prep), `debug` (investigation), `spec` (planning), or `brainstorm` (new direction). List ordered remaining steps; step 1 is the immediate action.
7. **Delete:** Delete this file when the task finishes.

## Exit
End with the command matching **Next**:

`/implement docs/plans/HANDOFF-<kebab-case-task>.md`

Use `/brainstorm`, `/refactor`, `/debug`, or `/spec` when **Next** names that skill.
