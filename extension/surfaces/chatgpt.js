/* chatgpt.js — capture adapter for chatgpt.com.
 *
 * Selectors track the host UI and drift when it changes; when they miss,
 * capture silently stops and the instrument undercounts (LIMITS.md).
 * Listeners delegate from the document so re-renders don't detach them.
 */

(() => {
  const SELECTORS = {
    composer: "#prompt-textarea",
    sendButton: 'button[data-testid="send-button"], button[aria-label*="Send"]',
    retryButton: 'button[aria-label*="Regenerate"], [data-testid="regenerate-button"]',
    copyButton: 'button[aria-label*="Copy"], [data-testid="copy-turn-action-button"]',
    assistantMessage: '[data-message-author-role="assistant"]',
    modelPicker: '[data-testid="model-switcher-dropdown-button"]',
  };

  const adapter = {
    surface: "chatgpt.com",
    getConvoPath() {
      const m = location.pathname.match(/\/c\/[0-9a-f-]+/);
      return m ? m[0] : location.pathname;
    },
    getModelName() {
      const el = document.querySelector(SELECTORS.modelPicker);
      return el ? el.textContent : "";
    },
    assistantMessageCount() {
      return document.querySelectorAll(SELECTORS.assistantMessage).length;
    },
    lastAssistantText() {
      const els = document.querySelectorAll(SELECTORS.assistantMessage);
      return els.length ? els[els.length - 1].textContent : "";
    },
  };

  function composerText() {
    const el = document.querySelector(SELECTORS.composer);
    if (!el) return "";
    return el instanceof HTMLTextAreaElement ? el.value : el.textContent;
  }

  document.addEventListener(
    "click",
    (ev) => {
      const target = ev.target instanceof Element ? ev.target : null;
      if (!target) return;
      if (target.closest(SELECTORS.sendButton)) KladeCapture.promptSent(composerText());
      else if (target.closest(SELECTORS.retryButton)) KladeCapture.regenClicked();
      else if (target.closest(SELECTORS.copyButton)) KladeCapture.copyOut();
    },
    true
  );

  document.addEventListener(
    "keydown",
    (ev) => {
      if (ev.key !== "Enter" || ev.shiftKey) return;
      const target = ev.target instanceof Element ? ev.target : null;
      if (target && target.closest(SELECTORS.composer)) KladeCapture.promptSent(composerText());
    },
    true
  );

  document.addEventListener("copy", () => {
    const sel = document.getSelection();
    const node = sel && sel.anchorNode;
    const el = node instanceof Element ? node : node ? node.parentElement : null;
    if (el && el.closest(SELECTORS.assistantMessage)) KladeCapture.copyOut();
  });

  KladeCapture.init(adapter);
})();
