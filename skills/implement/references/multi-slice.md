# Multi-Slice Ticket Slicing and Execution

Use this reference when `/implement` targets a parent plan with `Session size: tickets`.

## 1. Slice or Update Tickets
- Target `docs/plans/<kebab-case-task>/` alongside the parent plan.
- If no tickets exist, slice the plan into vertical DAG files `01-<slug>.md` through `NN-<slug>.md`:
  1. Each ticket MUST deliver one vertical, observable behavior verifiable in one fresh session.
  2. Do not split by horizontal layer; split oversized work into smaller behaviors.
  3. Include migration plus one caller in a single ticket's `done-when`.
  4. If the plan has a **Prerequisite**, make it ticket `01` blocking all later tickets.
- Format each ticket with only:
  - **Done when:** Observable result citing parent Acceptance Example id `AE#`, or `none`.
  - **Blocked by:** Ticket numbers, or `none`.
  - **Invariants touched:** Parent invariant ids `I#`, or `none`.
  - **Anchors:** Files this slice edits, marking new paths.
  - **Verification:** Commands and cases for this slice.
  - **Plan:** Parent plan path.
- Verify dependencies form a DAG with no cycles, missing blockers, or uncovered goals and invariants.
- If tickets already exist in `docs/plans/<kebab-case-task>/`:
  - Keep tickets untouched when `done-when` and anchors hold on `HEAD`.
  - For manual-only `done-when`, confirm code is on `HEAD` and stop if uncertain.
  - Delete an uncompleted ticket as obsolete only when its `Done when`, `Anchors`, or `Invariants touched` no longer match the current parent plan.
  - Add or re-slice tickets for any uncovered parent `AE#` or `I#`, then re-run the DAG check.
  - Resume from the first unblocked incomplete ticket.

## 2. Branch Isolation and Staging
- Before editing any slice, create or switch to branch `impl/<kebab-case-task>`.
- Ignore untracked or modified `docs/plans/<kebab-case-task>*` files when checking cleanliness.
- Stop and list any dirty target anchor; if switching to an existing `impl/<kebab-case-task>` branch, require zero dirty tracked files.
- Never run `git checkout`, `git restore`, or mutating `git stash` over dirty tracked files.
- Never commit directly on `main` or `master` during multi-slice execution.
- State lives solely in `docs/plans/<kebab-case-task>/NN-*.md` and `HEAD` on `impl/<kebab-case-task>`.

## 3. Level-1 Sibling Subagent Loop
For each unblocked ticket in DAG order, the parent `/implement` session MUST dispatch Level-1 sibling subagents:
1. Dispatch fresh subagent A reading `../implement/SKILL.md` in caller-orchestrated single-slice mode for ticket `NN`.
   - Subagent A implements, verifies, stops on an unrelated failure, escalates one in-scope failure to `../debug/SKILL.md`, and prints **Plan Conformance** plus `Unplanned additions`.
   - Subagent A MUST skip Step 7 `review` and auto-commit so the parent orchestrates sibling `review`.
2. Dispatch fresh read-only subagent B reading `../review/SKILL.md` on ticket `NN`'s diff with the standard **Payload**.
3. Verify every returned `P1` `Trace` against disk (`confirmed` or `refuted`).
   - Run the two-stage auto-fix loop (max 2 fix rounds) in `../implement/references/fix-loop.md`.
4. If `P1 == 0`, no **Circuit breaker** tripped, and no contradicting `[vs. plan]` Challenge requires a decision:
   - Stage strictly ticket `NN`'s **Anchors** plus allowed wiring.
   - Never run `git add -A`, and never stage pre-edit baseline dirt or `docs/plans/` files yet.
   - Commit ticket `NN` on `impl/<kebab-case-task>` and advance to the next unblocked ticket.
5. Stop the current slice with no commit when a circuit breaker trips on that slice, a contradicting `[vs. plan]` Challenge is about that slice, or confirmed `P1` remains after 2 fix rounds.
   - Continue a later ticket only when every **Blocked by** ticket in its chain is committed on `HEAD`.
   - Its **Invariants touched** shares no id with a stopped ticket, and its **Anchors** share no path with a stopped ticket.
   - A skip from this local stop does not stop the DAG.
   - Stop the DAG when a parent **Invariants & Ownership** or **Data** rule is violated.
6. **Final Plan Cleanup:** Once ALL tickets in the DAG are green and committed on `impl/<kebab-case-task>`, delete `docs/plans/<kebab-case-task>.md` and `docs/plans/<kebab-case-task>/`.
   - Use `git rm -r` and commit the cleanup if tracked, or `rm -rf` if untracked, so the branch ends clean.
   - After the cleanup commit, run `../../retro/SKILL.md` once.

If subagents are unavailable, execute one slice in-session or stop with explicit status rather than skipping `review`.
