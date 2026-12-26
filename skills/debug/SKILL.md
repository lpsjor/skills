---
name: debug
description: Symptom-driven root-cause investigation, minimal origin fix, sibling scan, regression test, and scoped commit. Invoke ONLY via /debug.
disable-model-invocation: true
---

# Debug - Root-Cause Investigation

## Hard Rules
- Symptom-driven and runtime-driven; do not guess fixes from logs alone.
- You MUST NOT edit production code before establishing a failing reproduction or explicitly marking `unreproduced`.
- Fix at the origin where state first became invalid.
  - You MUST NOT patch the crash site unless the crash site is an external trust boundary.
- Dirty baseline: Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
- Remove all temporary instrumentation before verification and commit.
- Never invoke `/review`, `/spec`, or `/retro` automatically; if fixing the defect requires a design or contract change, stop and recommend `/spec`.

## Process
1. **Reproduce (`No repro, no fix`):** Capture the exact failing command or write a minimal failing test reproducing the symptom.
   - If unreproducible, state `unreproduced` and add temporary instrumentation to collect runtime evidence.
2. **Hypothesis & Trace Loop:** List candidate causes, test each with an experiment marked `confirmed` or `refuted`, and trace `Symptom at: file:line` back to `Origin at: file:line`.
   - For regressions that previously passed, stay on the current `HEAD` and name the introducing commit with `git log --no-merges`.
3. **Origin Fix & Sibling Scan:** Apply the smallest clean fix at the origin, following `../review/references/slop-catalog.md`.
   - Scan sibling functions and callers for the same defect pattern, fix confirmed siblings in scope, and record the exact checked files and symbols.
4. **Regression Test & Why Missed:** Keep the failing reproduction as a permanent regression test and run full verification.
   - Any new failure MUST stop execution until fixed; explain in one line why existing tests missed it.
5. **Scoped commit:** When verified green, stage strictly modified fix and regression test paths (never `git add -A` or baseline dirt), and commit on the current branch.
   - Confirm zero task-owned dirt via `git status --short -uall`, then stop for external `/review`.

## Output
End with a concise **Summary**:
- `Symptom at` and `Origin at`, confirmed hypothesis, and why existing tests missed it.
- Exact sibling files and symbols checked, verification command and result, commit SHA, and untouched baseline dirt.
