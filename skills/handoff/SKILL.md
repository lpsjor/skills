---
name: handoff
description: Write a compact handoff file so a fresh session can resume a slice already in progress. Use ONLY when the user invokes /handoff.
disable-model-invocation: true
---

# Handoff — Resume a Slice

## Hard Rules
- Write `docs/plans/HANDOFF-<kebab-case-task>.md` in under 60 lines (when overwriting an existing handoff for this task, preserve prior **Dead Ends** and `(pre-existing)` tags).
- Never read or write environment files, credentials, or personal data. Summarize status in your own words — never copy raw logs or command output into the handoff.
- Link the plan or ticket by path when one exists. Do not copy its text or its decisions. No transcripts and no code dumps.

## Format
1. **Objective:** One sentence, plus the plan or ticket path (if any).
2. **Current State:** Branch name (or `detached HEAD at <sha>`), ahead/behind against upstream (or `no upstream`), paths this slice has touched (not a full status listing) with brief done vs remaining status, and verification status (command, pass/fail, one-line failure summary, tagged `(pre-existing)` only when already known pre-existing — no raw logs).
3. **Dead Ends:** Hypotheses already ruled out.
4. **Anchors:** Paths, symbols, and invariants the remaining work needs that the plan does not already state.
5. **Settled this session:** New decisions not already in the plan (omit when none).
6. **Next:** `implement` (slice in progress), `refactor` (standalone refactor), `debug` (root-cause investigation), `spec` (planning), or `brainstorm` (discarding direction). Then list remaining steps; the first step is the immediate action.
7. **Delete:** Delete this file when the task is done.

## Exit
The last line of the reply names the skill from **Next**:

`/implement docs/plans/HANDOFF-<kebab-case-task>.md`

Use `/brainstorm`, `/refactor`, `/debug`, or `/spec` when **Next** is `brainstorm`, `refactor`, `debug`, or `spec`.
