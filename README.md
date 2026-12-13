![lpsjor/skills](.github/social-preview.png)

# lpsjor/skills

[![Release](https://img.shields.io/github/v/release/lpsjor/skills)](https://github.com/lpsjor/skills/releases)
[![Check Skills](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml/badge.svg)](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Disciplined, explicit-invocation dev skills built around **Clean-Core First** -- keeping coding agents sharp without prompt bloat, chat hijacking, or AI slop.

Built on the open `SKILL.md` format for **Claude Code**, **Codex**, **Grok Build**, **Antigravity**, and any agent supporting `npx skills`.

## Install

Start with one standalone skill on your next PR or module audit, or install the full 8-skill pack:

```bash
# Try one skill first (zero workflow lock-in)
npx skills add lpsjor/skills --skill review

# Install all 8 skills into the current project
npx skills add lpsjor/skills

# Install globally
npx skills add lpsjor/skills -g
```

## What It Looks Like

Run `/review` on an uncommitted diff, a branch range (`main..HEAD`), or a design proposal. It dispatches a zero-context read-only subagent, separates `Defects (P1)`, `Advisory (P2)`, and `Challenges (max 3)`, and requires concrete traces for every P1 finding:

```text
> /review main..HEAD

Tracks run: Pass 0, Code / Diff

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
   - Flaw: Sync + async limiter modes duplicate state paths for one caller.
   - Instead: Keep async-only limiter; removes 2 wrappers and 1 adapter test suite (internal callers only).
   - Skip: Ongoing dual-mode drift across future store changes.
```

## Why This Pack

| Common failure mode | How `lpsjor/skills` handles it |
| --- | --- |
| **Prompt bloat gets ignored** | Every skill stays under 800 words, `<= 35` words/line, `<= 1` parenthetical/line, and `<= 6` `MUST`/skill, with progressive `references/` and evidence-bound `Gates:` ledgers enforced in CI. |
| **Skills hijack normal chat** | 7 of 8 skills set `disable-model-invocation: true` -- zero ambient trigger noise. Only `/review` is model-invocable so `/spec`, `/implement`, `/simplify`, and `/debug` can call it. |
| **AI slop & over-abstraction** | `/spec` runs Blind Draft, Premise Red Team, Clean-Core First, a Banned-by-default list, a visible Surface Budget, and fresh-subagent `/review` for code or doc plans; `/simplify` runs Blind Draft and two-phase Clean-Core redesigns with `--numstat` proof; `/review` backs top Challenges with concrete `Sketch:` code. |
| **Silent scope & contract drift** | `HEAD` is the single source of truth; `/implement` stops on underspecified behavior or circuit breakers, runs deterministic `git status` scope checks against **Anchors**, and maps each in-slice Acceptance Example to its test or reader task; `/simplify` `preserving` mode keeps existing behavior and public interfaces. |
| **Untested prompt drift** | [`tests/check-skills.sh`](tests/check-skills.sh) enforces contracts and budgets in GitHub Actions, backed by adversarial regression scenarios ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) and a blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)). |

## Workflow

```mermaid
flowchart LR
    B["/brainstorm"] --> S["/spec + /review"]
    Y["/simplify + /review"] -. large / external .-> S
    Y --> C["git commit"]
    S --> T["/tickets"]
    T --> I["/implement + /review"]
    S --> I
    I --> C
    D["/debug + /review"] --> C
    D -. design change .-> S
    C --> R["/retro"]
```

- **Small ad-hoc edits:** Edit in normal chat, then run `/review`.
- **Planned feature or fix:** `/brainstorm` (optional) -> `/spec` (with Grill, Surface Budget, and `/review`) -> `/tickets` (if multi-session) -> `/implement` (auto-runs `/review`) -> commit -> `/retro` (optional).
- **Root-cause debugging:** `/debug` (repro first, trace symptom to origin, falsifiable hypotheses, origin + sibling fix, regression test, and `/review`; routes design changes to `/spec`).
- **Cleaning, optimizing, or simplifying modules/docs:** `/simplify` (Mode 0 churn hotspots; Phase 1 classifies `preserving` fast-lane cleanup/rename/optimization vs. `breaking-internal` Clean-Core redesign vs. `/spec` for external breaks -> Phase 2 execute and `/review`).

### Quickstart

