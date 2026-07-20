# Data fix pass — review findings against DATA_SPEC.md and METHODOLOGY.md

Read CLAUDE.md, METHODOLOGY.md, and DATA_SPEC.md in full. Work on branch `claude/execute-prompts-data-jxwl02` (the existing data branch). Amend `demo/data/firm_data.json` and `demo/data/validate.py` to fix the following review findings, re-run the validator until clean, commit with the validator output in your final report, and push to the same branch.

## Blocking fixes

1. **METHODOLOGY §5 violation.** `wf-diligence-memos` has `window_output_count: 47` (< 50) but `tier3.priced: true`. §5 requires n < 50 workflows to be reported Tier 1/Tier 2 only. Fix by raising `window_output_count` to ≥ 50 (suggest 53, with `baseline_output_count` scaled to 36) and recomputing every derived field in the entry (tier2 values, trend scale, tier3 range). METHODOLOGY governs over DATA_SPEC's example block, which shows 47; update that example in DATA_SPEC.md to match. No priced workflow may have n < 50.

2. **Off-scale trend arrays.** `trend_weekly_cost_per_output` must be consistent with the same entry's `tier2.cost_per_output_usd`. Currently `wf-lp-reporting` (trend mean $64.50 vs cost/output $115.63) and `wf-legal-review` (trend mean $357.50 vs $92.71) are on the wrong scale. Rescale so every workflow's 13-week mean is within ±15% of its `cost_per_output_usd`. Keep directions: lp-reporting worsening, legal-review improving, 3 improving / 1 worsening overall.

3. **Seat arithmetic must recompute from the rate card.** Adopt this model exactly: 74 provisioned = 65 active + 9 idle; quarterly seat cost = `seat_monthly_usd` × 3 = $174. Sum of workflow `seat_alloc_usd` = 65 × $174 = $11,310 (unvalued entries are inference-only). Waste finding `wf-004` = 9 × $174 = $1,566 — update `amount_usd`; DATA_SPEC's "~$2.4k" is an approximation and internal consistency wins (total Tier 1 becomes $9,366, still material at ~15.6% of spend). Recompute `fully_loaded_usd`, `spend_summary.total_usd`, `by_provider`, all tier2 values, and trend scales accordingly.

## Gate completeness fixes (same pass)

4. **Make Tier 3 recomputable from raw fields in the entry** (DATA_SPEC gate). Add `attributable_output_usd_low` and `attributable_output_usd_high` to each priced `tier3` object such that `ratio_low` = low ÷ `fully_loaded_usd` and `ratio_high` = high ÷ `fully_loaded_usd` (rounded to 1 decimal).

5. **validate.py gaps.** Remove the dangling comment block (lines ~70–76) describing a by-tier pricing check that does not exist. Add programmatic checks for: (a) per-workflow inference recomputes from the rate card — each `by_tier` USD implies token volume at the workflow's in:out mix, and implied tokens must match `tokens_in_m + tokens_out_m` within 0.5% (the current data reconciles exactly at 4:1 in:out); (b) trend mean within ±15% of `cost_per_output_usd`; (c) no workflow with `window_output_count` < 50 has `tier3.priced: true`; (d) seat reconciliation: workflow seat_alloc sum = active × seat_monthly × 3 and wf-004 amount = idle × seat_monthly × 3; (e) tier3 ratios recompute from the new numerator fields.

## Cosmetic

6. `benchmark.peer_set_label`: use an en dash — "Professional-services funds, 40–150 seats".

Everything else passed review and must not regress: all sums exact, tier2 recomputes exact, rate-card pricing exact at 4:1, waste findings wf-001–003 amounts, unvalued §6.5 language, demo notice, attribution-method spread across METHODOLOGY §3's three methods.
