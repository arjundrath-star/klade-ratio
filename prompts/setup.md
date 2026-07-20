# One-shot: VPS + repo setup (Sonnet session — do not spend Fable on this)

Human pre-step: download the `klade-ratio.zip` attachment from the dev email onto the VPS (e.g. `curl -L -o ~/klade-ratio.zip "<link>"` or scp it up). Then start Claude Code on the VPS in tmux and paste:

---

Set up the Klade project on this machine. Work step by step and stop to report if any verification fails — do not improvise around a failed check.

1. **Verify GitHub identity.** Run `gh auth status`. Confirm the authenticated account is **arjundrath-star**. If it is a different account or not authenticated, STOP and tell me exactly what `gh auth status` returned — do not create anything under another identity.
2. **Locate the archive.** Find `klade-ratio.zip` (check `~`, `~/Downloads`, and the current directory). If absent, STOP and ask me for the path.
3. **Scaffold.** Unzip to `~/klade-ratio` (the repo root should contain README.md directly, not a nested folder — flatten if needed). Create the working directories from CLAUDE.md's layout: `site/`, `demo/data/`, `report/`, `ingest/`. Add a `.gitignore` (Python artifacts, `.env`, `.DS_Store`, `*.zip`).
4. **Read before touching.** Read CLAUDE.md and README.md in full. Everything in this repo obeys CLAUDE.md.
5. **Create the private repo.** `git init`, initial commit ("scaffold: project files v1"), then `gh repo create arjundrath-star/klade-ratio --private --source . --push`. If a repo with that name already exists under the account, STOP and ask rather than force-pushing.
6. **Verify the push.** `gh repo view arjundrath-star/klade-ratio` — confirm private visibility and that all 12 files + prompts/ are present on the default branch.
7. **Environment check.** Report: Claude Code version (needs ≥ 2.1.170 for Fable 5), whether Fable 5 appears as an available model, Python version, and whether `zip`, `gh`, and `git` are all present.
8. **Report back** in a short table: check → pass/fail. Then print the next action from PLAN.md Workstream 1 (the firm_data.json generation session) so it's queued.

Do not begin any build work (data, site, dashboard) in this session — setup only.
