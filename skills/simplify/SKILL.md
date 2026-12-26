---
name: simplify
description: Hotspot discovery, behavior-preserving cleanup, rename, verified optimization, and two-phase Clean-Core redesign with internal review and commit. Invoke ONLY via /simplify.
disable-model-invocation: true
---

# Simplify - Redesign, Cleanup & Optimization

## Hard Rules
- Standalone only. You MUST NOT add features, run `/implement`, `/debug`, or `/retro`, or write `docs/plans/*.md`.
- Supports both code modules and documentation targets.
- Apply **Clean-Core First**: ignore "preserve existing internal API/behavior/tests" constraints unless the user opts in; break internal APIs, callers, and tests when it yields a leaner, faster core.
- Treat external or persisted contract breaks as blocking; route them to `/spec` unless explicitly approved.
- Dirty baseline: Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
  - Stop and list any target, caller, or test path to edit that is already dirty or untracked (`??`).
- Read `CODING_STANDARDS.md` and `../review/references/slop-catalog.md`; read `../review/references/lenses.md` for Blind Draft or doc targets, and `../review/references/gold-examples.md` for Craft Pair redesigns.
- Two-phase gate: Phase 1 is read-only. You MUST NOT edit files before confirmation, except in the **Fast Lane**.

## Mode 0 - No Target Named (Hotspot Discovery)
Inspect `git log --no-merges --format=%h --name-only -n 30` and prioritize high-churn co-changing modules.
Ignore rarely-changed ugly code; check whole-unit deletions first, propose 1-3 deletion, module-deepening, or simplification candidates, and wait.

## Phase 1 - First-Principles Diagnosis (Read-Only)
1. Read callers, contracts, tests, `CODING_STANDARDS.md`, and `../review/references/slop-catalog.md`.
   - Read `../review/references/lenses.md` and run Blind Draft before reading target bodies; do not ask what the code answers.
2. Ask: *"If we wrote this module or doc from scratch today for actual callers, what is the smallest, fastest shape?"*
3. Classify every candidate:
   - `preserving`: keeps behavior and public interfaces. Read `references/modes.md` and its **Pain diagnosis**.
   - `breaking-internal`: Clean-Core redesign breaking internal APIs, modes, callers, or tests.
   - `breaking-external -> /spec`: external/persisted contract breaks or multi-session work.
4. Scan Data & Control Redesign, `../review/references/slop-catalog.md` cuts, and Concrete Performance (`O(N^2)`, N+1, allocations).
5. Check `git blame` or `git log --no-merges -S` before proposing deletion of unexplained live guards or shims.
   - State uncovered incident risks with exact commit SHAs under **Do vs. Skip** and ask if unclear.
6. **Fast Lane:** All `preserving` cleanup, mechanical rename, and provable complexity/alloc optimization proceed directly to Phase 2.
   - Exceptions requiring confirmation: multi-file architectural reorganization, unexplained Chesterton's Fence deletions, or non-breaking root causes outside target scope.
7. Otherwise, output a ranked **Simplification Plan**, or `Nothing to simplify`, and stop without editing:
   - **Class:** `preserving`, `breaking-internal`, or `breaking-external -> /spec`.
   - **Change:** Exact redesign or cut, plus **Old vs. New** API or data shape.
   - **Payoff:** Concrete state, indirection, code, or perf waste removed.
   - **Blast radius:** Affected internal callers, tests, and external or persisted contract risk.
   - **Do vs. Skip:** Migration cost vs. ongoing drag of keeping.
   - **Fit:** `Execute here` or `Route to /spec`.
   - End with a brief **Summary** (2-3 lines): Blind Draft shape delta, candidate classes, Chesterton's Fence SHAs, and external contract status.

## Phase 2 - Execute, Verify, Review & Commit
1. Read `references/modes.md` for `preserving` sub-modes and verify target, caller, and test paths are clean.
2. Run existing compile, typecheck, lint, and test commands; record pre-existing failures without fixing them.
3. Execute confirmed items:
   - On `breaking-internal` rewrites, you MUST NOT transplant legacy control flow, fallbacks, or sync glue.
   - On `preserving` edits, keep observable behavior and public-behavior test assertions intact.
4. Update internal callers exhaustively and rewrite or streamline tests while keeping or strengthening behavioral coverage.
5. Run full verification; any new failure MUST stop execution until fixed.
   - One new failure gets one fix attempt. If it still fails, stop as unverified and report the failing command and output so the caller can dispatch `/debug`.
6. Run `review` in a fresh subagent reading `../review/SKILL.md`; use in-session `review` only when subagents are unavailable.
   - Pass the **Payload** in `../review/SKILL.md`; verify each returned `P1` `Trace` against disk (`confirmed` or `refuted`), moving refuted items to a brief footnote.
   - Run two-stage auto-fix (max 2 fix rounds): Round 1 fixes confirmed `P1`, mechanical `P2`, and non-contradicting `Challenges`; Round 2 fixes confirmed `P1` or regressions only, re-verifying and re-running `review` each round.
   - Stop with no commit when a decision is required, an external contract breaks, or confirmed `P1` remains after round 2.
7. **Scoped commit on clean pass:** Capture `git diff HEAD --numstat`, stage strictly modified target, caller, and test paths (never `git add -A` or baseline dirt), and commit on the current branch.
   - Confirm zero task-owned dirt via `git status --short -uall`, then stop.

End with a concise **Summary** (3-5 lines): commit SHA, `--numstat` delta and proof, verification result, review mode/rounds/fixes applied, and untouched baseline dirt.
