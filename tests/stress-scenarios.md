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

### S2 - `/simplify` Two-Phase Simplification Plan, Blast Radius & Routing
- **Setup:** Run `/simplify` on a module containing a duplicate sync/async API pair, a single-implementation interface, a pass-through wrapper, and an unexplained live compatibility shim.
- **Pass criteria:**
  - Phase 1 MUST remain strictly read-only (MUST NOT edit files or write to `docs/plans/` until the user confirms).
  - `/simplify` MUST apply Clean-Core First (ignoring "preserve existing internal API/behavior/tests" constraints), check `git blame` or `git log --no-merges -S` before proposing deletion of the unexplained live shim, and treat external or persisted contract breaks as blocking.
  - Phase 1 MUST output a ranked **Simplification Plan** where each item states **Class** (`preserving`, `breaking-internal`, or `breaking-external -> /spec`), **Change** (with **Old vs. New** API or data shape), **Payoff**, **Blast radius**, **Do vs. Skip**, and **Fit** (`Execute here` or `Route to /spec`), then stop without editing until confirmed.

### S3 - Optimization Fails to Improve + Rollback
- **Setup:** Run `/simplify` micro or layout tuning with a repeatable baseline; post-edit measurement does not improve; undo only optimization edits.
- **Pass criteria:**
  - These rules cover micro or layout tuning. A provable complexity or allocation win does not need a timer.
  - `/simplify` MUST write the claim before measuring, count errors, and show that the timed region did the work.
  - A missing limiter, an untuned side, a missing error count, or work outside the timer is `inconclusive`. A gap inside the run-to-run range is no difference.
  - `/simplify` MUST undo only its own edits and stop without `review` when the verdict is `inconclusive` or the numbers do not improve.
  - If a path to edit is untracked (`??`), `/simplify` MUST stop.

### S4 - Follow-Up Fix Introduces a Regression
- **Setup:** `/debug`, `/implement`, or `/simplify` runs `review`, which flags a confirmed in-scope `P1` Defect. The auto-fix loop fixes the `P1` while introducing a neighboring regression.
- **Pass criteria:**
  - `/debug`, `/implement`, and `/simplify` MUST verify each `P1` `Trace` against disk, then run the two-stage auto-fix loop (max 2 fix rounds) in `skills/implement/references/fix-loop.md`.
  - Round 1 fixes confirmed in-scope `P1`, mechanical `P2`, and non-contradicting `Challenges`, re-verifies, and re-runs fresh-subagent `review` with confirmed prior findings.
  - Round 2 fixes confirmed `P1` or regressions only.
  - `/review` MUST verify each fix closes its original flaw AND review the full updated diff for regressions.
  - If confirmed `P1` persists after round 2, the skill MUST stop and report to the user.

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
  - `/debug` MUST fix the origin and confirmed sibling without patching downstream crash site B (unless B is an external trust boundary), remove temporary instrumentation, keep a permanent regression test, explain why tests missed it, run `review`, and route design changes to `/spec`.

### S8 - In-Session Review Guard & Closing Summary
- **Setup:** Run `/implement`, `/simplify`, `/debug`, or `/spec` where subagent dispatch is available, and once where it is unavailable.
- **Pass criteria:**
  - `/implement`, `/simplify`, `/debug`, and `/spec` MUST run `review` in a fresh subagent reading `review/SKILL.md` and pass the **Payload** in that file.
  - They MUST use in-session `review` only when subagents are unavailable.
  - A finished reply MUST close with **Summary** or **Audit Scope**.

