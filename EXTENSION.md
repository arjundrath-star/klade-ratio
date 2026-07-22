# EXTENSION.md — individual Klade Ratio pilot (staged track, post-Jul 27 build)

**One line:** an open-source, opt-in browser extension a person installs on themselves to measure their own AI efficiency — Tier 1 waste, cost per counted output, a self-measured individual Klade Ratio range — computed locally, with nothing but derived numbers ever able to leave the browser.

## Track statement

Two tracks, one repo.

- **Track A — the product (unchanged):** fixed-price enterprise audits at workflow level. Every refusal in README.md holds inside engagements: nothing installed in customer environments, no per-person deliverables outside the contractually gated SKU, metadata only.
- **Track B — this pilot (staged experiment):** individual self-measurement. It exists to answer one question: can an individual Klade Ratio be measured honestly enough to become Scope Ladder item 4 (verified individual ratios)? It is an instrument experiment, not a product offer. METHODOLOGY §7 stands — no consumer scoring product is offered; any public availability follows the `klade-audit` triggers (OPEN_SOURCE.md).

## Deployment stages (the firewall)

1. **Stage 1 — self-measurement pilot (this build).** Founders and invited friends install it on themselves, opt-in in writing. Each person sees only their own numbers. No backend, no account; nothing leaves the browser except a user-triggered, human-inspected export.
2. **Stage 2 — enterprise SKU (not before design-partner audits).** Employer-connected deployment only inside the existing contractually gated per-employee SKU: no compensation or termination use, workflow-level aggregation by default. Per-person AI scoring in employment is regulated territory (NYC Local Law 144 bias-audit requirements; EU AI Act high-risk classification for employment scoring). The contract gate is load-bearing, not decorative.
3. **Stage 3 — verified individual Klade Ratio (Scope Ladder item 4).** A ratio becomes a credential only when its telemetry is verified — issued from enterprise engagements or a verified-issuance path. Until then every rendered ratio and every export says "self-measured · unverified · methodology v0.1-pilot" (rule inherited from OPEN_SOURCE.md: no certificates, no leaderboards).

## Capture policy: local-derived hybrid (enforced in code, not policy)

The extension observes AI surfaces in the user's own browser (claude.ai and chatgpt.com first; adapters per surface). Raw prompt and completion content is processed **in memory only** to compute derived metrics. What persists — and what can be exported — is derived data only:

- Event records: timestamp, surface, model tier where the page exposes it, event type (prompt sent, response received, regeneration, copy-out), estimated token counts
- Similarity signatures (shingle hashes) for duplicate-prompt detection — raw text is never written to storage
- Counted-output records: workflow class, unit, timestamp, source (manual or adapter)

Three invariants, testable in code review:

1. The storage and export schemas contain no field capable of holding prompt or completion text — the same mechanism the Collector bundle uses (COLLECTOR.md).
2. The extension makes zero network requests. Stage 1 has no telemetry, no analytics, no pings of any kind.
3. Export is user-triggered and rendered on screen for inspection before the file is written — the Collector's inspect-then-send inversion, applied to yourself.

The extension is open-source so these claims are checkable rather than taken on faith.

## The individual Klade Ratio (methodology v0.1-pilot)

Unit of analysis: the **person-workflow-class** — one person doing one repeatable class of work (memo drafting, outbound email, ticket resolution, coding sessions). There is **no composite person score**: a person carries one ratio range per qualifying workflow class, never a blended number. Same tier discipline as METHODOLOGY.md, with the differences stated.

### Tier 1 — hard waste (estimated, labeled as such)

Enterprise Tier 1 is arithmetic on metered admin-API telemetry. Individual Tier 1 is arithmetic on client-side observation with **estimated** token counts priced at a published rate card — labeled "estimated" everywhere it renders. Findings:

- **Duplicate prompting:** near-duplicate prompts within a rolling window (signature match), priced at the estimated cost of the redundant calls
- **Regeneration storms:** repeated regenerations on a single turn beyond a stated threshold
- **Abandoned sessions:** sessions above a turn threshold with no copy-out or use event
- **Tier mismatch:** frontier-tier usage on task classes with a declared cheaper-tier equivalent — heuristic in pilot, flagged as heuristic
- **Idle subscriptions:** user-declared AI subscriptions with de-minimis observed use in window

