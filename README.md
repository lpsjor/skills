![lpsjor/skills](.github/social-preview.png)

# lpsjor/skills

[![Release](https://img.shields.io/github/v/release/lpsjor/skills)](https://github.com/lpsjor/skills/releases)
[![Check Skills](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml/badge.svg)](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Atomic, explicit-invocation **ADE (Agentic Development Environment)** workflow skills built around **Clean-Core First** -- keeping coding agents sharp without prompt bloat, chat hijacking, or AI slop.

Built on the open `SKILL.md` format for **Claude Code**, **Codex**, **Grok Build**, **Antigravity**, and any ADE or agent supporting `npx skills`.

## Install

Try `/review` standalone on your next PR or module audit (zero workflow lock-in), or install the full 7-skill pack. `/brainstorm`, `/spec`, `/implement`, `/debug`, and `/simplify` read `review/references/` (and `/simplify` shares `spec/references/`) and require the full pack; `/retro` has no cross-skill file dependencies and routes post-task lessons into repo checks:

```bash
# Try /review standalone first (zero workflow lock-in)
npx skills add lpsjor/skills --skill review

# Install the full 7-skill pack into the current project (required for all other skills)
npx skills add lpsjor/skills

# Install globally
npx skills add lpsjor/skills -g
```

## What It Looks Like

Run `/review` on an uncommitted diff, a branch range (`main..HEAD`), or a design proposal. It dispatches a zero-context read-only subagent, emits `Coverage`, separates `Defects (P1)`, `Advisory (P2)`, and `Challenges (max 3)` with `Sketch:` code, and requires concrete traces for every P1 finding:

```text
> /review main..HEAD

Coverage:
- Concurrency (src/webhooks/limiter.ts:42-47): non-atomic read+incr race found.
- Pass 0 (src/webhooks/RateLimitFactory.ts): single-impl factory and dual-mode limiter found.

Defects (P1):
[P1 | Correctness & Red Team] src/webhooks/limiter.ts:42 - Concurrent requests
bypass the per-IP cap because check-then-increment is not atomic across await.
Trace: count=99 (limit=100) -> two requests arrive concurrently -> limiter.ts:42
reads 99 before either awaits store.incr() -> both pass, allowing 101+.
Fix: use atomic store.incrWithTtl(ip) and check the returned count.

Advisory (P2):
[P2 | Pass 0] src/webhooks/RateLimitFactory.ts - Single-implementation factory
wraps one constructor with no second backend.

Challenges:
1. [vs. plan] Dual-mode limiter.
   - Flaw: Duplicate sync/async state paths for one async caller.
   - Instead: Keep async-only limiter; removes 2 wrappers and 1 adapter test suite (internal callers only).
   - Sketch:
       export const allow = (store: Store, ip: string, limit: number, ttl: number) =>
         store.incrWithTtl(ip, ttl).then((count) => count <= limit);
   - Verify: npm test -- webhooks/limiter.test.ts
   - Skip: Ongoing dual-mode drift across future store changes.

Audit Scope: main..HEAD reviewed via fresh subagent (Pass 0, Code / Diff); 0 unsupported findings dropped.
```

## Why This Pack

| Common failure mode | How `lpsjor/skills` handles it |
| --- | --- |
| **Prompt bloat gets ignored** | Every skill stays under 1000 words, `<= 35` words/line, `<= 1` parenthetical/line, and `<= 10` `MUST`/skill, with tiered `references/` and concise evidence-backed summaries enforced in CI. |
| **Skills hijack normal chat** | All 7 skills set `disable-model-invocation: true` -- zero ambient trigger noise and zero hidden cross-skill invocations. |
| **AI slop & over-abstraction** | `/spec` runs Blind Draft, Premise Red Team, Clean-Core First, a Banned-by-default list, and a visible Surface Budget; `/simplify` runs Blind Draft and writes Clean-Core `docs/plans/` redesigns without touching code; `/review` backs top Challenges with concrete `Sketch:` code. |
| **Silent scope & contract drift** | `HEAD` is the single source of truth; `/implement` executes one slice on the current branch, stops on unmet blockers, dirty anchors, underspecified tie-breaks, and circuit breakers, runs deterministic `git status` scope checks against **Anchors**, and commits strictly scoped files without auto-chaining. |
| **Monolithic agents waste tokens or skip oversight** | Atomic single-role skills stop cleanly at disk/git boundaries, letting an ADE orchestrator route reasoning-heavy stages (`/brainstorm`, `/spec`, `/review`, `/debug`) to frontier models and tightly scoped `/implement` slices to faster models while preserving human gates. |
| **Untested prompt drift** | [`tests/check-skills.sh`](tests/check-skills.sh) enforces contracts and budgets in GitHub Actions, backed by adversarial regression scenarios ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) and a blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)). |

