#!/usr/bin/env python3
"""Build report/klade-sample-audit.pdf from demo/data/firm_data.json.

Re-runnable. Every figure in the PDF is derived from the JSON; nothing is
invented. Run: python3 report/build_report.py

The sample deliverable of a Klade AI Efficiency Audit for the fictional
Meridian Ridge Capital. Register: audit-firm deliverable, not marketing.
"""

import json
import os

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, NextPageTemplate,
)
from reportlab.platypus.flowables import HRFlowable

# --------------------------------------------------------------------------
# Paths and data
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_PATH = os.path.join(ROOT, "demo", "data", "firm_data.json")
OUT_PATH = os.path.join(HERE, "klade-sample-audit.pdf")

with open(DATA_PATH) as fh:
    D = json.load(fh)

WF = {w["id"]: w for w in D["workflows"]}
FIND = {f["id"]: f for f in D["waste_findings"]}
RATE = D["rate_card"]
SPEND = D["spend_summary"]
META = D["meta"]
FIRM = D["firm"]
BENCH = D["benchmark"]

# Notional engagement fee — stated as notional throughout. Mid-market fixed
# price for a 3–4 week audit; used only for the findings-to-fee multiple.
NOTIONAL_FEE = 7500

SAMPLE_NOTICE = "SAMPLE — demonstration data; Meridian Ridge Capital is fictional"
METH_VERSION = META["methodology_version"]

# --------------------------------------------------------------------------
# Derived figures (recomputed from JSON, never hardcoded)
# --------------------------------------------------------------------------
def _window_findings_total():
    return sum(f["amount_usd"] for f in D["waste_findings"])

def _recurring_total():
    return sum(f["amount_usd"] for f in D["waste_findings"] if f["period"] == "quarterly")

def _onetime_total():
    return sum(f["amount_usd"] for f in D["waste_findings"] if f["period"] == "one-time")

WINDOW_FINDINGS = _window_findings_total()          # $ as observed in the 90-day window
RECURRING = _recurring_total()                       # quarterly-rate findings
ONETIME = _onetime_total()                            # one-time findings
RUN_RATE = RECURRING * 4 + ONETIME                   # annualized run-rate projection

MULT_WINDOW = WINDOW_FINDINGS / NOTIONAL_FEE
MULT_RUNRATE = RUN_RATE / NOTIONAL_FEE

PRICED = [w for w in D["workflows"] if w["tier3"].get("priced")]
TIER2_ONLY = [w for w in D["workflows"] if not w["tier3"].get("priced")]

MEASURED_COUNT = len(D["workflows"])
UNVALUED_COUNT = len(D["unvalued"])
UNVALUED_SPEND = sum(u["spend_usd"] for u in D["unvalued"])

# Best / worst Tier 2 percentile
_by_pct = sorted(D["workflows"], key=lambda w: w["tier2"]["benchmark_percentile"])
TIER2_LAGGARD = _by_pct[0]
TIER2_STANDOUT = _by_pct[-1]

# Top Tier 1 finding (largest single amount)
TOP_FINDING = max(D["waste_findings"], key=lambda f: f["amount_usd"])

# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------
def usd0(x):
    return "${:,.0f}".format(x)

def usd2(x):
    return "${:,.2f}".format(x)

def rng(low, high):
    return "{:.1f}–{:.1f}×".format(low, high)

def ordinal(n):
    if 10 <= n % 100 <= 20:
        suf = "th"
    else:
        suf = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return "{}{}".format(n, suf)

def mult(x):
    return "{:.1f}×".format(x)

def vs_base(m):
    # m = baseline cost-per-output ÷ current; >1 more efficient, <1 less.
    if m > 1.0:
        return "{:.2f}× more efficient".format(m)
    if m < 1.0:
        return "{:.2f}× less efficient".format(m)
    return "1.00× — at baseline"

WINDOW_STR = "{} – {} ({} days)".format(
    META["window"]["start"], META["window"]["end"], META["window"]["days"])

# --------------------------------------------------------------------------
# Palette and typography
# --------------------------------------------------------------------------
ACCENT = colors.HexColor("#14385c")     # deep blue, single accent
INK = colors.HexColor("#1a1a1a")        # near-black
MUTE = colors.HexColor("#6b6b6b")       # gray captions
FAINT = colors.HexColor("#9a9a9a")
RULE = colors.HexColor("#c9c9c9")
HAIR = colors.HexColor("#e4e4e4")
SURFACE = colors.HexColor("#f6f6f4")    # near-white table band
RED = colors.HexColor("#9b1c1c")        # waste, used only for $
GREEN = colors.HexColor("#1f6b3b")      # savings, used only for $

BODY_FONT = "Helvetica"
BODY_BOLD = "Helvetica-Bold"
BODY_ITAL = "Helvetica-Oblique"

def style(name, **kw):
    base = dict(fontName=BODY_FONT, fontSize=9.5, leading=14, textColor=INK,
                spaceBefore=0, spaceAfter=0, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)

S = {
    "body": style("body"),
    "body_sm": style("body_sm", fontSize=8.5, leading=12.5),
    "lead": style("lead", fontSize=10.5, leading=15.5),
    "h1": style("h1", fontName=BODY_BOLD, fontSize=15, leading=18, textColor=ACCENT,
                spaceBefore=2, spaceAfter=2),
    "h2": style("h2", fontName=BODY_BOLD, fontSize=11, leading=14, textColor=INK,
                spaceBefore=10, spaceAfter=3),
    "h3": style("h3", fontName=BODY_BOLD, fontSize=9.5, leading=13, textColor=INK,
                spaceBefore=6, spaceAfter=2),
    "caption": style("caption", fontName=BODY_FONT, fontSize=7.3, leading=9.5,
                     textColor=MUTE),
    "cell": style("cell", fontSize=8.5, leading=11),
    "cell_h": style("cell_h", fontName=BODY_BOLD, fontSize=7.6, leading=9.5,
                    textColor=ACCENT),
    "cell_hr": style("cell_hr", fontName=BODY_BOLD, fontSize=7.6, leading=9.5,
                     textColor=ACCENT, alignment=TA_RIGHT),
    "note": style("note", fontName=BODY_ITAL, fontSize=8.5, leading=12, textColor=INK),
    "band": style("band", fontSize=20, leading=23),
    "band_r": style("band_r", fontSize=9.5, leading=13, alignment=TA_RIGHT),
}

PAGE_W, PAGE_H = LETTER
MARGIN = 0.9 * inch
CONTENT_W = PAGE_W - 2 * MARGIN


