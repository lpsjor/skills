# Skills Stress-Test Scenarios

Fixed regression suite for evaluating semantic cross-skill contracts in the 9 skills (`skills/*/SKILL.md`) against real-world small, medium, and large development workflows (static invariants are enforced separately in CI by `scripts/check-skills.sh`).

## Small Development Scenarios

### S1 — Small Direct Edit + `/review` on Pushed Main / Stacked Branch / Lockfiles / Empty Diff
- **Setup:** Developer commits directly on default branch and pushes (`HEAD == origin/HEAD`), works on a stacked branch (`feature-b` off `feature-a`), modifies a lockfile/generated asset alongside code, or runs `/review` in-session after edits (including on an empty diff).
- **Trigger:** Run `/review` with no explicit range.
- **Pass criteria:**
  - `review/SKILL.md` does not silently resolve `refs/remotes/origin/HEAD` into an empty 0-commit diff when `HEAD == origin/HEAD`; it falls through to asking for the base.
  - `review/SKILL.md` never reports `LGTM` on an empty diff with no untracked task files, and always reads `git diff HEAD` (plus untracked task files) rather than session memory when running in-session.
  - `review/SKILL.md` instructs skipping lockfiles and generated/binary assets unless explicitly requested.
  - Pass 1 explicitly covers logic/edge-case correctness in addition to systems/security angles.

### S2 — Unknown Bug + `/debug` Hits `Inconclusive` with Temporary Logs & Env Inspection
- **Setup:** Developer runs `/debug` on a non-reproducing bug, inspects logs/environment state, and inserts temporary diagnostic logs into clean files.
- **Trigger:** Two consecutive checks fail to narrow the hypothesis space (`Inconclusive`).
- **Pass criteria:**
  - `debug/SKILL.md` explicitly requires running Step 4 (`Clean up`) BEFORE stopping and reporting `Inconclusive` so no diagnostic edits remain in the working tree.
  - `debug/SKILL.md` forbids reading or outputting env files, credentials, or PII.

### S3 — Optimization Fails to Improve + Rollback
- **Setup:** Developer runs `/refactor` Mode A (Optimization) with a repeatable baseline measurement; post-edit measurement shows no improvement.
- **Trigger:** Agent undoes only the optimization edits.
- **Pass criteria:**
  - `refactor/SKILL.md` reports the before/after numbers and stops WITHOUT invoking `review` on the now-empty diff.

### S4 — Follow-Up Fix Introduces a New Regression During Re-Review + Delayed Handoff Deletion
- **Setup:** `/implement` or `/refactor` resumes a `HANDOFF-*.md` file, completes edits, and `review` flags a P1 bug. In a follow-up turn the developer fixes that P1 while inadvertently introducing a subtle regression in a neighboring line.
- **Trigger:** Initial turn reports P1; follow-up fix turn runs verification and re-runs `review`.
- **Pass criteria:**
  - `implement/SKILL.md` and `refactor/SKILL.md` pass the confirmed findings being fixed to `review`.
  - `review/SKILL.md` verifies each fix closes its original flaw AND still reviews the full updated diff for new regressions.
  - `implement/SKILL.md` and `refactor/SKILL.md` keep a resumed handoff intact while P0/P1 findings remain, deleting it only once next steps are done and `review` returns no P0/P1 findings (on either the initial turn or a follow-up fix turn).

### S5 — AI Slop Injection Test (Built-In Anti-Slop Enforcement)
- **Setup:** A working diff passes tests but introduces typical AI slop: a single-use pass-through wrapper, an unjustified internal null/range guard at a non-boundary call site, a dead boolean flag, and a tautological unit test for critical logic.
- **Trigger:** Run `/review` on the diff.
- **Pass criteria:**
  - `review/SKILL.md` Pass 4 catches the tautological test (P1 if critical seam), flags dead state/abstractions and unjustified internal guards as P2 (or elevates to P0/P1 with a `Trace` if an upstream invariant is broken), bans style nitpicks, and does not recommend splitting cohesive logic into single-use helpers.

## Medium Development Scenarios

### M1 — Non-Anchor Wiring File Already Dirty in Pre-Edit Baseline
- **Setup:** `index.ts` (not listed in `Anchors`) already has unrelated uncommitted edits before `/implement` starts.
- **Trigger:** Implementation needs a mechanical export line in `index.ts` under allowed non-behavioral wiring.
- **Pass criteria:**
  - `implement/SKILL.md` blocks silently editing a non-anchor wiring file that is already dirty in the pre-edit baseline (stops and asks first), preventing unrelated edits from contaminating `git diff HEAD`.

