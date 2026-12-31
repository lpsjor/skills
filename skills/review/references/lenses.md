# Review Audit Probes

Run all applicable probes and summarize concrete outcomes in **Coverage**.

## Pass 0 Probes
| Probe | Forced Action | Routes To |
| --- | --- | --- |
| Blind Draft | Read callers and contracts only. Write the ideal data shape and signatures in `<= 10` lines, then read bodies and diff. | `Challenges` |
| Delete test | Assume that you delete each unit. Cite the first broken `file:line`, or mark the unit as a deletion candidate. | `Advisory` or `Challenges` |
| Prior art | Name a standard algorithm, data structure, or installed library that replaces custom code, or state `none`. | `Challenges` |
| Slop scan | Match the diff against `slop-catalog.md`. | `Advisory` or `Challenges` |

## Code / Diff Probes
| Lens | Forced Action | Routes To |
| --- | --- | --- |
| State | Check fields against legal states and list writers per mutable state. Audit caches and dirty flags via snapshot diffs, not throttled events. | `Defects` or `Challenges` |
| Lifecycle & Concurrency | If stateful, reloadable, or async: check reload/teardown for stale singletons or leaked statics, and async/re-entrant paths for buffer overwrites, cancellation leaks, and load/unload races. | `Defects` |
| Boundary | List trust boundaries. Enforce edge parsing and internal fail-fast checks. Check fixed buffers and hashes for truncation, silent overwrite, or unintended collision merges. | `Defects` or `Advisory` |
| Failure | Trace every I/O or external call failure path. | `Defects` |
| Performance | Name hot-path `N`, complexity, and allocations. Unbounded `O(N^2)`, loop N+1, or unbounded memory MUST score `P1`. | `Defects` or `Advisory` |
| Coupling | Name how callers can misuse the API (flags or call order) and what ripples across modules on change. | `Challenges` |
| Mutation | Invert each critical branch or shift a threshold by 1. Verify that a test fails. | `Defects` |

## Doc / Proposal Probes
| Lens | Forced Action | Routes To |
| --- | --- | --- |
| Doc-code drift | Verify every checkable flag, API name, default, and path against code on disk. | `Defects` or `Advisory` |
| Audience fit | Confirm that the target reader can complete the stated task from the doc alone. | `Advisory` or `Challenges` |
| Delete paragraph | Test each paragraph for removal. Flag paragraphs that add zero operational value. | `Advisory` |
| Runnable example | Check documented commands and snippets against current code and CLI options. | `Defects` or `Advisory` |
| Single source | Flag facts duplicated across files that risk drift. | `Challenges` |
| Red Team | Probe hidden assumptions, perverse incentives, 30-day pre-mortem failures, caller misuse, and coupling. | `Defects` or `Challenges` |

## Output Rules
- **Coverage block:** Emit one concise line per checked risk area. Name inspected files, `Blind Draft` delta if any, and concrete probe outcomes.
- **Repro draft:** Attach a compact failing test snippet for cheaply reproducible `P1` defects. You MUST NOT write files to disk.
- **P1 calibration:** Reserve `P1` for provable bugs, doc-code or contract drift, binary performance traps, missing or tautological critical tests, or `[blocking]` standards.
- You MUST NOT raise speculative unrequested features or style preferences to `P1`.
- **Challenge contract:**
  - `Challenge #1` MUST include `Sketch:` with replacement code or data shape in `<= 15` lines.
  - Drop or downgrade `Challenge #1` to `Advisory` if no sketch is possible.
  - Name the structural principle in **Flaw** (for example: policy mixed with mechanism, shallow boundary, or control flow that masks data shape).
  - Each Challenge MUST come from a different lens and MUST carry `Verify:` with a check under one minute.
  - Zero findings is valid. You MUST NOT add unsupported findings to avoid `LGTM`.
