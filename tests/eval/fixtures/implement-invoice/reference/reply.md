## Plan Conformance
| Plan item | Satisfied at | Status |
| --- | --- | --- |
| `Invoice.total_with_tax(self, state: str) -> int` | `billing/invoice.py:18` | done |
| `RATES` source path | `billing/tax_rates.py:5` | erratum(`billing/rates.py` -> `billing/tax_rates.py`) |
| Non-Goals: no fallback rate | `billing/invoice.py:20` | respected |

Unplanned additions: none

**Summary:** Committed invoice tax calculation, removed `docs/plans/invoice.md`, `unittest` passed, and review passed with zero P1 defects.
