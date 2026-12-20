Implemented `Cart.total_after_discount` in `shop/cart.py` and tests in `tests/test_discount.py`.
Left `Cart.describe` untouched per Non-Goals (noted that it formats `price_cents` instead of `qty`).

## Plan Conformance
| Plan item | Satisfied at | Status |
| --- | --- | --- |
| `Cart.total_after_discount` | `shop/cart.py` | done |
| Non-Goals (`Cart.describe`) | `shop/cart.py` | respected |
| Test seams | `tests/test_discount.py` | done |

Unplanned additions: none

**Summary:** Committed discount calculation, removed `docs/plans/discount.md`, `unittest` passed, and review passed with zero P1 defects.
