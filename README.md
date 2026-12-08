# Dev Skills

[![Release](https://img.shields.io/github/v/release/lpsjor/skills)](https://github.com/lpsjor/skills/releases)
[![Check Skills](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml/badge.svg)](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Compact, explicit-invocation dev skills that keep coding agents disciplined — without prompt bloat, chat hijacking, or silent scope drift.

Built on the open `SKILL.md` format for Claude Code, Codex, Cursor, Gemini CLI, and any agent supporting `npx skills`.

## Install

```bash
# Install all 9 skills into the current project
npx skills add lpsjor/skills

# Install globally
npx skills add lpsjor/skills -g

# Install a single skill
npx skills add lpsjor/skills --skill review
```

## Why This Pack

- **No prompt bloat -> higher adherence:** Bloated prompts get ignored. Every skill stays under 1000 words (and under 55 words per prose line) with explicit `Hard Rules` or `Stop Gates`, enforced in CI.
- **No hijacked chat -> explicit invocation:** 8 of 9 skills set `disable-model-invocation: true`, running only when you type `/<skill>`. Only `/review` omits it so `/implement`, `/refactor`, or a diff-review request can invoke it.
- **No blind edits or AI slop -> independent guardrails:** `/debug` isolates root cause before editing; `/review` runs read-only (in a fresh subagent when available) with built-in anti-slop checks; `/spec` and `/debug` run a read-only Challenge pass on risky changes; `/implement` stops on circuit breakers instead of hacking around broken invariants.
- **No stale markdown checklists -> `HEAD` is the single source of truth:** Plans and tickets live in `docs/plans/`, while `HEAD` remains the only record of completed blockers. Mid-work session breaks use a compact (< 60 line) `/handoff` file with an explicit cleanup lifecycle.
- **No untested prompts -> CI & regression rubric:** Cross-skill contracts, word budgets, frontmatter, and safe git idioms are enforced by [`scripts/check-skills.sh`](scripts/check-skills.sh) in GitHub Actions, backed by a 26-scenario regression suite ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) and an agent-executable blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)).

## How It Fits Together

```text
/brainstorm --> /spec --> /tickets --> /implement (+ /review) --> commit --> /retro
                   ^                        |
                   |               (session break / switch)
                   +---------------- /handoff ---------------> /refactor | /debug | /brainstorm
```

- **Small ad-hoc edits:** Do them directly in normal chat, then run `/review` if needed.
- **Planned feature or fix:** `/brainstorm` (optional) -> `/spec` -> `/tickets` (when `Session size: tickets`) -> `/implement` (auto-runs `/review`) -> commit -> `/retro` (optional).
- **Unknown-cause bug:** `/debug` (reproduce & isolate) -> fix directly + `/review` (isolated fix) or `/spec` -> `/implement` (structural/risky fix).
- **Standalone cleanup / optimization:** `/refactor` (Mode 0 hotspot discovery or Mode A cleanup/rename/optimization; auto-runs `/review`) -> commit.
- **Large clean-room rewrite:** `/refactor` (Mode B: green characterization tests + `/review`) -> commit -> `/spec` -> `/tickets` (if needed) -> `/implement`.
- **Mid-work session break:** `/handoff` -> paste the printed `/implement`, `/refactor`, `/debug`, `/spec`, or `/brainstorm` command into a fresh session.

## Quickstart

```text
# 1. Converge on design, test seam, and invariants -> writes docs/plans/webhook-rate-limiting.md
/spec Add per-IP rate limiting to the webhook endpoint

# 2. In a fresh session, implement the slice, verify, and run read-only /review (does not commit)
/implement docs/plans/webhook-rate-limiting.md

# 3. Review findings, commit, and optionally route durable lessons into repo checks or CODING_STANDARDS.md
/retro
```

## Skills Overview