### Tier 2 — efficiency vs. baseline and cohort

Estimated cost per counted output, compared against (a) the person's own trailing baseline and (b) the consenting pilot cohort for the same workflow class, comparison n disclosed. No dollar value is assigned to the output itself.

### Tier 3 — value ratio (only where the person's output is priced)

Only where output carries a real price independent of the person's say-so about time saved: billable hours by task code, freelance invoices, commission-bearing sales. Range, never a point; the pricing source is named on the figure. Most pilot users will have no Tier 3. That is correct behavior, not a failure.

### Volume gate

No ratio is issued below minimum observation: **≥30 calendar days spanning ≥15 active days, and ≥30 counted outputs in the workflow class**. Below the gate the surface says "insufficient observation" and shows progress toward it. Every issued ratio renders with its window and n attached (e.g., "2.1–3.4× · 47 outputs · 62 days"). A short burst of efficient work does not earn a ratio; that is the point of the gate. These thresholds are pilot hypotheses; calibrating them is a pilot deliverable.

## Counted outputs: pluggable, sector-agnostic

The counting layer is adapters, same principle as the sector-agnostic `firm_data.json` schema. v0 ships manual one-click output logging (workflow class + unit) plus at most two automatic adapters (candidates: Gmail sent mail, GitHub merged PRs). Software engineering remains the enterprise product's excluded category; for individual self-measurement it is self-use and plumbing validation, the same logic PLAN.md applies to the ingestion spike. Further adapters (docs, tickets, CRM) are added as pilot users demand them.

## Stated limitations (standing section, rendered inside the extension)

1. Self-measured means unverified. Nothing here is a credential; Stage 3 exists for that.
2. Coverage: the extension sees browser AI use only. API, IDE, and native-app usage is invisible until imported (Claude Code OTel export, provider usage exports — the `klade-audit`/Collector core is the natural import path).
3. Token counts and costs are estimates, not metered spend.
4. Output counting is partly self-reported in v0 and therefore gameable; the volume gate and labels mitigate this, they do not eliminate it.
5. Output counts measure throughput, not quality (METHODOLOGY §6.1).
6. A measured tool can flatter its own measurement; only Stage 3 verification addresses this.

## Relationship to existing docs

- **README refusals:** "no client-side capture" is scoped to customer engagements — Klade never installs anything in a customer environment. Self-installed self-measurement is a different act: chosen, inspectable, exportable, and deletable by the person measured, and never employer-deployed outside the Stage 2 contract gate.
- **COLLECTOR.md:** the extension is the client-side sibling of the Collector — same enforced-in-code metadata discipline, same inspect-before-export trust inversion; exports align with the Klade Bundle manifest + derived-metrics shape.
- **OPEN_SOURCE.md:** `klade-audit` is the CLI self-audit for telemetry you already have; the extension is the instrument for browser work. They share the non-negotiables (free, never a credential, no hosted leaderboard) and, eventually, the share card.
- **CLAUDE.md rule 7 (no localStorage):** scoped to demo/marketing web artifacts. The extension is a measuring instrument that must persist derived data across ≥30 days; it uses `chrome.storage.local`, derived data only. Raw content is never at rest.

## Repo shape

`extension/` — Manifest V3, plain JS, no build step, no external libraries: `manifest.json`, capture adapters (`surfaces/`), metrics engine (`metrics/`), storage schema with write-time validation (`schema.js`), dashboard page in the enterprise-boring register, export/inspect view, `LIMITS.md` (the honesty inventory: every estimate and heuristic, listed). One-shot build prompt: `prompts/extension.md`.

## Pilot plan and keep/kill evidence (post Jul 27; does not touch the YC sprint)

- Build after YC submission. Build order relative to the Collector CLI is decided at the post-submission planning session — they share the import core, so sequencing either first is workable.
- Pilot cohort: 3 founders + ≥5 invited friends, 30–45 days, written opt-in, each participant sees only their own data.
- Keep/kill evidence, feeding the end-of-August commitment decision:
  1. ≥70% of pilot users reach the volume gate in at least one workflow class
  2. Tier 1 finds real waste: pilot users confirm on average ≥1 finding each as genuinely wasteful
  3. Tier 2 moves behavior: at least half of pilot users change something (model tier, prompting habit) and their trend line shows it
  4. No one needed content to leave the browser to get value — the local-derived hybrid held
