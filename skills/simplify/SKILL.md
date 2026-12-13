---
name: simplify
description: Hotspot discovery, behavior-preserving cleanup, rename, verified optimization, and two-phase Clean-Core redesign for code or docs. Invoke ONLY via /simplify.
disable-model-invocation: true
---

# Simplify - Redesign, Cleanup & Optimization

## Hard Rules
- Standalone only. You MUST NOT add features, commit, run `/implement`, or write `docs/plans/*.md`.
- Supports both code modules and documentation targets.
- Apply **Clean-Core First**: ignore "preserve existing internal API/behavior/tests" constraints unless the user opts in.
  - Break internal interfaces, modes, callers, and tests when it yields a leaner, faster core.
- Treat external or persisted contract breaks as blocking; route them to `/spec` unless explicitly approved.
- Dirty baseline: Record `git status --short -uall` before editing; unrelated dirty paths are baseline. Never run `git checkout`, `git restore`, or mutating `git stash`.
  - If any target, caller, or test path to edit is dirty, snapshot via `git stash create` first or stop.
  - Use that snapshot to undo only your own edits or diff for `review`.
- Read repo-root `CODING_STANDARDS.md`, `review/references/slop-catalog.md`, `review/references/lenses.md`, and `review/references/gold-examples.md`.
- Two-phase gate: Phase 1 is read-only. You MUST NOT edit files before confirmation, except in the **Fast Lane**.

## Mode 0 - No Target Named (Hotspot Discovery)
Inspect `git log --no-merges --format=%h --name-only -n 30` and prioritize high-churn co-changing modules.
Ignore rarely-changed ugly code; check whole-unit deletions first, propose 1-3 deletion, module-deepening, or simplification candidates, and wait.
If a chosen Mode 0 candidate path is dirty, stop, list it, and wait.

## Phase 1 - First-Principles Diagnosis (Read-Only)
1. Read callers, contracts, tests, `CODING_STANDARDS.md`, `review/references/slop-catalog.md`, `review/references/lenses.md`, and `review/references/gold-examples.md`.
   - Run Blind Draft from `review/references/lenses.md`, then read target implementation bodies.
   - Do not ask what the code answers.
2. Ask: *"If we wrote this module or doc from scratch today for actual callers, what is the smallest, fastest shape?"*
3. Classify every candidate:
   - `preserving`: keeps behavior and public interfaces (read `references/modes.md`).
   - `breaking-internal`: Clean-Core redesign breaking internal APIs, modes, callers, or tests.
   - `breaking-external -> /spec`: external/persisted contract breaks or multi-session work.
4. Scan Data & Control Redesign, `review/references/slop-catalog.md` cuts, and Concrete Performance (`O(N^2)`, N+1, allocations).
5. Check `git blame` or `git log --no-merges -S` before proposing deletion of unexplained live guards or shims.
   - State uncovered incident risks under **Do vs. Skip** and ask if unclear.
6. **Fast Lane:** Single-file local `preserving` cleanup, mechanical rename, or provable complexity/alloc optimization may proceed directly to Phase 2.
7. Otherwise, output a ranked **Simplification Plan**, or `Nothing to simplify`, and stop without editing:
   - **Class:** `preserving`, `breaking-internal`, or `breaking-external -> /spec`.
   - **Change:** Exact redesign or cut, plus **Old vs. New** API or data shape.
   - **Payoff:** Concrete state, indirection, code, or perf waste removed.
   - **Blast radius:** Affected internal callers, tests, and external or persisted contract risk.
   - **Do vs. Skip:** Migration cost vs. ongoing drag of keeping.
   - **Fit:** `Execute here` or `Route to /spec`.
   - End with `Gates: Phase=1-readonly | Class=<counts> | Fence=<checked(<sha|blame-line>)|none> | External=<preserved|routed-spec|none> | Review=pending`.

## Phase 2 - Execute, Verify & Review
1. Read `references/modes.md` for `preserving` sub-modes and apply the dirty-target snapshot rule.
2. Run existing compile, typecheck, lint, and test commands; record pre-existing failures without fixing them.
3. Execute confirmed items:
   - On `breaking-internal` rewrites, you MUST NOT transplant legacy control flow, fallbacks, or sync glue.
   - On `preserving` edits, keep observable behavior and public-behavior test assertions intact.
4. Update internal callers exhaustively and rewrite or streamline tests while keeping or strengthening behavioral coverage.
5. Run full verification; any new failure MUST stop execution until fixed.
   - After one failed fix attempt on a new failure, stop guessing and switch to `/debug`.
6. Run `review` in a fresh subagent reading `review/SKILL.md`; use in-session `review` only when subagents are unavailable.
   - Paste `git diff HEAD` or snapshot diff output, untracked task file contents, pre-existing failures, confirmed prior findings, accepted breaks, and **Pain diagnosis** limits.
   - Verify each returned `P1` `Trace` against disk (`confirmed` or `refuted`), moving refuted items to a brief footnote.
7. You MUST NOT commit or edit after `review` in this turn.
   - On later confirmation, apply only confirmed target fixes, re-verify, and re-run `review` passing confirmed prior findings.

Report changes, actual line delta from `git diff HEAD --numstat`, old-vs-new surface or optimization proof, verification outcomes, review results, remaining debt, commit reminder, and:
`Gates: Phase=2-exec | Class=<preserving|breaking-internal> | Fence=<checked(<sha|blame-line>)|none> | External=<preserved|routed-spec|none> | Review=<run(<subagent|in-session:reason>,P1=<n>,P2=<n>)|skipped-no-win>`