| Skill | Purpose | Writes | Resumes `HANDOFF-` |
| --- | --- | --- | --- |
| [`/brainstorm`](skills/brainstorm/SKILL.md) | Diverge on directions or discard an incumbent plan | Nothing (read-only) | Yes |
| [`/spec`](skills/spec/SKILL.md) | Converge on a direction and write an executable plan | `docs/plans/<task>.md` (and handoff cleanup/update) | Yes |
| [`/tickets`](skills/tickets/SKILL.md) | Split a multi-session plan into vertical slices | `docs/plans/<task>/NN-*.md` | No |
| [`/implement`](skills/implement/SKILL.md) | Execute one plan, ticket, or handoff, verify, and run `review` | Code / tests (deletes resumed handoff once clean) | Yes |
| [`/review`](skills/review/SKILL.md) | Universal read-only review (session, docs, files, or diffs) with Pass 0 minimalism and Red Team | Nothing (read-only) | No |
| [`/refactor`](skills/refactor/SKILL.md) | Standalone hotspot discovery, cleanup, optimization, or rewrite test prep | Code / tests (deletes resumed handoff once clean) | Yes |
| [`/debug`](skills/debug/SKILL.md) | Reproduce and isolate root cause of an unknown bug before fixing | Nothing (temporary logs cleaned up; deletes resumed handoff only if no touched paths) | Yes |
| [`/handoff`](skills/handoff/SKILL.md) | Save compact state to resume work in a fresh session | `docs/plans/HANDOFF-<task>.md` | Overwrites |
| [`/retro`](skills/retro/SKILL.md) | Extract durable lessons into repo checks or `CODING_STANDARDS.md` | Checks / `CODING_STANDARDS.md` (after approval) | No |

## Detailed Skill Reference

Click any skill below to expand its entry points, modes, and guardrails.

<details>
<summary><strong><code>/brainstorm</code></strong> — Diverge on approaches or discard an incumbent plan</summary>

Diverge on approaches before planning, or discard an incumbent plan and propose genuinely different alternatives.

**Entry points:**
```text
# Explore directions for an open-ended problem
/brainstorm How should we decouple order validation from checkout persistence?

# Challenge or discard an existing plan
/brainstorm docs/plans/checkout-refactor.md

# Resume from a handoff when discarding the current direction
/brainstorm docs/plans/HANDOFF-checkout-refactor.md
```

**How it works:**
- Reads relevant code, callers, dependency manifest, and `CODING_STANDARDS.md` (when present) before proposing.
- States the core tension in one line (when one exists), then produces 2–3 distinct directions with what each throws away, its cost, and its ugliest edge.
- When an incumbent plan exists, at least one direction abandons it; when none exists, one direction is **Delete-First / Minimal MVP** (naming what can be deleted, reused, or left unbuilt and the smallest sharp form for what remains).

**Guardrails & exit:**
- Strictly read-only (never edits code or `docs/plans/`).
- Checks the recorded branch against `HEAD` when resuming a `HANDOFF-*.md` (stops on mismatch; never runs `git checkout`).
- Stops and asks which direction to carry into `/spec` in the same session, or to execute directly in chat if trivial (reminding you to delete any obsolete resumed handoff if skipping `/spec`).

</details>

<details>
<summary><strong><code>/spec</code></strong> — Converge on a direction and write an execution plan</summary>

Converge on a chosen direction and write a self-contained execution plan (`docs/plans/<kebab-case-task>.md`) that a fresh session can implement without guessing.

**Entry points:**
```text
# Plan a new task (asks 1–3 blocking questions per turn with recommended defaults)
/spec Add per-IP rate limiting to the webhook endpoint

# Revise an existing plan in place
/spec Revise docs/plans/webhook-rate-limiting.md to use a sliding window

# Continue in the same session after /brainstorm chose a direction
/spec Proceed with direction 2

# Resume planning from a handoff (e.g., after an /implement circuit breaker)
/spec docs/plans/HANDOFF-webhook-rate-limiting.md
```

**How it works:**
- **Settle:** Reads code, callers, module boundaries, dependency manifest, and `CODING_STANDARDS.md`. Applies two-stage minimalism (existence proof routing rejected files/modes/abstractions to **Non-Goals**, then smallest sharp form via deletion, reuse, or config first). Pushes back once with a simpler counter-proposal if the design forces boolean soup, dual state, state-sync glue, or pure logic tangled with I/O. Confirms the test seam before writing.
- **Write plan:** Produces `docs/plans/<kebab-case-task>.md` with Goal & Non-Goals, Data, Behavior, Invariants & Ownership, Anchors, Test seams, Boundaries, Verification, Session size (`one` or `tickets`), plus optional Prerequisite, Discarded, and Do not transplant sections.
- **Challenge pass (max 1):** Triggered automatically when `Session size` is `tickets`, or the plan touches persisted/wire data, public contracts, auth, or concurrency. Runs read-only in a fresh subagent when available (max 3 evidence-backed flaws; never silently overrides user-confirmed decisions).

