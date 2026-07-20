# One-shot: kladeai.com landing page (Fable 5 session)

Paste after Claude Code has the repo open. Prereq: CLAUDE.md, README.md, METHODOLOGY.md present.

---

Read CLAUDE.md, README.md, and METHODOLOGY.md in full. Then build the complete Klade landing page in `site/` as static files (`index.html`, `styles.css`, minimal `app.js` only if needed). It replaces the current kladeai.com entirely.

**Register:** enterprise-boring per CLAUDE.md design standard. This should read like the cover letter of an audit firm, not a SaaS launch. Every claim traceable to README/METHODOLOGY. No pricing anywhere.

**Page structure, in order:**

1. **Masthead:** wordmark "Klade" (typeset, no logo file), nav: Methodology · Sample report · Request an audit.
2. **Hero (text-only):** H1: "Find out what your AI spend actually produced." Sub: one sentence — fixed-price AI efficiency audits and a published ratio (the Klade Ratio) for operational work. The pen test for your AI spend. Single CTA button: "Request an audit" (mailto: audits@kladeai.com for now).
3. **The problem, in three sourced numbers:** 70–95% of enterprises can't demonstrate AI ROI (five independent surveys); "determining AI value/ROI" = #3 AI-spend challenge (State of FinOps 2026, n=1,192); the category Forrester named in June 2026 has zero vendors. Set as a quiet three-column stat row with footnoted sources.
4. **How the audit works:** four steps in a plain numbered row — scoped read-only keys (metadata only, never content) → outputs from your systems of record → 3–4 weeks, deliver-and-exit → waste findings + Klade Ratios + benchmark. One line on SOC 2-scoped environment and contractual data destruction.
5. **The Klade Ratio:** compact explainer of the three tiers as a three-row table (Hard waste — measured $; Efficiency vs. benchmark — compared; Value attribution — range, only where outputs are priced). Include one worked illustrative row rendered exactly as the product would: "Diligence memo drafting — Tier 3: 3.2–4.6× (pre-adoption baseline, trend-adjusted)". Label it illustrative.
6. **What we refuse to do:** the five refusals from README, verbatim spirit, set as plain list. This section is the differentiation — give it room.
7. **Who it's for:** operational work, defined by the data condition (outputs counted in a system of record), with the example list (claims, deals screened, contracts, tickets, filings, billable hours). One line: software engineering excluded — that category is already served.
8. **Methodology link block:** "Our methodology is versioned and will be published." Links to a `site/methodology.html` page you generate from METHODOLOGY.md (rendered cleanly, including the limitations section in full).
9. **Footer:** Klade · Boston/NYC · audits@kladeai.com · © 2026. No social icons.

**Hard constraints:** no gradients, illustrations, stock photos, testimonials, logos, emoji, animated counters, or pricing. No localStorage. Semantic HTML. Lighthouse-clean. Works logged-out on mobile.

When done: list the files created and any copy you had to invent that isn't traceable to README/METHODOLOGY, so it can be reviewed.