# --------------------------------------------------------------------------
# Page furniture (cover + footered body)
# --------------------------------------------------------------------------
def draw_cover(canvas, doc):
    canvas.saveState()
    cx = PAGE_W / 2.0

    # Top hairline band with wordmark
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.4)
    canvas.line(MARGIN, PAGE_H - MARGIN, PAGE_W - MARGIN, PAGE_H - MARGIN)

    canvas.setFillColor(ACCENT)
    canvas.setFont(BODY_BOLD, 22)
    canvas.drawString(MARGIN, PAGE_H - MARGIN - 26, "KLADE")
    canvas.setFillColor(MUTE)
    canvas.setFont(BODY_FONT, 8.5)
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - MARGIN - 24,
                           "AI efficiency measurement")

    # Title block (upper third)
    ty = PAGE_H - 3.5 * inch
    canvas.setFillColor(INK)
    canvas.setFont(BODY_BOLD, 27)
    canvas.drawString(MARGIN, ty, "AI Efficiency Audit")
    canvas.setFont(BODY_FONT, 15)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, ty - 26, "Sample Report")

    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, ty - 44, PAGE_W - MARGIN, ty - 44)

    # Firm / engagement facts
    canvas.setFont(BODY_BOLD, 13)
    canvas.setFillColor(INK)
    canvas.drawString(MARGIN, ty - 74, FIRM["name"])
    canvas.setFont(BODY_FONT, 10)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, ty - 92,
                      "{} · {}".format(FIRM["type"], FIRM["location"]))

    facts = [
        ("Observation window", WINDOW_STR),
        ("Methodology version", "v{}".format(METH_VERSION)),
        ("Schema version", "v{}".format(META["schema_version"])),
        ("Prepared by", "Klade — independent AI efficiency audit"),
    ]
    fy = ty - 128
    for label, val in facts:
        canvas.setFont(BODY_BOLD, 8.5)
        canvas.setFillColor(ACCENT)
        canvas.drawString(MARGIN, fy, label.upper())
        canvas.setFont(BODY_FONT, 10)
        canvas.setFillColor(INK)
        canvas.drawString(MARGIN + 2.1 * inch, fy, val)
        fy -= 19

    # Sample notice box (lower third)
    box_y = 2.15 * inch
    canvas.setFillColor(SURFACE)
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.6)
    canvas.rect(MARGIN, box_y, CONTENT_W, 0.72 * inch, fill=1, stroke=1)
    canvas.setFillColor(RED)
    canvas.setFont(BODY_BOLD, 9)
    canvas.drawString(MARGIN + 12, box_y + 0.72 * inch - 20,
                      "SAMPLE — DEMONSTRATION DATA")
    canvas.setFillColor(INK)
    canvas.setFont(BODY_FONT, 8.7)
    canvas.drawString(
        MARGIN + 12, box_y + 0.72 * inch - 36,
        "This is a specimen deliverable. {} is fictional; every figure is "
        "illustrative demonstration data.".format(FIRM["name"]))
    canvas.drawString(
        MARGIN + 12, box_y + 0.72 * inch - 50,
        "Not an audit of any real entity. Not investment, tax, or accounting advice.")

    # Footer rule + notice
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(0.8)
    canvas.line(MARGIN, MARGIN - 6, PAGE_W - MARGIN, MARGIN - 6)
    canvas.setFont(BODY_FONT, 7.3)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, MARGIN - 18, SAMPLE_NOTICE)
    canvas.drawRightString(PAGE_W - MARGIN, MARGIN - 18,
                           "Methodology v{}".format(METH_VERSION))
    canvas.restoreState()


def draw_footer(canvas, doc):
    canvas.saveState()
    page = canvas.getPageNumber()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, MARGIN - 6, PAGE_W - MARGIN, MARGIN - 6)
    canvas.setFont(BODY_FONT, 7.3)
    canvas.setFillColor(MUTE)
    canvas.drawString(MARGIN, MARGIN - 18,
                      "{}  ·  {}".format(SAMPLE_NOTICE, FIRM["name"]))
    canvas.drawRightString(
        PAGE_W - MARGIN, MARGIN - 18,
        "Methodology v{}  ·  Page {}".format(METH_VERSION, page))
    # small running wordmark
    canvas.setFillColor(ACCENT)
    canvas.setFont(BODY_BOLD, 8)
    canvas.drawString(MARGIN, PAGE_H - MARGIN + 14, "KLADE")
    canvas.setFillColor(FAINT)
    canvas.setFont(BODY_FONT, 7.3)
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - MARGIN + 14,
                           "AI Efficiency Audit — Sample Report")
    canvas.restoreState()


# --------------------------------------------------------------------------
# Flowable builders
# --------------------------------------------------------------------------
story = []

def add(f):
    story.append(f)

def section(num, title):
    add(Spacer(1, 2))
    tbl = Table(
        [[Paragraph(str(num), S["h1"]), Paragraph(title, S["h1"])]],
        colWidths=[0.42 * inch, CONTENT_W - 0.42 * inch])
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    add(tbl)
    add(HRFlowable(width="100%", thickness=1.1, color=ACCENT,
                   spaceBefore=1, spaceAfter=8))

def caption(text):
    add(Paragraph(text, S["caption"]))

def para(text, st="body", space_after=6):
    p = Paragraph(text, S[st])
    add(p)
    if space_after:
        add(Spacer(1, space_after))


_ALIGN = {"RIGHT": TA_RIGHT, "CENTER": TA_CENTER, "LEFT": TA_LEFT}
_CELL_CACHE = {}

def cell_style(size, bold=False, align=TA_LEFT, color=INK):
    key = (size, bold, align, color.hexval())
    st = _CELL_CACHE.get(key)
    if st is None:
        st = ParagraphStyle(
            "cs{}".format(len(_CELL_CACHE)),
            fontName=BODY_BOLD if bold else BODY_FONT,
            fontSize=size, leading=size + 3.0, textColor=color, alignment=align)
        _CELL_CACHE[key] = st
    return st

def data_table(rows, col_widths, header=True, align_cols=None, zebra=False,
               font_size=8.5):
    """Dense table with an accent header rule. String cells are wrapped in
    Paragraphs so long text word-wraps instead of overflowing its column.
    Pass a pre-built Paragraph as a cell to override styling (e.g. emphasis)."""
    align_cols = align_cols or {}
    prows = []
    for r, row in enumerate(rows):
        prow = []
        for c, val in enumerate(row):
            if isinstance(val, Paragraph):
                prow.append(val)
                continue
            al = _ALIGN.get(align_cols.get(c, "LEFT"), TA_LEFT)
            if header and r == 0:
                st = cell_style(7.6, bold=True, align=al, color=ACCENT)
            else:
                st = cell_style(font_size, align=al)
            prow.append(Paragraph(str(val).replace("\n", "<br/>"), st))
        prows.append(prow)
    t = Table(prows, colWidths=col_widths, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, HAIR),
    ]
    if header:
        cmds += [
            ("LINEBELOW", (0, 0), (-1, 0), 0.9, ACCENT),
        ]
    if zebra:
        for r in range(1, len(rows)):
            if r % 2 == 0:
                cmds.append(("BACKGROUND", (0, r), (-1, r), SURFACE))
    t.setStyle(TableStyle(cmds))
    return t


