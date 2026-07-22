/* ratecard.js — the rate card behind every estimated dollar figure.
 *
 * As of: 2026-07-22.
 * Sources: anthropic.com/pricing (API rates), openai.com/api/pricing.
 *
 * Consumer chat surfaces are subscription-priced, not token-metered; this
 * card prices estimated tokens at published API list rates as a proxy.
 * Every figure derived from it is an estimate and renders labeled as one.
 * Tokens are estimated as ceil(characters / 4) — a stated heuristic, not a
 * tokenizer. "unknown" tier is priced at mid rates.
 */

const KladeRateCard = (() => {
  const AS_OF = "2026-07-22";
  const SOURCES = ["anthropic.com/pricing (API rates)", "openai.com/api/pricing"];
  const CHARS_PER_TOKEN = 4;

  /* USD per 1M tokens. */
  const RATES = {
    frontier: { input: 15.0, output: 75.0 },
    mid: { input: 3.0, output: 15.0 },
    efficient: { input: 0.8, output: 4.0 },
    unknown: { input: 3.0, output: 15.0 },
  };

  /* Maps the model name a surface exposes to a rate tier. Substring
   * heuristic; unmatched names become "unknown". */
  function tierFor(surface, rawName) {
    if (typeof rawName !== "string" || rawName.trim() === "") return "unknown";
    const name = rawName.toLowerCase();
    if (surface === "claude.ai") {
      if (name.includes("opus") || name.includes("fable")) return "frontier";
      if (name.includes("sonnet")) return "mid";
      if (name.includes("haiku")) return "efficient";
      return "unknown";
    }
    if (surface === "chatgpt.com") {
      if (name.includes("pro") || name.includes("thinking")) return "frontier";
      if (name.includes("mini") || name.includes("nano") || name.includes("instant")) return "efficient";
      if (name.includes("gpt")) return "mid";
      return "unknown";
    }
    return "unknown";
  }

  function estimateTokens(text) {
    return Math.ceil(text.length / CHARS_PER_TOKEN);
  }

  function costUsd(tier, estTokens, direction) {
    const rate = RATES[tier] || RATES.unknown;
    return (estTokens / 1e6) * (direction === "input" ? rate.input : rate.output);
  }

  return { AS_OF, SOURCES, CHARS_PER_TOKEN, RATES, tierFor, estimateTokens, costUsd };
})();
