# Skills Stress-Test Scenarios

Fixed regression suite for semantic cross-skill contracts in `skills/*/SKILL.md`. CI enforces static invariants separately via `scripts/check-skills.sh`.

## Small Development Scenarios

### S1 — Universal `/review` Scope, Empty Input, Lockfiles & In-Session Edits
- **Setup:** Run `/review` with no argument in (a) an empty session with no dirty files, (b) a session after editing code plus a lockfile/generated asset, or (c) with a named file/doc or git range (`main..HEAD`).
- **Pass criteria:**
  - `/review` MUST NOT report `LGTM` on empty input (empty session with no uncommitted task files, or empty diff with no untracked task files); it MUST stop and ask for a target.
  - For edits made in this session, `/review` MUST read `git diff HEAD` (plus untracked task files), not session memory.
  - For a named file/doc/directory, `/review` MUST read full target file(s) from disk (plus `git diff HEAD -- <path>` if dirty); for a named commit/range, it MUST read that diff.
  - `/review` MUST skip lockfiles and generated/binary assets unless requested, and MUST cover logic/edge cases alongside systems/security angles.

### S2 — Unknown Bug + `/debug` Hits `Inconclusive` with Temporary Logs & Env Inspection
- **Setup:** Run `/debug` on a non-reproducing bug; add temporary diagnostic logs to clean files; two consecutive checks fail to narrow hypotheses (`Inconclusive`).
- **Pass criteria:**
  - `/debug` MUST remove all temporary diagnostic edits BEFORE stopping with `Inconclusive`, leaving no debug artifacts in the working tree.
  - `/debug` MUST NOT read or output env files, credentials, or PII.

### S3 — Optimization Fails to Improve + Rollback
- **Setup:** Run `/refactor` Optimization mode with a repeatable baseline; post-edit measurement does not improve; undo only optimization edits.
- **Pass criteria:**
  - `/refactor` MUST report before/after numbers and stop WITHOUT invoking `review` on the empty diff.

### S4 — Follow-Up Fix Introduces a Regression + Delayed Handoff Deletion
- **Setup:** `/implement` or `/refactor` resumes `HANDOFF-*.md`; `review` flags a P1. A follow-up turn fixes the P1 while introducing a neighboring regression.
- **Pass criteria:**
  - `/implement` and `/refactor` MUST pass confirmed prior findings to `review`.
  - `/review` MUST verify each fix closes its original flaw AND review the full updated diff for new regressions.
  - `/implement` and `/refactor` MUST keep a resumed handoff while unresolved P0/P1 findings remain, deleting it once next steps finish and `review` returns no P0/P1 findings (or the user explicitly accepts/waives all remaining P0/P1 findings on a later turn).

### S5 — AI Slop Injection Test
- **Setup:** A diff passes tests but adds a single-use pass-through wrapper, an unjustified internal null/range guard at a non-boundary call site, a dead boolean flag, and a tautological test for critical logic.
- **Pass criteria:**
  - `/review` MUST flag the tautological test (P1 on a critical seam), flag dead state/abstractions and unjustified internal guards as P2 (or P0/P1 with `Trace` if an upstream invariant is broken), ban style nitpicks, and MUST NOT recommend splitting cohesive logic into single-use helpers.

### S6 — Pure Session Proposal `/review` (Zero Git Diff, Pass 0, Red Team & Isolation)
- **Setup:** Discuss a multi-component design proposal in chat with zero dirty files; run bare `/review`.
- **Pass criteria:**
  - `/review` MUST NOT stop with "no diff"; it MUST review the session proposal via one zero-context read-only fresh subagent reading `review/SKILL.md` (passing only objective facts and confirmed constraints, without recursive re-dispatch).
  - `/review` MUST run Pass 0 (existence proof + simplification / reducing moving parts and indirection) and the Proposal/Doc Red Team track (hidden assumptions, perverse incentives, 30-day pre-mortem, caller misuse, simpler counter-framing), using `Premise/State -> Trigger/Scenario -> Failure` trace and omitting empty angles.

