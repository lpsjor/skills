---
name: handoff
description: Write a compact handoff file so a fresh session can resume a slice already in progress. Use ONLY when the user invokes /handoff.
disable-model-invocation: true
---

# Handoff — Resume a Slice

Write `docs/plans/HANDOFF-<kebab-case-task>.md` in under 60 lines. Overwrite it if a handoff for this same task already exists. Never write secrets, tokens, or PII. If a failure message contains them, keep the error identity and redact the secret.

Link the plan or ticket by path when one exists. Do not copy its text or its decisions. Decisions made this session that are not in the plan go under **Settled this session**.

1. **Objective:** One sentence, plus the plan or ticket path (if any).
2. **Current State:** Branch name (or `detached HEAD at <sha>`). Ahead/behind against upstream, or `no upstream`. The paths this slice has touched, not a full status listing. Verification, plus one redacted failure line when something is failing.
3. **Dead Ends:** Hypotheses already ruled out.
4. **Anchors:** Paths, symbols, and invariants the remaining work needs that the plan does not already state.
5. **Settled this session:** New decisions not already in the plan. Omit when there are none.
6. **Next:** `implement` (plan or ticket slice in progress), `refactor` (standalone refactor in progress), `debug` (root-cause investigation in progress), or `spec` (planning in progress). Then the remaining steps. The first step is the immediate action.
7. **Delete:** Delete this file when the task is done.

No transcripts and no code dumps. The last line of the reply names the skill from **Next**:

`/implement docs/plans/HANDOFF-<kebab-case-task>.md`

Use `/refactor`, `/debug`, or `/spec` when **Next** is `refactor`, `debug`, or `spec`.