## Workflow & ADE Orchestration

Each skill is **atomic and stops at its own boundary** (no automatic cross-skill chaining). A human or an **ADE orchestrator** decides which skill and model tier to dispatch next:

```mermaid
flowchart LR
    B["/brainstorm"] -. optional .-> S["/spec (docs/plans/)"]
    Y["/simplify (docs/plans/)"] -. plan / tickets .-> V["/review (read-only)"]
    S -. plan / tickets .-> V
    V -. approved plan .-> I["/implement (1 slice + commit)"]
    I -. commit .-> V
    V -. P1 fix .-> I
    D["/debug (origin fix + commit)"] -. commit .-> V
    D -. design change .-> S
    V -. optional .-> R["/retro"]
```

- **Small ad-hoc edits:** Edit in normal chat, then run `/review`.
- **Planned feature or fix:** `/brainstorm` (optional, read-only) -> `/spec` (Settle, Surface Budget, write plan and slice `tickets` if needed, self-check, then stop) -> `/review` (optional external plan audit on another model) -> `/implement` (execute 1 plan or ticket slice on the current branch, verify, commit, and stop) -> `/review` (inspect the commit; dispatch `/implement` again if `P1` findings need fixing) -> `/retro` (optional).
- **Root-cause debugging:** `/debug` (repro first, trace symptom to origin, origin + sibling fix, regression test, scoped commit, and stop) -> `/review` (external audit on `HEAD`).
- **Cleaning, optimizing, or simplifying modules/docs:** `/simplify` (Mode 0 churn hotspots; First-Principles Diagnosis classifying `preserving`, `breaking-internal`, or `breaking-external` -> writes `docs/plans/<task>.md` without editing code, and stops) -> `/review` (optional external plan audit) -> `/implement` -> `/review`.

### ADE Model-Tier Routing

Because every handoff lives on disk (`docs/plans/`, `HEAD`, and structured summaries) with zero cross-skill invocations, an ADE workflow can assign different models per stage without losing discipline:

- **Frontier reasoning tier (`/brainstorm`, `/spec`, `/simplify`, `/review`, `/debug`):** Architecture, hotspot/simplification planning, premise red-teaming, root-cause tracing, and zero-context external audits on a separate model.
- **Fast execution tier (`/implement`):** Tightly scoped plan/ticket execution (including simplification plans) backed by deterministic verification.
- **Safe automation vs. human gates:** Automate `plan -> review -> implement -> review -> confirmed P1 fix` loops across different models in your ADE, while keeping hard human stops on premise pushbacks, external contract breaks, `breaking-internal` redesigns, `[vs. plan]` Challenges, and Circuit Breakers.

### Quickstart

```text
# 1. Settle design, Surface Budget, and invariants -> writes plan (and tickets if multi-slice) and stops
/spec Add per-IP rate limiting to the webhook endpoint

# 2. (Optional) Audit the written plan on another model
/review docs/plans/webhook-rate-limiting.md

# 3. Execute one plan or ticket slice on the current branch -> verifies, commits, and stops
/implement docs/plans/webhook-rate-limiting.md

# 4. Audit the commit in a clean read-only review
/review HEAD

# 5. Optionally route durable post-task lessons into deterministic repo checks
/retro
```

## Skills Overview

Read any `SKILL.md` directly for exact entry points, stop gates, and contracts:

