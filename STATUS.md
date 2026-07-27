# STATUS.md — standing snapshot

Canonical where-we-stand file for any session or founder arriving without prior context. Maintained by the repo session together with PLAN.md's Status section. Repo: `arjundrath-star/klade-ratio`, everything current is on `main`. Last updated: Sunday Jul 27, 2026 (submission day).

## Built, reviewed, and merged to main

| Artifact | What it is | State |
|---|---|---|
| `demo/data/firm_data.json` + `validate.py` | Fictional Meridian Ridge Capital dataset per DATA_SPEC.md | Every consistency gate validator-enforced; survived two review/fix rounds incl. mutation testing |
| `demo/` (index.html, styles.css, app.js) | Audit dashboard, static SPA rendering entirely from the JSON | All 8 CLAUDE.md hard rules verified; sector-swap proven; renders with zero console errors. Jul 27: worked-ratio strip + per-person averages added, headline type-scale bug fixed (mirrored to `site/demo/`) |
| `report/klade-sample-audit.pdf` + `build_report.py` | 13-page sample audit deliverable, re-runnable ReportLab build | Reviewed page-by-page; five limitations + §6.5 verbatim; fee multiple shown with labeled bases (1.2× observed window / 4.2× annualized run-rate projection) |
| Specs | METHODOLOGY v0.1, DATA_SPEC (gate strengthened twice), README, prompts/ | Current; prompts corrected where they contradicted METHODOLOGY |
| `extension/` + EXTENSION.md | Stage 1 self-measurement instrument (MV3, local-derived only) and the two-track spec behind it | Reviewed against EXTENSION.md invariants (no network, content-incapable schema, gate/ranges/labels enforced); one NUL-byte fix; merged Jul 22 |
| `site/` | Landing page + methodology page + deployed sample dashboard (`site/demo/`), static | Reviewed against CLAUDE.md design standard; design-elevation pass + client-access section; **LIVE at https://klade-ratio.vercel.app** (Jul 22); Gavin copy sign-off pending |

## Open items (everything blocking the Jul 27 YC submission)

1. **Founder video** — the three founders talking to a camera, one take, phone camera, per YC guidance. Owner: founders. Not started.
2. **METHODOLOGY gate** — Adam reads it cold and can restate the three tiers. Owner: Adam. Not started.
3. **kladeai.com now serves the Klade Ratio website (Jul 27, founder-directed).** Domain + www moved off the ad-studio "website" project onto `klade-ratio-site`; www 308-redirects to apex. The ad-studio site is no longer on the domain. Demo remains its own project. `demo.kladeai.com` is prepared on the Vercel side but needs one Cloudflare CNAME from Arjun.
4. **Dashboard v4 and memo v3 (Jul 27 evening, founder-directed).** Dashboard rebuilt as a panel-grid product view: weekly-spend chart with the runaway-agent spike annotated in red, usage-mix bars, program ledger with share bars, and a named "Top seats by spend" panel (per-person spend accounting under amended hard rule 1; validator bars scoring fields). Data expanded to six providers (adds Google Gemini Enterprise; Exa, People Data Labs, Deepgram as named API programs), 13-week spend history, usage types, and top seats, all validator-reconciled. Report regenerated as a consulting-form memo (MBB conventions from primary-source research: At a Glance opening, action-titled sections, takeaway-titled exhibits with Source/Note lines, gray chart with single accented series, hedged register, zero em dashes): `report/klade-monthly-audit-2026-07.pdf`, built by `report/build_monthly_report.py`.
5. **Earlier Jul 27 dashboard pass (superseded by v4):** status chips (data-through, next monthly audit), new "Spend by program" ledger (subscriptions + API keys — Anthropic, OpenAI, Exa, People Data Labs, Deepgram — validator-reconciled to the total), embedded methodology section replaced by a link to kladeai.com/methodology.html, section intros cut to one line.
5. **Monthly audit report v2 (Jul 27):** `report/build_monthly_report.py` generates a 10-page letter-format PDF (`report/klade-monthly-audit-2026-07.pdf`) from `firm_data.json` — cover, exec summary, waste ledger, spend composition, program ledger, workflows, worked ratio, remediation plan with independence guard, methodology, limitations. This is the application attachment; supersedes `klade-sample-audit.pdf` as the flagship deliverable.
6. **Website and demo split into two Vercel projects on the dev-klade account (Jul 27, founder-directed).** Website: **https://klade-ratio-site.vercel.app** (project `klade-ratio-site`, root `site/`, now carries a working waitlist — `site/api/waitlist.js` → Supabase `ratio_waitlist`, honeypot + identical-response anti-spam, verified end-to-end). Demo: **https://klade-ratio-demo.vercel.app** (project `klade-ratio-demo`, root `demo/`); site links point at it. Both deployed via Vercel CLI from the repo; to update, redeploy with `vercel --prod` (no git integration). The old Jul 22 deployment at klade-ratio.vercel.app (Adam's account, auto-deploys from main) is superseded — its copy of the waitlist has no Supabase env vars, so its form falls back to the mailto path by design. Use the two new URLs in the application; Adam can delete or repoint his project after Jul 27. Remaining: Gavin copy sign-off (now includes section 08 waitlist copy).
4. **Loom demo video** — 60–90s raw screen recording of the dashboard (a local render is fine: `python3 -m http.server` inside `demo/`), demo-data notice visible, legible logged-out. Embeds in the website hero when the site exists.
5. **Application assembly** — Friday Jul 24, from README/PLAN/DESIGN_PARTNERS facts only (no fabricated traction). **Submit Saturday Jul 25**, ≥24h before the deadline, demo + video links verified from a logged-out browser.

## Deferred — do not build before Jul 27

Klade Collector, `klade-audit` open-source repo, running the extension pilot cohort (the instrument itself is built and merged — EXTENSION.md), the ingestion spike (terminal-gated, first to cut), Higgsfield motion piece (nice-to-have, no gate). See PLAN.md.

## How builds run (session workflow)

A build session executes one `prompts/*.md` file and pushes its own branch → a founder pastes the session's recap to the repo session → the repo session reviews against the governing spec (DATA_SPEC for data, CLAUDE.md hard rules for anything rendered, METHODOLOGY for ratio copy), merges to `main` on pass or issues a fix prompt on fail, updates PLAN.md Status and this file. Model budget: Fable was reserved for two one-shots; the dashboard used one — **the website one-shot is the last Fable slot**. Everything else runs Sonnet/Opus.

## YC application framing note (candidate — needs founder sign-off, Workstream 4)

YC is currently receptive to companies offering services *for agents*. Klade fits as the efficiency/maintenance layer for the agentic workforce: as operational work shifts from copilots to agents, the spend becomes agentic and nobody measures what it produces. Two facts already in the repo support the frame — the planted waste findings "runaway agent" and "tier mismatch" are literally agent-efficiency failures, and COLLECTOR.md's kit is agent-runnable by design ("agents can run their own audit"). Metaphor discipline if used: "servicing / tune-up for agent fleets" — not EV-vs-gas, since an EV replaces the vehicle while Klade tunes the one you have. Core positioning is unchanged either way: the buyer is the CFO/FinOps, the category is AI-spend ROI for operational work.
