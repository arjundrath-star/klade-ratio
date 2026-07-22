/* capture.js — shared capture core for surface adapters.
 *
 * Raw prompt/completion text enters this file in function arguments, is
 * reduced to an estimated token count and (for prompts) a similarity
 * signature, and goes out of scope. It is never assigned to storage,
 * never posted anywhere, never logged. What persists is the derived event
 * record, validated by schema.js on write.
 */

const KladeCapture = (() => {
  const DEBOUNCE_MS = 400;

  let adapter = null;
  let activeCls = KladeSchema.UNCLASSIFIED;
  const pendingRegen = new Set();
  const lastFired = new Map();

  async function loadActiveCls() {
    const { settings } = await KladeSchema.readAll();
    activeCls = settings.active_cls;
  }

  /* Suppresses double-fired DOM events (one user action, two listeners). */
  function debounced(kind) {
    const now = Date.now();
    const last = lastFired.get(kind) || 0;
    lastFired.set(kind, now);
    return now - last < DEBOUNCE_MS;
  }

  function convoKey() {
    return KladeSignatures.digest8(adapter.surface + " " + adapter.getConvoPath());
  }

  function record(type, estTokens, sig) {
    const e = {
      id: KladeSchema.newId(),
      ts: Date.now(),
      surface: adapter.surface,
      convo: convoKey(),
      type,
      tier: KladeRateCard.tierFor(adapter.surface, adapter.getModelName()),
      est_tokens: estTokens,
      cls: activeCls,
    };
    if (sig !== undefined) e.sig = sig;
    return KladeSchema.appendEvent(e);
  }

  function promptSent(rawText) {
    if (typeof rawText !== "string" || rawText.trim() === "") return;
    if (debounced("prompt_sent")) return;
    record("prompt_sent", KladeRateCard.estimateTokens(rawText), KladeSignatures.signature(rawText));
  }

  /* A response arriving after a regeneration click on the same conversation
   * is recorded as type "regeneration"; otherwise "response_received". */
  function responseArrived(rawText) {
    if (typeof rawText !== "string" || rawText === "") return;
    if (debounced("response")) return;
    const key = convoKey();
    const type = pendingRegen.has(key) ? "regeneration" : "response_received";
    pendingRegen.delete(key);
    record(type, KladeRateCard.estimateTokens(rawText));
  }

  function regenClicked() {
    pendingRegen.add(convoKey());
  }

  function copyOut() {
    if (debounced("copy_out")) return;
    record("copy_out", 0);
  }

  /* Watches the adapter's assistant-message region and reports a response
   * once the DOM has been stable for STABLE_MS — a stated heuristic for
   * "streaming finished" (LIMITS.md). */
  const STABLE_MS = 1500;
  function observeResponses() {
    let timer = null;
    let recordedCount = adapter.assistantMessageCount();
    let lastConvo = convoKey();
    const observer = new MutationObserver(() => {
      if (timer) clearTimeout(timer);
      timer = setTimeout(() => {
        const convo = convoKey();
        if (convo !== lastConvo) {
          lastConvo = convo;
          recordedCount = adapter.assistantMessageCount();
          return;
        }
        const count = adapter.assistantMessageCount();
        const key = convoKey();
        if (count > recordedCount || (count === recordedCount && count > 0 && pendingRegen.has(key))) {
          recordedCount = count;
          responseArrived(adapter.lastAssistantText());
        }
      }, STABLE_MS);
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function init(surfaceAdapter) {
    adapter = surfaceAdapter;
    loadActiveCls();
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area === "local" && changes.settings) {
        activeCls = changes.settings.newValue
          ? changes.settings.newValue.active_cls
          : KladeSchema.UNCLASSIFIED;
      }
    });
    observeResponses();
  }

  return { init, promptSent, regenClicked, copyOut };
})();