| Skill | Purpose | Writes |
| --- | --- | --- |
| [`/brainstorm`](skills/brainstorm/SKILL.md) | Blind Draft and Clean-Core directions (single surviving direction or 2-3 options with `Kills`/`Reversibility` and Delete-First MVP) | Read-only |
| [`/simplify`](skills/simplify/SKILL.md) | Hotspot discovery, Blind Draft, Chesterton's Fence, and Clean-Core simplification plans written to `docs/plans/` (zero code edits) | `docs/plans/<task>.md` (+ tickets) |
| [`/spec`](skills/spec/SKILL.md) | Blind Draft, Premise Red Team, Banned-by-default list, Surface Budget, ticket slicing (`01-*.md`), and deterministic self-check | `docs/plans/<task>.md` (+ tickets) |
| [`/implement`](skills/implement/SKILL.md) | Execute one plan or ticket slice on the current branch with verification, Plan Conformance, and scoped commit (no auto-review or plan deletion) | Code / docs / tests + commit |
| [`/debug`](skills/debug/SKILL.md) | Symptom-driven root-cause investigation, origin + sibling fix, regression test, and scoped commit (no auto-review) | Code / tests + commit |
| [`/review`](skills/review/SKILL.md) | Universal read-only Principal-Engineer audit (Blind Draft, `Coverage`, `Defects`, `Advisory`, ranked `Challenges` with `Sketch:`) | Read-only |
| [`/retro`](skills/retro/SKILL.md) | Route durable post-task lessons into deterministic repo checks or `CODING_STANDARDS.md` with safe `/tmp` fail-then-pass proof | Checks / `CODING_STANDARDS.md` + commit |

Progressive references live under [`skills/review/references/`](skills/review/references/) (`slop-catalog.md`, `lenses.md`, `gold-examples.md`) and [`skills/spec/references/`](skills/spec/references/) (`plan-template.md`, `ticket-slicing.md`).

## When NOT to Use This Pack

- **You want zero-oversight autonomous swarms:** These skills stop whenever a genuine human decision is required (subjective design branches, `breaking-internal` redesign plans, external contract breaks, contradicting `[vs. plan]` Challenges, Circuit Breakers, or unresolved `P1` after 2 rounds).
- **You want always-on persona prompts or framework tutorials:** Every skill is language-agnostic and dormant until explicitly invoked via `/<skill>`.
- **You are doing a 5-line trivial edit:** Just do it in normal chat. Use `/review` afterward if you want a second pair of eyes.

## Conventions

- **Git boundary:** Assumes a git repository. `/implement`, `/debug`, and `/retro` commit strictly their touched files on the current branch without touching unrelated dirty baseline files or creating new branches/worktrees unless explicitly instructed.
- **`docs/plans/`:** Temporary execution scratchpad. Plans and ticket folders stay intact after `/implement` commits so external `/review` and any `P1` fix round can inspect them; delete them once review passes.
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules tagged `[blocking]` score as P1 in `/review`; other rules score as P2.

## Quality & Verification

Skill prompts in this repo are tested and linted like code:

- **Static CI checks ([`tests/check-skills.sh`](tests/check-skills.sh)):** Runs on every push and PR via [GitHub Actions](.github/workflows/check-skills.yml). Enforces budgets (`<= 1000` words/skill, `<= 800` words/ref, `<= 3` refs/skill, `<= 35` words/line, `<= 25` words/table cell, `<= 1` parenthetical/line, `<= 10` `MUST`/skill), human-readable closing summaries, valid `references/` links, YAML frontmatter, uniform `disable-model-invocation: true`, safe git idioms, zero `HANDOFF-` or `/handoff` references, zero cross-skill `SKILL.md` references, and README link coverage.
- **Regression suite ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) & blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)):** Adversarial edge cases covering `/spec` anti-slop gates, `/simplify` Simplification Plans, `/review` Defects vs. Challenges, session-first `/review`, boundary validation, circuit breakers, and mid-flight ticket re-slicing.
- **Behavioral fixture eval ([`tests/eval/`](tests/eval/)) & scoreboard ([`tests/eval/baseline.md`](tests/eval/baseline.md)):** Isolated Python git-repo fixtures with deterministic AST/hidden-test scoring and rubric judging across all core workflows.

```bash
# Run static checks and fixture selftests locally
bash tests/check-skills.sh
bash tests/eval/selftest.sh
```

To run the blind-audit regression loop with a coding agent, point it at [`tests/eval-runbook.md`](tests/eval-runbook.md).

## Stay Updated & Contribute

- **Track updates without noise:** Click **Watch -> Custom -> Releases** to get notified only on tagged SemVer releases (e.g., `v1.1.1`).
- **Found a prompt failure or edge case?** Open a [Prompt Regression issue](../../issues/new/choose) with the scenario so we can add it to [`tests/stress-scenarios.md`](tests/stress-scenarios.md), or start a [Discussion](../../discussions).
