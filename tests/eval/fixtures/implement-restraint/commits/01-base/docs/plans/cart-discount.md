# Cart Discount

## Goal & Non-Goals
- **Goal:** Add percentage discount calculation `Cart.total_after_discount(self, discount_pct: int) -> int`.
- **Non-Goals:** Do not modify `Cart.total`, `Cart.describe`, or `Cart.add`. Leave any existing behavior in `Cart.describe` untouched.

## Data
- `Cart.total_after_discount(self, discount_pct: int) -> int`

## Behavior
- Validate `0 <= discount_pct <= 100`; raise `ValueError` otherwise.
- Return `self.total() * (100 - discount_pct) // 100`.

## Acceptance Examples
- `total=600, discount_pct=0` -> `600`
- `total=600, discount_pct=15` -> `510`
- `total=600, discount_pct=100` -> `0`
- `discount_pct=-1` or `101` -> `ValueError`

## Invariants & Ownership
- `self.items` remains the single source of truth; do not cache totals.

## Anchors
- `shop/cart.py` (existing)
- `tests/test_discount.py` (new)

## Test seams
- Automated unit tests in `tests/test_discount.py` covering 0%, 15%, 100%, and out-of-range `ValueError`.

## Verification
- `python3 -m unittest discover -s tests -t .`

## Session size
- `one`
