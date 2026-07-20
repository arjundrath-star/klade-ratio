# One-shot: demo dashboard (Fable 5 session)

Prereq: `demo/data/firm_data.json` exists and passes DATA_SPEC.md consistency gates. Paste after Claude Code has the repo open.

---

Read CLAUDE.md, README.md, METHODOLOGY.md, and DATA_SPEC.md in full, then open `demo/data/firm_data.json`. Build the Klade audit dashboard in `demo/` as a static single-page app (`index.html`, `styles.css`, `app.js`) that renders entirely from that JSON — zero hardcoded firm data. Renaming workflows or swapping the JSON for another sector must re-render correctly.

**Register:** enterprise-boring per CLAUDE.md. This is the deliverable a CFO receives, not a product tour. Dense tables, tabular figures, footnotes. Persistent demo-data marker from `meta.demo_notice` in the header.

**Views (top-nav or anchored sections):**

1. **Engagement overview:** firm name/type/window from `meta`/`firm`; four headline figures — fully-loaded AI spend (window), Tier 1 waste identified ($, red), workflows measured (n of n, with unvalued count), benchmark peer set (label + n + the disclosure line verbatim). No composite score anywhere.
2. **Waste ledger (Tier 1):** table of `waste_findings` — finding, mechanism, $ (window/quarterly as specified), status, remediation. Sorted by $. Sum row. This view leads; make it the default.
3. **Workflows:** the core table, one row per workflow — name, team, output unit + count (vs. baseline), fully-loaded spend, cost per output, Tier 2 (percentile + vs-baseline multiple), Tier 3 (range with attribution method on hover/footnote, or "—" with "not priced" label), 13-week sparkline (hand-rolled SVG), Tier 1 waste if any. Row click expands the assumptions list. Tiers visually distinct; never blended.
4. **Unvalued spend:** small section listing `unvalued` items with their spend and the METHODOLOGY §6.5 sentence verbatim. Presence of this section is intentional and prominent enough to notice.
5. **Methodology:** in-page summary of the three tiers + full limitations list from METHODOLOGY.md, with methodology version from `meta`.

**Hard constraints (from CLAUDE.md, restated):** workflow-level only — no per-person anything; every Tier 3 value renders as a range, never a point; no chart libraries — hand-rolled SVG; no localStorage; no framework/build step; palette and typography per CLAUDE.md; units on every number; sources footnoted.

When done: run a self-check against the CLAUDE.md hard-rules list and report pass/fail per rule, then list anything in the JSON you found internally inconsistent rather than silently correcting it.
