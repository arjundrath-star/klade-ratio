# PLAN.md — ship by July 27 (YC deadline)

## Status

Maintained by the repo session; updated in every commit it makes. Full standing snapshot for sessions without prior context: [STATUS.md](./STATUS.md).

- **Last completed:** extension Stage 1 pilot instrument built (one-shot from `prompts/extension.md`, ahead of its post-Jul 27 slot at founder direction) and passed repo-session review against the EXTENSION.md invariants — zero network requests, content-incapable storage schema with write-time validation, ranges/volume-gate/unverified-label all enforced, LIMITS.md honesty inventory complete; one fix applied (literal NUL byte escaped in `metrics/signatures.js`, was making the file binary-undiffable) — and merged to main together with the two-track docs. All three demo artifacts (data, dashboard, report) remain built and reviewed.
- **Current:** user-side tasks — Loom demo video from the dashboard (60–90s, demo notice visible); founder video; Adam cold-read gate on METHODOLOGY
- **Next:** website decision gate Wed Jul 22 EOD — terminal back (Fable one-shot `prompts/website.md` + deploy) or code-tab build + no-terminal deploy (Vercel/Netlify web UI on this repo, or GitHub Pages). Known minor, non-blocking: validator does not pin `basis.mid_equivalent_usd` to the rate-card repricing (value verified by hand); report hardcodes the sample-notice string rather than reading `meta.demo_notice` (one-off sample, acceptable)
- **Awaiting review:** nothing — the next Claude build is the website

Deliverables-based, not day-by-day scheduled. Owner in brackets. A deliverable is done when its gate passes.

## Workstream 0 — Unblock (immediately) [Arjun]

- **Repo home: `arjundrath-star/klade-ratio` (private, personal account).** Claude Code on the VPS is connected as arjundrath-star — the setup one-shot (`prompts/setup.md`) verifies the identity before creating anything. Old klade org recovery becomes a background errand (Adam/Gavin re-add, or GitHub Support ticket); nothing blocks on it. Migrate/transfer the repo to the org later if recovered.
- **Setup one-shot:** email the zip to dev address → download onto the VPS → run `prompts/setup.md` in a Sonnet session. It verifies the GitHub account, scaffolds `~/klade-ratio` + working dirs, creates and pushes the private repo, and checks Claude Code ≥2.1.170 with Fable 5 available.
- **Fable budget:** Fable 5 = 50% of weekly limits on Max as of Jul 20, and weekly limits dropped ~33% same day. Fable is reserved for exactly two one-shots (dashboard, landing page). All iteration, data generation, and the report run on Sonnet/Opus.

## Workstream 1 — Data + methodology (Day 1) [Arjun]

- Finalize METHODOLOGY.md v0.1 (this repo). Gate: Adam reads it cold and can restate the three tiers.
- Generate `demo/data/firm_data.json` + a validator per DATA_SPEC.md — Meridian Ridge Capital, fictional ~60-person growth-stage venture fund, 8 workflows, 4 planted waste findings. Next session; runs now. Iterate until numbers are internally consistent (spends sum, ratios recompute from raw fields). Gate: the validator recomputes every ratio range from the raw numbers in the file and passes.

## Workstream 2 — Demo build (Day 2) [Arjun]

- **Dashboard** — Fable one-shot from `prompts/dashboard.md`, after `firm_data.json` commits clean. Gate: loads from the JSON; all CLAUDE.md hard rules pass on visual inspection; swapping in a different JSON (rename two workflows) re-renders correctly (sector-agnostic proof).
- **Sample audit report PDF** — Sonnet/Opus from `prompts/audit-report.md` + the same JSON, after the dashboard. Gate: a reader who has seen nothing else understands the engagement, findings, and limitations in 5 minutes.

## Workstream 3 — Build order: data → dashboard → report → website (resequenced Jul 20) [Arjun builds, Gavin copy review]

Website-first is replaced. Terminal/VPS access is down; deploy-dependent work is gated behind its return.

