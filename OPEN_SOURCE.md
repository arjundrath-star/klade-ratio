# OPEN_SOURCE.md — `klade-audit` (free self-audit repo)

**One line:** a free, open-source Claude Code skill + CLI that lets anyone audit their own AI usage — Tier 1 waste on yourself, cost-per-output trends, a self-measured Klade Ratio range — and share the result. Spreads the metric regardless of what happens to the company.

## Dual purpose (build once)

- **If Klade succeeds:** top-of-funnel, developer mindshare, and the standards play — the more people who compute a Klade Ratio, the more the benchmark and methodology are the reference. Feeds the enterprise motion.
- **If Klade fails:** the ratio outlives the company (the Sharpe outcome). A starred public repo + a defined metric is the salvage value — portfolio piece, LinkedIn distribution, proof of taste. Ship it either way.

## What it is

- Wraps the **Collector CLI core** (COLLECTOR.md) in self-serve mode: point it at your own telemetry — Claude Code OTel export, provider usage exports, gateway logs (LiteLLM/OpenRouter), Codex/other session data. Provider-agnostic.
- Runs the Tier 1 checks on yourself: tier mismatch, retry storms, duplicate calls, idle spend.
- Computes personal cost-per-output where you define your own counted output (commits shipped, PRs, docs, tickets — your call, your honesty), rendered as a range with the confidence tier labeled.
- Emits a **share card**: clean markdown/PNG summary designed to be posted. The card is the growth loop.

## Non-negotiable framing (from the pivot assessment — this is how the dead versions died)

1. **Free forever.** Paywalled personal scores never go viral; every surviving score is free at the moment of sharing.
2. **Never a credential.** Card says "self-measured · unverified · methodology v___". No certificates, no claims of employer recognition. Verified ratios exist only in the enterprise product.
3. **No hosted leaderboard.** People can share; we don't rank strangers. Rankings from unverifiable self-reports are the Klout mechanism.
4. **Metadata only**, same as everything else. The tool never reads or exports prompt/completion content.

## Repo shape

`klade/klade-audit` (public): README with a 30-second demo GIF and one-command install; `SKILL.md` (Claude Code skill: agent runs the whole audit on your session data); CLI (`pipx install klade-audit` → `klade-audit run`); `METHODOLOGY.md` (the public version — this repo is where the methodology goes public); sample output card; MIT license.

## Launch checklist (when triggered)

1. Methodology public version finalized (the repo IS the methodology's public home)
2. Demo GIF: real run on Arjun's own sessions, real waste finding found
3. LinkedIn post (Arjun) + Gavin's distribution: angle = "I audited my own AI usage. Here's what I wasted." — the self-deprecating waste finding is the hook, not the ratio
4. Show HN / r/ClaudeAI / X same week; respond in-thread for 48h
5. Star target honest: 200+ = real traction signal worth citing anywhere

## Trigger & timing

Not before Jul 27. Natural slot: immediately after Collector CLI core exists (it's the same code), OR as the contingency execution if the September commitment decision goes against continuing. Either trigger, same repo.
