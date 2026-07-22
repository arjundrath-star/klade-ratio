# One-shot: self-measurement extension, Stage 1 (Sonnet/Opus session, post Jul 27)

Prereq: EXTENSION.md merged to main; YC submission done. Paste after Claude Code has the repo open.

---

Read CLAUDE.md, README.md, METHODOLOGY.md, and EXTENSION.md in full. Build the Stage 1 self-measurement extension in `extension/` as a Manifest V3 browser extension — plain JavaScript, no build step, no external libraries, loadable unpacked in Chrome.

**Register:** a measuring instrument, not a product tour. The dashboard page inherits the enterprise-boring standard from CLAUDE.md — dense tables, tabular figures, units on every number, one accent color, semantic red only for waste. A skeptic should be able to read the entire source in one sitting; write it that way.

**Components:**

1. **Capture adapters** (`extension/surfaces/`): claude.ai and chatgpt.com. Observe prompt-sent, response-received, regeneration, and copy-out events; model tier where the page exposes it; token counts estimated by a stated heuristic and labeled as estimates. Raw text is passed to the metrics engine in memory and is never written to storage or logged.
2. **Metrics engine** (`extension/metrics/`): duplicate-prompt detection via shingle-hash signatures, regeneration-storm and session-abandonment detection with thresholds from EXTENSION.md, per-workflow-class aggregation, estimated cost from a rate-card table checked into the repo with its date and sources.
3. **Storage schema** (`extension/schema.js`): derived data only, `chrome.storage.local`, nothing else. The schema must contain no field capable of holding prompt or completion text; enforce this with a validation function every write passes through, not a comment.
4. **Output counting**: manual one-click logging from the popup (workflow class + unit + timestamp). Automatic adapters stubbed behind an interface, not implemented.
5. **Dashboard page**: Tier 1 estimated-waste ledger leading (red, every figure carrying "estimated"), Tier 2 cost-per-output trend vs. own trailing baseline (hand-rolled SVG sparkline), Tier 3 only if a priced-output source is configured, the volume gate rendered as "insufficient observation" with progress until thresholds are met, and the six standing limitations from EXTENSION.md rendered in full. Every ratio is a range with window and n attached. No composite person score anywhere. Header carries "self-measured · unverified · methodology v0.1-pilot" persistently.
6. **Export/inspect**: user-triggered JSON export of derived data, rendered on screen for inspection before the file is written. Export carries the same unverified label in its manifest block.

**Hard constraints (from EXTENSION.md, restated):** zero network requests — no fetch, XHR, websocket, analytics, or remote assets of any kind, and verify by grepping the finished source; no raw prompt/completion content at rest — signatures and aggregates only; ranges never points; tiers never blended; volume gate enforced before any ratio renders; no external libraries; no frameworks; no localStorage/sessionStorage — `chrome.storage.local` only, for derived data only.

When done: (1) run a self-check against the three EXTENSION.md invariants and the constraint list above, reporting pass/fail per item; (2) write `extension/LIMITS.md` — the honesty inventory listing every place a number is an estimate or a heuristic rather than an observation, with the mechanism named; (3) list anything in EXTENSION.md you found ambiguous or contradictory rather than silently resolving it.
