---
name: debug
description: Symptom-driven root-cause investigation, minimal origin fix, sibling scan, regression test, and review. Invoke ONLY via /debug.
disable-model-invocation: true
---

# Debug - Root-Cause Investigation

## Hard Rules
- Symptom-driven and runtime-driven; do not guess fixes from logs alone.
- You MUST NOT edit production code before establishing a failing reproduction or explicitly marking `unreproduced`.
- Fix at the origin where state first became invalid.
  - You MUST NOT patch the crash site unless the crash site is an external trust boundary.
- Dirty baseline: Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
- Remove all temporary instrumentation before verification and `review`.
- If fixing the defect requires a design or contract change, stop and route to `/spec`.
- You MUST NOT commit or edit after `review` in this turn.
- On later confirmation, apply only confirmed fixes, re-verify, and re-run `review` passing confirmed prior findings.

## Process
1. **Reproduce (`No repro, no fix`):** Capture the exact failing command or write a minimal failing test reproducing the symptom.
   - If unreproducible, state `unreproduced` and add temporary instrumentation to collect runtime evidence.
2. **Hypothesis & Trace Loop:** List candidate causes, test each with an experiment marked `confirmed` or `refuted`, and trace `Symptom at: file:line` back to `Origin at: file:line`.
   - For regressions that previously passed, stay on the current `HEAD` and name the introducing commit with `git log --no-merges`.
3. **Origin Fix & Sibling Scan:** Apply the smallest clean fix at the origin, following `review/references/slop-catalog.md`.
   - Scan sibling functions and callers for the same defect pattern and fix confirmed siblings in scope.
4. **Regression Test & Why Missed:** Keep the failing reproduction as a permanent regression test and run full verification.
   - Any new failure MUST stop execution until fixed; explain in one line why existing tests missed it.
5. **Review:** Run `review` in a fresh subagent reading `review/SKILL.md`; use in-session `review` only when subagents are unavailable.
   - Pass the **Payload** in `review/SKILL.md`.
   - Verify each returned `P1` `Trace` against disk (`confirmed` or `refuted`), moving refuted items to a brief footnote.

## Output
Report `Symptom at`, `Origin at`, tested hypotheses, sibling scan results, why tests missed it, exact verification outcomes, review results, commit reminder, and:
`Gates: Repro=<cmd|unreproduced> | Origin=<file:line> | Hypotheses=<confirmed-id>/<N> | SiblingScan=<checked(<N>)|none> | Instrumentation=<clean> | Review=<run(<subagent|in-session:reason>,P1=<n>,P2=<n>)|skipped(<reason>)>`