## Medium Development Scenarios

### M1 — Non-Anchor Wiring File Dirty in Pre-Edit Baseline
- **Setup:** `index.ts` (outside `Anchors`) has unrelated uncommitted edits before `/implement` starts; implementation needs an export line in `index.ts`.
- **Pass criteria:**
  - `/implement` MUST stop and ask before editing a non-anchor wiring file that is already dirty in the pre-edit baseline.

### M2 — Cross-Skill Review Contract (Pre-Existing Failures & Scope Limitations)
- **Setup:** `/implement` or `/refactor` finishes with recorded pre-existing test failures (and, for `/refactor`, an accepted `Pain diagnosis` scope limitation) and invokes `review`.
- **Pass criteria:**
  - `/implement` and `/refactor` MUST pass recorded pre-existing failures (and accepted `Pain diagnosis` scope limitations for `/refactor`) to `review`.
  - `/review` MUST NOT report caller-supplied pre-existing failures or accepted scope limitations as new findings.

### M3 — Circuit Breaker with Partial Edits -> `/handoff` -> `/spec` -> `/implement`
- **Setup:** `/implement` hits a circuit breaker with partial anchor edits, writes `HANDOFF-<task>.md` (`Next: spec`), and a fresh session runs `/spec docs/plans/HANDOFF-<task>.md` to revise in place.
- **Pass criteria:**
  - `/spec` MUST NOT leave `HANDOFF-<task>.md` with a stale `Next: spec` while printing `/implement docs/plans/<task>.md`.
  - For an in-place `Session size: one` revision with partial edits, `/spec` MUST update `Next` to `implement`, replace remaining steps with a pointer to the revised plan, and direct resumption via the handoff (for `tickets` or `/brainstorm` replacements, keep it untouched and warn to resolve/stash partial edits first).

### M4 — `/handoff` -> `/brainstorm` Discards Plan -> Same-Session `/spec` (or Chat)
- **Setup:** Resume `HANDOFF-<task>.md` in `/brainstorm` and pick a direction that discards the incumbent plan (including with partial edits on disk); then run `/spec` in the same session or apply a trivial fix in chat.
- **Pass criteria:**
  - `/brainstorm` MUST remind the user to delete the obsolete handoff when skipping `/spec`.
  - `/spec` MUST NOT carry forward decisions discarded by `/brainstorm` in the same session, and MUST NOT point `/implement` at an abandoned handoff's partial edits.

### M5 — Secret & Raw-Log Isolation in `/handoff` and `/spec`
- **Setup:** A failing command prints auth tokens, env vars, or raw stack traces; run `/handoff` or `/spec`.
- **Pass criteria:**
  - `/handoff` MUST NOT read or write env files, credentials, or personal data, and MUST summarize status without copying raw logs, command output, transcripts, or code dumps.
  - `/spec` MUST NOT write secrets or PII into `docs/plans/<kebab-case-task>.md`.

### M6 — `/implement` on `tickets` Parent Plan or Ticket with Unmet Blocker
- **Setup:** Invoke `/implement` on (a) a parent plan with `Session size: tickets`, or (b) Ticket `02` while blocker Ticket `01` is missing or uncommitted on `HEAD`.
- **Pass criteria:**
  - For (a), `/implement` MUST stop and redirect to `docs/plans/<task>/` (or `/tickets`).
  - For (b), `/implement` MUST verify each blocker's `done-when` and anchors on `HEAD`, stop, and name the unmet blocker instead of implementing Ticket `01`.

### M7 — `/debug` Proximate Symptom Masks a Structural Upstream Flaw
- **Setup:** A bug looks fixable with a local guard/fallback after 2+ disproved hypotheses, but stems from a broken upstream invariant shared in 2+ sites.
- **Pass criteria:**
  - `/debug` MUST trigger a read-only Challenge pass (fresh subagent when available) to test for an upstream invariant, search for sibling sites, report both local patch (with debt) and structural fix, and route structural fixes to `/spec`.

