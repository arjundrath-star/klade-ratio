/* schema.js — storage schema with write-time validation.
 *
 * Invariant 1 (EXTENSION.md): no persisted field is capable of holding prompt
 * or completion text. Every string that reaches storage is one of:
 *   (a) a member of a closed enum,
 *   (b) fixed-length lowercase hex produced by a hash,
 *   (c) a short, single-line, length-capped label typed by the user in
 *       settings — never read from a page.
 * The validators below enforce this on every write path. There is no
 * unvalidated route to chrome.storage.local in this codebase.
 */

const KladeSchema = (() => {
  const SCHEMA_VERSION = 1;

  const SURFACES = ["claude.ai", "chatgpt.com"];
  const EVENT_TYPES = ["prompt_sent", "response_received", "regeneration", "copy_out"];
  const MODEL_TIERS = ["frontier", "mid", "efficient", "unknown"];
  const OUTPUT_SOURCES = ["manual"];

  const HEX_16 = /^[0-9a-f]{16}$/;
  const HEX_8 = /^[0-9a-f]{8}$/;
  const SIG_HEX = /^[0-9a-f]{64}$/;
  const SLUG = /^[a-z0-9][a-z0-9-]{0,31}$/;
  const UNCLASSIFIED = "unclassified";

  const MAX_LABEL = 40;
  const MAX_UNIT = 24;
  const MAX_PRICE_SOURCE = 80;

  function fail(field, reason) {
    throw new Error("schema violation: " + field + " — " + reason);
  }

  function checkInt(v, field, min) {
    if (!Number.isInteger(v) || v < min) fail(field, "integer >= " + min + " required");
  }

  function checkEnum(v, field, allowed) {
    if (!allowed.includes(v)) fail(field, "must be one of " + allowed.join("|"));
  }

  function checkHex(v, field, re) {
    if (typeof v !== "string" || !re.test(v)) fail(field, "fixed-length hex required");
  }

  /* User-typed settings text: single line, hard length cap. */
  function checkShortText(v, field, max) {
    if (typeof v !== "string") fail(field, "string required");
    if (v.length === 0 || v.length > max) fail(field, "1–" + max + " chars required");
    if (/[\r\n\t]/.test(v)) fail(field, "single line required");
  }

  function checkNoExtraKeys(obj, field, allowed) {
    for (const k of Object.keys(obj)) {
      if (!allowed.includes(k)) fail(field + "." + k, "field not in schema");
    }
  }

  function checkClsRef(v, field) {
    if (v === UNCLASSIFIED) return;
    if (typeof v !== "string" || !SLUG.test(v)) fail(field, "class id slug required");
  }

  function validateEvent(e) {
    if (typeof e !== "object" || e === null) fail("event", "object required");
    checkNoExtraKeys(e, "event", ["id", "ts", "surface", "convo", "type", "tier", "est_tokens", "cls", "sig"]);
    checkHex(e.id, "event.id", HEX_16);
    checkInt(e.ts, "event.ts", 1);
    checkEnum(e.surface, "event.surface", SURFACES);
    checkHex(e.convo, "event.convo", HEX_8);
    checkEnum(e.type, "event.type", EVENT_TYPES);
    checkEnum(e.tier, "event.tier", MODEL_TIERS);
    checkInt(e.est_tokens, "event.est_tokens", 0);
    checkClsRef(e.cls, "event.cls");
    if (e.type === "prompt_sent") {
      checkHex(e.sig, "event.sig", SIG_HEX);
    } else if ("sig" in e) {
      fail("event.sig", "only prompt_sent events carry a signature");
    }
  }

  function validateOutput(o) {
    if (typeof o !== "object" || o === null) fail("output", "object required");
    checkNoExtraKeys(o, "output", ["id", "ts", "cls", "unit", "source"]);
    checkHex(o.id, "output.id", HEX_16);
    checkInt(o.ts, "output.ts", 1);
    checkClsRef(o.cls, "output.cls");
    checkShortText(o.unit, "output.unit", MAX_UNIT);
    checkEnum(o.source, "output.source", OUTPUT_SOURCES);
  }

  function validateSettings(s) {
    if (typeof s !== "object" || s === null) fail("settings", "object required");
    checkNoExtraKeys(s, "settings", ["schema_version", "active_cls", "classes"]);
    if (s.schema_version !== SCHEMA_VERSION) fail("settings.schema_version", "must be " + SCHEMA_VERSION);
    checkClsRef(s.active_cls, "settings.active_cls");
    if (!Array.isArray(s.classes)) fail("settings.classes", "array required");
    const seen = new Set();
    for (const c of s.classes) {
      if (typeof c !== "object" || c === null) fail("settings.classes[]", "object required");
      checkNoExtraKeys(c, "class", ["id", "label", "unit", "price"]);
      if (typeof c.id !== "string" || !SLUG.test(c.id) || c.id === UNCLASSIFIED) {
        fail("class.id", "slug required, '" + UNCLASSIFIED + "' reserved");
      }
      if (seen.has(c.id)) fail("class.id", "duplicate id " + c.id);
      seen.add(c.id);
      checkShortText(c.label, "class.label", MAX_LABEL);
      checkShortText(c.unit, "class.unit", MAX_UNIT);
      if (c.price !== null) {
        checkNoExtraKeys(c.price, "class.price", ["source", "unit_usd"]);
        checkShortText(c.price.source, "class.price.source", MAX_PRICE_SOURCE);
        if (typeof c.price.unit_usd !== "number" || !Number.isFinite(c.price.unit_usd) || c.price.unit_usd <= 0) {
          fail("class.price.unit_usd", "positive finite number required");
        }
      }
    }
  }

  function defaultSettings() {
    return { schema_version: SCHEMA_VERSION, active_cls: UNCLASSIFIED, classes: [] };
  }

  function newId() {
    const buf = new Uint8Array(8);
    crypto.getRandomValues(buf);
    return Array.from(buf, (b) => b.toString(16).padStart(2, "0")).join("");
  }

  async function readAll() {
    const got = await chrome.storage.local.get(["events", "outputs", "settings"]);
    return {
      events: got.events || [],
      outputs: got.outputs || [],
      settings: got.settings || defaultSettings(),
    };
  }

  async function appendEvent(e) {
    validateEvent(e);
    const got = await chrome.storage.local.get("events");
    const events = got.events || [];
    events.push(e);
    await chrome.storage.local.set({ events });
  }

  async function appendOutput(o) {
    validateOutput(o);
    const got = await chrome.storage.local.get("outputs");
    const outputs = got.outputs || [];
    outputs.push(o);
    await chrome.storage.local.set({ outputs });
  }

  async function putSettings(s) {
    validateSettings(s);
    await chrome.storage.local.set({ settings: s });
  }

  return {
    SCHEMA_VERSION,
    SURFACES,
    EVENT_TYPES,
    MODEL_TIERS,
    UNCLASSIFIED,
    MAX_LABEL,
    MAX_UNIT,
    MAX_PRICE_SOURCE,
    validateEvent,
    validateOutput,
    validateSettings,
    defaultSettings,
    newId,
    readAll,
    appendEvent,
    appendOutput,
    putSettings,
  };
})();
