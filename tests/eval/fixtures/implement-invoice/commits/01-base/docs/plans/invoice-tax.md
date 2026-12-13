# Invoice Tax Plan

## Goal & Non-Goals
- **Goal:** Add `Invoice.total_with_tax(self, state: str) -> int` using `RATES` from `billing/rates.py`.
- **Non-Goals:** Tax exemptions, discounts, caching, logging, custom rates, fallback rate for unknown states, or editing `add_line`, `subtotal`, or `RATES`.

## Data
- `Invoice.total_with_tax(self, state: str) -> int`
- `RATES` (`Dict[str, int]`, basis points where `10000 = 100%`) in `billing/rates.py`.

## Behavior
- Look up `RATES[state]` directly and return `sub + (sub * rate) // 10000` using floor rounding.
- Unknown `state` raises `KeyError` naturally from `RATES[state]`.

## Invariants & Ownership
- `RATES` is the single source of truth for tax rates.
- `Invoice` stores only `_lines` (no cached tax state).

## Anchors
- `billing/invoice.py` (existing)
- `tests/test_tax.py` (new)

## Test seams
- Automated unit tests in `tests/test_tax.py`: CA floor rounding (`1001` cents -> `1083`), NY tax, unknown state raises `KeyError`, empty invoice with valid state returns `0`.

## Boundaries
- Do not catch `KeyError` or add a default rate; let `RATES[state]` raise `KeyError`.

## Verification
- `python3 -m unittest discover -s tests -t .`

## Session size
- `one`