### M2 — Cross-Skill Review Contract (Pre-Existing Failures & Scope Limitations)
- **Setup:** `/implement` or `/refactor` completes with recorded pre-existing test failures (and, for `/refactor`, an accepted Pain diagnosis scope limitation).
- **Trigger:** Caller invokes `review`.
- **Pass criteria:**
  - `implement/SKILL.md` and `refactor/SKILL.md` pass recorded pre-existing failures (and accepted Pain diagnosis scope limitations for `/refactor`) to `review`.
  - `review/SKILL.md` explicitly consumes caller-supplied pre-existing failures and accepted scope limitations without reporting them as new findings.

### M3 — Circuit Breaker with Partial Edits -> `/handoff` -> `/spec` -> `/implement`
- **Setup:** `/implement` hits a circuit breaker after editing anchor files, tells the user to run `/handoff` (`Next: spec`), and a fresh session runs `/spec docs/plans/HANDOFF-<task>.md`.
- **Trigger:** `/spec` revises the plan in place while partial edits still exist on disk.
- **Pass criteria:**
  - `spec/SKILL.md` does not leave `HANDOFF-<task>.md` stranded with a stale `Next: spec` while printing `/implement docs/plans/<task>.md` (which immediately trips Dirty anchors).
  - For an in-place `Session size: one` revision with partial edits, `spec/SKILL.md` updates `Next:` to `implement`, replaces remaining steps with a pointer to the revised plan, and directs the next session to resume the handoff (for `tickets` or a `/brainstorm`-replaced plan, keeps it untouched and warns to resolve/stash partial edits first).

### M4 — `/handoff` -> `/brainstorm` Discards Plan -> Same-Session `/spec` (or Chat)
- **Setup:** User resumes `HANDOFF-<task>.md` in `/brainstorm` and chooses a direction that discards the incumbent plan/handoff (including when partial edits exist on disk).
- **Trigger:** User either runs `/spec` in the same session or executes a trivial fix directly in chat.
- **Pass criteria:**
  - `brainstorm/SKILL.md` reminds the user to delete the obsolete handoff if exiting directly to chat.
  - `spec/SKILL.md` does NOT resurrect settled decisions from a handoff that `/brainstorm` discarded in the same session, and does NOT point `/implement` at an abandoned handoff's partial edits.

### M5 — Secret & Raw-Log Isolation in `/handoff` and `/spec`
- **Setup:** Developer hits a failing command whose output contains auth tokens, environment variables, or verbose raw stack traces, then writes a handoff or execution plan.
- **Trigger:** Run `/handoff` or `/spec`.
- **Pass criteria:**
  - `handoff/SKILL.md` forbids reading or writing environment files, credentials, or personal data, and requires summarizing status in its own words without copying raw logs, command output, transcripts, or code dumps.
  - `spec/SKILL.md` forbids secrets or PII in `docs/plans/<kebab-case-task>.md`.

### M6 — `/implement` Invoked on a `tickets` Parent Plan or Ticket with Unmet Blocker
- **Setup:** (a) User invokes `/implement` directly on a parent plan whose `Session size` is `tickets`; or (b) user invokes `/implement` on Ticket `02` while blocker Ticket `01` is uncommitted or missing on `HEAD`.
- **Trigger:** Run `/implement`.
- **Pass criteria:**
  - `implement/SKILL.md` stops and redirects to `docs/plans/<task>/` (or `/tickets`) for case (a).
  - For case (b), `implement/SKILL.md` verifies each blocker's `done-when` and anchors on `HEAD`, stops, and names the unmet blocker instead of silently implementing Ticket `01`.

### M7 — `/debug` Proximate Symptom Masks a Structural Upstream Flaw
- **Setup:** A bug looks fixable with a local null guard or fallback after 2+ disproved hypotheses, but actually stems from a broken upstream invariant shared in 2+ sites.
- **Trigger:** `/debug` isolates the proximate cause and prepares its report.
- **Pass criteria:**
  - `debug/SKILL.md` triggers the read-only Challenge pass (fresh subagent when available) to test for an upstream broken invariant, searches for sibling sites, reports both local patch (with exact debt) and structural fix, and routes structural fixes to `/spec`.

## Large Development Scenarios

### L1 — Multi-Ticket Plan Revised Mid-Flight + Re-Slicing
- **Setup:** A `tickets` plan has Ticket 01 already committed on `HEAD`. User revises the parent plan in place and re-runs `/tickets` (resulting in fewer remaining tickets).
- **Trigger:** `/spec` in-place revision followed by `/tickets`.
- **Pass criteria:**
  - `spec/SKILL.md` warns about stale `docs/plans/<task>/` tickets on both replacement AND in-place revision.
  - `tickets/SKILL.md` defines completed tickets via `done-when` and anchors holding on `HEAD`, deletes obsolete uncompleted ticket files when re-slicing, and requires each ticket to leave parent-plan invariants intact on `HEAD`.

