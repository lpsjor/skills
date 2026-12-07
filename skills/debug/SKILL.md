---
name: debug
description: Systematically reproduce and isolate the root cause of an unknown bug before editing application code. Use ONLY when the user invokes /debug.
disable-model-invocation: true
---

# Debug — Root Cause First

## Hard Rules
- Do not apply a fix in this turn. Do not commit. Never read or output env files, credentials, or PII.
- If resuming a `docs/plans/HANDOFF-*.md` file, check its recorded branch against `HEAD` (if they differ, stop and name both; do not checkout), read **Dead Ends** and **Anchors**, and continue from **Next**.
  - On confirmed root cause, delete that handoff only if it lists no in-progress touched paths (name it); otherwise keep it untouched and warn the user.
- Temporary diagnostic edits or logs are allowed only to gather evidence; record `git status --short -uall` before making any. Do not edit already-dirty files for temporary logs (use non-invasive inspection or ask the user to commit/stash first). Clean up temporary diagnostic edits before writing a mid-debug `/handoff`.

## Steps
1. **Reproduce:** Establish the smallest repeatable reproduction (test, command, or exact steps) and observe the failure directly. If it cannot be reproduced yet, gather logs, inputs, and environment state to narrow the conditions.
2. **Gather evidence:** Read the failing code path, callers, recent `git log --no-merges --oneline -n 10` for the area, and the actual error or state. Never guess what the code or runtime already answers.
3. **Isolate:** List 1–3 concrete hypotheses, each with a falsifiable check. Run the cheapest check first, record dead ends, and narrow down until one root cause explains every observed symptom. If two consecutive checks fail to narrow the hypothesis space, run Step 4 (Clean up), then stop and report **Inconclusive**.
4. **Clean up:** Remove only your temporary diagnostic edits and confirm with `git status --short -uall` that no debug artifacts remain. Never run `git checkout` or `git restore` on files that were already dirty before debugging.
5. **Depth & blast radius (skip if Inconclusive):**
   - Classify the confirmed root cause as `Isolated mistake` or `Structural flaw` (same broken invariant/pattern in 2+ places, or proper fix changes ownership, contracts, or state across modules). When shared, run a targeted repo search for sibling sites.
   - Challenge pass (max 1): trigger if the proposed fix adds a guard, fallback, or state-sync glue, or took 2+ disproved hypotheses. Run read-only in a fresh subagent when available (if unavailable, note `Challenge pass: skipped` in the report).
   - Give the subagent only the repro, proposed root cause, and repo search access to test whether this is a proximate symptom of an upstream broken invariant. Instruct it to report at most 3 evidence-backed flaws, ban nitpicks/future-proofing, and reply `No blocking challenge` if none.
   - If it surfaces an evidence-backed upstream invariant, update **Root cause**, **Layer & blast radius**, and **Fix direction** (or report **Inconclusive** if the upstream cause is not yet proven).

## Report
If you cannot reproduce or prove a single root cause, stop and report **Inconclusive**: what was ruled out, top remaining hypotheses, and the exact missing signal or instrumentation needed next.

Otherwise report:
- **Repro:** Exact command or steps that reproduce the failure.
- **Root cause:** `Initial state -> Trigger -> file:line -> Failure`, backed by observed evidence.
- **Layer & blast radius:** `Isolated mistake` or `Structural flaw` (explain why the invalid state was representable when structural), plus the exact search run for sibling sites (or `N/A — unique local logic`).
- **Ruled out:** Hypotheses eliminated and what disproved them.
- **Fix direction:** Minimal fix scope (not applied yet). For a `Structural flaw`, give both the local patch (with exact debt left) and the structural fix (where the invariant should live).

The last line of the reply is the first match:
- `Structural flaw` (unless choosing the local patch), or touches auth, persisted/wire data, public contracts, concurrency, or unclear scope: `Run /spec to plan the fix`
- Otherwise: `Fix directly in chat and run /review`
