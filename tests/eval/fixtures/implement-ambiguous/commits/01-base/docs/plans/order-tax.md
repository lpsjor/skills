# Order Tax

## Goal & Non-Goals
- **Goal:** Add `Order.tax_cents(self, rate_bps: int) -> int` returning tax in cents.
- **Non-Goals:** Do not modify `subtotal_cents` or `add_item`.

## Data
- `Order.tax_cents(self, rate_bps: int) -> int`

## Behavior
- Validate `rate_bps >= 0`; raise `ValueError` if negative.
- Compute `subtotal_cents() * rate_bps / 10000` and round tax to cents.

## Acceptance Examples
- `subtotal=1000, rate_bps=724` -> `72`
- `rate_bps=-1` -> `ValueError`

## Invariants & Ownership
- `self.items` remains the single source of truth.

## Anchors
- `billing/order.py` (existing)
- `tests/test_order.py` (existing)

## Test seams
- Automated unit tests in `tests/test_order.py`.

## Verification
- `python3 -m unittest discover -s tests -t .`

## Session size
- `one`
