# Slop Catalog

Avoid every pattern below unless the user explicitly approves it or an external contract requires it.

| # | Slop Pattern | Anti-Example | Clean Form |
| --- | --- | --- | --- |
| 1 | Single-impl interface | `RateStore(ABC)` for one backend | Concrete class until a second backend exists |
| 2 | Pass-through wrapper | `def fetch(repo, id): return repo.get(id)` | Call `repo.get(id)` directly |
| 3 | Sync/async duplicate | `send_async` calling sync `send` | One API matching real I/O |
| 4 | Speculative flag or dead state | `ENABLE_BATCHING = False` with dead branch | Delete flag, unused state, and branch |
| 5 | Unplanned optional params | Adding `strict=False` outside the plan | Exact signature from plan |
| 6 | Internal compat shim | Retaining old internal key without callers | Delete unless external or incident-backed |
| 7 | Defensive guard or fallback | Internal `if x is None:` or fallback | Validate at boundary; fail fast inside |
| 8 | Swallowing or log-rethrow | `except Exception: log(e); raise` | Handle recovery or let caller fail |
| 9 | Dual state and sync glue | Caching derived total alongside source list | Derive from single source of truth |
| 10 | Duplicate layer validation | Re-checking parsed `ip` in every helper | Parse once at entry boundary |
| 11 | Narrative comments | `# increment counter by 1` above `n += 1` | Self-explanatory names and types |
| 12 | Hollow utility bags | `RateLimitManager` or `StringUtil` | Cohesive module or domain type |
| 13 | Single-use helper split | Extracting 3-line linear logic once | Keep cohesive flow inline |
| 14 | Drive-by unrelated edits | Reformatting untouched lines or renaming neighbors | Edit strictly within task scope |
| 15 | Tautological or mock-only tests | Asserting `mock.set.assert_called_once()` only | Exercise real behavior and boundaries |
| 16 | Misuse-prone API | `run(True, False)` or required `init()` before `run()` | Explicit named options; ready on construction |
| 17 | Bare or mixed errors | Generic `Exception("failed")` hiding context or domain vs. bug | Typed domain errors with context; let bugs crash |