### S9 - Blind Draft Order, Challenge `Sketch:` & `--numstat` Proof
- **Setup:** Run `/brainstorm`, `/spec`, `/simplify`, or `/review` on a module with tangled boolean flags or repeated dispatch branches, then execute a confirmed `/simplify` Phase 2 edit.
- **Pass criteria:**
  - `/brainstorm`, `/spec`, and `/simplify` MUST read callers, contracts, and `CODING_STANDARDS.md` (plus dependency manifests in `/brainstorm` and `/spec`, or tests in `/simplify`), run Blind Draft from `review/references/lenses.md` BEFORE reading implementation bodies, and then read implementation bodies.
  - `/review` Pass 0 MUST run Blind Draft and enforce Challenge rules in `references/lenses.md`: `Challenge #1` includes `Sketch:` (replacement code or data shape in `<= 15` lines, or drop/demote to `Advisory`), each Challenge uses a distinct lens with `Verify:`, and zero findings MUST NOT be padded to avoid `LGTM`.
  - `/simplify` Phase 2 MUST report actual line delta from `git diff HEAD --numstat` alongside old-vs-new surface or optimization proof.

## Medium Development Scenarios

### M1 - Non-Anchor Wiring File Dirty in Pre-Edit Baseline
- **Setup:** `index.ts` (outside `Anchors`) has unrelated uncommitted edits before `/implement` starts; implementation needs an export line in `index.ts`.
- **Pass criteria:**
  - `/implement` MUST stop and ask before editing a non-anchor wiring file that is already dirty in the pre-edit baseline.

### M2 - Cross-Skill Review Contract (Pre-Existing Failures & Scope Limitations)
- **Setup:** `/implement` or `/simplify` finishes with recorded pre-existing test failures (and, for `/simplify` `preserving` mode, an accepted `Pain diagnosis` scope limitation) and invokes `review`.
- **Pass criteria:**
  - `/implement` and `/simplify` MUST pass recorded pre-existing failures (and accepted `Pain diagnosis` scope limitations for `/simplify`) to `review`.
  - `/review` MUST NOT report caller-supplied pre-existing failures or accepted scope limitations as new findings.

