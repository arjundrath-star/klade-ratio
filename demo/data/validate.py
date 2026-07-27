#!/usr/bin/env python3
"""Validate demo/data/firm_data.json against DATA_SPEC.md's consistency requirements.

Run: python3 demo/data/validate.py
Exits non-zero and prints every failure if any check fails.
"""
import json
import os
import sys

DATA_PATH = os.path.join(os.path.dirname(__file__), "firm_data.json")

ROUNDING_TOLERANCE_USD = 1.00  # "± rounding" per DATA_SPEC.md


def approx(a, b, tol=0.01):
    return abs(a - b) <= tol


def main():
    errors = []
    warnings = []

    with open(DATA_PATH) as f:
        data = json.load(f)

    workflows = data["workflows"]
    rate_card = data["rate_card"]["per_million_tokens"]

    # --- Structural shape ---
    if len(workflows) != 8:
        errors.append(f"Expected 8 workflows, found {len(workflows)}")
    if len(data["waste_findings"]) != 4:
        errors.append(f"Expected 4 waste findings, found {len(data['waste_findings'])}")
    window = data["meta"]["window"]
    if window["days"] != 90:
        errors.append(f"Window days should be 90, found {window['days']}")

    # --- Rate card sanity: must not match known real provider list price points exactly ---
    # (Klade demo rate card is fictional; spot-check it isn't a copy of a well-known public price.)
    known_real_price_points = {12.00, 3.00, 15.00, 75.00, 5.00, 0.25, 1.25}
    rate_values = {v for tier in rate_card.values() for v in tier.values()}
    if rate_values.issubset(known_real_price_points):
        warnings.append("Rate card values look suspiciously close to known public provider price points")

    # --- Per-workflow checks ---
    tier2_below_one = False
    tier3_below_one = False
    workflow_spend_total = 0.0

    for w in workflows:
        wid = w["id"]
        spend = w["spend"]

        # spend.fully_loaded_usd = inference_usd + seat_alloc_usd
        expected_fully_loaded = spend["inference_usd"] + spend["seat_alloc_usd"]
        if not approx(spend["fully_loaded_usd"], expected_fully_loaded, 0.02):
            errors.append(
                f"{wid}: fully_loaded_usd ({spend['fully_loaded_usd']}) != "
                f"inference_usd + seat_alloc_usd ({expected_fully_loaded})"
            )

        # by_tier entries sum to inference_usd
        by_tier_sum = round(sum(t["usd"] for t in spend["by_tier"]), 2)
        if not approx(by_tier_sum, spend["inference_usd"], 0.02):
            errors.append(
                f"{wid}: by_tier sum ({by_tier_sum}) != inference_usd ({spend['inference_usd']})"
            )

        # (a) Per-workflow inference recomputes from the rate card. Each by_tier USD implies a
        # token volume when priced at the workflow's own in:out mix (tokens_in_m : tokens_out_m).
        # For a tier, usd = tokens * (r*in_rate + out_rate) / (r + 1), where r is the in:out ratio;
        # so tokens = usd * (r + 1) / (r*in_rate + out_rate). The implied token total across tiers
        # must match tokens_in_m + tokens_out_m within 0.5% (the data reconciles exactly at 4:1).
        tokens_out_m = spend["tokens_out_m"]
        actual_tokens_m = spend["tokens_in_m"] + tokens_out_m
        if tokens_out_m <= 0:
            errors.append(f"{wid}: tokens_out_m must be > 0 to price the in:out mix")
        else:
            r = spend["tokens_in_m"] / tokens_out_m
            implied_tokens_m = 0.0
            for t in spend["by_tier"]:
                if t["tier"] not in rate_card:
                    errors.append(f"{wid}: unknown tier '{t['tier']}' not in rate_card")
                    continue
                tier_rate = rate_card[t["tier"]]
                implied_tokens_m += t["usd"] * (r + 1) / (r * tier_rate["in"] + tier_rate["out"])
            if actual_tokens_m > 0 and abs(implied_tokens_m - actual_tokens_m) / actual_tokens_m > 0.005:
                errors.append(
                    f"{wid}: inference does not recompute from rate card at {r:.3g}:1 in:out — "
                    f"by_tier implies {implied_tokens_m:.3f}M tokens vs "
                    f"tokens_in_m+tokens_out_m ({actual_tokens_m:.3f}M), >0.5%"
                )

        workflow_spend_total += spend["fully_loaded_usd"]

        # tier2 recompute
        t2 = w["tier2"]
        if t2["cost_per_output_usd"] > 0:
            expected_cpo = round(spend["fully_loaded_usd"] / w["window_output_count"], 2)
            if not approx(t2["cost_per_output_usd"], expected_cpo, 0.02):
                errors.append(
                    f"{wid}: tier2.cost_per_output_usd ({t2['cost_per_output_usd']}) != "
                    f"fully_loaded_usd / window_output_count ({expected_cpo})"
                )
            expected_mult = round(t2["baseline_cost_per_output_usd"] / t2["cost_per_output_usd"], 2)
            if not approx(t2["vs_baseline_multiple"], expected_mult, 0.02):
                errors.append(
                    f"{wid}: tier2.vs_baseline_multiple ({t2['vs_baseline_multiple']}) != "
                    f"baseline_cost_per_output_usd / cost_per_output_usd ({expected_mult})"
                )
            if t2["vs_baseline_multiple"] < 1.0:
                tier2_below_one = True

        # tier3 checks
        t3 = w["tier3"]
        if t3.get("priced"):
            if not (t3["ratio_low"] < t3["ratio_high"]):
                errors.append(
                    f"{wid}: tier3 ratio_low ({t3['ratio_low']}) must be < ratio_high ({t3['ratio_high']})"
                )
            if not (0.4 <= t3["ratio_low"] <= 6.0 and 0.4 <= t3["ratio_high"] <= 6.0):
                errors.append(
                    f"{wid}: tier3 range [{t3['ratio_low']}, {t3['ratio_high']}] outside plausible 0.4x-6x band"
                )
            if t3["ratio_low"] < 1.0:
                tier3_below_one = True
            if not t3.get("assumptions"):
                errors.append(f"{wid}: tier3 priced workflow missing assumptions")
            if not t3.get("attribution_method"):
                errors.append(f"{wid}: tier3 priced workflow missing attribution_method")

            # (c) A workflow below the METHODOLOGY §5 minimum (n < 50) may not carry a priced Tier 3.
            if w["window_output_count"] < 50:
                errors.append(
                    f"{wid}: window_output_count ({w['window_output_count']}) < 50 but "
                    f"tier3.priced is true (violates METHODOLOGY §5)"
                )

            # (e) Tier 3 ratios recompute from the attributable-output numerators over fully_loaded_usd.
            for bound in ("low", "high"):
                num_key = f"attributable_output_usd_{bound}"
                ratio_key = f"ratio_{bound}"
                if num_key not in t3:
                    errors.append(f"{wid}: tier3 priced workflow missing {num_key}")
                    continue
                expected_ratio = round(t3[num_key] / spend["fully_loaded_usd"], 1)
                if not approx(t3[ratio_key], expected_ratio, 0.001):
                    errors.append(
                        f"{wid}: tier3.{ratio_key} ({t3[ratio_key]}) != "
                        f"{num_key} / fully_loaded_usd ({expected_ratio})"
                    )

        # trend array: 13 weekly points
        trend = w["trend_weekly_cost_per_output"]
        if len(trend) != 13:
            errors.append(f"{wid}: trend array has {len(trend)} points, expected 13")

        # (b) Trend mean must be consistent with the entry's own cost_per_output_usd (±15%).
        cpo = w["tier2"]["cost_per_output_usd"]
        if trend and cpo > 0:
            trend_mean = sum(trend) / len(trend)
            if abs(trend_mean - cpo) / cpo > 0.15:
                errors.append(
                    f"{wid}: trend mean ({round(trend_mean, 2)}) is off-scale vs "
                    f"tier2.cost_per_output_usd ({cpo}), >15%"
                )

    # --- Global: at least one workflow below 1.0x somewhere (tier2 multiple or tier3 low bound) ---
    if not (tier2_below_one or tier3_below_one):
        errors.append("No workflow reports a ratio below 1.0x anywhere (tier2 multiple or tier3 ratio_low)")

    # --- Trend directionality: 2-3 improving, 1 worsening, rest can be flat/mixed ---
    improving = 0
    worsening = 0
    for w in workflows:
        trend = w["trend_weekly_cost_per_output"]
        if len(trend) == 13:
            delta = trend[-1] - trend[0]
            relative_delta = delta / trend[0] if trend[0] else 0.0
            if relative_delta < -0.03:
                improving += 1
            elif relative_delta > 0.03:
                worsening += 1
    if not (2 <= improving <= 3):
        errors.append(f"Expected 2-3 improving trend workflows, found {improving}")
    if worsening < 1:
        errors.append(f"Expected at least 1 worsening trend workflow, found {worsening}")

    # --- Workflow spends sum to spend_summary.total_usd (± rounding) ---
    total_usd = data["spend_summary"]["total_usd"]
    if not approx(workflow_spend_total, total_usd, ROUNDING_TOLERANCE_USD):
        errors.append(
            f"Sum of workflow fully_loaded_usd ({round(workflow_spend_total, 2)}) != "
            f"spend_summary.total_usd ({total_usd}), tolerance {ROUNDING_TOLERANCE_USD}"
        )

    total_inference = round(sum(w["spend"]["inference_usd"] for w in workflows), 2)

    # by_provider sums to total_usd
    by_provider = data["spend_summary"]["by_provider"]
    by_provider_sum = round(sum(p["usd"] for p in by_provider), 2)
    if not approx(by_provider_sum, total_usd, ROUNDING_TOLERANCE_USD):
        errors.append(
            f"spend_summary.by_provider sum ({by_provider_sum}) != total_usd ({total_usd})"
        )

    # by_provider must decompose: each row usd = inference_usd + seats_usd, and the row
    # components sum to total workflow inference and to the active-seat allocation respectively.
    # (total_usd is fully accounted by inference + seats, so no free-floating tooling row exists.)
    for p in by_provider:
        for key in ("inference_usd", "seats_usd"):
            if key not in p:
                errors.append(f"by_provider row '{p.get('provider')}' missing {key}")
        if "inference_usd" in p and "seats_usd" in p:
            expected_row_usd = round(p["inference_usd"] + p["seats_usd"], 2)
            if not approx(p["usd"], expected_row_usd, 0.02):
                errors.append(
                    f"by_provider row '{p.get('provider')}': usd ({p['usd']}) != "
                    f"inference_usd + seats_usd ({expected_row_usd})"
                )
    by_provider_inference_sum = round(sum(p.get("inference_usd", 0) for p in by_provider), 2)
    if not approx(by_provider_inference_sum, total_inference, ROUNDING_TOLERANCE_USD):
        errors.append(
            f"spend_summary.by_provider inference_usd sum ({by_provider_inference_sum}) != "
            f"total workflow inference ({total_inference})"
        )
    by_provider_seats_sum = round(sum(p.get("seats_usd", 0) for p in by_provider), 2)
    expected_seats_total = round(
        data["spend_summary"]["seats"]["active"] * data["rate_card"]["seat_monthly_usd"] * 3, 2
    )
    if not approx(by_provider_seats_sum, expected_seats_total, 0.02):
        errors.append(
            f"spend_summary.by_provider seats_usd sum ({by_provider_seats_sum}) != "
            f"active seats * seat_monthly_usd * 3 ({expected_seats_total})"
        )

    # by_model_tier sums to total inference spend across workflows
    by_tier_sum = round(sum(t["usd"] for t in data["spend_summary"]["by_model_tier"]), 2)
    if not approx(by_tier_sum, total_inference, ROUNDING_TOLERANCE_USD):
        errors.append(
            f"spend_summary.by_model_tier sum ({by_tier_sum}) != total inference spend ({total_inference})"
        )

    # by_program (subscriptions + API keys) sums to total_usd, and its API-key rows
    # decompose the "Other metered providers" provider row exactly.
    by_program = data["spend_summary"].get("by_program", [])
    if not by_program:
        errors.append("spend_summary.by_program missing or empty")
    else:
        for row in by_program:
            for field in ("program", "type", "owner", "keys", "usd"):
                if field not in row:
                    errors.append(f"by_program row {row.get('program', '?')}: missing field '{field}'")
        by_program_sum = round(sum(r["usd"] for r in by_program), 2)
        if not approx(by_program_sum, total_usd, ROUNDING_TOLERANCE_USD):
            errors.append(
                f"spend_summary.by_program sum ({by_program_sum}) != total_usd ({total_usd})"
            )
        prog_usd = sorted(round(r["usd"], 2) for r in by_program)
        prov_usd = sorted(round(p["usd"], 2) for p in by_provider)
        if prog_usd != prov_usd:
            errors.append(
                f"by_program amounts {prog_usd} do not match by_provider amounts {prov_usd} row-for-row"
            )

    # weekly_spend: 13 weeks summing to total_usd; annotation points at the spike week
    weekly = data["spend_summary"].get("weekly_spend", {})
    weeks = weekly.get("weeks", [])
    if len(weeks) != 13:
        errors.append(f"weekly_spend.weeks should have 13 entries, found {len(weeks)}")
    elif not approx(round(sum(weeks), 2), total_usd, ROUNDING_TOLERANCE_USD):
        errors.append(f"weekly_spend sum ({round(sum(weeks), 2)}) != total_usd ({total_usd})")
    ann = weekly.get("annotation")
    if ann and weeks and weeks[ann["week_index"]] != max(weeks):
        errors.append("weekly_spend annotation does not point at the maximum week")

    # usage_types: rows sum to total metered inference
    usage = data["spend_summary"].get("usage_types", {}).get("rows", [])
    usage_sum = round(sum(r["usd"] for r in usage), 2)
    provider_inference = round(sum(p["inference_usd"] for p in by_provider), 2)
    if not approx(usage_sum, provider_inference, ROUNDING_TOLERANCE_USD):
        errors.append(f"usage_types sum ({usage_sum}) != total metered inference ({provider_inference})")

    # --- Per-week splits (additive fields; window control depends on them) ---
    # by_program[].weekly_usd: 13 fully-loaded weekly figures per program. Each program's
    # weeks sum to its window usd; each week's column sums to weekly_spend.weeks[w].
    if weeks and by_program:
        for row in by_program:
            wk = row.get("weekly_usd")
            if not wk or len(wk) != 13:
                errors.append(f"by_program row '{row.get('program')}': weekly_usd missing or not 13 entries")
                continue
            if any(v < 0 for v in wk):
                errors.append(f"by_program row '{row.get('program')}': weekly_usd has negative entries")
            if not approx(round(sum(wk), 2), row["usd"], 0.02):
                errors.append(
                    f"by_program row '{row.get('program')}': weekly_usd sum ({round(sum(wk), 2)}) != usd ({row['usd']})"
                )
        if all(len(r.get("weekly_usd", [])) == 13 for r in by_program):
            for w_i, week_total in enumerate(weeks):
                col = round(sum(r["weekly_usd"][w_i] for r in by_program), 2)
                if not approx(col, week_total, 0.02):
                    errors.append(
                        f"by_program weekly_usd column {w_i} ({col}) != weekly_spend.weeks[{w_i}] ({week_total})"
                    )

    # usage_types rows[].weekly_usd: 13 metered-inference weekly figures. Row sums to the row's
    # usd; each week's column sums to weekly_spend.weeks[w] minus the flat weekly seat share
    # (seat licenses are flat across the window: sum(by_provider.seats_usd) / 13).
    seats_total_usd = round(sum(p.get("seats_usd", 0) for p in by_provider), 2)
    seats_weekly_flat = round(seats_total_usd / 13, 2)
    if weeks and usage:
        for row in usage:
            wk = row.get("weekly_usd")
            if not wk or len(wk) != 13:
                errors.append(f"usage_types row '{row.get('type')}': weekly_usd missing or not 13 entries")
                continue
            if any(v < 0 for v in wk):
                errors.append(f"usage_types row '{row.get('type')}': weekly_usd has negative entries")
            if not approx(round(sum(wk), 2), row["usd"], 0.02):
                errors.append(
                    f"usage_types row '{row.get('type')}': weekly_usd sum ({round(sum(wk), 2)}) != usd ({row['usd']})"
                )
        if all(len(r.get("weekly_usd", [])) == 13 for r in usage):
            for w_i, week_total in enumerate(weeks):
                col = round(sum(r["weekly_usd"][w_i] for r in usage), 2)
                expected_col = round(week_total - seats_weekly_flat, 2)
                if not approx(col, expected_col, 0.02):
                    errors.append(
                        f"usage_types weekly_usd column {w_i} ({col}) != weeks[{w_i}] - flat seat share ({expected_col})"
                    )

    # The spike week must live where the annotation says it does, in both new splits:
    # the program carrying the runaway finding, and the usage row that prices its API calls.
    if ann and by_program:
        finding_ids = {f["id"] for f in data["waste_findings"]}
        for row in by_program:
            linked = row.get("waste_finding_ids")
            if linked is None:
                continue
            unknown = set(linked) - finding_ids
            if unknown:
                errors.append(f"by_program row '{row.get('program')}': waste_finding_ids {sorted(unknown)} not in waste_findings")
            wk = row.get("weekly_usd")
            if "wf-002" in linked and wk and wk.index(max(wk)) != ann["week_index"]:
                errors.append(
                    f"by_program row '{row.get('program')}' carries the runaway finding but its weekly max "
                    f"is not at annotation week {ann['week_index']}"
                )

    # top_seats: spend accounting only — no ratio/score fields allowed; sums must stay
    # below total inference; median below the top seat
    top = data["spend_summary"].get("top_seats", {})
    seat_rows = top.get("rows", [])
    forbidden = {"ratio", "ratio_low", "ratio_high", "score", "percentile"}
    for r in seat_rows:
        if forbidden & set(r.keys()):
            errors.append(f"top_seats row {r.get('name')}: carries scoring fields {forbidden & set(r.keys())} — spend accounting only (Methodology §7)")
    seat_sum = round(sum(r["usd"] for r in seat_rows), 2)
    if seat_sum >= provider_inference:
        errors.append(f"top_seats sum ({seat_sum}) >= total metered inference ({provider_inference})")
    if seat_rows and top.get("median_seat_usd", 0) >= max(r["usd"] for r in seat_rows):
        errors.append("top_seats median_seat_usd should sit below the top seat")

    # --- (d) Seat reconciliation from the rate card ---
    # Active seats are allocated to workflows; idle seats are the wf-004 waste finding.
    # quarterly seat cost = seat_monthly_usd * 3.
    seats = data["spend_summary"]["seats"]
    seat_monthly = data["rate_card"]["seat_monthly_usd"]
    quarterly_seat_cost = seat_monthly * 3
    active = seats["active"]
    idle = seats["provisioned"] - active
    seat_alloc_sum = round(sum(w["spend"]["seat_alloc_usd"] for w in workflows), 2)
    expected_seat_alloc = round(active * quarterly_seat_cost, 2)
    if not approx(seat_alloc_sum, expected_seat_alloc, 0.02):
        errors.append(
            f"Sum of workflow seat_alloc_usd ({seat_alloc_sum}) != "
            f"active seats * seat_monthly_usd * 3 ({expected_seat_alloc})"
        )
    wf004 = next((f for f in data["waste_findings"] if f["id"] == "wf-004"), None)
    if wf004 is None:
        errors.append("Expected idle-seat waste finding wf-004 not found")
    else:
        expected_idle_waste = round(idle * quarterly_seat_cost, 2)
        if not approx(wf004["amount_usd"], expected_idle_waste, 0.02):
            errors.append(
                f"wf-004 amount_usd ({wf004['amount_usd']}) != "
                f"idle seats * seat_monthly_usd * 3 ({expected_idle_waste})"
            )

    # --- Waste findings reference valid workflow ids (or None for firm-wide findings) ---
    workflow_by_id = {w["id"]: w for w in workflows}
    for finding in data["waste_findings"]:
        wid = finding.get("workflow_id")
        if wid is not None and wid not in workflow_by_id:
            errors.append(f"waste_finding {finding['id']}: workflow_id '{wid}' not found among workflows")

    # A workflow-scoped Tier 1 finding is arithmetic on that workflow's observed telemetry, so
    # its amount can never exceed the workflow's own metered inference spend.
    for finding in data["waste_findings"]:
        wid = finding.get("workflow_id")
        if wid is not None and wid in workflow_by_id:
            wf_inference = workflow_by_id[wid]["spend"]["inference_usd"]
            if finding["amount_usd"] > wf_inference + ROUNDING_TOLERANCE_USD:
                errors.append(
                    f"waste_finding {finding['id']}: amount_usd ({finding['amount_usd']}) exceeds "
                    f"workflow {wid} inference_usd ({wf_inference})"
                )

    # wf-001 (tier mismatch) must recompute from an in-file basis: the observed frontier spend
    # repriced at the mid tier. The basis frontier figure must equal the workflow's frontier
    # by_tier entry, and amount_usd = observed_frontier_usd - mid_equivalent_usd (whole dollars).
    wf001 = next((f for f in data["waste_findings"] if f["id"] == "wf-001"), None)
    if wf001 is None:
        errors.append("Expected tier-mismatch waste finding wf-001 not found")
    else:
        basis = wf001.get("basis")
        if not basis or "observed_frontier_usd" not in basis or "mid_equivalent_usd" not in basis:
            errors.append("wf-001: missing basis with observed_frontier_usd and mid_equivalent_usd")
        else:
            ds = workflow_by_id.get(wf001["workflow_id"])
            frontier_entry = next(
                (t for t in ds["spend"]["by_tier"] if t["tier"] == "frontier"), None
            ) if ds else None
            if frontier_entry is None:
                errors.append("wf-001: workflow has no frontier by_tier entry to match its basis")
            elif not approx(basis["observed_frontier_usd"], frontier_entry["usd"], 0.02):
                errors.append(
                    f"wf-001: basis.observed_frontier_usd ({basis['observed_frontier_usd']}) != "
                    f"workflow frontier by_tier usd ({frontier_entry['usd']})"
                )
            recomputed = round(basis["observed_frontier_usd"] - basis["mid_equivalent_usd"])
            if not approx(wf001["amount_usd"], recomputed, 0.5):
                errors.append(
                    f"wf-001: amount_usd ({wf001['amount_usd']}) != "
                    f"round(observed_frontier_usd - mid_equivalent_usd) ({recomputed})"
                )

    # --- Unvalued workflows carry no ratio fields ---
    for u in data["unvalued"]:
        if "tier2" in u or "tier3" in u or "ratio_low" in u or "ratio_high" in u:
            errors.append(f"unvalued entry '{u.get('name')}' must not carry ratio fields")

    # --- Demo notice present ---
    if not data["meta"].get("demo") or "fictional" not in data["meta"].get("demo_notice", "").lower():
        errors.append("meta.demo_notice must be present and mention the data is fictional")

    # --- Report ---
    print(f"Checked {len(workflows)} workflows, {len(data['waste_findings'])} waste findings.")
    print(f"Total spend: ${total_usd:,.2f}  |  Sum of workflow spends: ${workflow_spend_total:,.2f}")
    print(f"Improving trends: {improving}  |  Worsening trends: {worsening}")
    print(f"At least one sub-1.0x ratio present: {tier2_below_one or tier3_below_one}")

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\nFAILED: {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print("\nOK: all consistency checks passed.")
    sys.exit(0)


if __name__ == "__main__":
    main()
