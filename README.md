# Dev Skills

Language- and project-agnostic agent skills for daily software development.

## Install

```bash
npx skills add lpsjor/skills
```

## Skills

| Skill | Purpose | Writes |
| --- | --- | --- |
| `/brainstorm` | Diverge on directions or discard an incumbent plan | Nothing (read-only) |
| `/spec` | Converge on a direction and write an executable plan | `docs/plans/<task>.md` |
| `/tickets` | Split a multi-session plan into vertical slices | `docs/plans/<task>/NN-*.md` |
| `/implement` | Execute one plan, ticket, or handoff, verify, and run `review` | Code / tests |
| `/review` | Read-only diff review for bugs, plan compliance, and standards | Nothing (read-only) |
| `/refactor` | Standalone hotspot discovery, cleanup, optimization, or rewrite test prep | Code / tests |
| `/debug` | Reproduce and isolate root cause of an unknown bug before fixing | Nothing (diagnostic only) |
| `/handoff` | Save compact state to resume an in-progress slice in a fresh session | `docs/plans/HANDOFF-*.md` |
| `/retro` | Extract durable lessons into repo checks or `CODING_STANDARDS.md` | Checks / `CODING_STANDARDS.md` |

## Workflow

- **Small ad-hoc edits:** Do them directly in normal chat, then run `/review` if needed.
- **Planned work:** `/brainstorm` (optional) -> `/spec` -> `/tickets` (if multi-session) -> `/implement` (runs `/review`) -> commit -> `/retro` (optional).
- **Unknown-cause bug:** `/debug` (isolate root cause) -> fix directly + `/review` (small fix) or `/spec` -> `/implement` (complex fix).
- **Standalone cleanup / optimization:** `/refactor` (runs `/review`) -> commit.
- **Large clean-room rewrite:** `/refactor` (Mode B: green characterization tests) -> commit -> `/spec` -> `/tickets` (if needed) -> `/implement`.
- **Mid-slice session break:** `/handoff` -> open a fresh session with the printed command.

## Conventions

- **Git boundary:** Assumes a git repository. Start each new slice on clean target paths (except when resuming a `HANDOFF-*.md`) and commit after reviewing each slice so `HEAD` reflects completed blockers.
- **`docs/plans/`:** Stores plans, tickets, and temporary `HANDOFF-*.md` files. Add `docs/plans/` to `.gitignore` (or `.git/info/exclude`) if you do not want plans in git, or commit them as design records — both work. `HANDOFF-*.md` files are deleted automatically once the resumed slice finishes cleanly; delete or archive completed plans and ticket folders after merging so `docs/plans/` stays current.
- **`CODING_STANDARDS.md`:** Optional repo-root file for non-lintable judgement calls added via `/retro`. Rules marked `[blocking]` are scored as P1 by `/review`; other rules are P2.
