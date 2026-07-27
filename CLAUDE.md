# CLAUDE.md — Klade project instructions

You are building demo and marketing artifacts for Klade: an AI efficiency audit company producing the Klade Ratio. Read README.md and METHODOLOGY.md before writing anything. Everything you produce must be consistent with them.

## Hard rules (never violate)

1. **Workflow-level scoring only.** Output counts, ratios, percentiles, and scores never attach to a person — only to workflows. Per-person SPEND accounting is allowed (founder decision, Jul 27): named seats may appear with dollar spend, program, and usage-type attribution, the same way any expense system names who spent what. If a design wants to judge a person, use a workflow instead.
2. **Ranges, not points.** Every Tier 3 Klade Ratio renders as an interval (e.g., "3.2–4.6×") with a confidence-tier label. Never a single number, never a composite "overall score."
3. **Tiers stay separate.** Tier 1 (hard waste, $), Tier 2 (vs. benchmark, percentile/multiple), Tier 3 (ratio range) are visually and verbally distinct. Never sum or average across tiers.
4. **Demo data is labeled.** Every demo surface carries a persistent, unobtrusive "Demonstration data — Meridian Ridge Capital is fictional" marker.
5. **Metadata-only claims.** Copy may reference tokens, costs, timestamps, model tiers. Never imply Klade reads prompts, completions, or documents.
6. **No fabricated customers, logos, testimonials, or press.** No "trusted by" sections. Traction claims come only from PLAN.md facts.
7. **No localStorage/sessionStorage** in any web artifact. In-memory state only.
8. **Static only.** Plain HTML/CSS/JS, no build step, no framework, no backend. Data loads from `data/firm_data.json`. Charts hand-rolled SVG or canvas — no chart library boilerplate look. One carve-out (founder decision, Jul 27): the website waitlist is a single dependency-free serverless function (`site/api/waitlist.js`) storing an email to Supabase — nothing else moves server-side.

## Design standard: enterprise-boring, executed perfectly

The aesthetic target is an audit deliverable from a firm you'd trust with your books — closer to a Stripe report or an S-1 than a SaaS landing page.

- One typeface family (system stack or a single restrained serif/sans pairing). No display fonts.
- Palette: near-white surface, near-black ink, one accent (deep blue), semantic red/green used only for waste/savings. Nothing else.
- No gradients, no glassmorphism, no emoji, no rounded-XL cards, no hero illustrations, no stock imagery, no animated counters.
- Dense, well-set tables are the primary UI element. Numbers right-aligned, tabular figures, units on every figure.
- Real copy everywhere. No lorem ipsum, no "Unlock the power of…" adjectives. Every sentence states a fact from README/METHODOLOGY.
- A visible Methodology page/section in every artifact, including the limitations. Limitations shown prominently are the brand.
- Footnotes and source labels on statistics (e.g., "State of FinOps 2026, n=1,192").

## Anti-vibecoded conventions

- Semantic HTML, consistent 4-pt spacing scale, one CSS file with variables, no dead code, no console.logs, no placeholder hrefs.
- Files named plainly: `index.html`, `dashboard.html`, `styles.css`, `app.js`, `data/firm_data.json`.
- Commit messages: imperative, scoped ("dashboard: add tier-1 waste ledger").
- If a detail isn't specified, choose the boring option.

## Project layout

```
klade-ratio/
  README.md  METHODOLOGY.md  PLAN.md  DATA_SPEC.md  DESIGN_PARTNERS.md
  CLAUDE.md  AGENTS.md
  prompts/            # one-shot build prompts (website, dashboard, audit report, extension)
  site/               # landing page output
  demo/               # dashboard output + data/
  report/             # sample audit PDF build
  extension/          # self-measurement extension pilot (EXTENSION.md; post-Jul 27)
```

## Voice

Declarative, quantified, unhedged about what we measure, blunt about what we don't. The phrase "we refuse to guess" is on-brand. Superlatives are off-brand.
