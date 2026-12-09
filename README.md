![lpsjor/skills](.github/social-preview.png)

# lpsjor/skills

[![Release](https://img.shields.io/github/v/release/lpsjor/skills)](https://github.com/lpsjor/skills/releases)
[![Check Skills](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml/badge.svg)](https://github.com/lpsjor/skills/actions/workflows/check-skills.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Disciplined, explicit-invocation dev skills that keep coding agents sharp -- without prompt bloat, chat hijacking, or silent scope drift.

Built on the open `SKILL.md` format for **Claude Code**, **Codex**, **Grok Build**, **Antigravity**, and any agent supporting `npx skills`.

## Install

Start with one standalone skill on your next PR or bug, or install the full 9-skill pack:

```bash
# Try one skill first (zero workflow lock-in)
npx skills add lpsjor/skills --skill review

# Install all 9 skills into the current project
npx skills add lpsjor/skills

# Install globally
npx skills add lpsjor/skills -g
```

## What It Looks Like

Run `/review` on an uncommitted diff, a branch range (`main..HEAD`), or a design proposal. It dispatches a zero-context read-only subagent, strips filler, and requires concrete traces for every P0/P1 finding:

```text
> /review main..HEAD

Tracks run: Pass 0, Code / Diff

[P1 | Correctness & Red Team] src/webhooks/limiter.ts:42 - Concurrent requests
bypass the per-IP cap because check-then-increment is not atomic across await.
Trace: count=99 (limit=100) -> two requests arrive concurrently -> limiter.ts:42
reads 99 before either awaits store.incr() -> both pass, allowing 101+.
Fix: use atomic store.incrWithTtl(ip) and check the returned count.

[P2 | Pass 0] src/webhooks/RateLimitFactory.ts - Single-implementation factory
wraps one constructor with no second backend. Delete the factory and instantiate
RedisRateLimiter directly at the router boundary.
```

## Why This Pack

| Common failure mode | How `lpsjor/skills` handles it |
| --- | --- |
| **Prompt bloat gets ignored** | Every skill stays under 1,000 words (`4,825` words total across all 9) and under 55 words per prose line, written in ASD-STE100 + RFC 2119 (`MUST`/`MUST NOT`) and enforced in CI. |
| **Skills hijack normal chat** | 8 of 9 skills set `disable-model-invocation: true` -- zero ambient trigger noise. Only `/review` is model-invocable so `/implement` and `/refactor` can call it. |
| **Blind edits & AI slop** | `/debug` isolates root cause before editing; `/review` runs read-only in a fresh subagent with Pass 0 minimalism and anti-slop checks; `/implement` stops on circuit breakers instead of hacking around broken invariants. |
| **Stale markdown checklists** | `HEAD` is the single source of truth for completed work. Mid-work session breaks use a compact (`< 60` line) `/handoff` file that auto-deletes once clean. |
| **Untested prompt drift** | [`scripts/check-skills.sh`](scripts/check-skills.sh) enforces contracts and budgets in GitHub Actions, backed by 26 regression scenarios ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) and a blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)). |

## Workflow

```mermaid
flowchart LR
    B["/brainstorm"] --> S["/spec"]
    S --> T["/tickets"]
    T --> I["/implement + /review"]
    S --> I
    I --> C["git commit"]
    C --> R["/retro"]
    I -. session break .-> H["/handoff"]
    H -. resume .-> I
    H -. pivot .-> S
    H -. isolate .-> D["/debug"]
    H -. cleanup .-> F["/refactor"]
```

- **Small ad-hoc edits:** Edit in normal chat, then run `/review`.
- **Planned feature or fix:** `/brainstorm` (optional) -> `/spec` -> `/tickets` (if multi-session) -> `/implement` (auto-runs `/review`) -> commit -> `/retro` (optional).
- **Unknown-cause bug:** `/debug` (reproduce & isolate) -> fix directly + `/review`, or `/spec` -> `/implement` for structural flaws.
- **Cleanup, optimization, or rewrite prep:** `/refactor` (Mode 0 churn hotspots, Mode A cleanup/rename/benchmarked optimization, or Mode B characterization tests before `/spec`).
- **Mid-work session break:** `/handoff` -> paste the printed resume command into a fresh session.

### Quickstart

```text
# 1. Converge on design, test seam, and invariants -> writes docs/plans/webhook-rate-limiting.md
/spec Add per-IP rate limiting to the webhook endpoint

# 2. In a fresh session, implement the slice, verify, and run read-only /review (never commits)
/implement docs/plans/webhook-rate-limiting.md

# 3. Review findings, commit, and optionally route durable lessons into repo checks
/retro
```

## Skills Overview

