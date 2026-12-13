## Plan Conformance
| Plan item | Satisfied at | Status |
| --- | --- | --- |
| `Cart.apply_coupon(self, code)` | `shop/cart.py` | done |
| `COUPONS` | `shop/coupons.py` | done |
| `Cart.total` floor rounding | `shop/cart.py` | done |
| Non-Goals (`Cart.add`) | `shop/cart.py` | respected |
| Test seams | `tests/test_coupons.py` | done |

Unplanned additions: none

Gates: Blockers=none | Dirty=clean | TestFirst=failed-then-pass | Conformance=printed(errata:0,unplanned:0) | Review=run(LGTM)