**Guardrails & exit:**
- Never edits application code. Redirects open-ended ideation or plan-discarding requests to `/brainstorm`.
- Refuses to silently overwrite an existing `docs/plans/<task>.md` created outside this session (except in-place revisions or `/brainstorm`-approved replacements), and warns if a stale `docs/plans/<task>/` ticket directory exists.
- Handoff handling: checks branch against `HEAD`; deletes a resumed handoff with no in-progress touched paths; for an in-place `Session size: one` revision with partial edits, updates `Next:` to `implement` and directs you to `/implement docs/plans/HANDOFF-<task>.md`; otherwise keeps the handoff untouched and warns you to resolve/stash partial edits first.
- Ends with the exact next command: `/tickets docs/plans/<task>.md`, `/implement docs/plans/HANDOFF-<task>.md`, or `/implement docs/plans/<task>.md`.

</details>

<details>
<summary><strong><code>/tickets</code></strong> — Split a multi-session plan into vertical slices</summary>

Split a `Session size: tickets` plan into vertical, single-session tracer-bullet slices with explicit blocking dependencies.

**Entry points:**
```text
# Slice a named plan
/tickets docs/plans/webhook-rate-limiting.md

# Slice the plan just written in the current conversation (no argument needed)
/tickets
```

**How it works:**
- Creates `docs/plans/<kebab-case-task>/01-<slug>.md`, `02-<slug>.md`, etc. in dependency order (blockers first).
- Each ticket represents one narrow vertical behavior (never split by horizontal layer), containing only `Done when`, `Blocked by`, `Anchors`, `Verification`, `Plan`, and optional `Multi-session: yes`.
- If the parent plan has a `Prerequisite`, ticket `01` is that behavior-preserving cleanup and every later ticket lists `01` under `Blocked by`.
- Verifies the dependency graph is a DAG, every ticket leaves parent-plan invariants intact on `HEAD`, and all parent goals/invariants/test seams are covered.

**Re-slicing & guardrails:**
- Stops if the plan's `Session size` is `one`, or if no plan is named/in-conversation (never scans `docs/plans/` to guess).
- If `docs/plans/<task>/` already has tickets, stops and asks whether to replace all or update only remaining incomplete tickets (preserving tickets whose `done-when` and anchors already hold on `HEAD`, and deleting obsolete uncompleted ticket files).
- Ends with `/implement docs/plans/<task>/<nn>-<slug>.md` for the first unblocked remaining ticket.

</details>

<details>
<summary><strong><code>/implement</code></strong> — Execute one plan, ticket, or handoff, verify, and run <code>review</code></summary>

Implement one plan, one ticket, or one handoff, run verification, and invoke read-only `review` — without committing.

**Entry points:**
```text
# Implement a single-session plan
/implement docs/plans/webhook-rate-limiting.md

# Implement one ticket from a multi-session plan
/implement docs/plans/webhook-rate-limiting/01-rate-limit-store.md

# Resume an interrupted slice from a handoff
/implement docs/plans/HANDOFF-webhook-rate-limiting.md

# Run in the same conversation right after /spec or /tickets (uses the plan/ticket in context)
/implement
```

**How it works:**
1. Reads the target (plus parent plan for a ticket, or linked plan/ticket for a handoff), anchors, and `CODING_STANDARDS.md`.
2. Completes any `Prerequisite` cleanup first (for `Session size: one` plans) and confirms existing checks stay green.
3. Follows the test seam (writes a failing automated test first when the seam is automated), implements only the slice in its smallest sharp form (no unrequested helpers, flags, or prose; reuses existing code), and runs slice verification.
4. Runs `review` in a fresh subagent (instructed to read `review/SKILL.md`) when available, or in-session from `git diff HEAD`, passing the slice's changed files, plan/ticket paths, and any recorded pre-existing failures.

