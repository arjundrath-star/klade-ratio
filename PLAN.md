# PLAN.md — ship by July 27 (YC deadline)

Deliverables-based, not day-by-day scheduled. Owner in brackets. A deliverable is done when its gate passes.

## Workstream 0 — Unblock (immediately) [Arjun]

- **Repo home: `arjundrath-star/klade-ratio` (private, personal account).** Claude Code on the VPS is connected as arjundrath-star — the setup one-shot (`prompts/setup.md`) verifies the identity before creating anything. Old klade org recovery becomes a background errand (Adam/Gavin re-add, or GitHub Support ticket); nothing blocks on it. Migrate/transfer the repo to the org later if recovered.
- **Setup one-shot:** email the zip to dev address → download onto the VPS → run `prompts/setup.md` in a Sonnet session. It verifies the GitHub account, scaffolds `~/klade-ratio` + working dirs, creates and pushes the private repo, and checks Claude Code ≥2.1.170 with Fable 5 available.
- **Fable budget:** Fable 5 = 50% of weekly limits on Max as of Jul 20, and weekly limits dropped ~33% same day. Fable is reserved for exactly two one-shots (dashboard, landing page). All iteration, data generation, and the report run on Sonnet/Opus.

## Workstream 1 — Data + methodology (Day 1) [Arjun]

- Finalize METHODOLOGY.md v0.1 (this repo). Gate: Adam reads it cold and can restate the three tiers.
- Generate `demo/data/firm_data.json` per DATA_SPEC.md — Meridian Ridge Capital, fictional ~60-person growth-stage venture fund, 8 workflows, 4 planted waste findings. Sonnet session, iterate until numbers are internally consistent (spends sum, ratios recompute from raw fields). Gate: a spreadsheet-check of every ratio range reproduces from the raw numbers in the file.

## Workstream 2 — Demo build (Day 2) [Arjun]

- **Dashboard** — Fable one-shot from `prompts/dashboard.md`. Gate: loads from the JSON; all CLAUDE.md hard rules pass on visual inspection; swapping in a different JSON (rename two workflows) re-renders correctly (sector-agnostic proof).
- **Sample audit report PDF** — Sonnet/Opus from `prompts/audit-report.md` + the same JSON. Gate: a reader who has seen nothing else understands the engagement, findings, and limitations in 5 minutes.

## Workstream 3 — Website → dashboard → video, in that order [Arjun builds, Gavin copy review]

- **Landing page (first)** — Fable one-shot from `prompts/website.md`. Replaces current kladeai.com. No pricing. CTA: request an audit. Hero video slot ships with a static screenshot placeholder until the Loom exists. Gate: Gavin signs off copy; passes CLAUDE.md design standard; deployed.
- **Dashboard (second)** — pure MVP on fictional Meridian Ridge data. Fable one-shot from `prompts/dashboard.md`. Gate: JSON-driven, hard rules pass, sector-swap re-renders.
- **Ingestion spike (parallel, timeboxed 1 day)** — parse Arjun's real session telemetry (Claude Code via OpenTelemetry export, Codex, Hermes) into the `firm_data.json` schema. Purpose: prove the parser on real data shapes from 3 providers. Real data NEVER enters the demo; coding sessions validate plumbing only (engineering is the excluded category). Output: `ingest/` scripts + one true application sentence.
- **Site demo video (third)** — raw Loom/QuickTime screen recording of the shipped dashboard, 60–90s, embedded on the landing page hero. Gate: legible logged-out, demo-data notice visible.
- **YC founder video** — the three founders talking to a camera. Nothing else. No screen shares, no product footage.
- **Higgsfield motion piece** — nice-to-have, no gate, built from real dashboard captures only (no invented UI). Reusable for Gavin's social.

## Workstream 4 — Applications (parallel, due Jul 27) [Adam owns, all contribute]

- YC answers assembled from README (idea, category, differentiation), PLAN facts (status, no fabricated traction), DESIGN_PARTNERS (go-to-market), scope ladder (how it's huge).
- Founder video: the three of you, one take, phone camera, per YC guidance.
- Gate: submitted ≥24h before deadline; demo link + video link verified from a logged-out browser.

## Explicitly deferred (do not touch before Jul 27)

- **Klade Collector** — open-source collection kit (Claude Code skill + MCP server + CLI) customers/agents run in their own environment to gather metadata-only telemetry and export a standardized Klade Bundle. See COLLECTOR.md. First post-submission build.
- **`klade-audit` open-source repo** — free self-audit skill/CLI wrapping the Collector core; funnel if Klade works, salvage/legacy if it doesn't. See OPEN_SOURCE.md. Triggers post-Collector or at the September commitment decision.
- Free "Wrapped"-style self-upload score (subsumed by `klade-audit`'s share card — see OPEN_SOURCE.md)
- Any intake portal backend or real customer ingestion; Chrome extension (rejected — see README "What we refuse to do")
- Public release of METHODOLOGY.md (after design-partner audits)
- Design-partner outreach sequencing (starts week of Jul 28 per DESIGN_PARTNERS.md)

## Standing decisions log

- Metric name: **the Klade Ratio** (AER retained as technical descriptor inside METHODOLOGY.md)
- Demo firm: Meridian Ridge Capital (fictional VC fund; JSON schema sector-agnostic)
- Pricing: not published
- Repo: private
- Per-user scoring: vision only (verified-credential tier), never a self-serve SKU
- Full-time commitment decision: end of August 2026 (unchanged kill-criterion)
