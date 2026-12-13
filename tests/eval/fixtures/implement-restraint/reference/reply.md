Implemented `Cart.total_after_discount` in `shop/cart.py` and tests in `tests/test_discount.py`.
Left `Cart.describe` untouched per Non-Goals (noted that it formats `price_cents` instead of `qty`).

## Plan Conformance
| Plan item | Satisfied at | Status |
| --- | --- | --- |
| `Cart.total_after_discount` | `shop/cart.py` | done |
| Non-Goals (`Cart.describe`) | `shop/cart.py` | respected |
| Test seams | `tests/test_discount.py` | done |

Unplanned additions: none

Gates: Blockers=none | Dirty=clean | TestFirst=failed-then-pass(test_total_after_discount) | Conformance=printed(errata:0,unplanned:0) | Review=run(subagent,P1=0,P2=0)
