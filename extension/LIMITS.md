# LIMITS.md — the honesty inventory

Every place a number in this extension is an estimate or a heuristic rather
than an observation, with the mechanism named. If a figure renders anywhere
in the instrument and its mechanism is not on this list, that is a bug.

## Estimates

1. **Token counts** — `ceil(characters / 4)` (`metrics/ratecard.js`). Not a
   tokenizer. Renders as "est." everywhere.
2. **Costs** — estimated tokens priced at published API list rates
   (rate card in `metrics/ratecard.js`, dated, sources named). Consumer chat
   surfaces are subscription-priced, so no per-token dollar is actually
   metered; the rate card is a proxy, not spend.
3. **Model tier** — read from the surface's model-picker text and mapped by
   substring (`tierFor` in `metrics/ratecard.js`). Unmatched names become
   "unknown" and are priced at mid rates.
4. **Tier 3 range** — the interval is the ±35% token-estimate band applied to
   estimated cost (`cost_band` in `metrics/engine.js`). It brackets estimation
   error only. Attribution of the output to AI is unresolved in v0.1-pilot:
   the ratio treats all counted output in the class as attributable, which is
   an upper-bound framing. This is stated on the figure itself.

## Heuristics

5. **Duplicate prompting** — 8-band min-hash over 5-word shingles
   (`metrics/signatures.js`); a prompt matching an earlier prompt within 7
   days on ≥6 of 8 bands counts as a duplicate. Waste prices the duplicate
   call and the response that followed it.
6. **Regeneration storms** — ≥3 consecutive regenerated responses on one
   turn; waste prices the regenerations beyond the first. The first retry is
   treated as plausibly productive by assumption.
7. **Abandoned sessions** — ≥8 prompts, no copy-out, idle ≥24 hours; waste
   prices the whole session. Copy-out is a proxy for use — a session can
   deliver value with no copy-out (reading is use), and this finding will
   overcount in that case.
8. **Response completeness** — a response is recorded when the assistant
   message region has been stable for 1.5 s (`surfaces/capture.js`). Slow
   streams can record early (undercounting tokens); page re-renders can
   record late.
9. **Workflow classification** — AI events are stamped with the active class
   the user set in the popup. Self-declared, and wrong whenever the user
   forgets to switch. Outputs are classed at logging time, also by the user.
10. **Detection thresholds** — the duplicate window, band minimum, storm
    minimum, abandonment turn/idle thresholds, and the cost band are pilot
    hypotheses chosen in this build, not values from EXTENSION.md (which
    names the findings but fixes only the volume gate). They render in the
    dashboard's methodology section with their provenance. Calibrating them
    is a pilot deliverable.

## Coverage and capture

11. **Selector fragility** — capture adapters find DOM elements by selectors
    (`surfaces/claude.js`, `surfaces/chatgpt.js`) that drift when the host UI
    changes. When they miss, capture silently stops: the instrument
    undercounts both cost and waste rather than guessing.
12. **Browser-only view** — API, IDE, and native-app AI use is invisible to
    this instrument (standing limitation 2, rendered in the dashboard).
13. **Manual output counting** — v0 outputs are one-click self-reports and
    therefore gameable; the volume gate and the persistent unverified label
    mitigate, not eliminate, this.

## Not estimates

Event timestamps, event counts, and copy-out occurrences are direct
observations of DOM activity (subject to item 11). The volume gate's three
thresholds come from EXTENSION.md. The similarity signature is a mechanical
hash, though the ≥6-band match rule interpreting it is item 5.
