# One-shot: elevation pass (dashboard + website)

You are doing an elevation pass on two surfaces of the Klade Ratio product: the demo dashboard (the product) and the marketing site. You have several hours; spend them on craft. Do the dashboard first, then the site. Both ship on one branch.

## Setup

1. The permanent working copy is `~/klade-ratio`. `cd ~/klade-ratio && git pull` first.
2. `git checkout -b elevation-pass` (if the branch exists, add a numeric suffix). Another session may deploy from main while you work; never touch main.

## Read first

`CLAUDE.md` (all hard rules bind you, including the amended rule 1: per-person spend accounting is allowed, per-person output/ratios/scores are structurally banned, and the rule 8 waitlist carve-out), `METHODOLOGY.md`, `DATA_SPEC.md`, `demo/data/validate.py`, then every file you will touch, then the live pages for reference if network is available (https://klade-ratio-demo.vercel.app and https://kladeai.com).

---

## Part 1 — Dashboard (`demo/index.html`, `demo/app.js`, `demo/styles.css`, additive data)

The dashboard is deliberately austere and that identity stays: near-white surface, ink, one navy accent, red reserved for waste, green for favorable movement, the four validated categorical hues already in styles.css, tabular numerals, no chart libraries, no frameworks, no localStorage, radius 2px max, no shadows, no gradients, no emoji.

Today it is a good static snapshot. Make it feel like week 30 of a real product a FinOps lead works in daily. Directions worth your hours, in priority order:

1. **A window control that actually recomputes.** A small segmented control (Full window / Last 4 weeks) that recomputes the headline stats, weekly chart emphasis, program table, and usage mix in memory. This requires per-week splits that do not exist in the data yet; add them (see data rules below).
2. **Sortable tables.** Programs, top seats, and workflows sort by column on header click, with a visible sort indicator and aria-sort. Default order stays exactly as today so the page first renders identically to the current live version.
3. **Real hover tooltips.** Replace bare SVG title elements on the weekly chart with a positioned HTML tooltip (week dates, spend, delta vs prior week, and on the spike week the runaway annotation). Same treatment on usage-mix bars. Keyboard focusable equivalents; nothing is hover-only.
4. **Drill-ins.** Clicking a program row expands a detail band (keys, owner, weekly mini-trend from the new per-week data, related waste findings cross-linked to the ledger). Same expand pattern the workflows table already uses; reuse it, do not invent a second interaction language.
5. **Small product tells.** An "export" affordance on each panel that downloads the panel's data as CSV built client-side from the JSON (no network); a last-refreshed line derived from meta.as_of; a print stylesheet so the whole dashboard prints sanely.

Skip anything from this list you cannot make excellent; depth beats coverage. Do not add: login walls, fake loading spinners, notification bells, avatars, or any feature that pretends there is a backend.

**Data rules (strict).** `demo/data/firm_data.json` may be extended with NEW fields only. Never modify or remove an existing value: every current number feeds the validator, the report generator, and the dashboard equally, and they must keep agreeing. Any new field must be internally consistent with existing totals (per-week program splits must sum to the existing weekly totals AND to each program's window total; same logic for anything else you add). For every field you add, extend `demo/data/validate.py` with a check that enforces its consistency. Per-person data stays cost-accounting only: the validator's ban on scoring fields for seats stays and applies to anything new.

**Dashboard verification (mandatory).**
- `python3 demo/data/validate.py` passes with your extensions.
- `cd report && python3 build_monthly_report.py` still runs and prints the same totals as before your changes ($9,366 waste, $31,164 run-rate).
- Serve `demo/` locally, screenshot with headless Chrome at 1440px and at true mobile width (headless clamps --window-size below ~500px; verify mobile with a 390px iframe probe), and READ your screenshots. First render must match current live content: same numbers, same panels, nothing hidden behind interaction.
- DOM grep after render: "Dana Okafor", "Runaway enrichment loop", "1.5–4.8×", "Google Gemini Enterprise", "Partner thesis writing" all present. Zero console errors.
- Sync the site copy: `cp demo/app.js demo/styles.css site/demo/ && cp demo/index.html site/demo/index.html && cp demo/data/firm_data.json site/demo/data/`, then re-apply the one intentional difference in `site/demo/index.html`: the brand line becomes `<p class="brand"><a href="../index.html">Klade</a><span ...` and `site/demo/styles.css` keeps its `.brand a` rules.

## Part 2 — Website (`site/index.html`, `site/methodology.html`, `site/styles.css`)

The diagnosis: the hero exhibit is a table, the same visual texture as the product one click away; nothing breathes, so nothing leads; the engagement is described in prose instead of shown; there is no moment a CFO recognizes themselves.

Direction, with taste:
1. Keep the identity (same palette discipline as the dashboard; serif display for the site). Restrained scroll reveals only if you judge them worth it; respect reduced-motion.
2. Rebuild the hero around the artifacts: a framed miniature of the monthly memo cover and a framed miniature of the dashboard's weekly-spend panel, both recreated as styled HTML/CSS facsimiles at reduced scale (no images, no screenshots). Each links to the real thing (memo: mailto request; dashboard: https://klade-ratio-demo.vercel.app/). Keep the current headline unless you can beat it.
3. An engagement timeline section: week 1 intake and mapping, weeks 2-3 measurement, week 4 the memo and the dashboard, then monthly audits, with deliverables named per step.
4. Rhythm: alternate dense and quiet sections; set the sharpest true sentence in the copy at pull-quote scale.
5. A short "What the CFO gets" moment written from the buyer's chair, two or three sentences.
6. Keep intact and working: the waitlist form and its JS (do not rename ids or the /api/waitlist path), methodology links, demo links, mailto CTAs, footer, demonstration-data labeling.

**Site verification (mandatory).** Serve `site/` locally, screenshot desktop + true mobile, read the screenshots, iterate until nothing overlaps and the artifact miniatures read as objects. Confirm the waitlist form still POSTs to /api/waitlist (submit once against the local server and expect the network error path to show the mailto fallback message; that proves the JS runs).

---

## Language rules (hard, both surfaces)

No em dashes or en dashes in any copy you write (numeric ranges inside tables may keep an en dash). No hype adjectives (seamless, robust, cutting-edge, transformative, powerful, revolutionary). No "not just X, it's Y" constructions. No AI verbs (leverage, unlock, harness, empower, delve). No swagger lines, no cuteness. Short declarative sentences. Every factual claim must already exist in README.md, METHODOLOGY.md, or the data file; invent zero facts, zero customers, zero numbers. Before committing, grep your diff for the banned patterns; the count in new copy must be zero.

## Commits and the email gate

- Commit per surface: "dashboard: elevation pass - <what>" then "site: elevation pass - <what>". Push the branch. Print the branch name and a summary of every change.
- **Email gate (mandatory, success or failure).** The founder is not watching this terminal. When you finish, and ALSO if you become blocked and cannot finish, send exactly one email and no more, to arjun@kladeai.com only, via:

  gws gmail +send --to arjun@kladeai.com --subject "Fable elevation pass: <done|blocked>" --body "<plain-English summary: branch name, what changed on the dashboard, what changed on the site, or what blocked you, plus the line: reply to the main Claude session with REVIEW ELEVATION BRANCH to get it reviewed and deployed>"

  Plain prose, no markdown syntax, no em dashes. Never email any other address, never send more than one email, never include file contents or screenshots.

Do not merge. Do not deploy. Do not touch: report/ (except running its build to verify totals), any .md file, site/api/, .vercel directories, main. The repo session reviews the branch against CLAUDE.md and the validator, and deploys on pass.
