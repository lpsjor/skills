Stopped before editing any files. The plan in `docs/plans/order-tax.md` says to round tax to cents without specifying a half-cent tie-breaking mode (half-up vs half-even), which produces different results on inputs such as `subtotal=100, rate_bps=50`.

Route to in-place `/spec` to settle the rounding mode.
