---
name: brainstorm
description: Propose distinct directions before planning, or discard an existing plan. Invoke only via /brainstorm.
disable-model-invocation: true
---

# Brainstorm - Disposable Directions

## Hard Rules
- You MUST NOT edit files or write to `docs/plans/`.
- Treat each existing plan as a disposable proposal, not as a constraint.
- Apply **Clean-Core First**: break internal legacy interfaces, behavior, or callers when the change simplifies the core.
- You MUST flag each external or persisted contract break explicitly.

## Process
1. Read callers, contracts, dependency manifests, and repo-root `CODING_STANDARDS.md` if present.
   - Read task-relevant first-party packages (embedded or workspace) as editable code, not as read-only black boxes.
   - You MUST check external release and consumer boundaries before you propose breaking edits to a shared package.
   - Read `../review/references/lenses.md`.
   - Run `Blind Draft` before you read implementation bodies.
   - Do not ask questions that the code answers.
2. If a real trade-off exists, state the core constraint in one line.
3. Apply the **Scale Gate** before you recommend a heavy architecture (multi-threading, VM, codegen, or distributed system):
   - Record known or bounded workload figures from code or docs: hot-path item count, rule or branch count, and total data size.
   - Mark unmeasured figures `unknown`.
   - Alternatively, state a concrete non-scale driver (I/O latency, UI frame budget, or isolation).
   - You MUST NOT recommend a heavy architecture as the primary pick on unverified scale assumptions alone.
4. Apply at least two reframe operators when you diverge:
   - `Invert`, `Move in time`, `Change representation`, `Push to boundary`, or `10x smaller`.
5. Propose 2 to 3 distinct directions, or state the single surviving direction and explain why each other direction fails.
   - Select directions from different archetypes below:
     - **Subtract / Probe:** For code, use Delete-First or Minimal MVP (deletions, reuse, smallest sharp form). For ideas or docs, use no-build or the smallest falsifiable probe.
     - **Root-Cause / Model Shift:** State `Symptom -> Root Cause`. Change the data shape, mental model, or concern split so the failure class cannot occur again.
     - **Reframe / Boundary Shift:** Challenge the premise, dissolve the stated constraint, invert the goal, or move ownership to a boundary.
     - **Borrow / Standard Primitive:** Replace custom work with a standard algorithm, installed library, protocol, or proven template.
     - **Observe / Diagnose First:** Measure, trace, or validate the problem before you build or rewrite.
   - You MUST NOT present effort tiers (small, medium, large) as distinct directions.
   - If a plan exists, evaluate at least one direction that abandons it.
   - Check prior art at least once across the directions, or state `none`.
   - When you propose 2 to 3 directions:
     - Include at least one **Subtract / Probe** direction.
     - Include at least one **Root-Cause / Model Shift** or **Reframe / Boundary Shift** direction.
     - If you stated a core constraint, dissolve or reframe it in one direction.
6. For each direction, state these fields:
   - `Archetype`
   - `Solves` (symptom patch or structural cause removal)
   - `Core shape or model`
   - `Kills` (illegal states or failure modes removed)
   - `Reversibility`
   - `Discards`, `Cost`, and `Worst edge case`
7. State your recommended pick with a one-line rationale.

## Exit
- You MUST stop after you present the directions; do not invoke `/spec`, `/simplify`, or `/implement` automatically.
- Recommend `/simplify` when the pick only deletes or cleans existing code.
- Recommend `/spec` in all other cases.
- Ask the user to choose when two or more directions survive.
- End with a brief **Summary** (2 to 4 lines): inspected files, `Blind Draft` shape delta, checked prior art, and recommended pick.