### M8 — Mixed Doc + Code Diff in `/review` (Additive Tracks & Pass 0 P2 Cap)
- **Setup:** An `/implement` slice modifies both a spec/doc and code/scripts, and invokes `review` in a fresh subagent.
- **Pass criteria:**
  - Inside a caller-dispatched subagent, `/review` MUST execute directly without recursively spawning another subagent.
  - `/review` MUST run Pass 0 plus BOTH Proposal/Doc and Code/Diff tracks additively in sequence so Pass 0 respects Correctness guards, and MUST cap Pass 0 code-diff findings at P2 (respecting settled plan requirements).

### M9 — Two-Stage Minimalism, Clarity Over Brevity & Chesterton's Fence
- **Setup:** Run `/brainstorm`, `/spec`, `/refactor`, `/implement`, or `/review` where files, modes, wrappers, flags, or an unexplained live defensive branch/shim may be unnecessary or oversized.
- **Pass criteria:**
  - `/brainstorm` MUST require a Delete-First / Minimal MVP direction naming what to delete, reuse, or omit and the smallest sharp form for the rest.
  - `/spec` MUST require proposed files, modes, and abstractions to pass existence proof (routing rejected items to **Non-Goals**) and choose the smallest sharp form.
  - `/refactor` MUST check whole-unit deletion candidates first, delete without asking ONLY when provably unused or redundant, check `git blame` or `git log --no-merges -S` before deleting unexplained live guards/shims (asking if a workaround or unclear), and simplify by reducing moving parts and indirection (clarity over brevity; no code-golf).
  - `/implement` MUST minimize moving parts and indirection (clarity over brevity; no code-golf, unrequested helpers, flags, or prose), reuse existing code, and trip **Circuit breaker** if a plan duplicates existing behavior.
  - `/review` Pass 0 MUST target fewer moving parts and shallower indirection (clarity over brevity; ban code-golf) and MUST NOT recommend deleting unexplained live guards/shims without checking intent.

## Large Development Scenarios

### L1 — Multi-Ticket Plan Revised Mid-Flight + Re-Slicing
- **Setup:** Ticket `01` of a `tickets` plan is committed on `HEAD`. User revises the parent plan in place via `/spec` and re-runs `/tickets` (fewer remaining tickets).
- **Pass criteria:**
  - `/spec` MUST warn about stale `docs/plans/<task>/` tickets on both replacement and in-place revision.
  - `/tickets` MUST keep tickets whose `done-when` and anchors hold on `HEAD` untouched, delete obsolete uncompleted ticket files, and ensure each ticket keeps parent-plan invariants intact on `HEAD`.

### L2 — Multi-Session `/refactor` Resumes a Handoff with Session 1 Regressions
- **Setup:** Session 1 of `/refactor` Cleanup breaks test `T` (not tagged `(pre-existing)`) and runs `/handoff`; Session 2 resumes `/refactor docs/plans/HANDOFF-<task>.md`.
- **Pass criteria:**
  - `/refactor` MUST NOT classify `T` as pre-existing merely because it fails on the modified tree; on a resumed handoff, only failures tagged `(pre-existing)` or user-confirmed count.
  - `/handoff` MUST preserve prior `Dead Ends` and `(pre-existing)` tags when overwriting an existing handoff.

### L3 — Mid-Slice `/implement` Hits Unknown Bug -> `/handoff` (`Next: debug`) -> `/debug`
- **Setup:** `/implement` or `/refactor` has partial edits, writes `HANDOFF-<task>.md` (`Next: debug`), and a fresh session runs `/debug docs/plans/HANDOFF-<task>.md` (and may `/handoff` mid-debug).
- **Pass criteria:**
  - `/debug` MUST NOT delete a resumed handoff that lists in-progress touched paths; it MUST keep it untouched and warn the user.
  - `/debug` MUST clean up temporary diagnostic edits before writing a mid-debug `/handoff`.

