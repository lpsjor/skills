# Review Audit Probes

Execute applicable probes and summarize concrete outcomes in **Coverage**.

## Pass 0 Probes
| Probe | Forced Action | Routes To |
| --- | --- | --- |
| Blind Draft | Read only callers and contracts; write ideal data shape and signatures in <= 10 lines; then read bodies and diff | `Challenges` |
| Delete test | Assume each unit is deleted; cite first broken `file:line` or mark candidate | `Advisory` or `Challenges` |
| Prior art | Name standard algorithm, data structure, or installed library replacing custom code, or `none` | `Challenges` |
| Slop scan | Match diff against `slop-catalog.md` | `Advisory` or `Challenges` |

## Code / Diff Probes
| Lens | Forced Action | Routes To |
| --- | --- | --- |
| State | Compare field combinations vs. legal states; list all writers per mutable state | `Defects` or `Challenges` |
| Boundary | List trust boundaries; require parse at edge and fail-fast inside | `Defects` or `Advisory` |
| Failure | Trace every I/O or external call failure path | `Defects` |
| Performance | Name hot-path `N`, complexity, and allocations; unbounded `O(N^2)`, loop N+1, or unbounded memory are `P1` | `Defects` or `Advisory` |
| Coupling | Name how callers can misuse the API (flags, order) and what ripples across modules on change | `Challenges` |
| Mutation | Invert each critical branch or shift threshold by 1; verify a test fails | `Defects` |

## Doc / Proposal Probes
| Lens | Forced Action | Routes To |
| --- | --- | --- |
| Doc-code drift | Verify every checkable flag, API name, default, and path against code on disk | `Defects` or `Advisory` |
| Audience fit | Confirm target reader can complete the stated task from the doc alone | `Advisory` or `Challenges` |
| Delete paragraph | Test each paragraph for removal; flag paragraphs adding zero operational value | `Advisory` |
| Runnable example | Check documented commands and snippets against current code and CLI options | `Defects` or `Advisory` |
| Single source | Flag facts duplicated across files that risk drifting | `Challenges` |
| Red Team | Probe hidden assumptions, perverse incentives, 30-day pre-mortem, caller misuse, coupling | `Defects` or `Challenges` |

## Output Rules
- **Coverage block:** Emit one concise line per checked risk area naming inspected files, Blind Draft delta if any, and concrete probe outcomes.
- **Repro draft:** Attach a compact failing test snippet for cheaply reproducible `P1` defects; never write files to disk.
- **P1 calibration:** Reserve `P1` for provable bugs, doc-code or contract drift, binary perf traps, missing/tautological critical tests, or `[blocking]` standards.
- Never inflate speculative unrequested features or stylistic preferences to `P1`.
- **Challenge contract:**
  - `Challenge #1` includes `Sketch:` with replacement code or data shape in `<= 15` lines; drop or demote to `Advisory` if no sketch is possible.
  - Name the structural principle in **Flaw** (e.g. policy mixed with mechanism, shallow boundary, control flow masking data shape).
  - Each Challenge comes from a different lens and carries `Verify:` with a check under one minute.
  - Zero findings is valid; do not pad findings to avoid `LGTM`.
