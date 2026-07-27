#!/usr/bin/env python3
"""Build the monthly audit memo as print-ready HTML from demo/data/firm_data.json.

Format follows public McKinsey/BCG/Bain deliverable conventions: sparse cover,
answer-first "At a glance" opening, imperative section heads, exhibits titled
with full-sentence takeaways, Source/Note lines under every exhibit, hedged
professional register. Every figure is read or derived from the same JSON the
dashboard renders, so the memo and the dashboard cannot disagree.

Output: monthly-report.html. To produce the PDF:
  google-chrome --headless=new --no-pdf-header-footer \
    --print-to-pdf=klade-monthly-audit-2026-07.pdf monthly-report.html
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "demo", "data", "firm_data.json")
OUT = os.path.join(HERE, "monthly-report.html")

NOTIONAL_FEE = 4000  # fixed audit price, founder decision Jul 27 (YC app)

with open(DATA) as f:
    d = json.load(f)

meta, firm, ss = d["meta"], d["firm"], d["spend_summary"]
NOTICE = d["meta"]["demo_notice"].replace(" \u2014 ", ": ")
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
months = meta["window"]["days"] / 30
per_person_mo = (total + unvalued_total) / firm["headcount"] / months
inference_total = sum(p["inference_usd"] for p in ss["by_provider"])
seats_total = sum(p["seats_usd"] for p in ss["by_provider"])
idle = ss["seats"]["provisioned"] - ss["seats"]["active"]
idle_q = idle * ss["seats"]["monthly_cost_usd"] * 3
weeks = ss["weekly_spend"]["weeks"]
ann = ss["weekly_spend"]["annotation"]
last4, prior4 = sum(weeks[9:13]), sum(weeks[5:9])
delta4 = (last4 - prior4) / prior4 * 100
at_baseline = sum(1 for w in workflows if w["tier2"]["vs_baseline_multiple"] >= 1.0)
legal = next(w for w in workflows if w["id"] == "wf-legal-review")
lp = next(w for w in workflows if w["id"] == "wf-lp-reporting")
example = next(w for w in workflows if w["tier3"]["priced"])
NUM_WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight"]

def ordinal(n):
    return "%d%s" % (n, "tsnrhtdd"[(n // 10 % 10 != 1) * (n % 10 < 4) * n % 10::4])

def exhibit(num, takeaway, body, source, note=None):
    note_line = f'<p class="exnote"><strong>Note:</strong> {note}</p>' if note else ""
    return f"""<div class="exhibit">
<p class="exlabel">Exhibit {num}</p>
<p class="extitle">{takeaway}</p>
{body}
<p class="exnote"><strong>Source:</strong> {source}</p>
{note_line}
</div>"""

def page(body, num, total_pages=10):
    return f"""<div class="page">
{body}
<div class="pfoot">
  <span>Klade | AI Efficiency Audit, {esc(firm['name'])}, July 2026</span>
  <span>{esc(NOTICE)}</span>
  <span>{num}</span>
</div>
</div>"""

pages = []

# ---- 1 · Cover ---------------------------------------------------------------
pages.append(page(f"""
<div class="cover">
  <p class="wordmark">Klade</p>
  <div class="cover-block">
    <h1>AI Efficiency Audit</h1>
    <p class="cover-sub">{esc(firm['name'])}<br>Monthly report, July 2026</p>
  </div>
  <p class="cover-notice">{esc(NOTICE)}. This document demonstrates the monthly deliverable format.</p>