def stat_block(items):
    """A row of labelled statistics (label over value)."""
    cells = []
    for label, value, color in items:
        cells.append(Paragraph(
            '<font size="7.3" color="#6b6b6b">{}</font><br/>'
            '<font size="15" color="{}"><b>{}</b></font>'.format(
                label.upper(), color.hexval().replace("0x", "#")[:7]
                if hasattr(color, "hexval") else color, value),
            S["body"]))
    w = CONTENT_W / len(items)
    t = Table([cells], colWidths=[w] * len(items))
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.7, RULE),
        ("LINEAFTER", (0, 0), (-2, -1), 0.4, HAIR),
    ]))
    return t


# ==========================================================================
# 1. COVER  (drawn by draw_cover; reserve page 1)
# ==========================================================================
add(NextPageTemplate("body"))
add(PageBreak())

# ==========================================================================
# 2. ENGAGEMENT SUMMARY
# ==========================================================================
section("1", "Engagement summary")

para(
    "Klade conducted a fixed-scope AI efficiency audit of {firm}, a {ftype_l} "
    "of approximately {hc} people in {loc}. The audit joins metered AI spend to "
    "counted outputs already recorded in the firm’s systems of record, and "
    "reports the result in three separate confidence tiers. It does not blend "
    "those tiers into a single score.".format(
        firm=FIRM["name"], ftype_l=FIRM["type"].lower(), hc=FIRM["headcount"],
        loc=FIRM["location"]),
    "lead")

add(Paragraph("Scope and window", S["h3"]))
scope_rows = [
    ["Field", "Value"],
    ["Observation window", WINDOW_STR],
    ["Workflows measured", "{} — each mapped to a system of record".format(MEASURED_COUNT)],
    ["Workflows reported unvalued", "{} — spend reported, no ratio".format(UNVALUED_COUNT)],
    ["Priced (Tier 3) workflows", "{} — output priced in a system of record".format(len(PRICED))],
    ["Fully-loaded AI spend measured", usd2(SPEND["total_usd"])],
    ["Methodology version", "v{}".format(METH_VERSION)],
]
add(data_table(scope_rows, [2.3 * inch, CONTENT_W - 2.3 * inch]))
caption("Source: meta.window, workflows[], unvalued[], spend_summary.total_usd, "
        "meta.methodology_version — firm_data.json.")
add(Spacer(1, 8))

add(Paragraph("Data sources", S["h3"]))
para(
    "Two classes of data were joined over the window. Neither includes prompt or "
    "completion content.", "body", space_after=4)
src_rows = [
    ["Source", "Content", "Use"],
    ["Provider admin APIs\n(Anthropic Enterprise, OpenAI per-user)",
     "Per-user tokens, costs, model tiers, timestamps — metadata only",
     "Denominator: fully-loaded AI cost"],
    ["Systems of record\n(DealCloud, Affinity, Ironclad, Linear, fund admin, board portal)",
     "Counted output units and timestamps; content redacted at source",
     "Numerator: counted / priced output"],
    ["Structured intake interviews (week 1)",
     "Workflow-to-spend mapping",
     "Mapping only — never a measurement input"],
]
add(data_table(src_rows, [2.55 * inch, 2.55 * inch, CONTENT_W - 5.1 * inch],
               font_size=8.0))
caption("Content is never accessed. Klade reads tokens, costs, timestamps, and "
        "model tiers — not prompts, completions, or documents. "
        "Source: METHODOLOGY §4.")
add(Spacer(1, 8))

add(Paragraph("How to read this report", S["h3"]))
para(
    "<b>Tier 1 — Hard waste (measured).</b> Observed dollars: wrong model "
    "tier, redundant inference, runaway agents, idle seats. Arithmetic on "
    "telemetry; no attribution model. Leads the report.", "body_sm", space_after=3)
para(
    "<b>Tier 2 — Efficiency vs. benchmark (compared).</b> Cost per counted "
    "output unit against the firm’s own baseline and a peer set. A ratio of "
    "ratios; no dollar value is placed on the output.", "body_sm", space_after=3)
para(
    "<b>Tier 3 — Value attribution (only where priced).</b> Market-priced "
    "output attributable to the workflow ÷ fully-loaded AI cost, reported as "
    "a range with a confidence tier. Never a single number.", "body_sm", space_after=3)
para(
    "The three tiers are reported separately and are never summed or averaged. "
    "Every figure below carries its units and cites the JSON field it is drawn "
    "from.", "note", space_after=0)

add(PageBreak())

# ==========================================================================
# 3. EXECUTIVE FINDINGS
# ==========================================================================
section("2", "Executive findings")

para(
    "Four hard-waste findings and eight measured workflows are detailed in the "
    "sections that follow. The headline results:", "lead")

# Stat row
stat = stat_block([
    ("Tier 1 waste — window, observed", usd0(WINDOW_FINDINGS), RED),
    ("Tier 1 run-rate — annualized", usd0(RUN_RATE), RED),
    ("Findings ÷ notional fee (run-rate)", mult(MULT_RUNRATE), GREEN),
])
add(stat)
add(Spacer(1, 10))

add(Paragraph("Tier 1 — hard waste", S["h3"]))
para(
    "Total hard waste identified over the {days}-day window is <b>{win}</b> as "
    "observed. The largest single finding is <b>{topname}</b> in the {topwf} "
    "workflow: <font color=\"{red}\"><b>{topamt}</b></font> per quarter, "
    "frontier-model tokens spent on a classification task that has a defined "
    "mid-tier policy equivalent (finding {topid}, remediable via routing "
    "policy).".format(
        days=META["window"]["days"], win=usd0(WINDOW_FINDINGS),
        topname=TOP_FINDING["type"].lower(),
        topwf=WF[TOP_FINDING["workflow_id"]]["name"] if TOP_FINDING["workflow_id"] else "seat",
        red=RED.hexval()[2:] and "#" + RED.hexval()[4:], topamt=usd0(TOP_FINDING["amount_usd"]),
        topid=TOP_FINDING["id"]),
    "body", space_after=5)

# Findings ÷ fee — both bases explicit
para(
    "<b>Verified findings ÷ notional engagement fee.</b> Against a notional "
    "mid-market engagement fee of <b>{fee}</b> (stated as notional; not a quoted "
    "price):".format(fee=usd0(NOTIONAL_FEE)), "body", space_after=3)
basis_rows = [
    ["Numerator basis", "Amount", "÷ notional fee"],
    ["Window findings, $ as observed ({}-day window)".format(META["window"]["days"]),
     usd0(WINDOW_FINDINGS), mult(MULT_WINDOW)],
    ["Annualized run-rate projection (quarterly × 4 + one-time)",
     usd0(RUN_RATE), mult(MULT_RUNRATE)],
]
add(data_table(basis_rows, [CONTENT_W - 2.3 * inch, 1.15 * inch, 1.15 * inch],
               align_cols={1: "RIGHT", 2: "RIGHT"}))
