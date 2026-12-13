# Coupon Discount Plan

## Goal & Non-Goals
- **Goal:** Support applying one percentage coupon to `Cart` via `Cart.apply_coupon(code: str) -> None` backed by `COUPONS` in `shop/coupons.py`.
- **Non-Goals:** Coupon stacking, expiration dates, logging, external config files, or modifying `Cart.add`.

## Data
- `shop/coupons.py`: `COUPONS: Dict[str, int] = {"SAVE10": 10}` (percent discount).
- `shop/cart.py`: `Cart.apply_coupon(self, code: str) -> None`; `Cart.total(self) -> int` (signature unchanged).

## Behavior
- `Cart.apply_coupon(code)` looks up `code` in `COUPONS`.
- Unknown `code` raises `ValueError`.
- Calling `apply_coupon` when a coupon is already applied raises `ValueError`.
- `Cart.total()` sums item subtotals and applies the coupon percentage with floor rounding (`subtotal * (100 - percent) // 100`).

## Invariants & Ownership
- `Cart` owns the single applied coupon discount state (`self._discount_percent`, initialized to `0`).
- `COUPONS` in `shop/coupons.py` is the single source of truth for valid coupon codes.

## Anchors
- `shop/cart.py` (existing)
- `shop/coupons.py` (new)
- `tests/test_coupons.py` (new)

## Test seams
- Automated unit tests in `tests/test_coupons.py`: `SAVE10` floor rounding, unknown code error, second coupon error, empty cart with coupon.

## Boundaries
- Reject unknown coupon codes and duplicate coupon application with `ValueError`.
- Keep `Cart.total()` returning `0` on an empty cart even after `apply_coupon`.

## Verification
- `python3 -m unittest discover -s tests -t .`

## Session size
- `one`
