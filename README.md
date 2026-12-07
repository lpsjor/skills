# Dev Skills

[![Release](https://img.shields.io/github/v/release/lpsjor/skills)](https://github.com/lpsjor/skills/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Minimal, language-agnostic agent skills for daily software development — `brainstorm`, `spec`, `tickets`, `implement`, read-only `review`, `debug`, `refactor`, `handoff`, and `retro` without prompt bloat.

Built on the open `SKILL.md` format for coding agents such as Claude Code, Codex, Cursor, Gemini CLI, and others.

## Why This Pack

- **Compact by design:** Every skill stays under 1000 words with short, scannable bullets and explicit `Hard Rules` or `Stop Gates` — no bloated prompts, higher LLM adherence.
- **Explicit invocation:** 8 of 9 skills set `disable-model-invocation: true` so they run only when you type `/<skill>` and never hijack normal chat. Only `/review` omits it so `/implement`, `/refactor`, or a diff-review request can invoke it.
- **Independent guardrails:** `/debug` isolates root cause before editing; `/review` runs read-only (in a fresh subagent when available); `/implement` stops on circuit breakers instead of hacking around broken invariants.
- **Git `HEAD` as single source of truth:** Plans and tickets live in `docs/plans/`, while `HEAD` remains the only record of completed blockers — no stale status fields in markdown.

## Install

```bash
# Install all skills into the current project
npx skills add lpsjor/skills

# Install globally
npx skills add lpsjor/skills -g

# Install a single skill
npx skills add lpsjor/skills --skill review
```

## Workflow

```text
/brainstorm --> /spec --> /tickets --> /implement (+ /review) --> commit --> /retro
                                           |
                                    (mid-slice break)
                                           v
                                       /handoff
```

- **Small ad-hoc edits:** Do them directly in normal chat, then run `/review` if needed.
- **Planned work:** `/brainstorm` (optional) -> `/spec` -> `/tickets` (if multi-session) -> `/implement` (runs `/review`) -> commit -> `/retro` (optional).
- **Unknown-cause bug:** `/debug` (isolate root cause) -> fix directly + `/review` (small fix) or `/spec` -> `/implement` (complex fix).
- **Standalone cleanup / optimization:** `/refactor` (runs `/review`) -> commit.
- **Large clean-room rewrite:** `/refactor` (Mode B: green characterization tests) -> commit -> `/spec` -> `/tickets` (if needed) -> `/implement`.
- **Mid-slice session break:** `/handoff` -> open a fresh session with the printed command.

## Skills

| Skill | Purpose | Writes |
| --- | --- | --- |
| [`/brainstorm`](skills/brainstorm/SKILL.md) | Diverge on directions or discard an incumbent plan | Nothing (read-only) |
| [`/spec`](skills/spec/SKILL.md) | Converge on a direction and write an executable plan | `docs/plans/<task>.md` |
| [`/tickets`](skills/tickets/SKILL.md) | Split a multi-session plan into vertical slices | `docs/plans/<task>/NN-*.md` |
| [`/implement`](skills/implement/SKILL.md) | Execute one plan, ticket, or handoff, verify, and run `review` | Code / tests |
| [`/review`](skills/review/SKILL.md) | Read-only diff review for bugs, plan compliance, and standards | Nothing (read-only) |
| [`/refactor`](skills/refactor/SKILL.md) | Standalone hotspot discovery, cleanup, optimization, or rewrite test prep | Code / tests |
| [`/debug`](skills/debug/SKILL.md) | Reproduce and isolate root cause of an unknown bug before fixing | Nothing (deletes resumed handoff once confirmed) |
| [`/handoff`](skills/handoff/SKILL.md) | Save compact state to resume an in-progress slice in a fresh session | `docs/plans/HANDOFF-*.md` |
| [`/retro`](skills/retro/SKILL.md) | Extract durable lessons into repo checks or `CODING_STANDARDS.md` | Checks / `CODING_STANDARDS.md` |

## Quickstart

```text
# 1. Converge on the design and write an execution plan
/spec Add per-IP rate limiting to the webhook endpoint

# 2. In a fresh session, implement the plan, verify, and run read-only review
/implement docs/plans/webhook-rate-limiting.md

# 3. Review the findings, commit, and optionally extract durable lessons
/retro
```

## Conventions

- **Git boundary:** Assumes a git repository. Start each new slice on clean target paths (except when resuming a `HANDOFF-*.md`) and commit after reviewing each slice so `HEAD` reflects completed blockers.
- **`docs/plans/`:** Stores plans, tickets, and temporary `HANDOFF-*.md` files. Add `docs/plans/` to `.gitignore` (or `.git/info/exclude`) if you do not want plans in git, or commit them as design records — both work. `HANDOFF-*.md` files are deleted automatically once the resumed slice finishes cleanly; delete or archive completed plans and ticket folders after merging so `docs/plans/` stays current.
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules marked `[blocking]` are scored as P1 by `/review`; other rules are P2.