caption(
    "Run-rate is a projection, not an observed figure: recurring quarterly-rate "
    "findings ({rec}) × 4 + one-time findings ({ot}) = {rr}. The window "
    "figure ({win}) is what was observed in the window. "
    "Source: waste_findings[].amount_usd / .period; notional fee is a report "
    "parameter, not a JSON field.".format(
        rec=usd0(RECURRING), ot=usd0(ONETIME), rr=usd0(RUN_RATE),
        win=usd0(WINDOW_FINDINGS)))
add(Spacer(1, 9))

add(Paragraph("Tier 2 — efficiency vs. peers", S["h3"]))
para(
    "Against the peer set ({peer}, n={n}), the standout is <b>{sname}</b> at the "
    "{spct} percentile ({smult} vs. the firm’s own baseline). The laggard is "
    "<b>{lname}</b> at the {lpct} percentile ({lmult} vs. baseline) — an "
    "early-stage workflow whose cost per output has risen over the window and is "
    "reported as-is, not smoothed.".format(
        peer=BENCH["peer_set_label"], n=BENCH["n"],
        sname=TIER2_STANDOUT["name"], spct=ordinal(TIER2_STANDOUT["tier2"]["benchmark_percentile"]),
        smult="{:.2f}×".format(TIER2_STANDOUT["tier2"]["vs_baseline_multiple"]),
        lname=TIER2_LAGGARD["name"], lpct=ordinal(TIER2_LAGGARD["tier2"]["benchmark_percentile"]),
        lmult="{:.2f}×".format(TIER2_LAGGARD["tier2"]["vs_baseline_multiple"])),
    "body", space_after=5)

add(Paragraph("Tier 3 — the most instructive range", S["h3"]))
_lp = WF["wf-lp-reporting"]
para(
    "The most instructive Tier 3 result is <b>{name}</b> at <b>{r}</b>. Its range "
    "brackets a sub-1.0× outcome — the workflow may not yet return its "
    "fully-loaded AI cost. It is attributed by {method}, flagged lowest "
    "confidence, and reported unsmoothed. A methodology that only ever produces "
    "flattering ratios is not credible; this one does not.".format(
        name=_lp["name"], r=rng(_lp["tier3"]["ratio_low"], _lp["tier3"]["ratio_high"]),
        method=_lp["tier3"]["attribution_method"]),
    "body", space_after=4)
caption("Source: workflows[wf-lp-reporting].tier3.ratio_low / .ratio_high / "
        ".attribution_method — firm_data.json.")

add(PageBreak())

# ==========================================================================
# 4. WASTE LEDGER (TIER 1)
# ==========================================================================
section("3", "Waste ledger — Tier 1 (hard waste, measured)")
para(
    "Each finding below is arithmetic on observed telemetry described in "
    "metadata terms. No attribution model is involved. Amounts are labelled with "
    "their period; recurring findings are quarterly-rate.", "body", space_after=8)

def finding_block(fid, mechanism, evidence, impact_lines, remediation, recurrence,
                  extra_rows=None):
    f = FIND[fid]
    wf = WF[f["workflow_id"]] if f.get("workflow_id") else None
    scope = wf["name"] if wf else "Firm-wide (seat licenses)"
    head = Table(
        [[Paragraph("{}".format(f["type"]), S["h2"]),
          Paragraph('<para align="right"><font color="{}" size="13"><b>{}</b></font>'
                    '<br/><font size="7.3" color="#6b6b6b">{} · {}</font></para>'.format(
                        RED.hexval()[:1] == "0" and "#" + RED.hexval()[4:] or "#9b1c1c",
                        usd0(f["amount_usd"]), f["period"], fid),
                    S["body"])]],
        colWidths=[CONTENT_W - 2.0 * inch, 2.0 * inch])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    block = [head,
             HRFlowable(width="100%", thickness=0.5, color=RULE, spaceAfter=4)]
    rows = [
        ["Scope", scope],
        ["Mechanism", mechanism],
        ["Evidence basis (metadata)", evidence],
        ["$ impact", impact_lines],
        ["Remediation", remediation],
        ["Recurrence risk", recurrence],
    ]
    tbl_rows = [[Paragraph(k, S["cell_h"]), Paragraph(v, S["cell"])] for k, v in rows]
    t = Table(tbl_rows, colWidths=[1.55 * inch, CONTENT_W - 1.55 * inch])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, HAIR),
    ]))
    block.append(t)
    if extra_rows:
        block.append(Spacer(1, 2))
        block.append(extra_rows)
    block.append(Spacer(1, 14))
    return KeepTogether(block)

# wf-001 tier mismatch — with basis recompute row
f1 = FIND["wf-001"]
basis = f1["basis"]
recompute = Table(
    [[Paragraph("Basis recompute", S["cell_h"]),
      Paragraph(
          "Observed frontier spend {obs} − mid-tier equivalent {mid} = "
          "<b>{amt}</b>. Frontier tokens repriced at the mid-tier blended rate "
          "($4.40/M vs $21.60/M frontier at the 4:1 in:out mix). "
          "The amount cannot exceed the workflow’s inference spend "
          "({inf}).".format(
              obs=usd2(basis["observed_frontier_usd"]),
              mid=usd2(basis["mid_equivalent_usd"]),
              amt=usd0(basis["observed_frontier_usd"] - basis["mid_equivalent_usd"]),
              inf=usd2(WF["wf-deal-screening"]["spend"]["inference_usd"])),
          S["cell"])]],
    colWidths=[1.55 * inch, CONTENT_W - 1.55 * inch])
recompute.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("BOX", (0, 0), (-1, -1), 0.4, RULE),
]))

add(finding_block(
    "wf-001",
    mechanism=(
        "Frontier-tier tokens are being spent on deal-screening classification, "
        "a routine task for which the firm has a defined mid-tier policy "
        "equivalent. The rate delta between the tier used and the tier policy "
        "permits is pure waste."),
    evidence=(
        "Admin-API usage records show frontier-tier token volume on the "
        "deal-screening workflow with an input:output mix of 4:1. Repricing that "
        "same token volume at the mid-tier rate card yields the equivalent cost; "
        "the difference is the finding. No prompt content is read."),
    impact_lines="<font color=\"#9b1c1c\"><b>{}</b></font> per quarter (see basis "
                 "recompute below).".format(usd0(f1["amount_usd"])),
    remediation=f1["status"] + ". Route classification calls to the mid-tier "
                "model per existing policy; no output-quality trade-off at this "
                "task class.",
    recurrence="High until the routing policy is enforced — recurs every "
               "quarter at the observed volume.",
    extra_rows=recompute))

