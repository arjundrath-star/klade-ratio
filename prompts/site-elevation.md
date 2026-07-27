# One-shot: website elevation pass (kladeai.com)

You are doing a design-elevation pass on the Klade Ratio marketing site. You have several hours; spend them on craft, not scope creep. The site works and is live; your job is to make it feel like a boutique advisory firm with a hard product edge, instead of feeling like the audit dashboard's sibling document.

## Setup

1. The permanent working copy is `~/klade-ratio`. `cd ~/klade-ratio && git pull` first.
2. `git checkout -b site-elevation` (if the branch exists, add a numeric suffix). Another session may deploy from main while you work; never touch main.
3. Work ONLY in `site/index.html`, `site/methodology.html`, `site/styles.css`. Do NOT touch `site/demo/`, `site/api/`, `demo/`, `report/`, any data file, or any .md file. Do NOT run any deploy command; the branch gets reviewed and deployed by the repo session.

## Read first

`CLAUDE.md` (all hard rules bind you, including the amended rule 1 and the rule 8 waitlist carve-out), `METHODOLOGY.md`, `README.md`, then the current three site files, then load the live pages once for reference if network is available (https://kladeai.com).

## The diagnosis you are fixing

- The hero exhibit is a table, the same visual texture as the product demo one click away. The site never shows the firm's actual artifacts as artifacts.
- Every section is set in the same density; nothing breathes, so nothing leads. It reads like one more audit document, not like the firm that writes them.
- The engagement itself (what happens in weeks 1 through 4, what lands on your desk at the end) is described in table-of-contents prose rather than shown as a timeline with deliverables.
- The copy is disciplined but airless; there is no moment a CFO recognizes themselves in.

## Direction (follow, with taste)

1. Keep the identity: near-white surface, near-black serif display, one navy accent, red reserved for waste figures, no gradients, no stock imagery, no rounded-XL cards, no animation beyond restrained scroll reveals if you judge them worth it (respect reduced-motion).
2. Rebuild the hero around the artifacts: a framed miniature of the monthly memo cover (recreate it in HTML/CSS as a styled facsimile at reduced scale; do not screenshot or embed images) beside a framed miniature of the dashboard's weekly-spend panel (same approach, a few CSS bars with the red spike). Each framed artifact links to the real thing (memo: mailto request; dashboard: https://klade-ratio-demo.vercel.app/). One human headline above them. Keep the current headline unless you can beat it; "Find out what your AI spend actually produced." is strong.
3. Add an engagement timeline section (week 1 intake and mapping, weeks 2-3 measurement, week 4 the memo and the dashboard, then monthly audits). Deliverables named per step. This replaces vague process prose.
4. Give the page rhythm: alternate dense and quiet sections; let one pull-quote-scale line carry the positioning ("We report what we measured and refuse to guess the rest." exists in spirit in the copy; find the sharpest true sentence and set it large).
5. A short "What the CFO gets" moment written from the buyer's chair: Monday morning, the memo is in their inbox, three numbers matter. Two or three sentences, no melodrama.
6. Keep intact and working: the waitlist form and its JS (do not rename ids), the methodology page link structure, the demo links, the mailto CTAs, the footer, the demonstration-data labeling.

## Language rules (hard)

No em dashes or en dashes in any copy you write (numeric ranges inside tables may keep an en dash). No hype adjectives (seamless, robust, cutting-edge, transformative, powerful). No "not just X, it's Y" constructions. No swagger lines. Short declarative sentences. Every factual claim must already exist in README.md or METHODOLOGY.md; invent zero facts, zero customers, zero numbers.

## Verify before you finish (mandatory)

- Serve `site/` locally (`python3 -m http.server`) and screenshot with headless Chrome at 1440px and at true mobile width (note: headless Chrome clamps --window-size below ~500px; use a 390px iframe probe or DevTools emulation to verify no horizontal overflow).
- Read your own screenshots. Iterate until nothing overlaps, the artifact miniatures look like objects rather than divs with borders, and the page reads top to bottom as: what we do, proof artifacts, how it works, what you get, who it is for, the standard, the list.
- Run a copy self-check: grep your diff for em dashes and the banned words above; count must be zero in new copy.
- `git add site/ && git commit` with message "site: elevation pass - artifact hero, engagement timeline, rhythm" and push the branch. Print the branch name and a summary of every change.

## Email gate (mandatory, success or failure)

The founder is not watching this terminal. When you finish, and ALSO if you become blocked and cannot finish, send exactly one email and no more, to arjun@kladeai.com only, via:

gws gmail +send --to arjun@kladeai.com --subject "Fable site pass: <done|blocked>" --body "<plain-English summary: branch name, what changed section by section or what blocked you, and the one-line instruction: reply to the main Claude session with REVIEW SITE BRANCH to get it reviewed and deployed>"

Plain prose in the body, no markdown syntax, no em dashes. Never email any other address, never send more than one email, and never include file contents or screenshots in the email.

Do not merge. Do not deploy. The repo session reviews the branch against CLAUDE.md and deploys on pass.
