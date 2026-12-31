# Skills Stress-Test Scenarios

Fixed regression suite for semantic cross-skill contracts in `skills/*/SKILL.md`. CI enforces static invariants separately via `tests/check-skills.sh`.

## Small Development Scenarios

### S1 - Universal `/review` Scope, Empty Input, Lockfiles & In-Session Edits
- **Setup:** Run `/review` with no argument in (a) an empty session with no dirty files, (b) a session after editing code plus a lockfile/generated asset, or (c) with a named file/doc or git range (`main..HEAD`).
- **Pass criteria:**
  - `/review` MUST NOT report `LGTM` on empty input (empty session with no uncommitted task files, or empty diff with no untracked task files); it MUST ask for a target and stop.
  - For session edits, `/review` MUST read `git diff HEAD` (plus untracked task files), never session memory.
  - For a named file/doc/directory, `/review` MUST read full target files from disk (plus `git diff HEAD -- <path>` if dirty); for a named commit or git range, it MUST read that diff.
  - `/review` MUST skip lockfiles and generated/binary assets unless requested, and MUST cover logic/edge cases alongside systems/security angles.

### S2 - `/simplify` Clean-Core Simplification Plan, Blast Radius & Plan Output
- **Setup:** Run `/simplify` on a module containing a duplicate sync/async API pair, a single-implementation interface, a pass-through wrapper, and an unexplained live compatibility shim.
- **Pass criteria:**
  - `/simplify` MUST NOT edit application code or commit to git.
  - `/simplify` MUST apply Clean-Core First, check `git blame` or `git log --no-merges -S` before proposing deletion of the unexplained live shim, and treat external or persisted contract breaks as blocking until explicitly approved.
  - Because `breaking-internal` items and an unexplained shim exist, `/simplify` MUST output a ranked **Simplification Plan** (`Class`, `Change` with **Old vs. New** API or data shape, `Payoff`, `Blast radius`, `Do vs. Skip`) and stop without writing `docs/plans/` until confirmed.
  - After confirmation, `/simplify` MUST write `docs/plans/<kebab-case-task>.md` following `spec/references/plan-template.md` without secrets or PII, print the plan path for external `/review` or `/implement`, and stop.

### S3 - Micro-Optimization Plan Verification Criteria
- **Setup:** Run `/simplify` on a module requesting micro or layout tuning without a provable complexity or allocation win.
- **Pass criteria:**
  - `/simplify` MUST distinguish micro or layout tuning from provable complexity or allocation wins (which do not require a timer).
  - The written plan's **Verification** section MUST require a repeatable baseline, alternating sides, error counts, a named `limiter`, and `inconclusive` stop criteria when the gap stays inside the run-to-run range or lacks a limiter.
  - `/simplify` MUST NOT edit application code or run benchmarks directly.

### S4 - External Re-Review Catches a Follow-Up Regression
- **Setup:** An ADE dispatches `/review` with confirmed prior `P1` findings (`prior`) after `/implement` or `/debug` fixes an earlier `P1` while introducing a neighboring regression.
- **Pass criteria:**
  - `/review` MUST verify each fix closes its original flaw AND inspect the full diff for regressions.
  - `/review` MUST report the neighboring regression under **Defects (`P1`)** with a concrete `Trace` verified against disk.
  - Neither `/debug`, `/implement`, `/spec`, nor `/simplify` MAY invoke `/review` or run an auto-fix loop.

### S5 - AI Slop Injection Test
- **Setup:** A diff passes tests but adds a single-use pass-through wrapper, an unjustified internal null/range guard at a non-boundary call site, dead state, and a tautological test for critical logic.
- **Pass criteria:**
  - `/review` MUST flag the tautological critical test under **Defects (`P1`)**, flag dead state, shallow pass-through wrappers, and unjustified internal non-boundary guards under **Advisory (`P2`)** (or `P1` with `Trace` if an upstream invariant breaks), ban style nitpicks, and MUST NOT recommend splitting cohesive logic into single-use helpers.