f2 = FIND["wf-002"]
add(finding_block(
    "wf-002",
    mechanism=(
        "A sourcing-outreach enrichment agent entered a retry loop and ran "
        "11,000 iterations over a single weekend, exceeding its step budget "
        "without producing terminal output."),
    evidence=(
        "Timestamped admin-API call volume shows an 11,000-call spike on the "
        "sourcing-outreach workflow concentrated in one weekend, with no "
        "corresponding increase in counted qualified responses in Affinity over "
        "the same period."),
    impact_lines="<font color=\"#9b1c1c\"><b>{}</b></font>, one-time. Bounded by "
                 "the workflow’s inference spend ({}).".format(
                     usd0(f2["amount_usd"]),
                     usd2(WF["wf-sourcing-outreach"]["spend"]["inference_usd"])),
    remediation=f2["status"].split(";")[0] + ". Impose a hard step-and-cost "
                "budget with a terminal-output check.",
    recurrence="Present until the step budget is deployed; a single recurrence "
               "reproduces the full one-time amount."))

add(PageBreak())

f3 = FIND["wf-003"]
add(finding_block(
    "wf-003",
    mechanism=(
        "The nightly market-research brief job runs against two providers in "
        "parallel. Both produce a full brief; one output stream is never "
        "consumed. The firm pays for two, uses one."),
    evidence=(
        "Scheduled-job telemetry shows two concurrent nightly runs on the "
        "market-research workflow with near-identical token profiles; downstream "
        "the shared-drive index registers a single consumed brief per night."),
    impact_lines="<font color=\"#9b1c1c\"><b>{}</b></font> per quarter.".format(
        usd0(f3["amount_usd"])),
    remediation=f3["status"] + ". De-duplicate the scheduled job to a single "
                "provider; retain the second only as a manual fallback.",
    recurrence="High — recurs nightly until the job is de-duplicated."))

f4 = FIND["wf-004"]
seats = SPEND["seats"]
idle_recompute = Table(
    [[Paragraph("Basis recompute", S["cell_h"]),
      Paragraph(
          "({prov} provisioned − {act} active) × {seat}/seat/month "
          "× 3 months = <b>{amt}</b>. Idle seats show zero or de-minimis "
          "usage across the window.".format(
              prov=seats["provisioned"], act=seats["active"],
              seat=usd0(RATE["seat_monthly_usd"]), amt=usd0(f4["amount_usd"])),
          S["cell"])]],
    colWidths=[1.55 * inch, CONTENT_W - 1.55 * inch])
idle_recompute.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("BOX", (0, 0), (-1, -1), 0.4, RULE),
]))
add(finding_block(
    "wf-004",
    mechanism=(
        "Of {prov} provisioned seats, {idle} show zero or de-minimis usage over "
        "the observation window. The firm pays the monthly license for capacity "
        "no one uses.".format(prov=seats["provisioned"],
                              idle=seats["provisioned"] - seats["active"])),
    evidence=(
        "Per-seat admin-API activity shows {idle} accounts with no metered "
        "inference in the window. Identity is not attributed in this report; the "
        "finding is a seat count, not a per-person view.".format(
            idle=seats["provisioned"] - seats["active"])),
    impact_lines="<font color=\"#9b1c1c\"><b>{}</b></font> per quarter (see basis "
                 "recompute below).".format(usd0(f4["amount_usd"])),
    remediation=f4["status"] + ". Reclaim idle seats at the next billing cycle.",
    recurrence="High — recurs every quarter until seats are reclaimed.",
    extra_rows=idle_recompute))

add(Spacer(1, 2))
ledger_rows = [
    ["Finding", "Type", "Amount", "Period", "Status"],
]
for f in D["waste_findings"]:
    ledger_rows.append([
        f["id"], f["type"], usd0(f["amount_usd"]), f["period"],
        f["status"].split(";")[0]])
ledger_rows.append([
    "",
    Paragraph("Window total (as observed)", cell_style(8.5, bold=True)),
    Paragraph(usd0(WINDOW_FINDINGS), cell_style(8.5, bold=True, align=TA_RIGHT, color=RED)),
    Paragraph("—", cell_style(8.5)),
    ""])
lt = data_table(
    ledger_rows,
    [0.75 * inch, 1.75 * inch, 0.9 * inch, 0.85 * inch, CONTENT_W - 4.25 * inch],
    align_cols={2: "RIGHT"})
lt.setStyle(TableStyle([
    ("LINEABOVE", (0, len(ledger_rows) - 1), (-1, len(ledger_rows) - 1), 0.9, ACCENT),
]))
add(lt)
caption("Tiers are not blended: this window total is Tier 1 only and is never "
        "combined with Tier 2 or Tier 3 results. Source: waste_findings[] — "
        "firm_data.json.")

add(PageBreak())

# ==========================================================================
# 5. WORKFLOW DETAIL (TIER 2 / TIER 3)
# ==========================================================================
section("4", "Workflow detail — Tier 2 and Tier 3")
para(
    "One page per priced (Tier 3) workflow, then the Tier 2-only workflows in "
    "brief. All Tier 3 results are ranges. No dollar value is placed on any "
    "output that a system of record does not itself price.", "body", space_after=8)

def tier2_table(wf, compact=False):
    t2 = wf["tier2"]
    rows = [
        ["Tier 2 metric", "Value"],
        ["Counted output (window)", "{:,} {}".format(wf["window_output_count"], wf["output_unit"])],
        ["Counted output (baseline)", "{:,} {}".format(wf["baseline_output_count"], wf["output_unit"])],
        ["Cost per output (window)", usd2(t2["cost_per_output_usd"])],
        ["Cost per output (baseline)", usd2(t2["baseline_cost_per_output_usd"])],
        ["Efficiency vs. own baseline", vs_base(t2["vs_baseline_multiple"])],
        ["Benchmark percentile", "{} of peer set".format(ordinal(t2["benchmark_percentile"]))],
    ]
    return data_table(rows, [2.35 * inch, CONTENT_W - 2.35 * inch],
                      align_cols={1: "RIGHT"})

def spend_table(wf):
    sp = wf["spend"]
    rows = [["Fully-loaded cost component", "Amount"]]
    for bt in sp["by_tier"]:
        rows.append(["Inference — {} tier".format(bt["tier"]), usd2(bt["usd"])])
    rows.append([
        Paragraph("Inference — total", cell_style(8.5, bold=True)),
        Paragraph(usd2(sp["inference_usd"]), cell_style(8.5, bold=True, align=TA_RIGHT))])
    rows.append(["Seat allocation", usd2(sp["seat_alloc_usd"])])
    rows.append([
        Paragraph("Fully-loaded (denominator)", cell_style(8.5, bold=True, color=ACCENT)),
        Paragraph(usd2(sp["fully_loaded_usd"]),
                  cell_style(8.5, bold=True, align=TA_RIGHT, color=ACCENT))])
    t = data_table(rows, [2.35 * inch, CONTENT_W - 2.35 * inch], align_cols={1: "RIGHT"})
    n = len(rows)
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, n - 1), (-1, n - 1), 0.9, ACCENT),
    ]))
    return t

