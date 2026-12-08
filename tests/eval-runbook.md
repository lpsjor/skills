# Skills Evaluation Runbook

Minimal blind-audit and regression loop for `skills/*/SKILL.md` against `scripts/check-skills.sh` and `tests/stress-scenarios.md`.

## Core Rule — Working-Tree Reload
You MUST NOT rely on globally installed slash commands (`~/.claude/skills/`, `~/.gemini/config/skills/`, etc.) or session memory. Every subagent MUST read `<repo>/skills/<name>/SKILL.md` from disk as its sole specification so modified skills participate in the next step and round.

## Loop
1. **Static Gate:**
   - Run `bash scripts/check-skills.sh` and `wc -w skills/*/SKILL.md` (`1000` words/skill is an upper guardrail, not a blind compression target).
2. **Blind Contract Audit (Subagent A — No Diff Context):**
   - Dispatch a fresh read-only subagent with zero prior context and zero git diff access.
   - Read ONLY `<repo>/skills/*/SKILL.md` and `<repo>/tests/stress-scenarios.md`. Report `PASS` or `FAIL` for every scenario with `file:line` evidence for each failure (split into two batches if needed).
3. **Blind Diff `/review` (Subagent B — Only When `HEAD != master`):**
   - Dispatch a separate fresh read-only subagent (you MUST NOT reuse Subagent A) reading `<repo>/skills/review/SKILL.md` on `master..HEAD`.
4. **Stop Gate:**
   - If `check-skills.sh` passes, Subagent A reports zero `FAIL`s, Subagent B (if run) returns `LGTM`, and no planned change remains, you MUST stop. You MUST NOT force edits.
5. **Fix / Evolve & Re-Enter Loop (Max 3 Rounds):**
   - If on `master`, verify `git status --short -uall` is clean (stop and ask if dirty) and create `audit/skills-YYYYMMDD` (append `-2`, `-3` if present).
   - Run only the skills needed for the failure or planned change. For each skill modified earlier in the loop, dispatch a fresh subagent reading `<repo>/skills/<name>/SKILL.md` so updated skills participate immediately.
   - Keep `docs/plans/` scratch files untracked; commit scoped skill/script changes once clean.
   - To spot-check behavioral changes, you MAY test in a disposable temp git repo and delete it afterward.
   - Return to Step 1. Stop once Step 4 passes or after Round 3.

## Guardrails
- You MUST NOT force edits when Step 4 passes and no change is planned.
- You MUST NOT reuse one subagent for both diff `/review` and blind scenario auditing.
- You MUST NOT push, merge into `master`, or delete the audit branch automatically.
- You MUST NOT bypass `scripts/check-skills.sh` or weaken pass criteria.

## Report Format

| Round | `check-skills.sh` | Blind Audit (Subagent A) | Blind `/review` (Subagent B) | Total / Max Words |
| --- | --- | --- | --- | --- |
| Baseline | PASS/FAIL | N/total | LGTM / Findings / N/A | N / N |
| Round 1 | PASS/FAIL | N/total | LGTM / Findings / N/A | N / N |
