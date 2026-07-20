# One-shot: sample audit report PDF (Sonnet/Opus session — do not spend Fable on this)

Prereq: `demo/data/firm_data.json` final. Paste after Claude Code has the repo open.

---

Read CLAUDE.md, README.md, METHODOLOGY.md, DATA_SPEC.md, and `demo/data/firm_data.json`. Build `report/klade-sample-audit.pdf` via ReportLab (Python, `report/build_report.py`, re-runnable). This is the sample deliverable of a Klade AI Efficiency Audit for Meridian Ridge Capital — the artifact a prospect reads to decide whether to buy one. Every number sourced from the JSON; nothing invented.

**Register:** audit-firm deliverable. Cover page, footered pages, numbered sections, footnotes, one accent color. "SAMPLE — demonstration data; Meridian Ridge Capital is fictional" on the cover and in every page footer. 10–14 pages.

**Structure:**

1. **Cover:** Klade wordmark, "AI Efficiency Audit — Sample Report," firm, window, methodology version, sample notice.
2. **Engagement summary (1 page):** scope, data sources (admin-API metadata + systems of record; content never accessed), window, workflows measured/unvalued counts.
3. **Executive findings (1 page):** Tier 1 waste total with the top finding named; the single most instructive Tier 3 range; one Tier 2 standout (best percentile) and one laggard; the sentence "Verified findings ÷ notional engagement fee: [computed]×" with the notional fee stated as notional. State the numerator's basis explicitly: window findings ($ as observed) and, if also shown, annualized recurring findings (quarterly-rate findings × 4 + one-time) labeled as a run-rate projection — never an unlabeled annualized figure.
4. **Waste ledger (Tier 1):** the four findings, each a half-page — mechanism, evidence basis (telemetry pattern described in metadata terms), $ impact, remediation, recurrence risk.
5. **Workflow detail (Tier 2/3):** one page per priced workflow (3), half-page per Tier 2-only workflow — table + assumptions + attribution method; ranges only.
6. **Unvalued spend:** the two items, spend, and the §6.5 refusal language verbatim.
7. **Benchmark note:** peer set label, n, disclosure line.
8. **Methodology & limitations (2 pages):** three tiers condensed + the five stated limitations in full (METHODOLOGY §6, verbatim).
9. **Back page:** what a real engagement includes, contact, methodology version, sample notice.

**Constraints:** no per-person data; tiers never blended; every figure carries units and a footnote to its JSON field; conservative typography (one serif for body or clean sans throughout, tabular figures in tables); no marketing adjectives anywhere in body copy.

When done: print the computed savings-multiple and confirm it recomputes from the JSON, and flag any place the JSON forced an awkward sentence.
