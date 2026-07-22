/* dashboard.js — renders the analysis. All dynamic text is set via
 * textContent/attributes; user-typed labels never reach innerHTML. */

(() => {
  const FINDING_COPY = {
    duplicate_prompting: {
      label: "Duplicate prompting",
      note: "Near-duplicate prompts within the 7-day look-back, matching on ≥6 of 8 signature bands. Waste prices the duplicate call and the response that followed it.",
    },
    regeneration_storm: {
      label: "Regeneration storms",
      note: "≥3 consecutive regenerations on one turn. Waste prices the regenerations beyond the first; the first retry is treated as plausibly productive.",
    },
    abandoned_session: {
      label: "Abandoned sessions",
      note: "≥8 prompts, no copy-out, idle ≥24 hours. Waste prices the whole session. Copy-out is a proxy for use; a session can deliver value without one.",
    },
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function fmtUsd(v) {
    const digits = Math.abs(v) < 1 ? 4 : 2;
    return "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: digits });
  }

  function fmtInt(v) {
    return v.toLocaleString("en-US");
  }

  function fmtRatio(v) {
    return v >= 100 ? v.toFixed(0) : v.toFixed(1);
  }

  function fmtDate(ts) {
    return new Date(ts).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  }

  function clsLabel(analysis, id) {
    const c = analysis.classes.find((x) => x.id === id);
    return c ? c.label : id;
  }

  function stat(label, value, sub, neg) {
    const box = el("div", "stat");
    box.appendChild(el("p", "stat-label", label));
    box.appendChild(el("p", "stat-value" + (neg ? " neg" : ""), value));
    if (sub) box.appendChild(el("p", "stat-sub", sub));
    return box;
  }

  function renderSummary(analysis, data) {
    const meta = document.getElementById("window-meta");
    if (analysis.window) {
      meta.textContent =
        "Observation window: " + fmtDate(analysis.window.start) + " – " + fmtDate(analysis.window.end) +
        " (" + fmtInt(analysis.window.days) + " calendar days) · " + fmtInt(data.events.length) +
        " events · " + fmtInt(data.outputs.length) + " counted outputs.";
    }

    const stats = document.getElementById("obs-stats");
    stats.textContent = "";
    const totalCost = analysis.surfaces.reduce((s, x) => s + x.est_cost_usd, 0);
    const totalWaste = analysis.findings.reduce((s, f) => s + f.est_waste_usd, 0);
    stats.appendChild(stat("Events observed", fmtInt(data.events.length), "prompts, responses, regenerations, copy-outs"));
    stats.appendChild(stat("Outputs counted", fmtInt(data.outputs.length), "manual one-click log"));
    stats.appendChild(stat("Est. AI cost observed", fmtUsd(totalCost), "estimated tokens × rate card, not metered spend"));
    stats.appendChild(stat("Est. waste identified", fmtUsd(totalWaste), "Tier 1 findings below, estimated", totalWaste > 0));

    const tbody = document.querySelector("#surface-table tbody");
    tbody.textContent = "";
    if (analysis.surfaces.length === 0) {
      const tr = el("tr");
      tr.appendChild(el("td", "muted", "No events observed yet."));
      tr.appendChild(el("td", "num", "—"));
      tr.appendChild(el("td", "num", "—"));
      tr.appendChild(el("td", "num", "—"));
      tr.appendChild(el("td", "num", "—"));
      tbody.appendChild(tr);
      return;
    }
    for (const s of analysis.surfaces) {
      const tr = el("tr");
      tr.appendChild(el("td", null, s.surface));
      tr.appendChild(el("td", "num", fmtInt(s.events)));
      tr.appendChild(el("td", "num", fmtInt(s.est_in_tokens) + " est."));
      tr.appendChild(el("td", "num", fmtInt(s.est_out_tokens) + " est."));
      tr.appendChild(el("td", "num", fmtUsd(s.est_cost_usd) + " est."));
      tbody.appendChild(tr);
    }
  }

  function renderTier1(analysis) {
    const tbody = document.querySelector("#tier1-table tbody");
    const tfoot = document.querySelector("#tier1-table tfoot");
    const notes = document.getElementById("tier1-notes");
    tbody.textContent = "";
    tfoot.textContent = "";
    notes.textContent = "";

    const findings = [...analysis.findings].sort((a, b) => b.est_waste_usd - a.est_waste_usd);
    if (findings.length === 0) {
      const tr = el("tr");
      const td = el("td", "muted", "No waste findings in the observation window.");
      td.colSpan = 4;
      tr.appendChild(td);
      tbody.appendChild(tr);
    }
    for (const f of findings) {
      const tr = el("tr");
      tr.appendChild(el("td", null, FINDING_COPY[f.kind].label));
      tr.appendChild(el("td", null, clsLabel(analysis, f.cls)));
      tr.appendChild(el("td", "num", fmtInt(f.incidents)));
      tr.appendChild(el("td", "num waste-amount", fmtUsd(f.est_waste_usd) + " est."));
      tbody.appendChild(tr);
    }
    if (findings.length > 0) {
      const tr = el("tr");
      const th = el("th", null, "Total estimated waste");
      th.scope = "row";
      th.colSpan = 2;
      tr.appendChild(th);
      tr.appendChild(el("td", "num", fmtInt(findings.reduce((s, f) => s + f.incidents, 0))));
      tr.appendChild(el("td", "num waste-amount", fmtUsd(findings.reduce((s, f) => s + f.est_waste_usd, 0)) + " est."));
      tfoot.appendChild(tr);
    }
    for (const kind of Object.keys(FINDING_COPY)) {
      notes.appendChild(el("li", null, FINDING_COPY[kind].label + ": " + FINDING_COPY[kind].note));
    }
    notes.appendChild(el("li", null, "Tier mismatch and idle subscriptions (EXTENSION.md Tier 1) are not implemented in this build; both need user declarations that v0 does not collect."));
  }

  function sparkline(weeks, baseline) {
    const W = 240;
    const H = 40;
    const PAD = 3;
    const pts = weeks
      .map((w, i) => ({ i, cpo: w.cost_per_output }))
      .filter((p) => p.cpo !== null);
    const max = Math.max(...pts.map((p) => p.cpo), baseline || 0);
    const x = (i) => PAD + (weeks.length === 1 ? 0 : (i / (weeks.length - 1)) * (W - 2 * PAD));
    const y = (v) => H - PAD - (max > 0 ? (v / max) * (H - 2 * PAD) : 0);

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "spark trend");
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Weekly estimated cost per output");

    if (baseline !== null) {
      const base = document.createElementNS("http://www.w3.org/2000/svg", "line");
      base.setAttribute("x1", PAD);
      base.setAttribute("x2", W - PAD);
      base.setAttribute("y1", y(baseline));
      base.setAttribute("y2", y(baseline));
      base.setAttribute("class", "spark-baseline");
      svg.appendChild(base);
    }
    const line = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
    line.setAttribute("points", pts.map((p) => x(p.i) + "," + y(p.cpo)).join(" "));
    svg.appendChild(line);
    for (const p of pts) {
      const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      dot.setAttribute("cx", x(p.i));
      dot.setAttribute("cy", y(p.cpo));
      dot.setAttribute("r", 1.8);
      svg.appendChild(dot);
    }
    return svg;
  }

  function renderTier2(analysis) {
    const body = document.getElementById("tier2-body");
    body.textContent = "";
    const gated = analysis.classes.filter((c) => c.gate.passed && c.tier2);
    if (gated.length === 0) {
      body.appendChild(el("p", "muted", "No workflow class has passed the volume gate yet — see the volume gate section for progress."));
      return;
    }
    for (const c of gated) {
      const block = el("div", "tier2-block");
      block.appendChild(el("h3", null, c.label));
      if (c.tier2.baseline_cpo === null) {
        block.appendChild(el("p", "muted",
          "Only " + c.tier2.n_weeks + " week with counted outputs — at least two are needed for a trend against your own baseline."));
        body.appendChild(block);
        continue;
      }
      const cur = c.tier2.current_cpo;
      const base = c.tier2.baseline_cpo;
      const deltaPct = ((cur - base) / base) * 100;
      const line = el("p", "tier2-figures");
      line.appendChild(el("span", null, "Current week: " + fmtUsd(cur) + " est. per " + (c.unit || "output") + " · trailing baseline: " + fmtUsd(base) + " est. · "));
      const deltaTxt = Math.abs(deltaPct) < 10 ? deltaPct.toFixed(1) : deltaPct.toFixed(0);
      line.appendChild(el("span", deltaPct <= 0 ? "delta-good" : "delta-bad",
        (deltaPct <= 0 ? "" : "+") + deltaTxt + "% vs. baseline"));
      block.appendChild(line);
      block.appendChild(sparkline(c.tier2.weeks, base));
      block.appendChild(el("p", "detail-source",
        "Weekly buckets over the observation window; baseline is the mean of prior weeks with outputs. " +
        c.tier2.n_weeks + " weeks with outputs · n = " + fmtInt(c.outputs_n) + " outputs · " + fmtInt(c.gate.calendar_days) + " days."));
      body.appendChild(block);
    }
  }

  function renderTier3(analysis) {
    const body = document.getElementById("tier3-body");
    body.textContent = "";
    const gated = analysis.classes.filter((c) => c.gate.passed);
    const rendered = [];
    for (const c of gated) {
      if (!c.tier3) continue;
      rendered.push(c.id);
      const block = el("div", "tier3-block");
      block.appendChild(el("h3", null, c.label));
      block.appendChild(el("p", "ratio-figure",
        fmtRatio(c.tier3.low) + "–" + fmtRatio(c.tier3.high) + "× · " +
        fmtInt(c.tier3.outputs_n) + " outputs · " + fmtInt(c.tier3.days) + " days"));
      block.appendChild(el("p", "detail-source", "Pricing source: " + c.tier3.source + "."));
      block.appendChild(el("p", "detail-source",
        "Basis: " + fmtInt(c.tier3.outputs_n) + " outputs × unit price = " + fmtUsd(c.tier3.value_usd) +
        " ÷ estimated AI cost " + fmtUsd(c.tier3.est_cost_usd) + " est. The range is the ±35% token-estimate band. " +
        "Attribution of the output to AI is unresolved in v0.1-pilot: the ratio treats all counted output in the class as attributable, an upper-bound framing (LIMITS.md)."));
      block.appendChild(el("p", "marker", "self-measured · unverified · methodology v0.1-pilot"));
      body.appendChild(block);
    }
    const unpriced = gated.filter((c) => !rendered.includes(c.id));
    for (const c of unpriced) {
      body.appendChild(el("p", "muted",
        c.label + ": past the volume gate, but no ratio — " +
        (c.priced ? "no estimated AI cost observed in this class." : "no pricing source configured. If this work is priced by a system of record, set the source under workflow classes; if it is not, this stays unvalued — no guessing.")));
    }
    if (gated.length === 0) {
      body.appendChild(el("p", "muted", "No workflow class has passed the volume gate yet — see the volume gate section for progress."));
    }
  }

  function renderGate(analysis) {
    const tbody = document.querySelector("#gate-table tbody");
    tbody.textContent = "";
    const T = KladeEngine.T;
    const rows = analysis.classes.filter((c) => c.id !== KladeSchema.UNCLASSIFIED);
    if (rows.length === 0) {
      const tr = el("tr");
      const td = el("td", "muted", "No workflow classes yet. Add one below and log outputs from the popup.");
      td.colSpan = 5;
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }
    for (const c of rows) {
      const tr = el("tr");
      tr.appendChild(el("td", null, c.label));
      tr.appendChild(el("td", "num", fmtInt(c.gate.calendar_days) + " / " + T.gate_calendar_days));
      tr.appendChild(el("td", "num", fmtInt(c.gate.active_days) + " / " + T.gate_active_days));
      tr.appendChild(el("td", "num", fmtInt(c.gate.outputs) + " / " + T.gate_outputs));
      tr.appendChild(el("td", c.gate.passed ? null : "muted", c.gate.passed ? "gate met" : "insufficient observation"));
      tbody.appendChild(tr);
    }
  }

  function slugify(label, taken) {
    let base = label.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 28);
    if (!base) base = "class";
    let id = base;
    let n = 2;
    while (taken.has(id) || id === KladeSchema.UNCLASSIFIED) {
      id = base + "-" + n;
      n++;
    }
    return id;
  }

  function renderClasses(settings) {
    const tbody = document.querySelector("#classes-table tbody");
    tbody.textContent = "";
    if (settings.classes.length === 0) {
      const tr = el("tr");
      const td = el("td", "muted", "No classes configured.");
      td.colSpan = 5;
      tr.appendChild(td);
      tbody.appendChild(tr);
    }
    for (const c of settings.classes) {
      const tr = el("tr");
      tr.appendChild(el("td", null, c.label));
      tr.appendChild(el("td", null, c.unit));
      tr.appendChild(el("td", c.price ? null : "muted", c.price ? c.price.source : "none — Tier 3 not rendered"));
      tr.appendChild(el("td", "num", c.price ? fmtUsd(c.price.unit_usd) : "—"));
      const act = el("td");
      const del = el("button", "linklike", "Remove");
      del.onclick = async () => {
        if (!confirm("Remove class \"" + c.label + "\"? Recorded events and outputs are kept.")) return;
        const next = {
          ...settings,
          classes: settings.classes.filter((x) => x.id !== c.id),
          active_cls: settings.active_cls === c.id ? KladeSchema.UNCLASSIFIED : settings.active_cls,
        };
        await KladeSchema.putSettings(next);
      };
      act.appendChild(del);
      tr.appendChild(act);
      tbody.appendChild(tr);
    }

    const priceSel = document.getElementById("price-cls");
    priceSel.textContent = "";
    for (const c of settings.classes) {
      const opt = el("option", null, c.label);
      opt.value = c.id;
      priceSel.appendChild(opt);
    }
  }

  function wireForms(getSettings) {
    const status = document.getElementById("settings-status");

    document.getElementById("add-class-form").onsubmit = async (ev) => {
      ev.preventDefault();
      const settings = getSettings();
      const label = document.getElementById("new-label").value.trim();
      const unit = document.getElementById("new-unit").value.trim();
      const id = slugify(label, new Set(settings.classes.map((c) => c.id)));
      const next = { ...settings, classes: [...settings.classes, { id, label, unit, price: null }] };
      try {
        await KladeSchema.putSettings(next);
        ev.target.reset();
        status.textContent = "Added class \"" + label + "\".";
      } catch (err) {
        status.textContent = err.message;
      }
    };

    document.getElementById("price-form").onsubmit = async (ev) => {
      ev.preventDefault();
      const settings = getSettings();
      const id = document.getElementById("price-cls").value;
      const source = document.getElementById("price-source").value.trim();
      const usd = Number(document.getElementById("price-usd").value);
      const next = {
        ...settings,
        classes: settings.classes.map((c) => (c.id === id ? { ...c, price: { source, unit_usd: usd } } : c)),
      };
      try {
        await KladeSchema.putSettings(next);
        status.textContent = "Pricing set. The source is named on the Tier 3 figure.";
      } catch (err) {
        status.textContent = err.message;
      }
    };

    document.getElementById("clear-price").onclick = async () => {
      const settings = getSettings();
      const id = document.getElementById("price-cls").value;
      if (!id) return;
      const next = { ...settings, classes: settings.classes.map((c) => (c.id === id ? { ...c, price: null } : c)) };
      await KladeSchema.putSettings(next);
      status.textContent = "Pricing cleared.";
    };
  }

  function wireExport(getData) {
    const view = document.getElementById("export-view");
    const pre = document.getElementById("export-json");

    document.getElementById("prepare-export").onclick = () => {
      const data = getData();
      try {
        KladeSchema.validateSettings(data.settings);
        for (const e of data.events) KladeSchema.validateEvent(e);
        for (const o of data.outputs) KladeSchema.validateOutput(o);
      } catch (err) {
        pre.textContent = "Export refused — a stored record failed schema validation: " + err.message;
        view.hidden = false;
        document.getElementById("write-export").disabled = true;
        return;
      }
      const ts = data.events.map((e) => e.ts).concat(data.outputs.map((o) => o.ts));
      const bundle = {
        manifest: {
          generator: "klade-self-measurement-extension",
          version: "0.1.0",
          methodology_version: "v0.1-pilot",
          label: "self-measured · unverified · methodology v0.1-pilot",
          schema_version: KladeSchema.SCHEMA_VERSION,
          generated_at: new Date().toISOString(),
          window: ts.length
            ? { start: new Date(Math.min(...ts)).toISOString(), end: new Date(Math.max(...ts)).toISOString() }
            : null,
          sources: [...new Set(data.events.map((e) => e.surface)), "manual output log"],
          counts: { events: data.events.length, outputs: data.outputs.length },
          integrity: {
            events_fnv1a: KladeSignatures.digest8(JSON.stringify(data.events)),
            outputs_fnv1a: KladeSignatures.digest8(JSON.stringify(data.outputs)),
          },
        },
        settings: data.settings,
        events: data.events,
        outputs: data.outputs,
      };
      pre.textContent = JSON.stringify(bundle, null, 2);
      view.hidden = false;
      document.getElementById("write-export").disabled = false;
    };

    document.getElementById("write-export").onclick = () => {
      const blob = new Blob([pre.textContent], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "klade-self-measurement-export-" + new Date().toISOString().slice(0, 10) + ".json";
      a.click();
      URL.revokeObjectURL(url);
    };
  }

  function renderMethodology() {
    const tbody = document.querySelector("#thresholds-table tbody");
    tbody.textContent = "";
    for (const t of KladeEngine.THRESHOLDS) {
      const tr = el("tr");
      tr.appendChild(el("td", null, t.key));
      tr.appendChild(el("td", "num", String(t.value)));
      tr.appendChild(el("td", null, t.unit));
      tr.appendChild(el("td", t.source.startsWith("pilot") ? "muted" : null, t.source));
      tbody.appendChild(tr);
    }

    document.getElementById("ratecard-meta").textContent =
      "As of " + KladeRateCard.AS_OF + ". Sources: " + KladeRateCard.SOURCES.join("; ") +
      ". Consumer chat surfaces are subscription-priced; API list rates are used as a proxy on estimated tokens (" +
      KladeRateCard.CHARS_PER_TOKEN + " characters per token). Unknown model tiers are priced at mid rates.";
    const rc = document.querySelector("#ratecard-table tbody");
    rc.textContent = "";
    for (const [tier, rate] of Object.entries(KladeRateCard.RATES)) {
      const tr = el("tr");
      tr.appendChild(el("td", null, tier));
      tr.appendChild(el("td", "num", "$" + rate.input.toFixed(2)));
      tr.appendChild(el("td", "num", "$" + rate.output.toFixed(2)));
      rc.appendChild(tr);
    }
  }

  let current = null;

  async function render() {
    current = await KladeSchema.readAll();
    const analysis = KladeEngine.analyze(current, Date.now());
    renderSummary(analysis, current);
    renderTier1(analysis);
    renderTier2(analysis);
    renderTier3(analysis);
    renderGate(analysis);
    renderClasses(current.settings);
    renderMethodology();
  }

  wireForms(() => current.settings);
  wireExport(() => current);
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local") render();
  });
  render();
})();