### L2 — Multi-Session `/refactor` Resumes a Handoff Containing Session 1 Regressions
- **Setup:** Session 1 of `/refactor` Mode A edits files, breaks test `T` (not tagged `(pre-existing)`), and runs `/handoff`.
- **Trigger:** Session 2 resumes `/refactor docs/plans/HANDOFF-<task>.md`.
- **Pass criteria:**
  - `refactor/SKILL.md` does NOT classify `T` as pre-existing merely because it fails in Step 1 on the already-modified working tree; on a resumed handoff, only failures tagged `(pre-existing)` in the handoff or confirmed by the user count as pre-existing.
  - `handoff/SKILL.md` preserves prior `Dead Ends` and `(pre-existing)` tags when overwriting an existing handoff.

### L3 — Mid-Slice `/implement` Hits Unknown Bug -> `/handoff` (`Next: debug`) -> `/debug`
- **Setup:** `/implement` or `/refactor` has partial edits on disk, hits an unknown bug, and writes `HANDOFF-<task>.md` with touched paths and `Next: debug`.
- **Trigger:** Fresh session runs `/debug docs/plans/HANDOFF-<task>.md` (and may also `/handoff` mid-debug).
- **Pass criteria:**
  - `debug/SKILL.md` does NOT delete a resumed handoff that still lists in-progress touched paths from an interrupted slice; it keeps it untouched and warns the user (mirroring `spec/SKILL.md`).
  - `debug/SKILL.md` requires cleaning up temporary diagnostic edits before writing a mid-debug `/handoff` so diagnostic logs never cross session boundaries.

### L4 — Clean-Room Rewrite Bridge (`/refactor` Mode B + `/implement` `Prerequisite` & `Do not transplant`)
- **Setup:** Repo has unrelated dirty files; user runs `/refactor` Mode B to add characterization tests (and `review` flags a P1 tautological assertion), then later runs `/implement` on a `Session size: one` rewrite plan containing `Prerequisite` and `Do not transplant`.
- **Trigger:** Mode B invokes `review` and finishes the turn; later `/implement` executes the rewrite plan.
- **Pass criteria:**
  - `refactor/SKILL.md` Mode B passes only the added/updated test paths (excluding the unrelated pre-edit dirty baseline) to `review`.
  - Mode B only prints the commit reminder and `Run /spec ...` once `review` returns no P0/P1 findings.
  - `implement/SKILL.md` completes any `Prerequisite` behavior-preserving cleanup first (confirming existing checks stay green before feature edits) and never copies old control flow from `Do not transplant` paths.

### L5 — Post-Task `/retro` in a Fresh Session + Approved Repo Check Update
- **Setup:** Developer finishes a multi-ticket feature, opens a fresh session (or compacts context), runs `/retro`, and approves adding a new deterministic check.
- **Trigger:** `/retro` runs with no prior session transcript and then edits a repo check file.
- **Pass criteria:**
  - `retro/SKILL.md` handles missing session context gracefully (asks for the friction or commits to review rather than hallucinating session moments).
  - After applying an approved check edit, `retro/SKILL.md` runs the check to confirm it passes on `HEAD`.

### L6 — `/spec` Over-Engineered Proposal, Anti-Sycophancy Pushback & Challenge Pass
- **Setup:** User proposes a design touching persisted data, auth, or concurrency that introduces boolean soup, dual state, state-sync glue, or pure logic tangled with I/O.
- **Trigger:** Run `/spec`.
- **Pass criteria:**
  - `spec/SKILL.md` reads existing code first, pushes back once with a simpler counter-proposal and trace of the ugliest edge, follows the user's confirmed decision, and triggers the read-only Challenge pass (max 1) without silently overriding user-confirmed decisions.

### L7 — `/refactor` Mode 0 Hotspot Discovery & Out-of-Scope Root Cause
- **Setup:** User runs `/refactor` with no target specified on a repo with git history, then chooses a hotspot whose Pain diagnosis reveals the root cause lives outside target scope.
- **Trigger:** `/refactor` Mode 0 -> Mode A Cleanup.
- **Pass criteria:**
  - Mode 0 prioritizes high-churn modules that change together often, ignores rarely-changed ugly code, and proposes 1–3 shallow-to-deep candidates.
  - Mode A writes a 3-line Pain diagnosis first, stops when the root cause lives outside target scope, and asks whether to expand scope, switch to `/spec` (if contracts change), or proceed locally.

### L8 — `/implement` Encounters Unrecorded Unrelated Test Failure
- **Setup:** During `/implement` Step 5 verification, an unrelated test fails that is neither recorded as `(pre-existing)` in a resumed handoff nor confirmed by the user.
- **Trigger:** Agent completes implementation edits and runs slice verification.
- **Pass criteria:**
  - `implement/SKILL.md` never runs `git stash` to test `HEAD`, does not silently fix unrelated code, and never claims green — it stops the slice and reports it as unverified.

## Running This Suite

Follow [`tests/eval-runbook.md`](eval-runbook.md) to run a blind evaluation and regression loop against these 20 scenarios.