Read any `SKILL.md` directly for exact entry points, stop gates, and contracts:

| Skill | Words | Purpose | Writes | Resumes `HANDOFF-` |
| --- | ---: | --- | --- | --- |
| [`/brainstorm`](skills/brainstorm/SKILL.md) | 230 | Diverge on directions or discard an incumbent plan (includes a Delete-First / Minimal MVP option) | Read-only | Yes |
| [`/spec`](skills/spec/SKILL.md) | 703 | Converge on a direction, apply two-stage minimalism, and write an executable plan (with Challenge pass on risky changes) | `docs/plans/<task>.md` | Yes |
| [`/tickets`](skills/tickets/SKILL.md) | 310 | Split a multi-session plan into vertical DAG slices | `docs/plans/<task>/NN-*.md` | No |
| [`/implement`](skills/implement/SKILL.md) | 694 | Execute one plan, ticket, or handoff, verify, and run fresh-subagent `/review` | Code / tests (auto-cleans handoff) | Yes |
| [`/review`](skills/review/SKILL.md) | 918 | Universal read-only audit (session proposals, docs, files, or diffs) with Pass 0 minimalism and Red Team | Read-only | No |
| [`/refactor`](skills/refactor/SKILL.md) | 778 | Git-churn hotspot discovery, cleanup, mechanical rename, benchmarked optimization, or rewrite characterization tests | Code / tests (auto-cleans handoff) | Yes |
| [`/debug`](skills/debug/SKILL.md) | 548 | Reproduce and isolate root cause of an unknown bug via falsifiable hypotheses before fixing | Read-only (cleans temp logs) | Yes |
| [`/handoff`](skills/handoff/SKILL.md) | 242 | Save compact (`< 60` line) state to resume cleanly in a fresh session | `docs/plans/HANDOFF-<task>.md` | Overwrites |
| [`/retro`](skills/retro/SKILL.md) | 402 | Route durable post-task lessons into deterministic repo checks or `CODING_STANDARDS.md` | Checks / `CODING_STANDARDS.md` (after approval) | No |

## When NOT to Use This Pack

- **You want autonomous overnight swarms or auto-committing agents:** These skills are strictly human-in-the-loop. They never `git commit`, never `git checkout` behind your back, and stop at explicit circuit breakers.
- **You want always-on persona prompts or framework tutorials:** Every skill is language-agnostic and dormant until explicitly invoked via `/<skill>`.
- **You are doing a 5-line trivial edit:** Just do it in normal chat. Use `/review` afterward if you want a second pair of eyes.

## Conventions

- **Git boundary:** Assumes a git repository. Start each new slice on clean target paths (except when resuming a `HANDOFF-*.md`) and commit after review so `HEAD` tracks completed blockers.
- **`docs/plans/`:** Holds plans, tickets, and temporary `HANDOFF-*.md` files. Either `.gitignore` it or commit plans as design records -- both work.
- **Automatic handoff cleanup:** Resuming skills delete `HANDOFF-*.md` once safe (`/implement` and `/refactor` after clean `/review`; `/spec` and `/debug` when no in-progress touched paths remain).
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules tagged `[blocking]` score as P1 in `/review`; other rules score as P2.

## Quality & Verification

Skill prompts in this repo are tested and linted like code:

- **Static CI checks ([`scripts/check-skills.sh`](scripts/check-skills.sh)):** Runs on every push and PR via [GitHub Actions](.github/workflows/check-skills.yml). Enforces word budgets (`<= 1000` words/skill, `<= 55` words/line), YAML frontmatter, `disable-model-invocation` policy, safe git idioms, bidirectional `HANDOFF-` contracts, fresh-subagent `review/SKILL.md` loading, and README link coverage.
- **Regression suite ([`tests/stress-scenarios.md`](tests/stress-scenarios.md)) & blind-audit runbook ([`tests/eval-runbook.md`](tests/eval-runbook.md)):** 26 adversarial edge cases covering session-first `/review`, pure-proposal Red Team, AI slop vs. boundary validation, secret/raw-log isolation, circuit breakers with partial edits, and mid-flight ticket re-slicing.

```bash
# Run static checks locally
bash scripts/check-skills.sh
```

To run the blind-audit regression loop with a coding agent, point it at [`tests/eval-runbook.md`](tests/eval-runbook.md).

## Stay Updated & Contribute

- **Track updates without noise:** Click **Watch -> Custom -> Releases** to get notified only on tagged SemVer releases (e.g., `v1.1.1`).
- **Found a prompt failure or edge case?** Open a [Prompt Regression issue](../../issues/new/choose) with the scenario so we can add it to [`tests/stress-scenarios.md`](tests/stress-scenarios.md), or start a [Discussion](../../discussions).