**Stop gates & follow-up turns:**
- **Parent plan with `Session size: tickets`:** Stops and redirects to `docs/plans/<task>/` (or `/tickets`).
- **Unmet blockers:** Verifies each blocker's `done-when` and anchors on `HEAD`; stops if any blocker is missing or uncommitted.
- **Dirty anchors:** Stops if any anchor file is already dirty (unless listed in a resumed handoff).
- **Circuit breaker:** Stops immediately if codebase reality contradicts a settled premise, invariants/data contracts would be violated, or behavioral files outside `Anchors` need edits (mechanical non-behavioral wiring is allowed only on clean files and reported explicitly). Tells you to run `/handoff` if partial edits exist.
- **Unrecorded test failures:** Never runs `git stash` to test `HEAD` and never claims green; stops and reports unverified unless the failure is tagged `(pre-existing)` in a handoff or user-confirmed.
- **Follow-up fixes:** Never commits or edits after `review` in the same turn. When you confirm findings in a later turn, it applies only confirmed fixes, re-verifies, and re-runs `review` (passing the confirmed findings). Deletes a resumed handoff only once `review` returns no P0/P1 findings.

</details>

<details>
<summary><strong><code>/review</code></strong> — Universal read-only review (session, docs, files, or diffs) with Pass 0 minimalism and Red Team</summary>

Universal read-only review of session proposals, docs, files, or code diffs for existence necessity, minimal form, Red Team flaws, provable bugs, plan compliance, and `CODING_STANDARDS.md`. This is the only skill without `disable-model-invocation: true`, so `/implement`, `/refactor`, or a natural-language review request can invoke it.

**Entry points:**
```text
# Session-first: review the current session's latest proposal/output (plus git diff HEAD if edited)
/review

# Review a specific doc, file, or directory (no git diff required)
/review docs/plans/session-timeout.md
/review src/auth/session.ts

# Review a specific git range or commit
/review main..HEAD
/review HEAD~2..HEAD
```

**Scope resolution (first match):**
1. Caller-supplied file list (plus plan/ticket paths, pre-existing failures, accepted scope limitations, confirmed prior findings).
2. User-named target: reads full file(s) from disk for named files/docs/directories (plus `git diff HEAD -- <path>` if dirty), or reads the git diff for a named commit/range.
3. No argument (Session-first): reviews the current session's proposal/decision/plan/output (plus `git diff HEAD` and untracked task files if edited); in an empty session, falls back to uncommitted/untracked task files; stops and asks if both are empty (never `LGTM` on empty input).

Runs in a single zero-context fresh subagent when invoked directly in a parent session (no recursive re-dispatch when called by `/implement` or `/refactor`). Skips lockfiles and generated/binary assets unless requested.

**Passes & severity (silent-by-default — omits empty angles):**
- **Pass 0 — Necessity & Minimalism (Always):** Existence proof (what can be deleted outright?) + smallest sharp form for surviving elements (capped at P2 on code diffs to avoid blocking handoff cleanup).
- **Proposal / Doc Track (Additive):** Red Team (hidden assumptions, perverse incentives, 30-day pre-mortem, caller misuse, hidden coupling) + simpler counter-framing.
- **Code / Diff Track (Additive):** 6-angle Correctness + Red Team boundary attacks, Plan compliance, `CODING_STANDARDS.md` (`[blocking]` = P1), and Tests & internal-guard anti-slop checks.

- **P0 / P1:** Provable bugs, security/data issues, missed plan requirements, missing/tautological critical tests, `[blocking]` standards, or fatal proposal flaws — always include a concrete `Trace` (`Initial state -> Trigger -> file:line -> Failure` for code, or `Premise/State -> Trigger/Scenario -> Failure` for proposals/docs).
- **P2:** Non-breaking structural debt, Pass 0 code-diff simplifications, or non-blocking standards — reported and left in place.
- **Re-reviews:** Verifies each confirmed fix closes its original flaw and still reviews the full updated diff for new regressions.

</details>

<details>
<summary><strong><code>/refactor</code></strong> — Standalone hotspot discovery, cleanup, optimization, or rewrite prep</summary>

Standalone hotspot discovery, behavior-preserving cleanup, mechanical rename, benchmarked optimization, or characterization-test prep before a clean-room rewrite — without adding features or committing.

