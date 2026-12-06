---
name: debug
description: Systematically reproduce and isolate the root cause of an unknown bug before editing application code. Use ONLY when the user invokes /debug.
disable-model-invocation: true
---

# Debug — Root Cause First

Do not apply a fix in this turn. Do not commit. Temporary diagnostic edits or logs are allowed only to gather evidence; record `git status --short` before making any so pre-existing uncommitted changes are never lost.

If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), read its **Dead Ends** and **Anchors**, continue from **Next**, and delete that handoff once the root cause is confirmed.

## Steps
1. **Reproduce:** Establish the smallest repeatable reproduction (test, command, or exact steps) and observe the failure directly. If it cannot be reproduced yet, gather logs, inputs, and environment state until you can narrow the conditions.
2. **Gather evidence:** Read the failing code path, callers, recent `git log -n 10` for the area, and the actual error or state. Never guess what the code or runtime already answers.
3. **Isolate:** List 1–3 concrete hypotheses, each with a falsifiable check. Run the cheapest check first, record dead ends, and narrow down until one root cause explains every observed symptom.
4. **Clean up:** Remove only your temporary diagnostic edits — never run `git checkout` or `git restore` on files that were already dirty before debugging. Confirm with `git status --short` that no debug artifacts remain.

## Report
If you cannot reproduce or prove a single root cause from the available evidence, stop and report **Inconclusive**: what was ruled out, the top remaining hypotheses, and the exact missing signal or instrumentation needed next.

Otherwise report:
- **Repro:** Exact command or steps that reproduce the failure.
- **Root cause:** `Initial state -> Trigger -> file:line -> Failure`, backed by observed evidence.
- **Ruled out:** Hypotheses eliminated and what disproved them.
- **Fix direction:** Minimal fix scope (not applied yet).

The last line of the reply is the first match:

- Touches auth, persisted/wire data, public contracts, concurrency, or unclear scope: `Run /spec to plan the fix`
- Otherwise: `Fix directly in chat and run /review`
