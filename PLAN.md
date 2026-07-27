# PLAN.md — ship by July 27 (YC deadline)

## Status

Maintained by the repo session; updated in every commit it makes. Full standing snapshot for sessions without prior context: [STATUS.md](./STATUS.md).

- **Last completed:** demo-clean pass Jul 27 (submission day) — dashboard gains a worked-ratio strip ("How the Klade Ratio is computed", one priced workflow traced spend → counted output → cost per output → ratio range) and a "Spend per person — firm-level averages" panel (per-person / per-active-seat / idle-seat cost; averages only, no individual usage, consistent with hard rule 1 and METHODOLOGY §7); fixed a stylesheet specificity bug (`.section p` outranked `.stat-value`) that had been rendering every headline figure at body size on the live site; applied to both `demo/` and `site/demo/`. Before that: website built and reviewed Jul 22 — the code-tab path of the decision gate, executed as a Fable one-shot from `prompts/website.md` (`site/index.html`, `site/methodology.html`, `site/styles.css`; no scripts, no images, all copy traceable or flagged). Passed repo-session review against the CLAUDE.md design standard. Same day: extension Stage 1 instrument built, reviewed against EXTENSION.md invariants (one NUL-byte fix), and merged. All demo artifacts (data, dashboard, report) remain built and reviewed.
- **Current (Jul 27, submission day):** **https://kladeai.com is the website** (domain moved off the ad-studio site onto project `klade-ratio-site`; waitlist live, Supabase-backed). **Demo: https://klade-ratio-demo.vercel.app** (own project; `demo.kladeai.com` pending one Cloudflare CNAME from Arjun). Dashboard recast as a live dashboard (status chips, Spend-by-program ledger, methodology moved to a link). **Application attachment: `report/klade-monthly-audit-2026-07.pdf`** — 10-page monthly audit generated from the same `firm_data.json` as the dashboard. Superseded: klade-ratio.vercel.app (Adam's account), klade-sample-audit.pdf (Vercel project on arjundrath-star's account, root directory `site/`, auto-deploys on every push to main — deployed by Adam, Jul 22, closing the website gate). Remaining user-side: founder logged-out verification of `/`, `/methodology.html`, `/demo/`; Gavin copy sign-off before the URL enters the application (his flags: methodology page publishes METHODOLOGY.md content while PLAN defers "public release" — founder call; sample report is available-on-request via mailto; new client-access section copy); Loom demo video (can now be recorded from the live `/demo/`); founder video; Adam cold-read gate on METHODOLOGY (readable at the live `/methodology.html`)
- **Next:** application assembly Fri Jul 24 from repo facts; submit Sat Jul 25, links verified logged-out
- **Awaiting review:** nothing — remaining Claude builds (Collector, `klade-audit`, extension pilot iteration) are post-Jul 27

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
4. **Website: BUILT Jul 22** (code-tab Fable one-shot from `prompts/website.md`; hero is text-only per the prompt — Loom embeds later). Remaining gate: Gavin signs off copy; **deployed via Netlify/Vercel web UI** (no-terminal path). Replaces current kladeai.com. No pricing. CTA: request an audit.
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
- Pricing: not published on the site. Decided for the YC application (Arjun, Jul 27): $4,000 fixed entry audit (40-150 seats; larger estates price up), $1,500/month dashboard + monthly memo continuation, advisory remediation $5k-15k fixed scope with the independence guard. Sample memo regenerated at the $4,000 notional fee (findings 2.3x in-window, 7.8x annualized).
- Repo: private
- Per-user scoring: vision only (verified-credential tier), never a self-serve SKU
- Advisory follow-on (founders, Jul 22): remediation consulting on audit findings is part of the revenue model — the audit surfaces what a firm is good and bad at; helping fix it is a second engagement. Non-negotiable framing: the audit stays fixed-price and deliver-and-exit, the advisory engagement is optional and separately priced, and the ratio is never contingent on buying it (auditor-independence guard). Site carries one paragraph in section 02; README/positioning update and the YC revenue answer should reflect all three legs (audit fee, advisory follow-on, Ratio SaaS) — founder sign-off needed
- Individual-ratio extension: blanket rejection reversed (Arjun, Jul 22) → staged track per EXTENSION.md — Stage 1 self-measurement opt-in only, local-derived hybrid capture (raw content processed in-browser, only derived metrics persist or export), no employer deployment outside the contractually gated SKU, credential only when verified. README refusal language re-scoped to customer engagements accordingly; METHODOLOGY §7 unchanged. Post-Jul 27 build; does not touch the YC sprint.
- Per-person spend accounting on demo surfaces (Arjun, Jul 27): hard rule 1 amended — named seats may carry dollar spend, program, and usage-type attribution (cost accounting, like any expense system). Output counts, ratios, percentiles, and scores remain workflow-only; the validator enforces that top_seats rows carry no scoring fields. Site client-access copy updated to match. METHODOLOGY §7 unchanged (it bars scoring, not spend accounting).
- Full-time commitment decision: end of August 2026 (unchanged kill-criterion)
- Post-build review: after each build session commits, the repo session reviews what shipped against the governing spec — DATA_SPEC.md for data, CLAUDE.md hard rules for anything rendered, METHODOLOGY.md for ratio copy — and reports pass/fail per requirement, flagging anything claimed but not done
