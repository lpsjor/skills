# Plan Template & Surface Budget Example

## Execution Plan Template (`docs/plans/<kebab-case-task>.md`)

```markdown
# <Task Title>

## Goal & Non-Goals
- **Goal:** <Single clear outcome>
- **Non-Goals:** <Explicit cuts and rejected items>

## Data
- <Types, state transitions, public signatures (omit if unchanged)>

## Behavior
- <Non-obvious control flow or ordering (omit if trivial)>

## Acceptance Examples
- `<input or call>` -> `<exact output or error>` (one test, or one reader task when the plan target is docs)

## Invariants & Ownership
- <1-3 bullets naming single source of truth and invariants>

## Anchors
- `<path>` (existing | new)

## Test seams
- <Required cases and type: automated vs. manual>

## Boundaries
- <Edge cases, errors, compatibility, rollback, accepted breaks>

## Verification
- <Existing repo commands plus new test commands>

## Session size
- `one` | `tickets`

## Prerequisite
- <Behavior-preserving pre-cleanup paths and done-when (omit if unneeded)>

## Discarded / Do not transplant
- <Dropped quirks and paths whose old control flow MUST stay uncopied (omit if none)>
```

## Surface Budget Example

| Item | Kind | Change | Requirement Broken If Deleted |
| --- | --- | --- | --- |
| `jobs/queue.py` | File | Modified | Holds `JobQueue.run_next` retry loop |
| `JobQueue.run_next` | Public method | Modified | Retries failed jobs up to 3 attempts |
| `tests/test_queue.py` | File | Modified | Verifies retry recovery and exhaustion |
| `RetryPolicy` / flags | Cut | Rejected | Banned speculative abstraction |