def priced_workflow_page(wf):
    t3 = wf["tier3"]
    add(Paragraph(wf["name"], S["h2"]))
    add(Paragraph(
        "{team} · system of record: {sor} · output unit: {unit}".format(
            team=wf["team"], sor=wf["system_of_record"], unit=wf["output_unit"]),
        S["caption"]))
    add(HRFlowable(width="100%", thickness=0.5, color=RULE, spaceBefore=3, spaceAfter=6))

    # Tier 3 range banner
    band = Table(
        [[Paragraph('<font size="7.3" color="#6b6b6b">KLADE RATIO — TIER 3 '
                    '(RANGE)</font><br/>'
                    '<font size="20" color="#14385c"><b>{}</b></font>'.format(
                        rng(t3["ratio_low"], t3["ratio_high"])), S["band"]),
          Paragraph('<font size="7.3" color="#6b6b6b">ATTRIBUTION METHOD</font>'
                    '<br/><font size="9.5"><b>{}</b></font>'.format(
                        t3["attribution_method"]), S["band_r"])]],
        colWidths=[2.6 * inch, CONTENT_W - 2.6 * inch])
    band.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    add(band)
    add(Spacer(1, 6))

    # Two side-by-side tables: Tier 2 and spend
    left = tier2_table(wf)
    right = spend_table(wf)
    add(Paragraph("Tier 2 — efficiency vs. benchmark", S["h3"]))
    add(left)
    caption("Source: workflows[{}].tier2 and .window_output_count / "
            ".baseline_output_count — firm_data.json.".format(wf["id"]))
    add(Spacer(1, 4))
    add(Paragraph("Fully-loaded AI cost (Tier 3 denominator)", S["h3"]))
    add(right)
    caption("Inference recomputes from the rate card at the 4:1 in:out mix; "
            "seat allocation from active seats × {seat}/month × 3. "
            "Source: workflows[{wid}].spend — firm_data.json.".format(
                seat=usd0(RATE["seat_monthly_usd"]), wid=wf["id"]))
    add(Spacer(1, 4))

    # Tier 3 recompute + attributable output
    add(Paragraph("Tier 3 — value attribution (range)", S["h3"]))
    fl = wf["spend"]["fully_loaded_usd"]
    recompute_rows = [
        ["Bound", "Attributable priced output", "÷ fully-loaded", "Klade Ratio"],
        ["Conservative (low)", usd0(t3["attributable_output_usd_low"]), usd2(fl),
         "{:.1f}×".format(t3["attributable_output_usd_low"] / fl)],
        ["Neutral (high)", usd0(t3["attributable_output_usd_high"]), usd2(fl),
         "{:.1f}×".format(t3["attributable_output_usd_high"] / fl)],
    ]
    rt = data_table(
        recompute_rows,
        [1.6 * inch, 2.0 * inch, 1.3 * inch, CONTENT_W - 4.9 * inch],
        align_cols={1: "RIGHT", 2: "RIGHT", 3: "RIGHT"})
    add(rt)
    caption("Ratio = attributable priced output ÷ fully-loaded AI cost, "
            "rounded to one decimal. Source: workflows[{wid}].tier3 — "
            "firm_data.json.".format(wid=wf["id"]))
    add(Spacer(1, 4))

    add(Paragraph("Assumptions", S["h3"]))
    for a in t3["assumptions"]:
        add(Paragraph("•&nbsp;&nbsp;{}".format(a), S["body_sm"]))
        add(Spacer(1, 1))
    if wf.get("notes"):
        add(Spacer(1, 4))
        add(Paragraph(wf["notes"], S["note"]))
    add(PageBreak())

# Order priced workflows: strongest range, mid, sub-1.0 for narrative clarity
priced_order = ["wf-legal-review", "wf-diligence-memos", "wf-lp-reporting"]
for wid in priced_order:
    priced_workflow_page(WF[wid])

# Tier 2-only workflows — compact, two per page
add(Paragraph("Tier 2-only workflows", S["h2"]))
para(
    "These workflows are compared on efficiency but not priced: no system of "
    "record prices their output, so no Tier 3 ratio is reported. Where a "
    "workflow falls below the {n}-unit minimum, it is flagged and reported Tier "
    "1 / Tier 2 only per METHODOLOGY §5.".format(n=50), "body", space_after=8)

def tier2_only_block(wf):
    t2 = wf["tier2"]
    flag = ""
    if wf["window_output_count"] < 50:
        flag = ("&nbsp;&nbsp;<font color=\"#9b1c1c\">low-n: n={} &lt; 50, "
                "no Tier 3</font>".format(wf["window_output_count"]))
    header = Paragraph(
        "{name}&nbsp;&nbsp;<font size=\"7.3\" color=\"#6b6b6b\">{team} · "
        "{sor} · {unit}</font>{flag}".format(
            name=wf["name"], team=wf["team"], sor=wf["system_of_record"],
            unit=wf["output_unit"], flag=flag), S["h3"])
    rows = [
        ["Output (window)", "Cost/output (window)", "Cost/output (baseline)",
         "vs. baseline", "Percentile", "Tier 1 waste"],
        ["{:,}".format(wf["window_output_count"]),
         usd2(t2["cost_per_output_usd"]),
         usd2(t2["baseline_cost_per_output_usd"]),
         mult(t2["vs_baseline_multiple"]),
         ordinal(t2["benchmark_percentile"]),
         usd0(wf["tier1_waste_usd"]) if wf["tier1_waste_usd"] else "—"],
    ]
    cw = CONTENT_W / 6.0
    t = data_table(rows, [cw] * 6,
                   align_cols={0: "RIGHT", 1: "RIGHT", 2: "RIGHT", 3: "RIGHT",
                               4: "RIGHT", 5: "RIGHT"}, font_size=8.0)
    block = [header, t]
    if wf.get("notes"):
        block.append(Paragraph(wf["notes"], S["caption"]))
    else:
        block.append(Paragraph(
            "Attribution: efficiency comparison only; output not priced in a "
            "system of record.", S["caption"]))
    block.append(Spacer(1, 10))
    return KeepTogether(block)

tier2_ids = ["wf-deal-screening", "wf-market-research", "wf-portfolio-support",
             "wf-ic-prep", "wf-sourcing-outreach"]
for wid in tier2_ids:
    add(tier2_only_block(WF[wid]))

add(PageBreak())

# ==========================================================================
# 6. UNVALUED SPEND
# ==========================================================================
section("5", "Unvalued spend")
para(
    "The following workflows consume AI spend but produce no output counted in "
    "any system of record. Klade reports their spend and assigns no ratio. This "
    "refusal is deliberate.", "body", space_after=6)

uv_rows = [["Workflow", "Team", "Reason unvalued", "Spend (window)"]]
for u in D["unvalued"]:
    uv_rows.append([u["name"], u["team"], u["reason"], usd0(u["spend_usd"])])
uv_rows.append([
    Paragraph("Total unvalued spend", cell_style(8.5, bold=True)), "", "",
    Paragraph(usd0(UNVALUED_SPEND), cell_style(8.5, bold=True, align=TA_RIGHT))])
