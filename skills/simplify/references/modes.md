# Simplify Preserving & Doc Sub-Modes

Use these rules when Phase 1 classifies work as `preserving` or targets documentation.

## 1. Local Cleanup & Internal Restructuring (`preserving`)
- Preserve observable behavior and public interfaces; write a 3-line **Pain diagnosis** first.
- Check unused internal whole-unit deletions first; delete unasked only when provably unused or redundant.
- Fix data shape first, separate pure logic from I/O, collapse shallow internal layers, and split God units.
- Follow `review/references/slop-catalog.md`; prefer clarity over brevity and avoid single-use helper fragmentation.
- Print a 3-line target shape and wait for confirmation before multi-file internal architectural reorganization.
- If a non-breaking root cause lives outside target scope, stop and ask whether to expand scope or proceed locally.
- If root cause requires breaking a public API or mode, stop and reclassify as `breaking-internal` or `breaking-external -> /spec`.
- Propose characterization tests first when risky structural edits lack test coverage.
- Never weaken public-behavior test assertions; if you uncover a real bug, preserve behavior, report it explicitly, and stop.

## 2. Mechanical Rename (`preserving`)
- Skip Pain diagnosis; preserve behavior and structure; update all references exhaustively; verify once.
- Run `review` only by Phase 2 step 6 in `skills/simplify/SKILL.md`.

## 3. Optimization (`preserving`)
- Preserve behavior and skip Pain diagnosis.
- **Micro or layout tuning:** Require a repeatable baseline measurement before editing.
  - Write the claim sentence before measuring.
  - Count errors. Show the timed region did the work.
  - Alternate sides on a comparison. A gap inside the run-to-run range is no difference.
  - Name the limiter, or mark the verdict `inconclusive`.
  - An untuned side, a missing error count, or work outside the timer is `inconclusive`.
  - If the verdict is `inconclusive` or the numbers do not improve, undo only your own edits, report the verdict, and stop without `review`.
- **Provable complexity or allocation win:** For provable `O(N^2)->O(N)`, N+1 removal, or hot-path allocation/GC wins:
  - A proof does not need a timer.
  - Report before/after proof, verify tests, and run `review` only by Phase 2 step 6 in `skills/simplify/SKILL.md`.

## 4. Doc Simplification
- Apply two-stage minimalism to target Markdown: delete zero-value paragraphs and unify duplicated facts.
- Verify documented flags, defaults, and commands against code on disk; preserve published external contract docs.