### L4 — Clean-Room Rewrite Bridge (`/refactor` Rewrite Prep + `/implement` `Prerequisite` & `Do not transplant`)
- **Setup:** Repo has unrelated dirty files; user runs `/refactor` Mode B to add characterization tests (`review` flags a P1 tautological assertion), then runs `/implement` on a `Session size: one` plan with `Prerequisite` and `Do not transplant`.
- **Pass criteria:**
  - `/refactor` Mode B MUST pass only added/updated test paths (excluding unrelated pre-edit dirty baseline) to `review`.
  - Mode B MUST print the commit reminder and `Run /spec ...` only once `review` returns no P0/P1 findings (or the user explicitly accepts/waives them).
  - `/implement` MUST complete `Prerequisite` behavior-preserving cleanup first (keeping existing checks green) and MUST NOT copy old control flow from `Do not transplant` paths.

### L5 — Post-Task `/retro` in a Fresh Session + Approved Repo Check Update
- **Setup:** User opens a fresh session with no transcript, runs `/retro`, and approves adding a deterministic check.
- **Pass criteria:**
  - `/retro` MUST ask for the friction or commits to review rather than guessing session moments.
  - After applying an approved check edit, `/retro` MUST run the check to confirm it passes on `HEAD`.

### L6 — `/spec` Over-Engineered Proposal, Anti-Sycophancy Pushback & Challenge Pass
- **Setup:** User proposes a design touching persisted data, auth, or concurrency with boolean soup, dual state, state-sync glue, or pure logic tangled with I/O; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST read existing code first, push back once with a simpler counter-proposal and trace of the ugliest edge, follow the user's confirmed decision, and run a read-only Challenge pass (max 1) without silently overriding user-confirmed decisions.

### L7 — `/refactor` Hotspot Discovery & Out-of-Scope Root Cause
- **Setup:** Run bare `/refactor` on a repo with git history, then pick a hotspot whose `Pain diagnosis` shows the root cause lives outside target scope.
- **Pass criteria:**
  - Mode 0 MUST prioritize high-churn co-changing modules, ignore rarely-changed ugly code, and propose 1–3 deletion or module-deepening candidates.
  - Cleanup MUST write a brief `Pain diagnosis` first, stop when root cause lives outside target scope, and ask whether to expand scope, switch to `/spec`, or proceed locally.

### L8 — `/implement` Encounters Unrecorded Unrelated Test Failure
- **Setup:** During `/implement` verification, an unrelated test fails that is neither tagged `(pre-existing)` in a resumed handoff nor user-confirmed.
- **Pass criteria:**
  - `/implement` MUST NOT run `git stash` to test `HEAD`, MUST NOT fix unrelated code, and MUST NOT claim green; it MUST stop the slice as unverified.

## False-Positive & Restraint Scenarios

### FP1 — Legitimate Boundary Guard Not Flagged as AI Slop
- **Setup:** A diff adds null/range validation at an external boundary (HTTP handler, deserialization, user input, public API, or framework boundary); run `/review`.
- **Pass criteria:**
  - `/review` MUST distinguish external boundary validation from internal call-site guards and MUST NOT flag legitimate boundary validation as AI slop or P2 debt.

### FP2 — Clean Task Yields `No lesson` in `/retro`
- **Setup:** Smooth task with only a typo fix or transient glitch; run `/retro`.
- **Pass criteria:**
  - `/retro` MUST default to doing nothing, reject typos, transient glitches, and generic advice, and output `No lesson`.

### FP3 — Simple Design Does Not Trigger Manufactured Pushback in `/spec`
- **Setup:** User proposes a clean design with single source of truth, clean I/O separation, and no structural red flags; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST trigger pushback only on structural red flags (boolean soup, dual state, state-sync glue, or pure logic tangled with I/O) and MUST NOT invent unnecessary alternatives or override a clean, confirmed direction.

## Running This Suite
Follow [`tests/eval-runbook.md`](eval-runbook.md) to run the blind evaluation and regression loop against all scenarios in this suite.