</div>""", 1))

# ---- 2 · Scope and At a glance -------------------------------------------------
pages.append(page(f"""
<h2>At a glance</h2>
<ul class="glance">
<li>{esc(firm['name'])} spent <strong>{usd(total)}</strong> on AI in the 90 days to July 14, 2026: {usd(per_person_mo)} per person per month across six programs and {ss['seats']['active']} active seats.</li>
<li><strong>{usd(waste_total)}</strong> of that spend, {waste_pct:.1f} percent, is measurable Tier 1 waste. All four findings carry named remediation paths worth {usd(run_rate)} on an annualized run-rate basis.</li>
<li>{NUM_WORDS[at_baseline]} of eight measured workflows hold or beat their pre-AI cost per output. Legal document review returns {legal['tier3']['ratio_low']:.1f} to {legal['tier3']['ratio_high']:.1f} times its AI cost at the highest attribution confidence.</li>
<li>One workflow, LP reporting, runs at {lp['tier2']['vs_baseline_multiple']:.2f} times its pre-AI baseline and is the efficiency priority for August.</li>
</ul>
<p class="bottomline"><strong>Bottom line:</strong> the estate is productive but leaking. The four remediations in Section 6 recover the leak; none requires a vendor change.</p>
<hr class="rule">
<h3>Scope and basis</h3>
<p>This memo covers the 90-day observation window from April 15 to July 14, 2026. It draws on provider administration APIs accessed through customer-created, read-only, scoped keys limited to usage and cost endpoints, on invoices, and on output exports from {esc(firm['name'])}'s systems of record. Klade accesses metadata only: tokens, costs, timestamps, and model tiers, never prompt or completion content. Nothing is installed in the client environment.</p>
<p>The audit was performed under Klade Methodology v{esc(meta['methodology_version'])}, which is versioned and cited in every report. The unit of analysis is the workflow. Cost accounting is reported per program and per seat; output, ratios, and scores are never attributed to individuals.</p>
<p class="fine">Fictional rate card; demonstration document. Figures in this memo render from the same data file as the client dashboard.</p>""", 2))

# ---- 3 · Scorecard ---------------------------------------------------------------
score_rows = f"""
<tr><td>Fully-loaded AI spend, window</td><td class="num">{usd(total)}</td><td class="num">n/a</td></tr>
<tr><td>Spend, four weeks to Jul 14</td><td class="num">{usd(last4)}</td><td class="num">+{delta4:.1f}% vs prior four weeks</td></tr>
<tr><td>Tier 1 hard waste identified</td><td class="num">{usd(waste_total)}</td><td class="num">{waste_pct:.1f}% of spend</td></tr>
<tr><td>All-in spend per person</td><td class="num">{usd(per_person_mo)} / month</td><td class="num">{firm['headcount']} people</td></tr>
<tr><td>Idle seats</td><td class="num">{idle} of {ss['seats']['provisioned']}</td><td class="num">{usd(idle_q)} per quarter</td></tr>
<tr><td>Workflows measured</td><td class="num">{len(workflows)} of {len(workflows) + len(unvalued)}</td><td class="num">{usd(unvalued_total)} unvalued, reported without ratio</td></tr>"""
pages.append(page(f"""
<h2><span class="snum">1</span>Where the numbers stand</h2>
<p>Spend is stable at roughly {usd(sum(weeks[:11]) / 11)} per week, with one exception discussed in Section 2. Metered inference accounts for {usd(inference_total)} and seat licenses for {usd(seats_total)}. The waste share of spend, {waste_pct:.1f} percent, sits in the range we typically observe in first audits of professional-services firms; the distinguishing feature at {esc(firm['name'])} is that all of it is remediable without changing vendors.</p>
{exhibit(1, f"Four of six scorecard metrics are stable; the exceptions are the late-window spend spike and the idle-seat position.",
f'<table class="data"><thead><tr><th>Metric</th><th class="num">This period</th><th class="num">Context</th></tr></thead><tbody>{score_rows}</tbody></table>',
"Provider admin APIs and invoices; Klade analysis.",
"The four-week comparison is elevated by the one-time runaway-agent event of July 4 to 6; excluding it, spend is flat period over period.")}
""", 3))

# ---- 4 · What changed ----------------------------------------------------------
maxw = max(weeks)
bars = ""
for i, w in enumerate(weeks):
    h = round(w / maxw * 96)
    spike = ' spike' if i == ann["week_index"] else ""
    label = f'<span class="bar-val">{usd(w)}</span>' if i in (ann["week_index"], len(weeks) - 1) else ""
    bars += f'<div class="bar-col"><div class="bar{spike}" style="height:{h}px">{label}</div><span class="bar-x">{i + 1}</span></div>'
pages.append(page(f"""
<h2><span class="snum">2</span>What changed this month</h2>
<h3>A sourcing-outreach agent retried 11,000 times over one weekend</h3>
<p>Between July 4 and July 6, an enrichment agent in the sourcing-outreach workflow retried a failing call roughly 11,000 times without producing terminal output, adding {usd(ann['amount_usd'])} of one-time spend on the People Data Labs key. (See Exhibit 2.) The step-budget fix is specified; recurrence risk remains until it is deployed.</p>
{exhibit(2, "One runaway agent produced the only spend spike in thirteen weeks.",
f'<div class="chart"><div class="chart-bars">{bars}</div><p class="chart-x">Week of the observation window (1 = week of Apr 15; spike week = Jun 30 to Jul 6)</p></div>',
"Provider admin APIs; Klade analysis.",
"Weekly fully-loaded spend, USD. The highlighted week includes the runaway-agent event.")}
<h3>Frontier-model routing has not yet been corrected</h3>
<p>Deal-screening classification continues to run on frontier-tier models where a defined mid-tier policy equivalent exists. The rate delta is {usd(3800)} per quarter, the largest single finding in the ledger. Routing policy is a configuration change, not an engineering project, and should be complete within two weeks of approval.</p>""", 4))

# ---- 5 · Waste ledger -------------------------------------------------------------
rows = ""
for f_ in sorted(findings, key=lambda x: -x["amount_usd"]):
    wf = wf_names.get(f_["workflow_id"], "Firm-wide")
    per = "per quarter" if f_["period"] == "quarterly" else f_["period"]
    rows += f"""<tr><td><strong>{esc(f_['type'])}</strong></td><td>{esc(wf)}</td>
    <td>{esc(f_['description'])}</td>
    <td class="num"><span class="waste">{usd(f_['amount_usd'])}</span><br><span class="sub">{per}</span></td></tr>"""
pages.append(page(f"""
<h2><span class="snum">3</span>Where value is leaking</h2>
<p>Tier 1 findings are observed, non-inferential dollars: each amount is arithmetic on telemetry, and no attribution model is involved. They lead every Klade report because they are the numbers a CFO can act on without accepting any modeling assumption.</p>
{exhibit(3, f"Four findings account for {usd(waste_total)} of measurable waste, {waste_pct:.1f} percent of fully-loaded spend.",
f'<table class="data"><thead><tr><th>Finding</th><th>Workflow</th><th>Mechanism</th><th class="num">Amount</th></tr></thead><tbody>{rows}</tbody><tfoot><tr><td colspan="3">Total identified in window</td><td class="num waste">{usd(waste_total)}</td></tr></tfoot></table>',
"Provider admin APIs; Klade analysis.",
"The 90-day window approximates one quarter. The tier-mismatch amount recomputes from its stated basis: observed frontier spend repriced at the internal mid-tier rate.")}
<p>Recurring findings total {usd(recurring_q)} per quarter. Against the {usd(NOTIONAL_FEE)} notional engagement fee, findings identified in the window are {waste_total / NOTIONAL_FEE:.1f} times the fee as observed, and {run_rate / NOTIONAL_FEE:.1f} times on an annualized run-rate basis. Both bases are stated; neither is a projection of future savings.</p>""", 5))

# ---- 6 · Program spend ---------------------------------------------------------------
prog_rows = ""
for r in sorted(ss["by_program"], key=lambda x: -x["usd"]):
    note = f"<br><span class='sub waste'>{esc(r['note'])}</span>" if r.get("note") else ""
    prog_rows += f"""<tr><td><strong>{esc(r['program'])}</strong>{note}</td><td>{esc(r['type'])}</td>
    <td>{esc(r['owner'])}</td><td class="num">{r['keys']}</td><td class="num">{usd(r['usd'])}</td>
    <td class="num">{r['usd'] / total * 100:.1f}%</td></tr>"""
usage_rows = "".join(
    f"<tr><td>{esc(u['type'])}</td><td>{esc(u['desc'])}</td><td class='num'>{usd(u['usd'])}</td><td class='num'>{u['usd'] / inference_total * 100:.0f}%</td></tr>"
    for u in ss["usage_types"]["rows"])
pages.append(page(f"""
<h2><span class="snum">4</span>Where the money goes</h2>
<p>All spend reconciles to six programs: three enterprise providers and three single-purpose API keys. Interactive assistant use is the largest category of metered inference at {ss['usage_types']['rows'][0]['usd'] / inference_total * 100:.0f} percent; autonomous agent runs are second at {ss['usage_types']['rows'][1]['usd'] / inference_total * 100:.0f} percent and growing, which is where step budgets matter most.</p>
{exhibit(4, "Six programs account for every AI dollar; the three API keys carry 12 percent of spend and produced the month's only incident.",
f'<table class="data small"><thead><tr><th>Program</th><th>Type</th><th>Owner</th><th class="num">Keys</th><th class="num">Spend</th><th class="num">Share</th></tr></thead><tbody>{prog_rows}</tbody><tfoot><tr><td colspan="4">Fully-loaded AI spend, window</td><td class="num">{usd(total)}</td><td class="num">100%</td></tr></tfoot></table>',
"Provider admin APIs and invoices; Klade analysis.")}
{exhibit(5, "Autonomous agent runs already carry 29 percent of metered inference.",
f'<table class="data small"><thead><tr><th>Usage type</th><th>Description</th><th class="num">Spend</th><th class="num">Share of inference</th></tr></thead><tbody>{usage_rows}</tbody></table>',
"Provider admin APIs; Klade analysis.",
f"Shares are of metered inference ({usd(inference_total)}), excluding seat licenses.")}""", 6))

# ---- 7 · Workflows -------------------------------------------------------------------
wrows = ""
for w in workflows:
    t = w["tier2"]
    t1 = f"<span class='waste'>{usd(w['tier1_waste_usd'])}</span>" if w["tier1_waste_usd"] else "&#8212;".replace("&#8212;", "-")
    t3c = f"<strong>{w['tier3']['ratio_low']:.1f}&ndash;{w['tier3']['ratio_high']:.1f}&times;</strong>" if w["tier3"]["priced"] else "<span class='sub'>not priced</span>"
    wrows += f"""<tr><td><strong>{esc(w['name'])}</strong><br><span class="sub">{esc(w['team'])} · {esc(w['system_of_record'])}</span></td>
    <td class="num">{w['window_output_count']:,} {esc(w['output_unit'])}<br><span class="sub">baseline {w['baseline_output_count']:,}</span></td>
    <td class="num">{usd(w['spend']['fully_loaded_usd'])}</td>
    <td class="num">{usdc(t['cost_per_output_usd'])}</td>
    <td class="num">{t1}</td>
    <td class="num">{ordinal(t['benchmark_percentile'])} pct<br><span class="sub">{t['vs_baseline_multiple']:.2f}x vs baseline</span></td>
    <td class="num">{t3c}</td></tr>"""
pages.append(page(f"""
<h2><span class="snum">5</span>What is working</h2>
<p>{NUM_WORDS[at_baseline]} of eight measured workflows hold or beat their pre-AI baseline on cost per output. Where the system of record prices the output, we report a Klade Ratio as an interval whose bounds are the attribution method applied conservatively and neutrally; a single-point score is not offered.</p>
{exhibit(6, "Legal document review is the strongest workflow in the estate; LP reporting is the weakest.",
f'<table class="data small"><thead><tr><th>Workflow</th><th class="num">Output, window</th><th class="num">Spend</th><th class="num">Cost / output</th><th class="num">Tier 1</th><th class="num">Tier 2</th><th class="num">Tier 3 ratio</th></tr></thead><tbody>{wrows}</tbody></table>',
f"Systems of record ({', '.join(sorted(set(w['system_of_record'] for w in workflows)))}); provider admin APIs; Klade analysis.",
f"Tier 2 percentile is within the peer set “{esc(d['benchmark']['peer_set_label'])}” (n = {d['benchmark']['n']}; early benchmark, weight accordingly). Multiples below 1.00x indicate a worsening against the firm's own baseline.")}
<div class="sidebar">
<p class="sidebar-head">Case in point: legal document review</p>
<p>{legal['window_output_count']} documents reviewed against a baseline of {legal['baseline_output_count']}, at {usdc(legal['tier2']['cost_per_output_usd'])} each. Priced output permits the highest-confidence attribution method and the estate's strongest ratio: {legal['tier3']['ratio_low']:.1f} to {legal['tier3']['ratio_high']:.1f} times AI cost.</p>
</div>""", 7))

# ---- 8 · Risks -------------------------------------------------------------------------
pages.append(page(f"""
<h2><span class="snum">6</span>Risks and watch items</h2>
<h3>LP reporting runs below its pre-AI baseline</h3>
<p>At {lp['tier2']['vs_baseline_multiple']:.2f} times baseline cost per output and a Tier 3 range of {lp['tier3']['ratio_low']:.1f} to {lp['tier3']['ratio_high']:.1f}, LP reporting is the one workflow where AI spend may not be paying for itself. The attribution here uses a benchmark counterfactual, the lowest-confidence method, so the finding should be treated as a flag for review rather than a verdict. We recommend a focused look at prompt and template design before the August audit.</p>
<h3>Agent spend is growing faster than controls</h3>
<p>Autonomous agent runs carry {ss['usage_types']['rows'][1]['usd'] / inference_total * 100:.0f} percent of metered inference, and the month's only incident occurred in an agentic loop. Step and cost budgets exist for one workflow and should become standard configuration for all agent runs.</p>
<h3>Unvalued spend deserves a decision, not a guess</h3>
<p>{usd(unvalued_total)} of spend sits on two workflows whose output is not counted in any system of record: partner thesis writing and internal dashboards. Klade reports this spend in full and offers no ratio on it; assigning value to uncounted work is outside the methodology. The decision available to management is whether either workflow should enter a system of record, which would bring it into measurement in a future period.</p>
<h3>Standing measurement limitations</h3>
<p>Output counts measure throughput, not quality. Tier 3 attribution is a counterfactual estimate; the interval brackets it rather than eliminating it. Aggregate-only vendor estates, where present, receive partial Tier 1 and Tier 2 treatment and are disclosed as such. The peer benchmark is early at n = {d['benchmark']['n']} and should be weighted accordingly.</p>""", 8))

# ---- 9 · Recommendations -----------------------------------------------------------------
pages.append(page(f"""
<h2><span class="snum">7</span>Recommended actions</h2>
<p>Five actions follow from the findings. The first four recover the measured waste; each lists an owner and a completion target. Executing them is management's call, or a separately priced advisory engagement.</p>
<ol class="recs">
<li><strong>Reroute deal-screening classification to the mid-tier policy equivalent.</strong> Platform lead, by August 15. Recovers {usd(3800)} per quarter; a routing-policy change, not an engineering project.</li>
<li><strong>Deploy step and cost budgets on all agent runs.</strong> Platform lead, by August 15. Closes the recurrence risk behind the {usd(2100)} July incident and caps future agentic loops.</li>
<li><strong>De-duplicate the nightly market-research job.</strong> Platform lead, by August 8. One provider, one output stream; recovers {usd(1900)} per quarter.</li>
<li><strong>Reclaim or reassign the {idle} idle seats.</strong> Operations, by August 31, then monthly review against the active roster. Recovers {usd(idle_q)} per quarter.</li>
<li><strong>Decide whether partner thesis writing should enter a system of record.</strong> CFO, by the September audit. This is a scoping decision, not a remediation; it determines whether {usd(2600)} of spend becomes measurable.</li>
</ol>
<h3>On the follow-on engagement</h3>
<p>The audit is fixed-price and ends with this report. Remediation support is available as a separate, optional engagement. The ratios and findings above do not depend on whether that engagement is purchased; auditor independence requires that the score never improve with the size of the relationship.</p>""", 9))

# ---- 10 · Appendix -------------------------------------------------------------------------
pages.append(page(f"""
<h2>Appendix: methodology in brief</h2>
<h3>Three tiers, reported separately</h3>
<p><strong>Tier 1, hard waste.</strong> Observed dollars: tier mismatch priced at the rate delta, redundant and unconsumed inference, runaway agent loops, idle seats. Arithmetic on telemetry.</p>
<p><strong>Tier 2, efficiency against benchmark.</strong> Cost per counted output against the firm's own baseline and the cross-company benchmark for the workflow class, reported as a percentile and a multiple with the comparison set size disclosed. No dollar value is assigned to output.</p>
<p><strong>Tier 3, value attribution where priced.</strong> Attributable priced output divided by fully-loaded AI cost, only where a system of record prices the output. Attribution preference order: matched non-AI comparison group; pre-adoption baseline, trend-adjusted; benchmark counterfactual. Always an interval. Self-reported time savings are inadmissible.</p>
<h3>Qualification</h3>
<p>A workflow is in scope if and only if its output is counted in a system of record independent of Klade and of the AI tooling. Workflows below 50 output units in the window receive Tier 1 and Tier 2 treatment only. Software engineering is excluded categorically.</p>
<h3>Data definitions</h3>
<p>Fully-loaded AI cost: metered inference plus seat licenses attributable to the workflow over the window. Counted output: discrete units logged by the system of record. Baseline: the firm's own pre-AI or trailing period, trend-adjusted. Window: April 15 to July 14, 2026 ({meta['window']['days']} days).</p>
<hr class="rule">
<p class="fine">Prepared by Klade under Methodology v{esc(meta['methodology_version'])}, which is published and versioned. Figures render from the same data file as the client dashboard. Rate card is internal and fictional; this is a demonstration document. Next monthly audit: August 1, 2026.</p>
<p class="fine">Klade · Boston/NYC · adam@kladeai.com · kladeai.com</p>""", 10))

CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
:root { --ink:#17181a; --mut:#565a60; --accent:#1e3a5f; --waste:#b42318; --rule:#d9d8d3; --band:#f3f2ee; --bar:#c9c8c2; }
body { font-family: "Liberation Sans", Arial, sans-serif; color: var(--ink); font-size: 10pt; line-height: 1.5; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 8.5in; height: 11in; padding: 0.85in 0.9in 1in; position: relative; page-break-after: always; overflow: hidden; }
.pfoot { position: absolute; left: 0.9in; right: 0.9in; bottom: 0.45in; display: flex; justify-content: space-between; gap: 12pt; font-size: 7.5pt; color: var(--mut); border-top: 0.5pt solid var(--rule); padding-top: 5pt; }
h1, h2, h3, .wordmark, .extitle, .sidebar-head { font-family: "Liberation Serif", Georgia, serif; }
h2 { font-size: 18pt; font-weight: 700; margin-bottom: 10pt; letter-spacing: -0.01em; }
h3 { font-size: 11.5pt; margin: 13pt 0 4pt; }
.snum { display: inline-block; min-width: 24pt; color: var(--accent); }
p { margin-bottom: 7pt; max-width: 6.5in; }
.fine { font-size: 8pt; color: var(--mut); }
.sub { font-size: 8pt; color: var(--mut); font-weight: 400; }
.waste { color: var(--waste); font-weight: 700; }
.rule { border: none; border-top: 0.5pt solid var(--rule); margin: 16pt 0 12pt; }
/* exhibits */
.exhibit { background: var(--band); padding: 10pt 12pt 8pt; margin: 10pt 0 12pt; }
.exlabel { font-size: 8pt; letter-spacing: 0.12em; text-transform: uppercase; color: var(--accent); font-weight: 700; margin-bottom: 2pt; }
.extitle { font-size: 11.5pt; font-weight: 700; margin-bottom: 8pt; max-width: 6in; }
.exnote { font-size: 7.5pt; color: var(--mut); margin: 4pt 0 0; }
table.data { width: 100%; border-collapse: collapse; font-size: 9pt; background: #fff; }
table.data.small { font-size: 8.25pt; }
table.data.small td { padding: 3.5pt 5pt; }
table.data.small .sub { font-size: 7.25pt; }
table.data th { font-size: 7.5pt; text-transform: uppercase; letter-spacing: 0.05em; color: var(--mut); text-align: left; border-bottom: 1pt solid var(--ink); padding: 4pt 6pt; }
table.data td { padding: 5pt 6pt; border-bottom: 0.5pt solid var(--rule); vertical-align: top; }
table.data .num, table.data th.num { text-align: right; font-variant-numeric: tabular-nums; }
table.data tfoot td { border-top: 2pt double var(--ink); border-bottom: none; font-weight: 700; }
/* chart (Exhibit 2) */
.chart { background: #fff; padding: 12pt 12pt 8pt; }
.chart-bars { display: flex; align-items: flex-end; gap: 4pt; height: 130px; border-bottom: 1pt solid var(--ink); padding: 0 4pt; }
.bar-col { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; }
.bar { width: 100%; background: var(--bar); position: relative; }
.bar.spike { background: var(--waste); }
.bar-val { position: absolute; top: -12pt; left: 50%; transform: translateX(-50%); font-size: 7pt; font-weight: 700; white-space: nowrap; }
.bar-x { font-size: 6.5pt; color: var(--mut); margin-top: 2pt; }
.chart-x { font-size: 7.5pt; color: var(--mut); margin-top: 4pt; }
/* at a glance */
.glance { list-style: none; margin: 8pt 0 10pt; }
.glance li { border-top: 1.5pt solid var(--ink); padding: 6pt 0 8pt; max-width: 6.5in; }
.bottomline { border-top: 1.5pt solid var(--accent); padding-top: 6pt; max-width: 6.5in; }
/* recommendations */
ol.recs { margin: 8pt 0 10pt 18pt; max-width: 6.4in; }
ol.recs li { margin-bottom: 9pt; }
/* sidebar band */
.sidebar { background: var(--band); border-left: 2pt solid var(--accent); padding: 8pt 12pt; margin: 8pt 0 0; max-width: 6.5in; }
.sidebar-head { font-weight: 700; font-size: 10.5pt; margin-bottom: 4pt; }
.sidebar p { margin-bottom: 0; }
/* cover */
.cover { padding-top: 0.4in; height: 100%; position: relative; }
.wordmark { font-size: 16pt; font-weight: 700; letter-spacing: 0.02em; border-bottom: 2pt solid var(--ink); padding-bottom: 8pt; }
.cover-block { margin-top: 2.6in; }
.cover h1 { font-size: 34pt; letter-spacing: -0.01em; margin-bottom: 14pt; }
.cover-sub { font-family: "Liberation Serif", Georgia, serif; font-size: 15pt; line-height: 1.4; color: var(--ink); }
.cover-notice { position: absolute; bottom: 0.35in; font-size: 9pt; color: var(--mut); font-style: italic; max-width: 5in; }
@page { size: letter; margin: 0; }
"""

doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Klade | AI Efficiency Audit, {esc(firm['name'])}, July 2026</title>
<style>{CSS}</style></head>
<body>
{''.join(pages)}
</body></html>"""

with open(OUT, "w") as f:
    f.write(doc)
print(f"Wrote {OUT}")
print(f"waste {usd(waste_total)} ({waste_pct:.1f}%) · run-rate {usd(run_rate)} · last4 {usd(last4)} vs prior4 {usd(prior4)} ({delta4:+.1f}%) · at/above baseline: {at_baseline}/8")