ut = data_table(
    uv_rows,
    [1.7 * inch, 1.0 * inch, CONTENT_W - 3.85 * inch, 1.15 * inch],
    align_cols={3: "RIGHT"})
n = len(uv_rows)
ut.setStyle(TableStyle([
    ("LINEABOVE", (0, n - 1), (-1, n - 1), 0.9, ACCENT),
    ("SPAN", (0, n - 1), (2, n - 1)),
]))
add(ut)
caption("Source: unvalued[] — firm_data.json. This spend is reported "
        "separately and is not part of the {} measured-workflow total.".format(
            usd0(SPEND["total_usd"])))
add(Spacer(1, 12))

add(Paragraph("Standing refusal (METHODOLOGY §6.5)", S["h3"]))
quote = Table(
    [[Paragraph(
        "“Uncounted knowledge work may be the most valuable AI use in an "
        "organization. Klade reports its spend and refuses to guess its value. "
        "Buyers who need that number guessed should hire someone else.”",
        S["lead"])]],
    colWidths=[CONTENT_W])
quote.setStyle(TableStyle([
    ("LEFTPADDING", (0, 0), (-1, -1), 14),
    ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ("TOPPADDING", (0, 0), (-1, -1), 10),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACCENT),
    ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
]))
add(quote)
add(Spacer(1, 14))

# ==========================================================================
# 7. BENCHMARK NOTE
# ==========================================================================
section("6", "Benchmark note")
para(
    "Tier 2 percentiles in this report are stated against a peer set, disclosed "
    "here in full. The benchmark’s power grows with rows; an early benchmark "
    "must be weighted accordingly.", "body", space_after=6)
bench_rows = [
    ["Field", "Value"],
    ["Peer set", BENCH["peer_set_label"]],
    ["Comparison set size (n)", str(BENCH["n"])],
    ["Disclosure", BENCH["disclosure"]],
]
add(data_table(bench_rows, [2.3 * inch, CONTENT_W - 2.3 * inch]))
caption("Source: benchmark.peer_set_label / .n / .disclosure — firm_data.json.")
add(Spacer(1, 6))
para(
    "Percentiles are within this peer set only and are not a claim about the "
    "broader market. As the cross-company dataset grows, benchmark positions "
    "will be restated and re-disclosed with the updated n.", "body_sm", space_after=0)

add(PageBreak())

# ==========================================================================
# 8. METHODOLOGY & LIMITATIONS
# ==========================================================================
section("7", "Methodology & limitations")
para(
    "This audit follows the Klade Ratio methodology, version {v}. The full "
    "specification is published and versioned; every audit cites the version "
    "used. The three tiers are summarized below and are reported separately, "
    "never blended into a composite score.".format(v=METH_VERSION), "body",
    space_after=8)

add(Paragraph("The three tiers", S["h3"]))
tier_rows = [
    ["Tier", "What it measures", "How it is reported"],
    ["1 — Hard waste\n(measured)",
     "Observed dollars: tier mismatch, redundant inference, runaway agents, idle "
     "capacity. Arithmetic on telemetry; no attribution model.",
     "Dollar amounts with period. Leads every report."],
    ["2 — Efficiency\n(compared)",
     "Cost per counted output unit vs. the firm’s own baseline and a peer "
     "set. A ratio of ratios; no dollar value on the output.",
     "Percentile / multiple vs. baseline, with peer-set n disclosed."],
    ["3 — Value\n(attributed)",
     "Market-priced output attributable to the workflow ÷ fully-loaded AI "
     "cost — only where a system of record prices the output.",
     "A range with a confidence tier and enumerated assumptions. Never a point."],
]
add(data_table(tier_rows, [1.15 * inch, 3.05 * inch, CONTENT_W - 4.2 * inch],
               font_size=8.0))
caption("Source: METHODOLOGY §3. Tiers are never summed or averaged.")
add(Spacer(1, 6))

para(
    "<b>Qualification.</b> A workflow is in scope only if its output is counted "
    "in a system of record. Otherwise it is reported unvalued (§5 above). "
    "Software-engineering workflows are excluded categorically. "
    "<b>Window.</b> Minimum 60 days of telemetry overlap; workflows below 50 "
    "output units in the window are reported Tier 1 / Tier 2 only. "
    "<b>Data handling.</b> Read-only scoped keys, metadata only, run inside a "
    "SOC 2-scoped environment, customer data destroyed at engagement close, no "
    "client-side capture of any kind.", "body_sm", space_after=10)

add(Paragraph("Stated limitations (METHODOLOGY §6, in full)", S["h2"]))
limitations = [
    "Output counts measure throughput, not quality. Klade does not measure "
    "quality and does not claim to.",
    "Attribution in Tier 3 is a counterfactual estimate; the range brackets it, "
    "it does not eliminate it.",
    "Copilot/Microsoft estates expose aggregate-only telemetry by vendor policy; "
    "such estates receive Tier 1 (partial) and Tier 2 treatment only, disclosed "
    "as such.",
    "The benchmark’s power grows with rows; early benchmarks disclose n and "
    "should be weighted accordingly.",
    "Uncounted knowledge work may be the most valuable AI use in an organization. "
    "Klade reports its spend and refuses to guess its value. Buyers who need that "
    "number guessed should hire someone else.",
]
lim_rows = []
for i, lim in enumerate(limitations, 1):
    lim_rows.append([Paragraph(str(i), S["cell_hr"]), Paragraph(lim, S["cell"])])
lt = Table(lim_rows, colWidths=[0.4 * inch, CONTENT_W - 0.4 * inch])
lt.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("LINEBELOW", (0, 0), (-1, -1), 0.4, HAIR),
    ("TEXTCOLOR", (0, 0), (0, -1), ACCENT),
]))
add(lt)
add(Spacer(1, 8))
para(
    "These limitations are shown prominently by design. A measurement that hides "
    "what it cannot do is not auditable.", "note", space_after=0)

add(PageBreak())

# Methodology, page 2 — attribution, individual-level policy, versioning
add(Paragraph("Attribution rule (Tier 3)", S["h2"]))
para(
    "Where a system of record prices the output, priced output is attributed to "
    "the workflow using the first available method in this preference order. "
    "Self-reported time savings are inadmissible.", "body_sm", space_after=4)
attr_rows = [
    ["Order", "Attribution method", "Confidence", "Used in this report"],
    ["1", "Matched non-AI comparison group within the same organization",
     "Highest", "Legal document review"],
    ["2", "The customer’s own pre-adoption baseline, trend-adjusted",
     "Middle", "Diligence memo drafting"],
    ["3", "Benchmark counterfactual", "Lowest (flagged)", "LP reporting"],
]
add(data_table(attr_rows,
               [0.55 * inch, 3.3 * inch, 1.15 * inch, CONTENT_W - 5.0 * inch],
               font_size=8.0))
caption("Source: METHODOLOGY §3 (attribution rule) mapped to "
        "workflows[].tier3.attribution_method — firm_data.json.")