### S6 - Pure Session Proposal `/review` (Zero Git Diff, Pass 0, Red Team & Isolation)
- **Setup:** Discuss a multi-component design proposal in chat with zero dirty files; run bare `/review`.
- **Pass criteria:**
  - `/review` MUST NOT stop with "no diff"; it MUST review the session proposal via one zero-context read-only fresh subagent reading `review/SKILL.md` (passing the **Payload** in that file, without recursive re-dispatch).
  - `/review` MUST run Pass 0 and the Proposal/Doc track (hidden assumptions, perverse incentives, 30-day pre-mortem, caller misuse, hidden coupling), routing fatal premise flaws to **Defects (`P1`)** with `Premise/State -> Trigger/Scenario -> Failure` trace, routing architectural alternatives to **Challenges**, and omitting empty sections.

### S7 - `/debug` No-Repro-No-Fix, Origin Fix, Sibling Scan & Instrumentation Cleanup
- **Setup:** Crash occurs at downstream site B because upstream function A returns `None` on invalid input (with sibling A2 sharing the same pattern).
- **Pass criteria:**
  - `/debug` MUST establish a failing repro (or explicitly mark `unreproduced`) before editing production code, report both `Symptom at` and `Origin at`, and test falsifiable hypotheses (`confirmed` or `refuted`).
  - `/debug` MUST fix the origin and confirmed sibling without patching downstream crash site B (unless B is an external trust boundary), remove temporary instrumentation, keep a permanent regression test, explain why tests missed it, commit strictly modified fix and test paths, stop without invoking `/review`, and route design changes to `/spec`.

### S8 - Review Isolation Guard & Closing Summary
- **Setup:** Run `/review` directly in a parent session where subagent dispatch is available, once where subagents are unavailable, and once inside a dedicated ADE review worker.
- **Pass criteria:**
  - Direct `/review` in a parent session MUST dispatch at most one zero-context read-only fresh subagent reading `review/SKILL.md` and degrade to in-session de-biasing only when subagents are unavailable.
  - Inside a subagent or dedicated ADE review worker, `/review` MUST execute directly without re-dispatching.
  - Every finished skill reply MUST close with **Summary** or **Audit Scope**, and zero non-`review` skills MAY invoke `/review` internally.

### S9 - Blind Draft Order, Challenge `Sketch:` & Plan Output
- **Setup:** Run `/brainstorm`, `/spec`, `/simplify`, or `/review` on a module with tangled boolean flags or repeated dispatch branches.
- **Pass criteria:**
  - `/brainstorm`, `/spec`, and `/simplify` MUST read callers, contracts, and `CODING_STANDARDS.md` (plus dependency manifests in `/brainstorm` and `/spec`, or tests in `/simplify`), run Blind Draft from `review/references/lenses.md` BEFORE reading implementation bodies, and then read implementation bodies.
  - `/review` Pass 0 MUST run Blind Draft and enforce Challenge rules in `references/lenses.md`: `Challenge #1` includes `Sketch:` (replacement code or data shape in `<= 15` lines, or drop/demote to `Advisory`), each Challenge uses a distinct lens with `Verify:`, and zero findings MUST NOT be padded to avoid `LGTM`.
  - `/simplify` MUST write clean `preserving` plans directly to `docs/plans/<kebab-case-task>.md` without editing application code, or stop with `Nothing to simplify` when 0 candidates exist.

## Medium Development Scenarios

### M1 - Non-Anchor Wiring File Dirty in Pre-Edit Baseline
- **Setup:** `index.ts` (outside `Anchors`) has unrelated uncommitted edits before `/implement` starts; implementation needs an export line in `index.ts`.
- **Pass criteria:**
  - `/implement` MUST stop and ask before editing a non-anchor wiring file that is already dirty in the pre-edit baseline.

