/* outputs.js — the output-counting layer.
 *
 * Counting is pluggable behind one interface. v0 implements manual one-click
 * logging only; the automatic adapters are declared seams, not implemented
 * (EXTENSION.md names Gmail sent mail and GitHub merged PRs as candidates).
 * An adapter that is not implemented cannot be enabled and records nothing.
 */

const KladeOutputs = (() => {
  const ADAPTERS = [
    {
      id: "manual",
      label: "Manual one-click log (popup)",
      implemented: true,
      log(cls, unit) {
        return KladeSchema.appendOutput({
          id: KladeSchema.newId(),
          ts: Date.now(),
          cls,
          unit,
          source: "manual",
        });
      },
    },
    { id: "gmail-sent", label: "Gmail sent mail (candidate)", implemented: false, log: null },
    { id: "github-merged-pr", label: "GitHub merged PRs (candidate)", implemented: false, log: null },
  ];

  function logManual(cls, unit) {
    return ADAPTERS.find((a) => a.id === "manual").log(cls, unit);
  }

  return { ADAPTERS, logManual };
})();