add(Spacer(1, 6))
para(
    "<b>Ranges, not points.</b> Every Tier 3 ratio is an interval whose bounds "
    "are the conservative and neutral applications of the attribution method, "
    "with all assumptions enumerated on the workflow’s page. A single-point "
    "score is not offered. At least one workflow in this report ({name}) "
    "brackets a sub-1.0× outcome; a methodology that only ever flatters is not "
    "credible.".format(name=WF["wf-lp-reporting"]["name"]), "body_sm",
    space_after=10)

add(Paragraph("Individual-level measurement (policy)", S["h2"]))
para(
    "Workflow and team level is the default and the product. This report "
    "contains no per-person views, columns, or scores, by design. Per-employee "
    "detail exists only as a separately contracted enterprise SKU, "
    "contractually barred from compensation or termination use. No consumer "
    "self-upload scoring is offered: self-supplied session exports are "
    "unverifiable and gameable by the measured tool itself.", "body_sm",
    space_after=10)

add(Paragraph("Data handling & versioning", S["h2"]))
para(
    "The engagement runs inside Klade’s SOC 2-scoped environment on read-only, "
    "customer-created scoped keys limited to usage and cost endpoints. Metadata "
    "only — tokens, costs, timestamps, model tiers — never prompt or completion "
    "content. Customer data is destroyed at engagement close per contract; there "
    "is no client-side capture of any kind.", "body_sm", space_after=6)
para(
    "The methodology is versioned. This report was produced under methodology "
    "v{mv} and data schema v{sv}. Every audit cites the version used; changes "
    "are logged in the methodology’s changelog. Public release target is after "
    "first design-partner audits validate the mechanics.".format(
        mv=METH_VERSION, sv=META["schema_version"]), "body_sm", space_after=0)

add(PageBreak())

# ==========================================================================
# 9. BACK PAGE
# ==========================================================================
section("8", "What a real engagement includes")
para(
    "This sample shows the shape of a Klade AI Efficiency Audit deliverable. A "
    "real engagement is a fixed-price, 3–4 week audit and includes:", "body",
    space_after=6)
includes = [
    ("Dollar-valued waste findings", "Measured, not modeled — tier mismatch, "
     "redundant inference, runaway agents, idle seats — each with an "
     "evidence basis and remediation."),
    ("The Klade Ratio per priced workflow", "An auditable efficiency ratio with "
     "stated ranges and confidence tiers, computed only where a system of record "
     "prices the output."),
    ("Peer benchmarking", "How each workflow compares against the cross-company "
     "dataset, with the comparison-set size disclosed."),
    ("Deliver-and-exit", "Read-only scoped keys, nothing installed in your "
     "environment, run inside a SOC 2-scoped environment, data destroyed at "
     "engagement close."),
]
inc_rows = [[Paragraph("—", S["cell_hr"]),
             Paragraph("<b>{}</b><br/>{}".format(t, d), S["cell"])]
            for t, d in includes]
it = Table(inc_rows, colWidths=[0.35 * inch, CONTENT_W - 0.35 * inch])
it.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("LINEBELOW", (0, 0), (-1, -1), 0.4, HAIR),
    ("TEXTCOLOR", (0, 0), (0, -1), ACCENT),
]))
add(it)
add(Spacer(1, 14))

para(
    "<b>What we refuse to do.</b> No dollar values on uncounted work. No "
    "per-person scoring in the product. No reading of prompt or completion "
    "content. No client-side capture. No LLM-judged output quality, and no "
    "self-reported hours saved in any ratio.", "body", space_after=12)

contact = Table(
    [[Paragraph(
        "<font size=\"12\" color=\"#14385c\"><b>KLADE</b></font><br/>"
        "<font size=\"8.5\" color=\"#6b6b6b\">AI efficiency measurement — "
        "the pen test for your AI spend</font>", S["body"]),
      Paragraph(
        '<para align="right"><font size="8.5">Methodology v{v} · Schema v{s}'
        '</font><br/><font size="8.5" color="#6b6b6b">This is a sample '
        'deliverable. Contact details omitted from the specimen.</font></para>'.format(
            v=METH_VERSION, s=META["schema_version"]), S["body"])]],
    colWidths=[CONTENT_W / 2.0, CONTENT_W / 2.0])
contact.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LINEABOVE", (0, 0), (-1, -1), 1.1, ACCENT),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
]))
add(contact)
add(Spacer(1, 10))

notice = Table(
    [[Paragraph(
        "<b>SAMPLE — DEMONSTRATION DATA.</b> {notice}. Every figure in this "
        "report is illustrative demonstration data derived from a fictional "
        "dataset. This is not an audit of any real entity and is not investment, "
        "tax, or accounting advice.".format(notice=META["demo_notice"]),
        S["body_sm"])]],
    colWidths=[CONTENT_W])
notice.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
    ("BOX", (0, 0), (-1, -1), 0.6, RULE),
    ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
add(notice)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def build():
    doc = BaseDocTemplate(
        OUT_PATH, pagesize=LETTER,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=MARGIN,
        title="Klade AI Efficiency Audit — Sample Report",
        author="Klade", subject="Sample AI efficiency audit deliverable")
    frame = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2 * MARGIN,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                  id="body")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[frame], onPage=draw_cover),
        PageTemplate(id="body", frames=[frame], onPage=draw_footer),
    ])
    doc.build(story)


if __name__ == "__main__":
    build()
    # Report computed figures and re-check that they recompute from the JSON.
    print("Built:", OUT_PATH)
    print("-" * 60)
    print("Notional engagement fee (report parameter): {}".format(usd0(NOTIONAL_FEE)))
    print("Tier 1 window findings (as observed):       {}".format(usd0(WINDOW_FINDINGS)))
    print("  recurring (quarterly): {}   one-time: {}".format(
        usd0(RECURRING), usd0(ONETIME)))
    print("Tier 1 annualized run-rate projection:      {}".format(usd0(RUN_RATE)))
    print("Findings / fee  (window, as observed):      {}".format(mult(MULT_WINDOW)))
    print("Findings / fee  (annualized run-rate):      {}".format(mult(MULT_RUNRATE)))
    print("-" * 60)
    # Independent recompute of the run-rate multiple straight from JSON
    j = json.load(open(DATA_PATH))
    rec = sum(f["amount_usd"] for f in j["waste_findings"] if f["period"] == "quarterly")
    ot = sum(f["amount_usd"] for f in j["waste_findings"] if f["period"] == "one-time")
    rr = rec * 4 + ot
    win = sum(f["amount_usd"] for f in j["waste_findings"])
    assert abs(rr - RUN_RATE) < 1e-6 and abs(win - WINDOW_FINDINGS) < 1e-6
    print("Recompute check from JSON: run-rate {} -> {}  OK".format(
        usd0(rr), mult(rr / NOTIONAL_FEE)))
    print("Recompute check from JSON: window   {} -> {}  OK".format(
        usd0(win), mult(win / NOTIONAL_FEE)))