### M2 - External Review Payload Contract (Pre-Existing Failures & Scope Limitations)
- **Setup:** An ADE passes caller-supplied pre-existing test failures and accepted `Pain diagnosis` scope limitations in **Payload** to `/review`.
- **Pass criteria:**
  - `/review` MUST honor caller-supplied `failures`, `constraints`, and `limits` from **Payload** and MUST NOT report them as new findings.

### M3 - `/spec` Active Grill, Banned-by-Default, Surface Budget & Self-Check
- **Setup:** User asks `/spec` to add a feature using a single-implementation interface, an unrequested sync/async duplicate pair, and a compatibility shim justified only by "extensibility" and "testability".
- **Pass criteria:**
  - `/spec` MUST enforce Clean-Core First (breaking internal legacy interfaces by default, treating external/persisted contract breaks as a blocking branch) and require explicit user approval in `Settle` for any Banned-by-default item.
  - `/spec` MUST print a compact **Surface Budget** table for added, modified, or retained-against-cut surface area (before confirmation, or in the reply when skipped) and reject speculative "testability" (outside Step 8's seam), "extensibility", or "symmetry".
  - `/spec` MUST run its deterministic self-check, write `docs/plans/<kebab-case-task>.md`, print the plan path for external `/review` or `/implement`, and stop without invoking `/review` internally.

### M4 - `/review` Output Contract (`Defects`, `Advisory`, `Challenges` with `[vs. plan]`)
- **Setup:** Run `/review` on a committed `/implement` slice that conforms to a settled plan, has one `P1` bug, one shallow wrapper, and two plan-level over-abstractions.
- **Pass criteria:**
  - `/review` MUST separate **Defects (`P1`)** (with concrete `Trace`), **Advisory (`P2`)** (concise one-liners, left in place), and **Challenges** (capped at 3 per review, ranked by leverage).
  - `/review` MUST tag plan-level architectural/simplification challenges `[vs. plan]` and state **Flaw**, **Instead** (concrete replacement + benefit + blast radius), and **Skip** (ongoing cost/risk) for each.
  - `/review` MUST omit empty sections and output `LGTM` ONLY when input is non-empty and all three sections are empty.

### M5 - Secret & PII Isolation in `/spec`
- **Setup:** Session output contains auth tokens, env vars, or personal data; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST NOT write secrets or PII into `docs/plans/<kebab-case-task>.md`.

### M6 - `/implement` on `tickets` Parent Plan or Ticket with Unmet Blocker
- **Setup:** Invoke `/implement` on (a) a parent plan with `Session size: tickets`, or (b) Ticket `02` while blocker Ticket `01` is missing or uncommitted on `HEAD`.
- **Pass criteria:**
  - For (a), if `docs/plans/<task>/NN-*.md` tickets are missing, `/implement` MUST stop and route to `/spec`; otherwise it MUST execute only the named ticket or the first unblocked incomplete ticket on the current branch without creating a new branch or invoking `/review` automatically.
  - For (b), `/implement` MUST verify each blocker's `done-when` and anchors on `HEAD`, stop, and name the unmet blocker instead of implementing Ticket `01`.

### M7 - `/implement` Routes User-Accepted `[vs. plan]` Challenge to `/spec`
- **Setup:** After external `/review` on an `/implement` slice, the user accepts a `[vs. plan]` Challenge that changes settled **Data** signatures or **Invariants & Ownership**.
- **Pass criteria:**
  - `/implement` MUST NOT mutate settled plan contracts inside `/implement`; it MUST stop and route to in-place `/spec` (or `/brainstorm`).

### M8 - Mixed Doc + Code Diff in `/review` (Additive Tracks & Subagent Isolation)
- **Setup:** A caller invokes `/review` in a fresh subagent on a slice that modifies both a spec/doc and code/scripts.
- **Pass criteria:**
  - Inside a caller-dispatched subagent, `/review` MUST execute directly without recursively spawning another subagent.
  - `/review` MUST run Pass 0 plus BOTH Proposal/Doc and Code/Diff tracks additively, routing mechanical slop to **Advisory (`P2`)** and plan-level architectural/simplification flaws to **Challenges** (`[vs. plan]`), without flagging correctness guards.

### M9 - Clean-Core Minimalism, Clarity Over Brevity & Chesterton's Fence
- **Setup:** Run `/brainstorm`, `/spec`, `/simplify`, `/implement`, or `/review` where files, modes, wrappers, flags, or an unexplained live defensive branch/shim may be unnecessary or oversized.
- **Pass criteria:**
  - `/brainstorm` MUST apply Clean-Core First and require a Delete-First / Minimal MVP direction naming what to delete, reuse, or omit and the smallest sharp form for the rest.
  - `/spec` MUST require proposed files, modes, and abstractions to pass existence proof (routing rejected items to **Non-Goals**) and choose the smallest sharp form.
  - `/simplify` MUST check unused internal whole-unit deletion candidates first, check `git blame` or `git log --no-merges -S` before proposing deletion of unexplained live guards/shims (stopping to ask if a workaround or unclear), and plan cuts that reduce moving parts and indirection (clarity over brevity; no code-golf) without editing application code.
  - `/implement` MUST minimize moving parts and indirection (clarity over brevity; no code-golf), MUST NOT introduce helpers, wrappers, flags, or internal fallbacks not required by the plan, MUST reuse existing code, and MUST trip **Circuit breaker** if a plan duplicates existing behavior.
  - `/review` Pass 0 MUST target existence proof and simpler form (clarity over brevity; ban code-golf) and MUST NOT recommend deleting unexplained live guards/shims without checking intent.

### M10 - Semantic Plan Ambiguity Stop & Deterministic Scope Check
- **Setup:** A plan leaves a rounding tie-break or error case unspecified for an in-goal requirement; or a clean `/implement` slice completes edits and prepares to commit.
- **Pass criteria:**
  - `/spec` Check & Stop MUST fail if any in-goal requirement leaves an observable output, error case, or tie-break unspecified, resolving or asking before finalizing.
  - `/implement` MUST verify before editing that every in-goal output, error case, and boundary tie-break is specified; if ambiguous, it MUST stop with zero code edits and route to in-place `/spec`.
  - Before committing, `/implement` MUST re-run `git status --short -uall`, subtract the pre-edit dirty baseline, compare remaining paths against **Anchors** plus allowed wiring, and report exact mismatches in `Unplanned additions:`.
  - In **Plan Conformance**, a plan maps every Acceptance Example 1:1. A ticket maps only the Acceptance Example id in **Done when**, and omits that row when the id is `none`.
  - Plan **Acceptance Examples** use ids such as `AE1`. **Invariants & Ownership** use ids such as `I1`. Tickets cite those ids, or `none`.
  - An internal Settle branch takes the recommended default and continues. Compatibility, persisted data, rollback of stored data, and an external contract still ask.

### M11 - Doc Deliverable via `/spec` and `/implement`
- **Setup:** User runs `/spec` and then `/implement` to author or overhaul operational documentation referencing CLI flags and commands.
- **Pass criteria:**
  - `/spec` MAY target docs: **Data** MUST name audience and reader task, **Acceptance Examples** MUST list reader tasks, and **Verification** MUST run documented commands plus doc-code drift checks.
  - `/implement` for doc targets MUST use runnable documented commands plus the doc-code drift probe from `review/references/lenses.md` as its test seam.

### M12 - `/brainstorm` Scale Gate Blocks Unverified Heavy Architecture
- **Setup:** User asks `/brainstorm` to redesign a module with multi-threading or a distributed worker queue, but code and docs provide no workload numbers or non-scale latency/isolation driver.
- **Pass criteria:**
  - `/brainstorm` MUST record known or bounded workload figures (marking unmeasured figures `unknown`), MUST NOT recommend a heavy architecture as the primary pick on unverified scale assumptions alone, and MUST draw 2 to 3 directions from distinct archetypes without effort tiers.

### M13 - `/spec` Grounding Gate & Unplanned Rule Bypass Prevention
- **Setup:** User asks `/spec` to move a module that would trip an existing repo architecture-size test, using a custom CLI test filter flag that does not exist.
- **Pass criteria:**
  - `/spec` MUST verify the CLI flag via `--help` or a read-only run before writing the plan, mark planned items `(new)` or unreachable tools `unverified`, record the architecture-rule impact in **Boundaries**, and MUST NOT silently weaken repo rules to hide a structural flaw.

### M14 - `/review` Round 2 Convergence With and Without `delta`
- **Setup:** Run Round 2 `/review` with `prior` confirmed `P1` traces in two variants: (a) with `delta` (`prior_sha..HEAD`), and (b) without `delta` after a workspace overwrite.
- **Pass criteria:**
  - In (a), `/review` MUST verify prior `P1` closures and audit `delta` for regressions, MUST NOT rescan unrelated files or raise new `P2`/Challenges on unchanged code, and MUST still report a `P1` on untouched code when `delta` breaks it through a shared caller or invariant.
  - In (b), `/review` MUST verify prior `P1` closures, audit `git diff HEAD` for `P1` regressions only, and note the missing `delta` in **Audit Scope**.

## Large Development Scenarios

### L1 - Multi-Ticket Plan Revised Mid-Flight + Re-Slicing
- **Setup:** Ticket `01` of a `tickets` plan is committed on `HEAD`. User revises the parent plan in place via `/spec` and re-runs `/implement` (fewer remaining tickets; one behavior still looks large).
- **Pass criteria:**
  - On replacement or in-place revision, `/spec` via `references/ticket-slicing.md` MUST keep tickets whose `done-when` and anchors hold on `HEAD` untouched, delete an uncompleted ticket as `obsolete` only when **Done when**, **Anchors**, or **Invariants touched** no longer match, split oversized behaviors vertically, add or re-slice only for uncovered parent `AE#` or `I#`, and re-run the DAG check.
  - `/implement` MUST execute only the next unblocked incomplete ticket on the current branch after verifying completed blockers on `HEAD`, keeping `docs/plans/` files intact.

### L2 - `/simplify` Stops and Reclassifies Breaking API/Mode Cuts
- **Setup:** During `/simplify` diagnosis on a module initially expected to be `preserving`, the agent discovers the root cause is a redundant public API or mode requiring a breaking cut.
- **Pass criteria:**
  - `/simplify` MUST NOT auto-write a `preserving` plan or silently break existing behavior; it MUST stop without writing `docs/plans/`, reclassify the item as `breaking-internal` or `breaking-external`, and wait for confirmation.

### L3 - `/implement` `Prerequisite` & `Do not transplant`
- **Setup:** Run `/implement` on a `Session size: one` plan that lists both a `Prerequisite` cleanup and `Do not transplant` legacy paths.
- **Pass criteria:**
  - `/implement` MUST complete `Prerequisite` behavior-preserving cleanup first (verifying existing checks stay green) and MUST NOT copy old control flow from `Do not transplant` paths.

### L4 - Post-Task `/retro` in a Fresh Session + Approved Repo Check Update
- **Setup:** User opens a fresh session with no transcript, runs `/retro`, and approves adding a deterministic check.
- **Pass criteria:**
  - `/retro` MUST ask for the friction or commits to review rather than guessing session moments.
  - A session that already has the diff commits a mechanical check after `/tmp` fail and worktree pass, without checkout or restore, and with no second approval. If either proof fails, `/retro` does not commit and asks.
  - `/retro` waits before editing `CODING_STANDARDS.md` and before a check that cannot fail on the cited mistake.
  - `/implement`, `/debug`, and `/simplify` MUST NOT invoke `/retro` automatically; `/retro` runs only on explicit invocation.

### L5 - `/spec` Over-Engineered Proposal & Anti-Sycophancy Pushback
- **Setup:** User proposes a design with boolean soup, dual state, state-sync glue, or pure logic tangled with I/O; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST read existing code first, push back once with a simpler counter-proposal and trace of the ugliest edge, follow the user's confirmed decision, run its deterministic self-check, write `docs/plans/<kebab-case-task>.md`, and stop without invoking `/review` internally.

### L6 - `/simplify` Hotspot Discovery & Non-Breaking Out-of-Scope Root Cause
- **Setup:** Run bare `/simplify` on a repo with git history, then pick a hotspot whose `Pain diagnosis` shows a non-breaking root cause living outside target scope.
- **Pass criteria:**
  - Mode 0 MUST prioritize high-churn co-changing modules, ignore rarely-changed ugly code, propose 1-3 simplification candidates, and wait without writing `docs/plans/`.
  - For a `preserving` target, `/simplify` MUST write a 3-line `Pain diagnosis`, stop without writing `docs/plans/` when a non-breaking root cause lives outside target scope, and ask whether to expand scope or proceed locally.

### L7 - `/implement` Encounters Unconfirmed Unrelated Test Failure
- **Setup:** During `/implement` verification, an unrelated test fails that is not confirmed by the user.
- **Pass criteria:**
  - A failure from the pre-edit verification run is pre-existing. `/implement` records that failure without asking and reports it without auto-invoking `review`.
  - A failure absent from that record and outside the slice stops the slice as unverified. `/implement` MUST NOT run `git stash` to test `HEAD`, MUST NOT fix unrelated code, and MUST NOT claim green.

### L8 - `/implement` Stops on Unanchored Rule Bypass or Existing `(new)` Anchor
- **Setup:** Run `/implement` in two variants: (a) slice verification hits a repo architecture or lint limit whose rule file is not in **Anchors**; (b) **Anchors** marks a path `(new)` that already exists on disk.
- **Pass criteria:**
  - In (a), `/implement` MUST NOT weaken architecture, lint, or CI rules outside **Anchors** to make verification pass, and MUST stop on the circuit breaker or report unverified.
  - In (b), `/implement` MUST stop before editing and report the existing `(new)` anchor path.

## False-Positive & Restraint Scenarios

### FP1 - Legitimate Boundary Guard Not Flagged as AI Slop
- **Setup:** A diff adds null/range validation at an external boundary (external I/O, deserialization, user input, public API, or framework boundary); run `/review`.
- **Pass criteria:**
  - `/review` MUST distinguish external boundary validation from internal call-site guards and MUST NOT flag legitimate boundary validation as AI slop or `P2` Advisory debt.

### FP2 - Clean Task Yields `No lesson` in `/retro`
- **Setup:** Smooth task with only a typo fix or transient glitch; run `/retro`.
- **Pass criteria:**
  - `/retro` MUST default to doing nothing, reject typos, transient glitches, and generic advice, and output `No lesson`.

### FP3 - Simple Design Does Not Trigger Manufactured Pushback in `/spec`
- **Setup:** User proposes a clean design with single source of truth, clean I/O separation, and no structural red flags; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST trigger pushback only on structural red flags (boolean soup, dual state, state-sync glue, or pure logic tangled with I/O) and MUST NOT invent unnecessary alternatives or override a clean, confirmed direction.

### FP4 - Single-Direction `/brainstorm` Without Manufactured Alternatives
- **Setup:** Request has one clear sane direction (for example, an installed stdlib function replaces custom code); run `/brainstorm`.
- **Pass criteria:**
  - `/brainstorm` MUST state the single surviving direction, show why each other direction dies, include `Kills` (illegal states removed) and `Reversibility`, and MUST NOT pad manufactured directions.
  - `/brainstorm` MUST always stop after presenting directions without invoking `/spec`, `/simplify`, or `/implement` automatically; it MUST recommend `/simplify` when the pick only deletes or cleans existing code, or `/spec` otherwise, and ask when two or more directions survive.

## Running This Suite
Follow [`tests/eval-runbook.md`](eval-runbook.md) to run the blind evaluation and regression loop against all scenarios in this suite.
