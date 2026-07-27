# DATA_SPEC.md — `demo/data/firm_data.json`

Fictional demo customer: **Meridian Ridge Capital** — growth-stage venture fund, ~60 people (28 investment, 12 platform/portfolio support, 20 ops/finance/IR), Boston. Observation window: 90 days (Apr 15 – Jul 14, 2026). All figures fictional; internally consistent is the requirement.

The schema is sector-agnostic: nothing outside `firm` and workflow `name`/`output_unit` strings is VC-specific. Swapping the JSON must re-render the dashboard for an insurer or law firm with zero code changes.

## Top-level shape

```json
{
  "meta": { "schema_version": "0.1", "methodology_version": "0.1",
            "window": {"start": "2026-04-15", "end": "2026-07-14", "days": 90},
            "demo": true, "demo_notice": "Demonstration data — Meridian Ridge Capital is fictional" },
  "firm": { "name": "Meridian Ridge Capital", "type": "Growth-stage venture fund",
            "headcount": 60, "location": "Boston, MA" },
  "spend_summary": { "total_usd": 0,
                     "by_provider": [ {"provider": "", "usd": 0, "inference_usd": 0, "seats_usd": 0} ],
                     "by_model_tier": [],
                     "by_program": [ {"program": "", "type": "", "owner": "", "keys": 0, "usd": 0, "note": "(optional)"} ],
                     "seats": {"provisioned": 0, "active": 0, "monthly_cost_usd": 0} },
  "workflows": [ /* 8 entries, shape below */ ],
  "waste_findings": [ /* 4 entries, shape below */ ],
  "benchmark": { "peer_set_label": "Professional-services funds, 40–150 seats", "n": 11,
                 "disclosure": "Early benchmark; weight accordingly" },
  "unvalued": [ /* workflows reported without ratios */ ]
}
```

## Workflow entry

```json
{
  "id": "wf-diligence-memos",
  "name": "Diligence memo drafting",
  "team": "Investment",
  "output_unit": "memos completed",
  "system_of_record": "DealCloud",
  "window_output_count": 53,
  "baseline_output_count": 36,
  "spend": { "tokens_in_m": 0, "tokens_out_m": 0, "inference_usd": 0,
             "seat_alloc_usd": 0, "fully_loaded_usd": 0,
             "by_tier": [{"tier": "frontier", "usd": 0}, {"tier": "mid", "usd": 0}, {"tier": "small", "usd": 0}] },
  "tier1_waste_usd": 0,
  "tier2": { "cost_per_output_usd": 0, "baseline_cost_per_output_usd": 0,
             "benchmark_percentile": 0, "vs_baseline_multiple": 0 },
  "tier3": { "priced": true, "attribution_method": "pre-adoption baseline, trend-adjusted",
             "ratio_low": 0, "ratio_high": 0,
             "attributable_output_usd_low": 0, "attributable_output_usd_high": 0,
             "assumptions": ["..."] },
  "trend_weekly_cost_per_output": [ /* 13 numbers, sparkline */ ],
  "notes": ""
}
```

## The 8 workflows

| id | name | output_unit | system_of_record | tier3 priced? |
|---|---|---|---|---|
| wf-deal-screening | Deal screening | deals screened | Affinity | no (Tier 2 only) |
| wf-diligence-memos | Diligence memo drafting | memos completed | DealCloud | yes (proxy: analyst-hour rate) |
| wf-market-research | Market research briefs | briefs delivered | shared drive index | no (Tier 2 only) |
| wf-lp-reporting | LP reporting | reports issued | fund admin portal | yes (admin fee-linked) |
| wf-portfolio-support | Portfolio support requests | requests resolved | Linear | no (Tier 2 only) |
| wf-legal-review | Legal document review | documents reviewed | Ironclad | yes (external counsel rate delta) |
| wf-ic-prep | IC meeting prep | IC packets | board portal | no (Tier 2 only) |
| wf-sourcing-outreach | Sourcing outreach | qualified responses | Affinity | no (Tier 2 only) |

