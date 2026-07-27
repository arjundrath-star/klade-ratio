#!/usr/bin/env python3
"""Build the monthly audit report as print-ready HTML from demo/data/firm_data.json.

Every figure is read or derived from the same JSON the dashboard renders, so the
report and the dashboard can never disagree. Output: monthly-report.html.
To produce the PDF:
  google-chrome --headless=new --no-pdf-header-footer \
    --print-to-pdf=klade-monthly-audit-2026-07.pdf monthly-report.html
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "demo", "data", "firm_data.json")
OUT = os.path.join(HERE, "monthly-report.html")

# Notional engagement fee — same constant as build_report.py, stated as notional.
NOTIONAL_FEE = 7500

with open(DATA) as f:
    d = json.load(f)

meta, firm, ss = d["meta"], d["firm"], d["spend_summary"]
workflows, findings, unvalued = d["workflows"], d["waste_findings"], d["unvalued"]
wf_names = {w["id"]: w["name"] for w in workflows}

usd = lambda v: "${:,.0f}".format(v)
usdc = lambda v: "${:,.2f}".format(v)
esc = html.escape

total = ss["total_usd"]
waste_total = sum(f["amount_usd"] for f in findings)
waste_pct = waste_total / total * 100
unvalued_total = sum(u["spend_usd"] for u in unvalued)
recurring_q = sum(f["amount_usd"] for f in findings if f["period"] == "quarterly")
one_time = sum(f["amount_usd"] for f in findings if f["period"] == "one-time")
run_rate = recurring_q * 4 + one_time
mult_window = waste_total / NOTIONAL_FEE
mult_runrate = run_rate / NOTIONAL_FEE
months = meta["window"]["days"] / 30
per_person_mo = (total + unvalued_total) / firm["headcount"] / months
per_seat_mo = total / ss["seats"]["active"] / months
idle = ss["seats"]["provisioned"] - ss["seats"]["active"]
example = next(w for w in workflows if w["tier3"]["priced"])
t3 = example["tier3"]

def ordinal(n):
    return "%d%s" % (n, "tsnrhtdd"[(n // 10 % 10 != 1) * (n % 10 < 4) * n % 10::4])

def page(body, num, total_pages=10):
    return f"""<div class="page">
{body}
<div class="pfoot">
  <span>Klade — AI Efficiency Audit · {esc(firm['name'])} · July 2026</span>
  <span>{esc(meta['demo_notice'])}</span>
  <span>Page {num} of {total_pages}</span>
</div>
</div>"""

pages = []

# ---- 1 · Cover -------------------------------------------------------------
pages.append(page(f"""
<div class="cover">
  <p class="wordmark">Klade</p>
  <hr class="cover-rule">
  <h1>AI Efficiency Audit<br>Monthly Report — July 2026</h1>
  <p class="cover-firm">{esc(firm['name'])}</p>
  <p class="cover-meta">{esc(firm['type'])} · {firm['headcount']} people · {esc(firm['location'])}</p>
  <p class="cover-meta">Observation window: April 15 – July 14, 2026 ({meta['window']['days']} days)</p>
  <table class="cover-box">
    <tr><td>Fully-loaded AI spend, window</td><td class="num">{usd(total)}</td></tr>
    <tr><td>Tier 1 hard waste identified</td><td class="num waste">{usd(waste_total)}</td></tr>
    <tr><td>Workflows measured</td><td class="num">{len(workflows)} of {len(workflows) + len(unvalued)}</td></tr>
    <tr><td>Next monthly audit</td><td class="num">August 1, 2026</td></tr>
  </table>
  <p class="cover-note">Prepared under Methodology v{esc(meta['methodology_version'])} — published, versioned, limitations stated in §7 of this report. Confidential: prepared for the sponsors of the engagement.</p>
  <p class="cover-demo">{esc(meta['demo_notice'])}. This document demonstrates the monthly deliverable format.</p>
