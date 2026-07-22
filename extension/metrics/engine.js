/* engine.js — turns stored derived events into findings and ratios.
 * Pure functions over storage snapshots; no I/O. Runs in the dashboard page.
 */

const KladeEngine = (() => {
  const DAY_MS = 86400e3;

  /* The volume gate comes from EXTENSION.md. The detection thresholds are
   * pilot hypotheses chosen in this build — EXTENSION.md names the findings
   * but does not fix their numbers. Calibrating them is a pilot deliverable.
   * Each entry renders in the dashboard's methodology section. */
  const THRESHOLDS = [
    { key: "gate_calendar_days", value: 30, unit: "calendar days", source: "EXTENSION.md volume gate" },
    { key: "gate_active_days", value: 15, unit: "active days", source: "EXTENSION.md volume gate" },
    { key: "gate_outputs", value: 30, unit: "counted outputs", source: "EXTENSION.md volume gate" },
    { key: "dup_window_days", value: 7, unit: "days look-back", source: "pilot hypothesis (this build)" },
    { key: "dup_min_bands", value: 6, unit: "of 8 signature bands", source: "pilot hypothesis (this build)" },
    { key: "regen_storm_min", value: 3, unit: "regenerations on one turn", source: "pilot hypothesis (this build)" },
    { key: "abandon_min_turns", value: 8, unit: "prompts in session", source: "pilot hypothesis (this build)" },
    { key: "abandon_idle_hours", value: 24, unit: "hours idle", source: "pilot hypothesis (this build)" },
    { key: "cost_band", value: 1.35, unit: "× token-estimate band", source: "pilot hypothesis (this build)" },
  ];

  const T = Object.fromEntries(THRESHOLDS.map((t) => [t.key, t.value]));

  function eventCost(e) {
    if (e.type === "prompt_sent") return KladeRateCard.costUsd(e.tier, e.est_tokens, "input");
    if (e.type === "response_received" || e.type === "regeneration") {
      return KladeRateCard.costUsd(e.tier, e.est_tokens, "output");
    }
    return 0;
  }

  function localDateKey(ts) {
    const d = new Date(ts);
    return d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
  }

  function groupByConvo(events) {
    const map = new Map();
    for (const e of events) {
      if (!map.has(e.convo)) map.set(e.convo, []);
      map.get(e.convo).push(e);
    }
    for (const list of map.values()) list.sort((a, b) => a.ts - b.ts);
    return map;
  }

  function modalCls(list) {
    const counts = new Map();
    for (const e of list) counts.set(e.cls, (counts.get(e.cls) || 0) + 1);
    let best = KladeSchema.UNCLASSIFIED;
    let bestN = -1;
    for (const [cls, n] of counts) {
      if (n > bestN) { best = cls; bestN = n; }
    }
    return best;
  }

  /* Duplicate prompting: a prompt whose signature matches an earlier prompt
   * within the look-back window on >= dup_min_bands of 8 bands. Waste is the
   * duplicate's estimated input cost plus the estimated output cost of the
   * response that followed it in the same conversation. */
  function findDuplicates(events, convos) {
    const prompts = events.filter((e) => e.type === "prompt_sent").sort((a, b) => a.ts - b.ts);
    const followCost = new Map();
    for (const list of convos.values()) {
      for (let i = 0; i < list.length; i++) {
        if (list[i].type !== "prompt_sent") continue;
        for (let j = i + 1; j < list.length; j++) {
          if (list[j].type === "prompt_sent") break;
          if (list[j].type === "response_received" || list[j].type === "regeneration") {
            followCost.set(list[i].id, eventCost(list[j]));
            break;
          }
        }
      }
    }
    const out = [];
    for (let i = 0; i < prompts.length; i++) {
      const p = prompts[i];
      for (let j = i - 1; j >= 0; j--) {
        const q = prompts[j];
        if (p.ts - q.ts > T.dup_window_days * DAY_MS) break;
        if (q.id === p.id) continue;
        if (KladeSignatures.matchingBands(p.sig, q.sig) >= T.dup_min_bands) {
          out.push({ cls: p.cls, wasteUsd: eventCost(p) + (followCost.get(p.id) || 0) });
          break;
        }
      }
    }
    return out;
  }

  /* Regeneration storm: >= regen_storm_min consecutive regenerated responses
   * on one turn. Waste prices the regenerations beyond the first — the first
   * retry is treated as plausibly productive. */
  function findRegenStorms(convos) {
    const out = [];
    for (const list of convos.values()) {
      let run = [];
      const flush = () => {
        if (run.length >= T.regen_storm_min) {
          const waste = run.slice(1).reduce((s, e) => s + eventCost(e), 0);
          out.push({ cls: modalCls(run), wasteUsd: waste });
        }
        run = [];
      };
      for (const e of list) {
        if (e.type === "regeneration") run.push(e);
        else if (e.type === "prompt_sent" || e.type === "response_received") flush();
      }
      flush();
    }
    return out;
  }

  /* Abandoned session: >= abandon_min_turns prompts, no copy-out, idle past
   * the threshold. Waste is the session's whole estimated cost. Copy-out is
   * a proxy for use — a session can deliver value without one (LIMITS.md). */
  function findAbandoned(convos, nowTs) {
    const out = [];
    for (const list of convos.values()) {
      const turns = list.filter((e) => e.type === "prompt_sent").length;
      const hasCopy = list.some((e) => e.type === "copy_out");
      const lastTs = list[list.length - 1].ts;
      if (turns >= T.abandon_min_turns && !hasCopy && nowTs - lastTs >= T.abandon_idle_hours * 3600e3) {
        out.push({ cls: modalCls(list), wasteUsd: list.reduce((s, e) => s + eventCost(e), 0) });
      }
    }
    return out;
  }

  function aggregateFindings(kind, items) {
    const byCls = new Map();
    for (const it of items) {
      const cur = byCls.get(it.cls) || { kind, cls: it.cls, incidents: 0, est_waste_usd: 0 };
      cur.incidents += 1;
      cur.est_waste_usd += it.wasteUsd;
      byCls.set(it.cls, cur);
    }
    return Array.from(byCls.values());
  }

  function classIndex(settings) {
    const map = new Map();
    for (const c of settings.classes) map.set(c.id, c);
    return map;
  }

  function analyze(data, nowTs) {
    const { events, outputs, settings } = data;
    const allTs = events.map((e) => e.ts).concat(outputs.map((o) => o.ts));
    const window = allTs.length
      ? { start: Math.min(...allTs), end: Math.max(...allTs) }
      : null;
    if (window) window.days = Math.floor((window.end - window.start) / DAY_MS) + 1;

    const surfaces = KladeSchema.SURFACES.map((surface) => {
      const evs = events.filter((e) => e.surface === surface);
      return {
        surface,
        events: evs.length,
        est_in_tokens: evs.filter((e) => e.type === "prompt_sent").reduce((s, e) => s + e.est_tokens, 0),
        est_out_tokens: evs
          .filter((e) => e.type === "response_received" || e.type === "regeneration")
          .reduce((s, e) => s + e.est_tokens, 0),
        est_cost_usd: evs.reduce((s, e) => s + eventCost(e), 0),
      };
    }).filter((s) => s.events > 0);

    const convos = groupByConvo(events);
    const findings = [
      ...aggregateFindings("duplicate_prompting", findDuplicates(events, convos)),
      ...aggregateFindings("regeneration_storm", findRegenStorms(convos)),
      ...aggregateFindings("abandoned_session", findAbandoned(convos, nowTs)),
    ];

    const clsIdx = classIndex(settings);
    const clsIds = new Set([
      ...events.map((e) => e.cls),
      ...outputs.map((o) => o.cls),
      ...settings.classes.map((c) => c.id),
    ]);

    const classes = [];
    for (const id of clsIds) {
      const cfg = clsIdx.get(id) || null;
      const evs = events.filter((e) => e.cls === id);
      const outs = outputs.filter((o) => o.cls === id);
      const ts = evs.map((e) => e.ts).concat(outs.map((o) => o.ts));
      const estCost = evs.reduce((s, e) => s + eventCost(e), 0);
      const activeDays = new Set(ts.map(localDateKey)).size;
      const calendarDays = ts.length ? Math.floor((Math.max(...ts) - Math.min(...ts)) / DAY_MS) + 1 : 0;

      const gate = {
        calendar_days: calendarDays,
        active_days: activeDays,
        outputs: outs.length,
        passed:
          calendarDays >= T.gate_calendar_days &&
          activeDays >= T.gate_active_days &&
          outs.length >= T.gate_outputs,
      };

      let tier2 = null;
      if (gate.passed && window) {
        const weeks = [];
        const nWeeks = Math.ceil(window.days / 7);
        for (let w = 0; w < nWeeks; w++) {
          const start = window.start + w * 7 * DAY_MS;
          const end = start + 7 * DAY_MS;
          const cost = evs.filter((e) => e.ts >= start && e.ts < end).reduce((s, e) => s + eventCost(e), 0);
          const n = outs.filter((o) => o.ts >= start && o.ts < end).length;
          weeks.push({ start, outputs: n, est_cost_usd: cost, cost_per_output: n > 0 ? cost / n : null });
        }
        const withCpo = weeks.filter((w) => w.cost_per_output !== null);
        if (withCpo.length >= 2) {
          const current = withCpo[withCpo.length - 1];
          const prior = withCpo.slice(0, -1);
          const baseline = prior.reduce((s, w) => s + w.cost_per_output, 0) / prior.length;
          tier2 = { weeks, baseline_cpo: baseline, current_cpo: current.cost_per_output, n_weeks: withCpo.length };
        } else {
          tier2 = { weeks, baseline_cpo: null, current_cpo: null, n_weeks: withCpo.length };
        }
      }

      let tier3 = null;
      if (gate.passed && cfg && cfg.price && estCost > 0) {
        const value = outs.length * cfg.price.unit_usd;
        tier3 = {
          low: value / (estCost * T.cost_band),
          high: value / (estCost / T.cost_band),
          outputs_n: outs.length,
          days: calendarDays,
          source: cfg.price.source,
          est_cost_usd: estCost,
          value_usd: value,
        };
      }

      classes.push({
        id,
        label: cfg ? cfg.label : id === KladeSchema.UNCLASSIFIED ? "Unclassified" : "removed class (" + id + ")",
        unit: cfg ? cfg.unit : null,
        priced: Boolean(cfg && cfg.price),
        events_n: evs.length,
        outputs_n: outs.length,
        est_cost_usd: estCost,
        gate,
        tier2,
        tier3,
      });
    }
    classes.sort((a, b) => b.est_cost_usd - a.est_cost_usd);

    return { window, surfaces, classes, findings };
  }

  return { THRESHOLDS, T, analyze, eventCost };
})();