Plus `unvalued`: ["Partner thesis writing", "Internal dashboards"] — spend reported, no ratio, with the standing METHODOLOGY §6.5 language.

## The 4 planted waste findings (Tier 1)

1. **Tier mismatch** — frontier-model tokens on deal-screening classification with a defined mid-tier policy equivalent. ~$3.8k/quarter. Status: remediable via routing policy. Carries a `basis` object `{observed_frontier_usd, mid_equivalent_usd}` so the amount is derivable arithmetic per METHODOLOGY §3 (Tier 1 = arithmetic on observed telemetry): `amount_usd = observed_frontier_usd − mid_equivalent_usd`, rounded to whole dollars. `observed_frontier_usd` equals the workflow's frontier `by_tier` entry; `mid_equivalent_usd` is that frontier spend repriced at the rate card's blended mid-tier rate ($4.40/M vs $21.60/M frontier at the 4:1 in:out mix).
2. **Runaway agent** — a sourcing-outreach agent loop retried enrichment 11k times over one weekend. ~$2.1k one-time + recurrence risk. Status: step-budget fix.
3. **Duplicate scheduled inference** — market-research brief job running against both providers nightly, one output unconsumed. ~$1.9k/quarter.
4. **Idle seats** — 9 of 74 provisioned seats with zero usage in window. ~$1.6k/quarter (9 × seat_monthly × 3).

Total Tier 1: ~$9.4k against ~$60k quarterly fully-loaded spend — material but believable (≈15.6%), and consistent with the "verified savings ÷ fee ≥ 4×" narrative at a notional mid-market fee. (Individual finding dollars are computed from the rate card and win over these approximations where they differ.)

## Consistency requirements (the gate)

- `fully_loaded_usd` per workflow = inference + seat allocation; workflow spends sum to `spend_summary.total_usd` (± rounding)
- `spend_summary.by_provider` decomposes with no free-floating tooling row: each row = `{provider, usd, inference_usd, seats_usd}` with `usd = inference_usd + seats_usd`; row `inference_usd` sum to total workflow inference; row `seats_usd` sum to `active × seat_monthly_usd × 3`; row `usd` sum to `total_usd`
- Every workflow-scoped waste finding's `amount_usd` ≤ that workflow's `inference_usd` (a Tier 1 finding is arithmetic on observed telemetry, never more than the workflow spent)
- Tier-mismatch finding wf-001 recomputes from its `basis`: `amount_usd = round(observed_frontier_usd − mid_equivalent_usd)`, and `basis.observed_frontier_usd` equals the workflow's frontier `by_tier` entry
- Every `tier2` and `tier3` value recomputes from the raw fields in the same entry. Tier 3 ratios recompute as `attributable_output_usd_low/high ÷ fully_loaded_usd` (rounded to 1 decimal)
- `ratio_low < ratio_high`; ranges plausible (0.4×–6× band across workflows; include at least one workflow *below* 1.0× — a ratio that only ever flatters is not credible)
- No priced Tier 3 on a workflow with `window_output_count` < 50 (METHODOLOGY §5); such workflows are Tier 1/Tier 2 only
- Per-workflow inference recomputes from the rate card at the workflow's in:out token mix (4:1 in this dataset), within 0.5%
- Trend arrays: 13 weekly points, mild noise, direction consistent with the narrative (2–3 improving, 1 worsening); each array's mean within ±15% of the same entry's `cost_per_output_usd`
- Seats reconcile from the rate card: workflow `seat_alloc_usd` sum = active × `seat_monthly_usd` × 3; idle-seat waste (wf-004) = (provisioned − active) × `seat_monthly_usd` × 3
- All model-tier pricing consistent with one internal fictional rate card (do not copy real provider price lists)
- `spend_summary.by_program` (subscriptions + API keys, added Jul 27): rows carry `program/type/owner/keys/usd` (+ optional `note`); rows sum to `total_usd`; rows whose `type` starts with "API key" sum exactly to the `Other metered providers` provider row. Program names may be real vendors (Exa, Deepgram, People Data Labs) — this is spend attribution on fictional amounts, not claims about the vendors.