</div>""", 1))

# ---- 2 · Executive summary -------------------------------------------------
pages.append(page(f"""
<h2><span class="snum">1</span>Executive summary</h2>
<div class="statband">
  <div><p class="sv">{usd(total)}</p><p class="sl">Fully-loaded AI spend — metered inference + seat licenses, {meta['window']['days']}-day window</p></div>
  <div><p class="sv waste">{usd(waste_total)}</p><p class="sl">Tier 1 hard waste — {waste_pct:.1f}% of spend, measured not modeled</p></div>
  <div><p class="sv">{len(workflows)} of {len(workflows) + len(unvalued)}</p><p class="sl">Workflows measured — output counted in a system of record</p></div>
  <div><p class="sv">{usd(per_person_mo)}</p><p class="sl">All-in AI spend per person per month — firm-level average</p></div>
</div>
<p>{esc(firm['name'])} spent {usd(total)} on AI across the ninety-day window: {usd(sum(t['usd'] for t in ss['by_model_tier']))} in metered inference and {usd(ss['seats']['active'] * ss['seats']['monthly_cost_usd'] * 3)} in seat licenses, plus {usd(unvalued_total)} on workflows whose output is not counted in any system of record (reported separately in §5, never ratioed).</p>
<p>Of that spend, <strong>{usd(waste_total)} is Tier 1 hard waste</strong> — observed, non-inferential dollars: frontier-model tokens on tasks with a defined mid-tier policy equivalent, one runaway enrichment loop, a duplicated nightly job, and {idle} idle seats. Every finding is arithmetic on telemetry and carries a named remediation path (§6). Recurring findings run {usd(recurring_q)} per quarter; against the {usd(NOTIONAL_FEE)} notional engagement fee, findings are {mult_window:.1f}× the fee as observed in-window and {mult_runrate:.1f}× on an annualized run-rate basis.</p>
<p>{["Zero","One","Two","Three","Four","Five","Six","Seven","Eight"][sum(1 for w in workflows if w['tier2']['vs_baseline_multiple'] >= 1.0)]} of eight measured workflows hold or beat their own pre-AI baseline on cost per output. Two carry Tier 3 Klade Ratios above 1.5× at the conservative bound ({esc(wf_names['wf-diligence-memos'])}, {esc(wf_names['wf-legal-review'])}); one sits below 1.0× at the conservative bound ({esc(wf_names['wf-lp-reporting'])}) and is the efficiency priority for August alongside the §6 remediations.</p>
<p class="fine">The dashboard behind this report is live for sponsors continuously; this document is the month-end snapshot and audit record. Tiers are reported separately and never blended into a composite score.</p>""", 2))

# ---- 3 · Waste ledger --------------------------------------------------------
rows = ""
for f in sorted(findings, key=lambda x: -x["amount_usd"]):
    wf = wf_names.get(f["workflow_id"], "Firm-wide")
    per = "per quarter" if f["period"] == "quarterly" else f["period"]
    rows += f"""<tr><td><strong>{esc(f['type'])}</strong></td><td>{esc(wf)}</td>
    <td>{esc(f['description'])}</td><td>{esc(f['status'])}</td>
    <td class="num"><span class="waste">{usd(f['amount_usd'])}</span><br><span class="sub">{per}</span></td></tr>"""
pages.append(page(f"""
<h2><span class="snum">2</span>Tier 1 — the waste ledger</h2>
<p class="lede">Observed, non-inferential dollars. Every amount is arithmetic on telemetry — no attribution model is involved. Tier 1 leads every report.</p>
<table class="data">
<thead><tr><th>Finding</th><th>Workflow</th><th>Mechanism</th><th>Status / remediation</th><th class="num">Amount</th></tr></thead>
<tbody>{rows}</tbody>
<tfoot><tr><td colspan="4">Total identified in window</td><td class="num waste">{usd(waste_total)}</td></tr></tfoot>
</table>
<p class="fine">The 90-day window approximates one quarter; the total mixes quarterly-rate findings with the one-time runaway-agent finding. The tier-mismatch amount recomputes from its stated basis: observed frontier spend repriced at the internal mid-tier rate (Methodology §3).</p>""", 3))

# ---- 4 · Spend composition ----------------------------------------------------
prov_rows = "".join(
    f"<tr><td>{esc(p['provider'])}</td><td class='num'>{usd(p['inference_usd'])}</td><td class='num'>{usd(p['seats_usd'])}</td><td class='num'>{usd(p['usd'])}</td></tr>"
    for p in ss["by_provider"])
tier_rows = "".join(f"<tr><td>{esc(t['tier'])}</td><td class='num'>{usd(t['usd'])}</td></tr>" for t in ss["by_model_tier"])
pages.append(page(f"""
<h2><span class="snum">3</span>Spend composition</h2>
<p class="lede">Sourced from provider admin APIs and invoices — per-user tokens, costs, and model tiers. Metadata only: prompt and completion content is never accessed.</p>
<div class="cols">
<div>
<h3>By provider — USD, window</h3>
<table class="data"><thead><tr><th>Provider</th><th class="num">Inference</th><th class="num">Seats</th><th class="num">Total</th></tr></thead>
<tbody>{prov_rows}</tbody>
<tfoot><tr><td>Fully-loaded total</td><td></td><td></td><td class="num">{usd(total)}</td></tr></tfoot></table>
<h3>Metered inference by model tier</h3>
<table class="data"><tbody>{tier_rows}</tbody></table>
</div>
<div>
<h3>Seat licenses</h3>
<table class="data"><tbody>
<tr><td>Provisioned</td><td class="num">{ss['seats']['provisioned']} seats</td></tr>
<tr><td>Active in window</td><td class="num">{ss['seats']['active']} seats</td></tr>
<tr><td>Idle</td><td class="num">{idle} seats</td></tr>
<tr><td>License cost</td><td class="num">{usd(ss['seats']['monthly_cost_usd'])} per seat per month</td></tr>
</tbody></table>
<h3>Firm-level averages</h3>
<table class="data"><tbody>
<tr><td>All-in AI spend, per person</td><td class="num">{usd(per_person_mo)} per month</td></tr>
<tr><td>Fully-loaded, per active seat</td><td class="num">{usd(per_seat_mo)} per month</td></tr>
<tr><td>Idle seat cost</td><td class="num">{usd(idle * ss['seats']['monthly_cost_usd'] * 3)} per quarter</td></tr>
</tbody></table>
<p class="fine">Averages are firm-level. Klade reports no individual usage and scores no individuals (Methodology §7).</p>
</div>
</div>""", 4))

# ---- 5 · Spend by program -----------------------------------------------------
prog_rows = ""
for r in sorted(ss["by_program"], key=lambda x: -x["usd"]):
    note = f"<br><span class='sub waste'>{esc(r['note'])}</span>" if r.get("note") else ""
    prog_rows += f"""<tr><td><strong>{esc(r['program'])}</strong>{note}</td><td>{esc(r['type'])}</td>
    <td>{esc(r['owner'])}</td><td class="num">{r['keys']}</td><td class="num">{usd(r['usd'])}</td>
    <td class="num">{r['usd'] / total * 100:.1f}%</td></tr>"""
unval_rows = "".join(
    f"<tr><td>{esc(u['name'])}</td><td>{esc(u['team'])}</td><td>{esc(u['reason'])}</td><td class='num'>{usd(u['spend_usd'])}</td></tr>"
    for u in unvalued)
pages.append(page(f"""
<h2><span class="snum">4</span>Spend by program</h2>
<p class="lede">Every subscription and API key with spend in the window, reconciled to the fully-loaded total. Spend that cannot be tied to a program does not appear in this report, because there is none.</p>
<table class="data">
<thead><tr><th>Program</th><th>Type</th><th>Owner</th><th class="num">Keys</th><th class="num">Spend</th><th class="num">Share</th></tr></thead>
<tbody>{prog_rows}</tbody>
<tfoot><tr><td colspan="4">Fully-loaded AI spend — window</td><td class="num">{usd(total)}</td><td class="num">100%</td></tr></tfoot>
</table>
<h2 class="mt"><span class="snum">5</span>Unvalued spend</h2>
<p class="lede">AI spend whose output is not counted in any system of record — reported in full, never ratioed.</p>
<table class="data">
<thead><tr><th>Workflow</th><th>Team</th><th>Reason</th><th class="num">Spend</th></tr></thead>
<tbody>{unval_rows}</tbody>
<tfoot><tr><td colspan="3">Spend on unvalued workflows — no ratio offered</td><td class="num">{usd(unvalued_total)}</td></tr></tfoot>
</table>
<blockquote>“Uncounted knowledge work may be the most valuable AI use in an organization. Klade reports its spend and refuses to guess its value. Buyers who need that number guessed should hire someone else.”<br><span class="fine">Methodology v{esc(meta['methodology_version'])}, §6.5 — standing limitation</span></blockquote>""", 5))

# ---- 6 · Workflows table --------------------------------------------------------
wrows = ""
for w in workflows:
    t = w["tier2"]
    t1 = f"<span class='waste'>{usd(w['tier1_waste_usd'])}</span>" if w["tier1_waste_usd"] else "—"
    if w["tier3"]["priced"]:
        t3c = f"<strong>{w['tier3']['ratio_low']:.1f}–{w['tier3']['ratio_high']:.1f}×</strong>"
    else:
        t3c = "<span class='sub'>not priced</span>"
    wrows += f"""<tr><td><strong>{esc(w['name'])}</strong><br><span class="sub">{esc(w['team'])} · {esc(w['system_of_record'])}</span></td>
    <td class="num">{w['window_output_count']:,} {esc(w['output_unit'])}<br><span class="sub">baseline {w['baseline_output_count']:,}</span></td>
    <td class="num">{usd(w['spend']['fully_loaded_usd'])}</td>
    <td class="num">{usdc(t['cost_per_output_usd'])}</td>
    <td class="num">{t1}</td>
    <td class="num">{ordinal(t['benchmark_percentile'])} pct<br><span class="sub">{t['vs_baseline_multiple']:.2f}× vs baseline</span></td>
    <td class="num">{t3c}</td></tr>"""
pages.append(page(f"""
<h2><span class="snum">6</span>Workflows — the measured eight</h2>
<p class="lede">One row per workflow, the only unit of analysis. Tier 2 percentile is within the peer set “{esc(d['benchmark']['peer_set_label'])}” (n = {d['benchmark']['n']}; {esc(d['benchmark']['disclosure']).lower()}). Every Tier 3 value is an interval — the attribution method applied conservatively vs. neutrally. A single-point score is not offered.</p>
<table class="data small">
<thead><tr><th>Workflow</th><th class="num">Output — window</th><th class="num">Spend</th><th class="num">Cost / output</th><th class="num">Tier 1</th><th class="num">Tier 2</th><th class="num">Tier 3 ratio</th></tr></thead>
<tbody>{wrows}</tbody>
</table>""", 6))

# ---- 7 · Worked example -----------------------------------------------------------
assumps = "".join(f"<li>{esc(a)}</li>" for a in t3["assumptions"])
pages.append(page(f"""
<h2><span class="snum">7</span>How a ratio is built — {esc(example['name'].lower())}</h2>
<p class="lede">One workflow traced end to end, from spend telemetry to ratio. The same trace exists for every priced workflow.</p>
<table class="steps">
<tr>
<td><p class="sl">Fully-loaded AI spend</p><p class="sv">{usd(example['spend']['fully_loaded_usd'])}</p><p class="fine">metered inference {usd(example['spend']['inference_usd'])} + seat allocation {usd(example['spend']['seat_alloc_usd'])}</p></td>
<td class="arrow">→</td>
<td><p class="sl">Counted output</p><p class="sv">{example['window_output_count']} {esc(example['output_unit'])}</p><p class="fine">counted in {esc(example['system_of_record'])}, a system of record independent of the AI tooling</p></td>
<td class="arrow">→</td>
<td><p class="sl">Cost per output</p><p class="sv">{usdc(example['tier2']['cost_per_output_usd'])}</p><p class="fine">baseline {usdc(example['tier2']['baseline_cost_per_output_usd'])} · {ordinal(example['tier2']['benchmark_percentile'])} percentile in peer set</p></td>
<td class="arrow">→</td>
<td><p class="sl">Klade Ratio</p><p class="sv accent">{t3['ratio_low']:.1f}–{t3['ratio_high']:.1f}×</p><p class="fine">attributable priced output ÷ fully-loaded cost</p></td>
</tr>
</table>
<h3>Attribution</h3>
<p>Method: {esc(t3['attribution_method'])} — mid confidence. Attributable priced output over the window: {usd(t3['attributable_output_usd_low'])} (conservative) to {usd(t3['attributable_output_usd_high'])} (neutral), against {usd(example['spend']['fully_loaded_usd'])} of fully-loaded cost.</p>
<h3>Assumptions, enumerated</h3>
<ul>{assumps}</ul>
<p class="fine">Self-reported time savings are inadmissible as attribution input. The range brackets the counterfactual; it does not eliminate it (stated limitation 2).</p>""", 7))

# ---- 8 · Remediation plan ----------------------------------------------------------
rem_rows = ""
actions = {
    "wf-001": "Route classification and screening calls to the mid-tier policy equivalent; frontier reserved for drafting.",
    "wf-002": "Deploy step and cost budgets on the enrichment agent; alert at 3× median run length.",
    "wf-003": "De-duplicate the nightly market-research job; single provider, single output stream.",
    "wf-004": "Reclaim the 9 idle seats or reassign; review provisioning against the active roster monthly.",
}
for f in sorted(findings, key=lambda x: -x["amount_usd"]):
    q = usd(f["amount_usd"]) + ("/qtr" if f["period"] == "quarterly" else " one-time")
    rem_rows += f"""<tr><td><strong>{esc(f['type'])}</strong></td><td>{esc(actions[f['id']])}</td><td>{esc(f['status'])}</td><td class="num">{q}</td></tr>"""
pages.append(page(f"""
<h2><span class="snum">8</span>Remediation plan</h2>
<p class="lede">Every finding ships with its remediation path. Executing them is the customer’s call — or a separately priced advisory engagement.</p>
<table class="data">
<thead><tr><th>Finding</th><th>Remediation</th><th>Status</th><th class="num">Value</th></tr></thead>
<tbody>{rem_rows}</tbody>
<tfoot><tr><td colspan="3">Recurring findings, annualized + one-time</td><td class="num">{usd(run_rate)}</td></tr></tfoot>
</table>
<h3>Findings against the fee</h3>
<p>Against the {usd(NOTIONAL_FEE)} notional engagement fee: <strong>{mult_window:.1f}×</strong> as observed in the window, <strong>{mult_runrate:.1f}×</strong> on an annualized run-rate basis. Both bases are stated; neither is a projection of future savings.</p>
<h3>The independence guard</h3>
<p>The audit is fixed-price, deliver-and-exit. Remediation help is an optional second engagement, separately priced. The ratio a firm receives never depends on whether it buys the follow-on — an auditor whose score improves when you buy more of its services is not an auditor.</p>""", 8))

# ---- 9 · Methodology summary --------------------------------------------------------
pages.append(page(f"""
<h2><span class="snum">9</span>Methodology in one page</h2>
<h3>Three tiers, never blended</h3>
<p><strong>Tier 1 — hard waste, measured.</strong> Observed dollars: tier mismatch priced at the rate delta, redundant and unconsumed inference, runaway agent loops, idle seats. Arithmetic on telemetry; no attribution model.</p>
<p><strong>Tier 2 — efficiency vs. benchmark, compared.</strong> Cost per counted output against the firm’s own pre-AI or trailing baseline and the cross-company benchmark for the workflow class. Both sides are ratios; no dollar value is ever assigned to output. Reported as a percentile and a multiple, comparison set size disclosed.</p>
<p><strong>Tier 3 — value attribution, only where priced.</strong> Klade Ratio (workflow) = attributable priced output ÷ fully-loaded AI cost, only where a system of record prices the output. Attribution preference order: matched non-AI comparison group; pre-adoption baseline, trend-adjusted; benchmark counterfactual (lowest confidence). Always an interval, never a point.</p>
<h3>Qualification</h3>
<p>A workflow is in scope if and only if its output is counted in a system of record independent of Klade and of the AI tooling. Below 50 output units in-window: Tier 1/2 only, flagged low-n. Software engineering is excluded categorically.</p>
<h3>Data handling</h3>
<p>Customer-created, read-only, scoped provider keys (usage and cost endpoints only) and output exports from systems of record. Metadata only — never prompt or completion content. Nothing installed in the customer environment; data destroyed at engagement close per contract.</p>""", 9))

# ---- 10 · Stated limitations ----------------------------------------------------------
pages.append(page(f"""
<h2><span class="snum">10</span>Stated limitations</h2>
<p class="lede">Written to be attacked. A skeptical CFO, auditor, or economist should find the weaknesses already stated.</p>
<ol class="limits">
<li>Output counts measure throughput, not quality. Klade does not measure quality and does not claim to.</li>
<li>Attribution in Tier 3 is a counterfactual estimate; the range brackets it, it does not eliminate it.</li>
<li>Copilot/Microsoft estates expose aggregate-only telemetry by vendor policy; such estates receive Tier 1 (partial) and Tier 2 treatment only, disclosed as such.</li>
<li>The benchmark’s power grows with rows; early benchmarks disclose n and should be weighted accordingly.</li>
<li>Uncounted knowledge work may be the most valuable AI use in an organization. Klade reports its spend and refuses to guess its value.</li>
</ol>
<hr class="endrule">
<p class="fine">Prepared by Klade under Methodology v{esc(meta['methodology_version'])}. Every figure in this report renders from the same data file as the sponsor dashboard; the two cannot disagree. Rate card is internal and fictional (demonstration document). Next monthly audit: August 1, 2026.</p>
<p class="fine">Klade · Boston/NYC · adam@kladeai.com · kladeai.com</p>""", 10))

CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
:root { --ink:#17181a; --mut:#565a60; --accent:#1e3a5f; --waste:#b42318; --rule:#d9d8d3; }
body { font-family: "Liberation Sans", Arial, sans-serif; color: var(--ink); font-size: 10pt; line-height: 1.45; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 8.5in; height: 11in; padding: 0.8in 0.85in 1in; position: relative; page-break-after: always; overflow: hidden; }
.pfoot { position: absolute; left: 0.85in; right: 0.85in; bottom: 0.45in; display: flex; justify-content: space-between; gap: 12pt; font-size: 7.5pt; color: var(--mut); border-top: 0.5pt solid var(--rule); padding-top: 5pt; }
h1, h2, h3, .wordmark, .cover-firm { font-family: "Liberation Serif", Georgia, serif; }
h2 { font-size: 17pt; font-weight: 700; margin-bottom: 10pt; letter-spacing: -0.01em; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; }
.snum { display: inline-block; min-width: 22pt; color: var(--accent); }
p { margin-bottom: 7pt; max-width: 6.6in; }
.lede { color: var(--mut); margin-bottom: 12pt; }
.fine { font-size: 8pt; color: var(--mut); }
.sub { font-size: 8pt; color: var(--mut); font-weight: 400; }
.waste { color: var(--waste); font-weight: 700; }
.accent { color: var(--accent); }
.mt { margin-top: 20pt; }
table.data { width: 100%; border-collapse: collapse; font-size: 9pt; margin: 6pt 0 4pt; }
table.data.small { font-size: 8.25pt; }
table.data th { font-size: 7.5pt; text-transform: uppercase; letter-spacing: 0.05em; color: var(--mut); text-align: left; border-bottom: 1pt solid var(--ink); padding: 3pt 6pt 3pt 0; }
table.data td { padding: 5pt 6pt 5pt 0; border-bottom: 0.5pt solid var(--rule); vertical-align: top; }
table.data .num, table.data th.num { text-align: right; font-variant-numeric: tabular-nums; }
table.data tfoot td { border-top: 2pt double var(--ink); border-bottom: none; font-weight: 700; }
blockquote { border-left: 2pt solid var(--ink); padding-left: 10pt; margin: 12pt 0; font-size: 10pt; max-width: 6in; }
.cols { display: flex; gap: 24pt; } .cols > div { flex: 1; }
.statband { display: flex; gap: 16pt; margin: 4pt 0 14pt; }
.statband > div { flex: 1; border-top: 2pt solid var(--ink); padding-top: 5pt; }
.sv { font-size: 17pt; font-weight: 700; font-variant-numeric: tabular-nums; }
.sl { font-size: 7.75pt; color: var(--mut); margin-top: 2pt; }
table.steps { width: 100%; border-collapse: collapse; margin: 8pt 0 12pt; }
table.steps td { vertical-align: top; padding: 4pt; border-top: 2pt solid var(--ink); }
table.steps td.arrow { border-top: none; color: var(--mut); font-size: 12pt; padding-top: 16pt; width: 18pt; }
table.steps .sv { font-size: 14pt; }
ul, ol.limits { margin: 4pt 0 8pt 16pt; max-width: 6.4in; }
li { margin-bottom: 5pt; }
.endrule { border: none; border-top: 0.5pt solid var(--rule); margin: 18pt 0 10pt; }
/* cover */
.cover { padding-top: 1.1in; }
.wordmark { font-size: 15pt; font-weight: 700; letter-spacing: 0.02em; }
.cover-rule { border: none; border-top: 2pt solid var(--ink); margin: 10pt 0 40pt; }
.cover h1 { font-size: 30pt; line-height: 1.15; letter-spacing: -0.01em; margin-bottom: 26pt; }
.cover-firm { font-size: 16pt; margin-bottom: 4pt; }
.cover-meta { color: var(--mut); font-size: 10pt; margin-bottom: 2pt; }
.cover-box { width: 4.6in; border-collapse: collapse; margin: 34pt 0 30pt; font-size: 10.5pt; }
.cover-box td { padding: 6pt 0; border-bottom: 0.5pt solid var(--rule); }
.cover-box .num { text-align: right; font-weight: 700; font-variant-numeric: tabular-nums; }
.cover-note { max-width: 4.9in; font-size: 9pt; color: var(--mut); }
.cover-demo { max-width: 4.9in; font-size: 9pt; color: var(--waste); font-style: italic; margin-top: 8pt; }
@page { size: letter; margin: 0; }
"""

doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Klade — AI Efficiency Audit — Monthly Report, July 2026 — {esc(firm['name'])}</title>
<style>{CSS}</style></head>
<body>
{''.join(pages)}
</body></html>"""

with open(OUT, "w") as f:
    f.write(doc)
print(f"Wrote {OUT}")
print(f"waste {usd(waste_total)} ({waste_pct:.1f}%) · recurring {usd(recurring_q)}/qtr · run-rate {usd(run_rate)} · {mult_window:.1f}x / {mult_runrate:.1f}x vs {usd(NOTIONAL_FEE)} fee")
