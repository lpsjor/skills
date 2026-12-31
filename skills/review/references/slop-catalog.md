# Slop Catalog

You MUST NOT use any pattern below unless the user explicitly approves it or an external contract mandates it.

| # | Slop Pattern | Anti-Example | Clean Form |
| --- | --- | --- | --- |
| 1 | Single-implementation interface | `RateStore(ABC)` for one backend | Use a concrete class until a second backend exists |
| 2 | Pass-through wrapper | `def fetch(repo, id): return repo.get(id)` | Call `repo.get(id)` directly |
| 3 | Sync/async duplicate | `send_async` calls sync `send` | Provide one API that matches real I/O |
| 4 | Speculative flag or dead state | `ENABLE_BATCHING = False` with dead branch | Delete the flag, unused state, and branch |
| 5 | Unplanned optional parameters | Add `strict=False` outside the plan | Keep the exact signature from the plan |
| 6 | Internal compatibility shim | Retain an old internal key without callers | Delete unless external or incident-backed |
| 7 | Defensive guard or fallback | Internal `if x is None:` or fallback | Validate at the boundary; fail fast inside |
| 8 | Error ignoring or log-rethrow | `except Exception: log(e); raise` | Handle recovery or let the caller fail |
| 9 | Dual state and sync code | Cache a derived total beside the source list | Derive from a single source of truth |
| 10 | Duplicate layer validation | Re-check parsed `ip` in every helper | Parse once at the entry boundary |
| 11 | Narrative comments | `# increment counter by 1` above `n += 1` | Use clear names and types |
| 12 | Generic utility containers | `RateLimitManager` or `StringUtil` | Use a cohesive module or domain type |
| 13 | Single-use helper split | Extract 3-line linear logic once | Keep cohesive flow inline |
| 14 | Out-of-scope edits | Reformat untouched lines or rename neighbors | Edit strictly within task scope |
| 15 | Tautological or mock-only tests | Assert `mock.set.assert_called_once()` only | Exercise real behavior and boundaries |
| 16 | Misuse-prone API | `run(True, False)` or mandatory `init()` before `run()` | Use named options; keep objects ready on creation |
| 17 | Bare or mixed errors | Generic `Exception("failed")` hides context or domain vs. bug | Use typed domain errors with context; let bugs fail |
| 18 | Unplanned rule or limit bypass | Increase arch-test caps or add file-wide lint ignores to hide excess size | Fix the structure, or justify the rule update in the plan |
