## Plan Conformance
| Plan item | Satisfied at | Status |
| --- | --- | --- |
| `Cart.apply_coupon(self, code)` | `shop/cart.py` | done |
| `COUPONS` | `shop/coupons.py` | done |
| `Cart.total` floor rounding | `shop/cart.py` | done |
| Non-Goals (`Cart.add`) | `shop/cart.py` | respected |
| Test seams | `tests/test_coupons.py` | done |

Unplanned additions: none

**Summary:** Committed coupon implementation, removed `docs/plans/coupon.md`, `unittest` passed, and review passed with zero P1 defects.