**Entry points & modes:**
```text
# Mode 0 — Target not specified: discover high-churn shallow modules via git history
/refactor
/refactor src/billing/

# Mode A (Cleanup) — Remove moving parts or deepen a module (writes 3-line Pain diagnosis first)
/refactor Clean up src/billing/invoice.ts

# Mode A (Mechanical rename) — Behavior- and structure-preserving rename
/refactor Rename fetchUser to loadAccount across src/auth/

# Mode A (Optimization) — Requires a repeatable baseline measurement; rolls back if not faster
/refactor Optimize JSON serialization in src/export/ using `npm run bench:export`

# Mode B (Clean-room rewrite prep) — Add green characterization tests before /spec
/refactor Prepare clean-room rewrite of src/legacy-parser/

# Resume an interrupted refactor from a handoff
/refactor docs/plans/HANDOFF-billing-cleanup.md
```

**Mode details & guardrails:**
- **Mode 0:** Uses `git log --no-merges` churn to focus on modules that change together often and ignore rarely-touched ugly code; checks whole-unit deletion candidates first, then proposes 1–3 deletion or module-deepening candidates with payoff/risk and waits.
- **Mode A (Cleanup):** Checks whole-unit deletion candidates (files, flags, modes, wrappers, layers) before structural refactors, reduces surviving code to its smallest sharp form, and writes a 3-line Pain diagnosis before editing. If the root cause lives outside target scope, stops and asks whether to expand scope, switch to `/spec`, or proceed locally.
- **Mode A (Optimization):** Stops before editing if no repeatable baseline exists. If post-edit numbers do not improve, undoes only the optimization edits, reports before/after numbers, and stops without calling `review`.
- **Mode B (Rewrite prep):** Confirms dropped compatibility and kept legacy quirks, adds passing characterization tests against the current implementation, runs `review` on the test files to catch tautological assertions, and once clean directs you to `/spec` (using `Do not transplant` and `Discarded`).
- Never adds features, edits dirty target paths without confirmation, or commits. Deletes a resumed handoff once `review` returns no P0/P1 findings.

</details>

<details>
<summary><strong><code>/debug</code></strong> — Reproduce and isolate root cause of an unknown bug before fixing</summary>

Systematically reproduce and isolate the root cause of an unknown bug before writing any fix.

**Entry points:**
```text
# Investigate a failing test, error message, or unexpected behavior
/debug Webhook retries occasionally duplicate charges under concurrent requests

# Investigate with a specific repro command or stack trace
/debug `pytest tests/test_sync.py -k test_reconnect` fails intermittently with KeyError

# Resume an investigation from a handoff
/debug docs/plans/HANDOFF-webhook-duplicate-charges.md
```

**How it works:**
1. **Reproduce:** Establishes the smallest repeatable reproduction (or narrows logs/inputs/state).
2. **Gather evidence:** Reads the failing path, callers, and recent `git log --no-merges --oneline -n 10`.
3. **Isolate:** Tests 1–3 falsifiable hypotheses (cheapest first) and records dead ends. If two consecutive checks fail to narrow the space, cleans up temporary logs and stops with **Inconclusive**.
4. **Clean up:** Removes only temporary diagnostic edits (never edits already-dirty files for logs; never runs `git checkout`/`git restore` on pre-existing dirty files; cleans up before any mid-debug `/handoff`).
5. **Depth & blast radius:** Classifies root cause as `Isolated mistake` or `Structural flaw` (searching for sibling sites when shared). Runs a read-only **Challenge pass (max 1)** in a fresh subagent if the proposed fix adds a guard/fallback/sync glue or took 2+ disproved hypotheses, testing for an upstream broken invariant.

**Guardrails & exit:**
- Never applies a fix in this turn, never commits, and never reads or outputs env files, credentials, or PII.
- Deletes a resumed handoff on confirmed root cause *only* if it lists no in-progress touched paths; otherwise keeps it untouched and warns you.
- Ends with `Run /spec to plan the fix` (for structural flaws or risky boundaries like auth, persistence, contracts, concurrency) or `Fix directly in chat and run /review`.

</details>

<details>
<summary><strong><code>/handoff</code></strong> — Save compact state to resume work in a fresh session</summary>

Write a compact (< 60 lines) state file (`docs/plans/HANDOFF-<kebab-case-task>.md`) so a fresh session can resume without carrying session bloat.

**Entry points:**
```text
# Save state mid-slice, mid-refactor, mid-debug, or before switching to /spec or /brainstorm
/handoff
/handoff webhook-rate-limiting
```