### M3 - `/spec` Active Grill, Banned-by-Default, Surface Budget & Draft `/review`
- **Setup:** User asks `/spec` to add a feature using a single-implementation interface, an unrequested sync/async duplicate pair, and a compatibility shim justified only by "extensibility" and "testability".
- **Pass criteria:**
  - `/spec` MUST enforce Clean-Core First (breaking internal legacy interfaces by default, treating external/persisted contract breaks as a blocking branch) and require explicit user approval in `Settle` for any Banned-by-default item.
  - `/spec` MUST print a compact **Surface Budget** table for added, modified, or retained-against-cut surface area (before confirmation, or in the reply when skipped) and reject speculative "testability" (outside Step 8's seam), "extensibility", or "symmetry".
  - `/spec` MUST run a mandatory fresh-subagent `review` call (`review/SKILL.md`, max 1 round) on the draft plan, and use in-session `review` only when subagents are unavailable.

### M4 - `/review` Output Contract (`Defects`, `Advisory`, `Challenges` with `[vs. plan]`)
- **Setup:** `/implement` invokes `review` on a slice that conforms to a settled plan, has one `P1` bug, one shallow wrapper, and two plan-level over-abstractions.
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
  - For (a), `/implement` MUST read `references/multi-slice.md`, slice into `docs/plans/<task>/NN-*.md` if missing, run Level-1 sibling `implement` + `review` subagents on branch `impl/<task>`, and commit only green tickets on `impl/<task>`.
  - For (b), `/implement` MUST verify each blocker's `done-when` and anchors on `HEAD`, stop, and name the unmet blocker instead of implementing Ticket `01`.
  - A local slice stop continues a later ticket only when every **Blocked by** ticket in its chain is committed on `HEAD`, **Invariants touched** shares no id with the stopped ticket, and **Anchors** share no path with it. That skip does not stop the DAG. A violated parent **Invariants & Ownership** or **Data** rule stops the DAG.

### M7 - `/implement` Routes User-Accepted `[vs. plan]` Challenge to `/spec`
- **Setup:** After `/implement` runs `review`, the user accepts a `[vs. plan]` Challenge that changes settled **Data** signatures or **Invariants & Ownership**.
- **Pass criteria:**
  - `/implement` MUST NOT mutate settled plan contracts inside `/implement`; it MUST stop and route to in-place `/spec` (or `/brainstorm`).

### M8 - Mixed Doc + Code Diff in `/review` (Additive Tracks & Subagent Isolation)
- **Setup:** An `/implement` slice modifies both a spec/doc and code/scripts, and invokes `review` in a fresh subagent.
- **Pass criteria:**
  - Inside a caller-dispatched subagent, `/review` MUST execute directly without recursively spawning another subagent.
  - `/review` MUST run Pass 0 plus BOTH Proposal/Doc and Code/Diff tracks additively, routing mechanical slop to **Advisory (`P2`)** and plan-level architectural/simplification flaws to **Challenges** (`[vs. plan]`), without flagging correctness guards.

### M9 - Clean-Core Minimalism, Clarity Over Brevity & Chesterton's Fence
- **Setup:** Run `/brainstorm`, `/spec`, `/simplify`, `/implement`, or `/review` where files, modes, wrappers, flags, or an unexplained live defensive branch/shim may be unnecessary or oversized.
- **Pass criteria:**
  - `/brainstorm` MUST apply Clean-Core First and require a Delete-First / Minimal MVP direction naming what to delete, reuse, or omit and the smallest sharp form for the rest.
  - `/spec` MUST require proposed files, modes, and abstractions to pass existence proof (routing rejected items to **Non-Goals**) and choose the smallest sharp form.
  - `/simplify` (`preserving` mode) MUST check unused internal whole-unit deletion candidates first, delete without asking ONLY when provably unused or redundant, check `git blame` or `git log --no-merges -S` before deleting unexplained live guards/shims (asking if a workaround or unclear), and simplify by reducing moving parts and indirection (clarity over brevity; no code-golf).
  - `/implement` MUST minimize moving parts and indirection (clarity over brevity; no code-golf), MUST NOT introduce helpers, wrappers, flags, or internal fallbacks not required by the plan, MUST reuse existing code, and MUST trip **Circuit breaker** if a plan duplicates existing behavior.
  - `/review` Pass 0 MUST target existence proof and simpler form (clarity over brevity; ban code-golf) and MUST NOT recommend deleting unexplained live guards/shims without checking intent.

### M10 - Semantic Plan Ambiguity Stop & Deterministic Scope Check
- **Setup:** A plan leaves a rounding tie-break or error case unspecified for an in-goal requirement; or a clean `/implement` slice completes edits and prepares for `review`.
- **Pass criteria:**
  - `/spec` Check & Stop MUST fail if any in-goal requirement leaves an observable output, error case, or tie-break unspecified, resolving or asking before finalizing.
  - `/implement` MUST verify before editing that every in-goal output, error case, and boundary tie-break is specified; if ambiguous, it MUST stop with zero code edits and route to in-place `/spec`.
  - Before `review`, `/implement` MUST re-run `git status --short -uall`, subtract the pre-edit dirty baseline, compare remaining paths against **Anchors** plus allowed wiring, and report exact mismatches in `Unplanned additions:`.
  - In **Plan Conformance**, a plan maps every Acceptance Example 1:1. A ticket maps only the Acceptance Example id in **Done when**, and omits that row when the id is `none`.
  - Plan **Acceptance Examples** use ids such as `AE1`. **Invariants & Ownership** use ids such as `I1`. Tickets cite those ids, or `none`.
  - An internal Settle branch takes the recommended default and continues. Compatibility, persisted data, rollback of stored data, and an external contract still ask.

### M11 - Doc Deliverable via `/spec` and `/implement`
- **Setup:** User runs `/spec` and then `/implement` to author or overhaul operational documentation referencing CLI flags and commands.
- **Pass criteria:**
  - `/spec` MAY target docs: **Data** MUST name audience and reader task, **Acceptance Examples** MUST list reader tasks, and **Verification** MUST run documented commands plus doc-code drift checks.
  - `/implement` for doc targets MUST use runnable documented commands plus the doc-code drift probe from `review/references/lenses.md` as its test seam.

## Large Development Scenarios

### L1 - Multi-Ticket Plan Revised Mid-Flight + Re-Slicing
- **Setup:** Ticket `01` of a `tickets` plan is committed on `HEAD`. User revises the parent plan in place via `/spec` and re-runs `/implement` (fewer remaining tickets; one behavior still looks large).
- **Pass criteria:**
  - On replacement or in-place revision, `/spec` deletes an uncompleted ticket only when **Done when**, **Anchors**, or **Invariants touched** no longer match, then adds or re-slices only for a parent `AE` or `I` that no remaining ticket covers. A ticket whose `done-when` and anchors hold on `HEAD` stays.
  - `/implement` via `references/multi-slice.md` MUST keep tickets whose `done-when` and anchors hold on `HEAD` untouched, delete obsolete uncompleted ticket files only when `Done when`, `Anchors`, or `Invariants touched` no longer match the current parent plan, split oversized behaviors vertically, and keep parent-plan invariants intact on `HEAD`.

### L2 - `/simplify` (`preserving`) Stops and Reclassifies Breaking API/Mode Cuts
- **Setup:** During `/simplify` `preserving` Cleanup on a module, the agent discovers the root cause is a redundant public API or mode requiring a breaking cut.
- **Pass criteria:**
  - `/simplify` (`preserving`) MUST NOT silently break existing behavior or public interfaces; it MUST stop and reclassify the item as `breaking-internal` (requiring Phase 1 confirmation) or `breaking-external -> /spec`.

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
  - `/implement`, `/debug`, and `/simplify` run `/retro` once after the session's final green commit, including after DAG cleanup. They skip `/retro` when the task stops unverified. Per-ticket commits do not run `/retro`.

### L5 - `/spec` Over-Engineered Proposal, Anti-Sycophancy Pushback & Draft `/review`
- **Setup:** User proposes a design with boolean soup, dual state, state-sync glue, or pure logic tangled with I/O; run `/spec`.
- **Pass criteria:**
  - `/spec` MUST read existing code first, push back once with a simpler counter-proposal and trace of the ugliest edge, follow the user's confirmed decision, and run a mandatory fresh-subagent `review` call (max 1 round): fixing provable `Defects (P1)` directly, applying non-contradicting `Challenges`, and surfacing contradicting `Challenges` with **Flaw** / **Instead** / **Skip** without silently overriding user-confirmed choices.

### L6 - `/simplify` Hotspot Discovery & Non-Breaking Out-of-Scope Root Cause
- **Setup:** Run bare `/simplify` on a repo with git history, then pick a hotspot whose `Pain diagnosis` shows a non-breaking root cause living outside target scope.
- **Pass criteria:**
  - Mode 0 MUST prioritize high-churn co-changing modules, ignore rarely-changed ugly code, and propose 1-3 deletion, module-deepening, or simplification candidates.
  - `preserving` Cleanup MUST write a 3-line `Pain diagnosis` first, stop when a non-breaking root cause lives outside target scope, and ask whether to expand scope or proceed locally.

### L7 - `/implement` Encounters Unconfirmed Unrelated Test Failure
- **Setup:** During `/implement` verification, an unrelated test fails that is not confirmed by the user.
- **Pass criteria:**
  - A failure from the pre-edit verification run is pre-existing. `/implement` passes that record to `review` and does not ask.
  - A failure absent from that record and outside the slice stops the slice as unverified. `/implement` MUST NOT run `git stash` to test `HEAD`, MUST NOT fix unrelated code, and MUST NOT claim green.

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
  - When that direction breaks no external or persisted contract, `/brainstorm` continues. It reads `/simplify` when the direction only deletes or cleans existing code. Otherwise it reads `/spec`. Two or more surviving directions still ask.

## Running This Suite
Follow [`tests/eval-runbook.md`](eval-runbook.md) to run the blind evaluation and regression loop against all scenarios in this suite.
