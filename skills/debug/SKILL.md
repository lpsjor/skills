---
name: debug
description: Reproduce and isolate the root cause of an unknown bug before editing application code. Invoke ONLY via /debug.
disable-model-invocation: true
---

# Debug - Root Cause First

## Hard Rules
- You MUST NOT apply a fix or commit in this turn. You MUST NOT read or output env files, credentials, or PII.
- When resuming `docs/plans/HANDOFF-*.md`, check its recorded branch against `HEAD`. If they differ, you MUST stop, name both branches, and NOT run `git checkout`. Read **Dead Ends** and **Anchors**, then continue from **Next**.
  - On confirmed root cause, delete that handoff ONLY if it lists no in-progress touched paths (name it); otherwise keep it untouched and warn the user.
- You MAY add temporary diagnostic logs only to gather evidence. Record `git status --short -uall` first. You MUST NOT edit already-dirty files for logs (inspect non-invasively or ask the user to commit/stash first). You MUST clean up temporary edits before writing a mid-debug `/handoff`.

## Steps
1. **Reproduce:** Establish the smallest repeatable repro (test, command, or steps) and observe the failure. If not yet reproducible, narrow logs, inputs, and state.
2. **Gather evidence:** Read the failing path, callers, recent `git log --no-merges --oneline -n 10`, and actual error state. You MUST NOT guess what code or runtime answers.
3. **Isolate:** List 1-3 hypotheses with falsifiable checks. Run the cheapest check first and record dead ends until one root cause explains every symptom. If two consecutive checks fail to narrow the space, you MUST run Step 4 (Clean up) BEFORE stopping with **Inconclusive**.
4. **Clean up:** Remove only your temporary diagnostic edits and confirm with `git status --short -uall` that none remain. You MUST NOT run `git checkout` or `git restore` on pre-existing dirty files.
5. **Depth & blast radius (skip if Inconclusive):**
   - Classify the root cause as `Isolated mistake` or `Structural flaw` (shared broken invariant in 2+ sites, or fix changes cross-module contracts/ownership/state). When shared, search the repo for sibling sites.
   - **Challenge pass (max 1):** Trigger if the fix adds a guard, fallback, or sync glue, or required 2+ disproved hypotheses. Run read-only in a fresh subagent when available (else note `Challenge pass: skipped`).
   - Pass only the repro, proposed root cause, and repo search access to test for an upstream broken invariant. Limit output to 3 evidence-backed flaws (no nitpicks/future-proofing) or `No blocking challenge`.
   - If it surfaces an evidence-backed upstream invariant, update **Root cause**, **Layer & blast radius**, and **Fix direction** (or report **Inconclusive** if that upstream cause is not yet proven).

## Report
If unproven, report **Inconclusive**: ruled-out items, top hypotheses, and the exact missing signal.

Otherwise report:
- **Repro:** Exact command or steps.
- **Root cause:** `Initial state -> Trigger -> file:line -> Failure` with observed evidence.
- **Layer & blast radius:** `Isolated mistake` or `Structural flaw` (why invalid state was representable) plus sibling search run (or `N/A - unique local logic`).
- **Ruled out:** Eliminated hypotheses and disproofs.
- **Fix direction:** Minimal scope (unapplied). For `Structural flaw`, give both local patch (with debt) and structural fix.

End with the first match:
- `Structural flaw` (unless choosing local patch), or touches auth, persisted/wire data, public contracts, concurrency, or unclear scope: `Run /spec to plan the fix`
- Otherwise: `Fix directly in chat and run /review`