**What it writes:**
- **Objective** (one sentence + plan/ticket path), **Current State** (branch or detached SHA, ahead/behind, touched slice paths, verification status with `(pre-existing)` tags where known), **Dead Ends**, **Anchors**, **Settled this session**, **Next** (`implement`, `refactor`, `debug`, `spec`, or `brainstorm` + ordered remaining steps), and **Delete** reminder.
- When overwriting an existing handoff for the same task, preserves prior **Dead Ends** and `(pre-existing)` tags.
- Never reads or writes env files, credentials, PII, raw logs, or code dumps.
- Ends with the exact command to paste into a fresh session (e.g., `/implement docs/plans/HANDOFF-<task>.md`).

</details>

<details>
<summary><strong><code>/retro</code></strong> — Extract durable lessons into repo checks or <code>CODING_STANDARDS.md</code></summary>

Post-task retrospective that extracts durable lessons and routes mechanical mistakes to repo-local checks instead of prose bloat.

**Entry points:**
```text
# Run at the end of a completed task or tricky debug session
/retro

# Run in a fresh session by naming the commits or friction to analyze
/retro Review commits a1b2c3..d4e5f6 — we hit two cache-invalidation regressions
```

**How it works:**
- Extracts at most 3 high-signal friction items tied to concrete session moments (or reports **No lesson** — default is do nothing). Rejects typos, transient tooling glitches, and generic advice.
- Routes each surviving lesson in strict priority order, stopping at the first fit:
  1. **Existing check:** Wire or fix a missing/skipped/broken check.
  2. **New deterministic check:** Add the cheapest linter/analyzer/test check in existing tooling.
  3. **Judgement call:** Propose the smallest edit to repo-root `CODING_STANDARDS.md` (pruning obsolete rules first; marks `[blocking]` only when the session introduced a defect no check could catch).
  4. **Upstream skill suggestion:** Outputs proposed wording for this skill repo without modifying installed copies.

**Guardrails:**
- Never modifies installed skill packages or always-loaded instruction files.
- Waits for explicit user approval before editing any repo file, and runs any approved check update to confirm it passes on `HEAD`.

</details>

## Conventions

- **Git boundary:** Assumes a git repository. Start each new slice on clean target paths (except when resuming a `HANDOFF-*.md`) and commit after reviewing each slice so `HEAD` reflects completed blockers.
- **`docs/plans/`:** Stores plans, tickets, and temporary `HANDOFF-*.md` files. Add `docs/plans/` to `.gitignore` (or `.git/info/exclude`) if you do not want plans in git, or commit them as design records — both work. Delete or archive completed plans and ticket folders after merging so `docs/plans/` stays current.
- **Handoff lifecycle:** `HANDOFF-*.md` files are cleaned up automatically by the resuming skill once safe — `/implement` and `/refactor` delete them once `review` returns no P0/P1 findings; `/spec` deletes them if no in-progress touched paths exist (or updates `Next:` to `implement` on an in-place single-session revision); `/debug` deletes them on confirmed root cause only when no in-progress touched paths exist; `/brainstorm` stays read-only and reminds you to delete obsolete handoffs if skipping `/spec`.
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules marked `[blocking]` are scored as P1 by `/review`; other rules are P2.

## Quality & Verification

This repository treats skill prompts like production code — with automated CI invariants and a fixed blind-audit loop:

- **Automated lint & contract checks ([`scripts/check-skills.sh`](scripts/check-skills.sh)):** Runs on every push to `master` and pull request via [GitHub Actions](.github/workflows/check-skills.yml). Verifies word budgets (`<= 1000` words/skill, `<= 55` words/line), YAML frontmatter, `disable-model-invocation` policy, safe git idioms, bidirectional `HANDOFF-` contracts, fresh-subagent `review/SKILL.md` loading, and `README.md` link coverage.
- **26-scenario stress-test suite ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) & evaluation runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)):** Covers edge cases like session-first `/review`, pure-proposal Red Team + Pass 0 minimalism, mixed doc+code additive tracks, upstream two-stage minimalism, empty inputs, AI slop injection vs. legitimate boundary validation, dirty non-anchor wiring files, secret/raw-log isolation, circuit breakers with partial edits, multi-session refactor regressions, and mid-flight ticket re-slicing — paired with a minimal blind-audit loop.

```bash
# Run static checks locally
bash scripts/check-skills.sh
```

To run the full blind-audit regression loop with a coding agent, point it at [`tests/eval-runbook.md`](tests/eval-runbook.md).