1. **`demo/data/firm_data.json` + validator** — next session, runs now (gate in Workstream 1).
2. **Dashboard** — Fable one-shot from `prompts/dashboard.md`, after the data commits clean. Pure MVP on fictional Meridian Ridge data (gate in Workstream 2).
3. **Sample audit report** — Sonnet/Opus from `prompts/audit-report.md` + the same JSON, after the dashboard (gate in Workstream 2).
4. **Website + deploy — DEFERRED until terminal/VPS access returns.** Fable one-shot from `prompts/website.md`. Replaces current kladeai.com. No pricing. CTA: request an audit. Hero video slot ships with a static screenshot placeholder until the Loom exists. Gate: Gavin signs off copy; passes CLAUDE.md design standard; deployed.
   - **Decision gate (the deferral has a deadline):** the YC application requires a live URL. If terminal access is not back by **Wednesday Jul 22 EOD**, the website builds anyway in a code-tab session and deploys via a no-terminal path — Vercel/Netlify web UI connected to this repo, or GitHub Pages.
5. **Loom demo video** — after the dashboard exists; recorded from a local/preview render, does not wait for the website. Raw Loom/QuickTime screen recording of the dashboard, 60–90s, embedded on the landing page hero. Gate: legible logged-out, demo-data notice visible.

Terminal-gated alongside the website, first to cut if time runs short:

- **Ingestion spike (timeboxed 1 day)** — parse Arjun's real session telemetry (Claude Code via OpenTelemetry export, Codex, Hermes) into the `firm_data.json` schema. Purpose: prove the parser on real data shapes from 3 providers. Real data NEVER enters the demo; coding sessions validate plumbing only (engineering is the excluded category). Output: `ingest/` scripts + one true application sentence.

Unchanged:

- **YC founder video** — the three founders talking to a camera. Nothing else. No screen shares, no product footage.
- **Higgsfield motion piece** — nice-to-have, no gate, built from real dashboard captures only (no invented UI). Reusable for Gavin's social.

## Workstream 4 — Applications (parallel, due Jul 27) [Adam owns, all contribute]

- YC answers assembled from README (idea, category, differentiation), PLAN facts (status, no fabricated traction), DESIGN_PARTNERS (go-to-market), scope ladder (how it's huge).
- Founder video: the three of you, one take, phone camera, per YC guidance.
- Gate: assembled Friday Jul 24; submitted Saturday Jul 25, ≥24h before deadline; demo link + video link verified from a logged-out browser.

## Explicitly deferred (do not touch before Jul 27)

- **Klade Collector** — open-source collection kit (Claude Code skill + MCP server + CLI) customers/agents run in their own environment to gather metadata-only telemetry and export a standardized Klade Bundle. See COLLECTOR.md. First post-submission build.
- **`klade-audit` open-source repo** — free self-audit skill/CLI wrapping the Collector core; funnel if Klade works, salvage/legacy if it doesn't. See OPEN_SOURCE.md. Triggers post-Collector or at the September commitment decision.
- Free "Wrapped"-style self-upload score (subsumed by `klade-audit`'s share card — see OPEN_SOURCE.md)
- Any intake portal backend or real customer ingestion
- **Self-measurement extension pilot** — Stage 1 instrument built and merged Jul 22 (see [EXTENSION.md](./EXTENSION.md)); what stays post-Jul 27 is running it: pilot cohort recruitment (3 founders + ≥5 friends, written opt-in), threshold calibration, automatic output adapters. Replaces the blanket extension rejection — see decisions log.
- Public release of METHODOLOGY.md (after design-partner audits)
- Design-partner outreach sequencing (starts week of Jul 28 per DESIGN_PARTNERS.md)

## Standing decisions log

- Metric name: **the Klade Ratio** (AER retained as technical descriptor inside METHODOLOGY.md)
- Demo firm: Meridian Ridge Capital (fictional VC fund; JSON schema sector-agnostic)
- Pricing: not published
- Repo: private
- Per-user scoring: vision only (verified-credential tier), never a self-serve SKU
- Individual-ratio extension: blanket rejection reversed (Arjun, Jul 22) → staged track per EXTENSION.md — Stage 1 self-measurement opt-in only, local-derived hybrid capture (raw content processed in-browser, only derived metrics persist or export), no employer deployment outside the contractually gated SKU, credential only when verified. README refusal language re-scoped to customer engagements accordingly; METHODOLOGY §7 unchanged. Post-Jul 27 build; does not touch the YC sprint.
- Full-time commitment decision: end of August 2026 (unchanged kill-criterion)
- Post-build review: after each build session commits, the repo session reviews what shipped against the governing spec — DATA_SPEC.md for data, CLAUDE.md hard rules for anything rendered, METHODOLOGY.md for ratio copy — and reports pass/fail per requirement, flagging anything claimed but not done
