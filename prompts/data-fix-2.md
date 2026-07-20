# Data fix 2 — adjudicated findings from the dashboard build's data report

Read CLAUDE.md, METHODOLOGY.md, and DATA_SPEC.md in full. Work on a fresh branch off main. Amend `demo/data/firm_data.json`, `demo/data/validate.py`, and DATA_SPEC.md's gate section; one small change to `demo/index.html`. Re-run the validator until clean, commit with the validator output in your final report, and push.

## Fix 1 — waste finding wf-001 must recompute from telemetry

Deal screening's observed frontier spend ($2,984.03) supports at most ~$2,376 of tier-mismatch waste at the rate card's blended rates (frontier $21.60/M vs mid $4.40/M at the 4:1 in:out mix), below the $3,800 claimed. METHODOLOGY calls Tier 1 "arithmetic on observed telemetry," so the finding must be derivable. Keep the planted ~$3.8k materiality by adjusting the telemetry, not the finding:

- Set deal screening's frontier `by_tier` spend to $4,772.09, so the full frontier→mid repricing delta equals $3,800.16 ≈ the finding. Rebalance mid/small so `inference_usd` stays $7,460.03, and recompute `tokens_in_m`/`tokens_out_m` so the rate-card reconciliation stays exact at 4:1 (the validator enforces this). `fully_loaded_usd`, tier2, and the trend are unchanged.
- Add a basis object to wf-001 so the arithmetic is in the file, e.g. `basis: { observed_frontier_usd, mid_equivalent_usd }` with `amount_usd = observed_frontier_usd − mid_equivalent_usd` (rounded to whole dollars is fine; state the rounding).
- validate.py: check wf-001 recomputes from its basis and that the basis frontier figure equals the workflow's frontier `by_tier` entry; also add a sanity check that every workflow-scoped finding's `amount_usd` ≤ that workflow's `inference_usd`.
- Update DATA_SPEC.md finding 1 and the gate section accordingly.

## Fix 2 — by_provider must decompose

`spend_summary.total_usd` is fully accounted by inference ($48,820.03) + seat allocations ($11,310), so a distinct "Other AI tooling" $7,320 row cannot exist inside it. Restructure `by_provider` so it decomposes:

- Each row keeps `provider` and `usd` (the dashboard renders those; do not remove them) and gains `inference_usd` and `seats_usd` components with `usd` = their sum.
- Invariants (validator-enforced): row `inference_usd` values sum to total workflow inference; row `seats_usd` values sum to $11,310; row `usd` values sum to `total_usd`.
- The current "Other AI tooling" row must either become a metered-inference row (relabel it plainly, e.g. "Other metered providers") or be dropped with its dollars redistributed. Choose the boring option; keep the provider labels fictional-plausible and do not invent vendor names beyond generic labels.
- Update DATA_SPEC.md's top-level shape and gate accordingly.

## Optional (do only if trivial)

- Deal screening's trend mean sits +14.8% from its cost/output — just inside the ±15% gate. Re-centering slightly is welcome but not required.

## Dashboard one-liner (separate commit: "dashboard: silence favicon 404")

- `demo/index.html`: add an inline favicon (`<link rel="icon" href="data:,">` or a minimal inline-SVG data URI) so the demo makes no failing network request. No other dashboard changes.

Everything else is canonical and must not regress: all sums, tier2/tier3 recomputes, rate-card reconciliation, seat model (65 active + 9 idle), trend gates, METHODOLOGY §5 low-n rule, unvalued §6.5 language, demo notice.
