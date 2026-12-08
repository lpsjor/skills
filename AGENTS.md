# Agent Rules — Dev Skills

## Writing Style (Skills & Docs)
- You MUST write all `skills/*/SKILL.md` files and operational docs (`tests/*.md`, `docs/plans/*.md`) in concise ASCII English using **ASD-STE100** (active voice, imperative mood, short direct sentences, consistent terminology, zero filler) and **RFC 2119** keywords (`MUST`, `MUST NOT`, `SHOULD`, `SHOULD NOT`, `MAY`).
- You MUST apply two-stage minimalism to every skill and doc edit: (1) prove existence (delete anything whose removal breaks no core goal) and (2) use the smallest sharp form.

## Verification
- After editing `skills/*/SKILL.md`, `scripts/check-skills.sh`, or `README.md`, you MUST run `bash scripts/check-skills.sh` and confirm zero failures (`<= 1000` words/skill, `<= 55` words/line).
- For semantic contract changes, you SHOULD run `tests/eval-runbook.md` against `tests/stress-scenarios.md` using working-tree `skills/*/SKILL.md` files directly (never globally installed copies).
