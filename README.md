# Klade

**Klade measures what AI spend actually produces — fixed-price audits and a published efficiency ratio (the Klade Ratio) for operational work. The pen test for your AI spend.**

## The problem

Enterprises now track every dollar of AI spend but cannot connect it to output. 70–95% of enterprises cannot demonstrate AI ROI (MIT, PwC, Forrester, IBM, Gartner — five independent surveys). "Determining AI value/ROI" is the #3 AI-spend challenge in the State of FinOps 2026 (n=1,192). Boards are demanding proof; budget freezes are following. The token-maxing era ended in mid-2026 — the question "what did we get for it?" is now standardized, and there is no standardized answer.

## What Klade does

Klade sells a fixed-price, 3–4 week **AI Efficiency Audit**. We join metered AI spend (provider admin APIs: per-user tokens, costs, model tiers — metadata only, never prompt or completion content) to **counted outputs** already sitting in the customer's systems of record — claims processed, deals screened, tickets resolved, contracts drafted, invoices reconciled, billable hours by task code. The deliverables:

1. **Dollar-valued waste findings** — measured, not modeled (wrong model tier, duplicate inference, runaway agents, idle seats)
2. **The Klade Ratio per workflow** — a published, auditable efficiency ratio with stated ranges and confidence tiers
3. **Peer benchmarking** — how each workflow compares against the growing cross-company dataset

Deliver-and-exit. Read-only scoped keys, nothing installed in the customer environment, data destroyed at engagement close, run inside a SOC 2-scoped environment.

## The category: operational work

We are sector-agnostic. Our qualification test is a **data condition**, not an industry: *is the output of this work already counted in a system of record?* Claims, loans, tickets, contracts, invoices, proposals, filings, memos, reconciliations, support conversations — most of the white-collar economy outside of code. If a workflow's outputs aren't counted anywhere, we say so and decline to value it. That refusal is the product's credibility.

Example qualifying environments: a venture fund (deals screened, diligence memos, LP reports), an insurer (claims adjudicated), a law firm (billable hours by task code), a real estate operator (transactions, underwriting memos). Examples, not identity.

**Explicitly excluded: software engineering.** Per-developer AI ROI is a solved, owned category (DX/Atlassian ~$1B, Jellyfish, Faros). We do not compete there, and saying so is part of the pitch.

## The Klade Ratio

The unit of analysis is the **workflow — never the prompt, the session, or the person.** Three confidence tiers, reported separately, never blended:

- **Tier 1 — Hard waste (measured).** Observed dollars: wrong tier for the task, retries, duplicates, runaway agents, unused seats. Leads every report.
- **Tier 2 — Efficiency vs. benchmark (compared).** Cost per unit of output vs. peers or the customer's own baseline. A ratio of ratios; requires no dollar value on the output.
- **Tier 3 — Value attribution (only where countable).** Klade Ratio = market-priced output attributable to the workflow ÷ fully-loaded AI cost. Only where a system of record prices the output. Always a range, never a point.

Full spec: [METHODOLOGY.md](./METHODOLOGY.md). The methodology is published and auditable — every incumbent ROI number is proprietary and mutually incomparable. Open methodology is the moat they structurally cannot copy.

## What we refuse to do

- No dollar values on uncounted work. Strategy memos and dashboards are listed as **unvalued**, not guessed at.
- No per-person scoring in the product. Workflow-level by default; per-employee detail exists only as a contractually gated enterprise SKU with no compensation/termination use.
- No reading prompt or completion content. Metadata only: tokens, costs, timestamps, model tiers.
- No client-side capture in customer engagements. Nothing installed in customer environments; no agents on employee machines. Individual self-measurement is a separate, opt-in, never employer-deployed track — see [EXTENSION.md](./EXTENSION.md).
- No LLM-judged "output quality." No self-reported hours saved in any ratio.

## Scope ladder

1. **Wedge:** fixed-price audits for operational workflows — self-funding customer acquisition with a named buyer (CFO/FinOps)
2. **Product:** Klade Ratio analytics SaaS — continuous measurement of any counted workflow, cross-functional, any sector
3. **Endgame:** the Klade Ratio as the published standard for measuring AI-assisted work — the DORA/FICO playbook. Forrester named "AI value management" as a category in June 2026 with zero vendors. The standard seat is open.
4. **Vision:** verified individual Klade Ratios — issued from real enterprise telemetry during engagements, portable credentials, verifier-pays. Not built until the enterprise motion earns the verification authority. Staging ground: the self-measurement extension pilot ([EXTENSION.md](./EXTENSION.md)).

Roadmap infrastructure: the **Klade Collector** — an open-source, customer-run collection kit (CLI + Claude Code skill + MCP server) that gathers metadata-only telemetry in the customer's own environment and exports a standardized Klade Bundle. Agents can run their own audit. Spec: [COLLECTOR.md](./COLLECTOR.md).

## Differentiation vs. "stranded ROI" startups

Nobody combines all four: (1) a **composed** ratio — metered denominator × counted-output numerator (Larridin holds both halves uncomposed; CloudZero has no numerator; Workhelix has no metered denominator); (2) **published methodology** — auditable, open, incomparable to proprietary black-box ROI claims; (3) **refusal to value intangibles** — tiered confidence instead of one contestable number; (4) **independence** — no AI vendor grading its own homework.

## Status

Pre-seed. Founding team of three (NYU Stern, Vanderbilt, Northwestern). Prior build: OpenClaw, an agentic infrastructure system with near-SOC 2 compliance posture (Thoropass). Currently in validation: discovery interviews, design-partner audits from warm network paths across three sectors, demo build. See [PLAN.md](./PLAN.md).