```text
# 1. Converge on a Clean-Core design, Surface Budget, and invariants -> writes docs/plans/webhook-rate-limiting.md
/spec Add per-IP rate limiting to the webhook endpoint

# 2. In a fresh session, implement the slice, verify, and run read-only /review (never commits)
/implement docs/plans/webhook-rate-limiting.md

# 3. Review findings, commit, and optionally route durable lessons into repo checks
/retro
```

## Skills Overview

Read any `SKILL.md` directly for exact entry points, stop gates, and contracts:

| Skill | Purpose | Writes |
| --- | --- | --- |
| [`/brainstorm`](skills/brainstorm/SKILL.md) | Blind Draft and Clean-Core directions (single surviving direction or 2-3 options with `Kills`/`Reversibility` and Delete-First MVP) | Read-only |
| [`/simplify`](skills/simplify/SKILL.md) | Hotspot discovery, Blind Draft, preserving cleanup/rename/optimization, and Clean-Core redesign with `--numstat` proof and `/review` | Code / docs / tests |
| [`/spec`](skills/spec/SKILL.md) | Blind Draft, Premise Red Team, Banned-by-default list, Surface Budget, and fresh-subagent `/review` for code or doc plans | `docs/plans/<task>.md` |
| [`/tickets`](skills/tickets/SKILL.md) | Split a multi-session plan into vertical DAG slices | `docs/plans/<task>/NN-*.md` |
| [`/implement`](skills/implement/SKILL.md) | Execute one code or doc plan/ticket faithfully with ambiguity stops, deterministic scope checks, and fresh-subagent `/review` | Code / docs / tests |
| [`/debug`](skills/debug/SKILL.md) | Symptom-driven root-cause investigation, origin + sibling fix, regression test, and `/review` | Code / tests |
| [`/review`](skills/review/SKILL.md) | Universal read-only Principal-Engineer audit (Blind Draft, `Coverage`, `Defects`, `Advisory`, ranked `Challenges` with `Sketch:`) | Read-only |
| [`/retro`](skills/retro/SKILL.md) | Route durable post-task lessons into deterministic repo checks or `CODING_STANDARDS.md` | Checks / `CODING_STANDARDS.md` (after approval) |

Progressive references live under [`skills/review/references/`](skills/review/references/) (`slop-catalog.md`, `lenses.md`, `gold-examples.md`), [`skills/spec/references/plan-template.md`](skills/spec/references/plan-template.md), and [`skills/simplify/references/modes.md`](skills/simplify/references/modes.md).

## When NOT to Use This Pack

- **You want autonomous overnight swarms or auto-committing agents:** These skills are strictly human-in-the-loop. They never `git commit`, never `git checkout` behind your back, and stop at explicit circuit breakers.
- **You want always-on persona prompts or framework tutorials:** Every skill is language-agnostic and dormant until explicitly invoked via `/<skill>`.
- **You are doing a 5-line trivial edit:** Just do it in normal chat. Use `/review` afterward if you want a second pair of eyes.

## Conventions

- **Git boundary:** Assumes a git repository. Start each new slice on clean target paths and commit after review so `HEAD` tracks completed blockers.
- **`docs/plans/`:** Holds plans and tickets. Either `.gitignore` it or commit plans as design records -- both work.
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules tagged `[blocking]` score as P1 in `/review`; other rules score as P2.

## Quality & Verification

Skill prompts in this repo are tested and linted like code:

- **Static CI checks ([`tests/check-skills.sh`](tests/check-skills.sh)):** Runs on every push and PR via [GitHub Actions](.github/workflows/check-skills.yml). Enforces budgets (`<= 800` words/skill, `<= 800` words/ref, `<= 3` refs/skill, `<= 35` words/line, `<= 25` words/table cell, `<= 1` parenthetical/line, `<= 6` `MUST`/skill), `Gates:` ledgers, valid `references/` links, YAML frontmatter, `disable-model-invocation` policy, safe git idioms, zero `HANDOFF-` or `/handoff` references, fresh-subagent `review/SKILL.md` loading, and README link coverage.
- **Regression suite ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) & blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)):** Adversarial edge cases covering `/spec` anti-slop gates, `/simplify` Cut Lists, `/review` Defects vs. Challenges, session-first `/review`, boundary validation, circuit breakers, and mid-flight ticket re-slicing.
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
