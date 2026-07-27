'use strict';

(() => {
  const SVG_NS = 'http://www.w3.org/2000/svg';

  const usdWhole = new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD', maximumFractionDigits: 0,
  });
  const usdCents = new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD', minimumFractionDigits: 2, maximumFractionDigits: 2,
  });
  const integer = new Intl.NumberFormat('en-US');
  const oneDecimal = new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 });

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [key, value] of Object.entries(attrs)) {
        if (key === 'class') node.className = value;
        else node.setAttribute(key, value);
      }
    }
    for (const child of children) {
      if (child == null) continue;
      node.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return node;
  }

  function svgEl(tag, attrs, ...children) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    }
    for (const child of children) {
      if (child == null) continue;
      node.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return node;
  }

  function ordinal(n) {
    const suffixes = ['th', 'st', 'nd', 'rd'];
    const v = n % 100;
    return `${n}${suffixes[(v - 20) % 10] || suffixes[v] || suffixes[0]}`;
  }

  function fmtDate(iso, withYear) {
    const opts = { timeZone: 'UTC', month: 'short', day: 'numeric' };
    if (withYear) opts.year = 'numeric';
    return new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-US', opts);
  }

  function fmtWindow(win) {
    const sameYear = win.start.slice(0, 4) === win.end.slice(0, 4);
    return `${fmtDate(win.start, !sameYear)} – ${fmtDate(win.end, true)}`;
  }

  function weekStartISO(startIso, index) {
    const d = new Date(`${startIso}T00:00:00Z`);
    d.setUTCDate(d.getUTCDate() + index * 7);
    return d.toISOString().slice(0, 10);
  }

  function periodLabel(period) {
    return period === 'quarterly' ? 'per quarter' : period;
  }

  // Confidence labels follow the METHODOLOGY §3 attribution preference order.
  const ATTRIBUTION_CONFIDENCE = [
    { pattern: /matched/i, short: 'matched comparison group', confidence: 'highest confidence' },
    { pattern: /pre-adoption/i, short: 'pre-adoption baseline', confidence: 'mid confidence' },
    { pattern: /counterfactual/i, short: 'benchmark counterfactual', confidence: 'lowest confidence' },
  ];

  function attributionLabel(method) {
    const match = ATTRIBUTION_CONFIDENCE.find((a) => a.pattern.test(method));
    return match || { short: method, confidence: 'confidence unstated' };
  }

  function ratioRange(tier3) {
    return `${tier3.ratio_low.toFixed(1)}–${tier3.ratio_high.toFixed(1)}×`;
  }

  function sparkline(values) {
    const w = 132;
    const h = 30;
    const pad = 3;
    const min = Math.min(...values);
    const max = Math.max(...values);
    const span = max - min || 1;
    const step = (w - 2 * pad) / (values.length - 1);

    // Cost per output falling is favorable; the trend color states that judgment
    // alongside the signed delta text, never instead of it.
    const drift = (values[values.length - 1] - values[0]) / values[0];
    const trend = drift <= -0.02 ? 'trend-down' : (drift >= 0.02 ? 'trend-up' : 'trend-flat');
    const svg = svgEl('svg', {
      class: `spark ${trend}`, width: w, height: h, viewBox: `0 0 ${w} ${h}`, role: 'img',
    });

    const first = values[0];
    const last = values[values.length - 1];
    const label = `Weekly cost per output, ${values.length} weeks: ${usdCents.format(first)} in week 1 to ${usdCents.format(last)} in week ${values.length}`;
    svg.setAttribute('aria-label', label);
    svg.append(svgEl('title', null, label));

    const points = values
      .map((v, i) => {
        const x = pad + i * step;
        const y = h - pad - ((v - min) / span) * (h - 2 * pad);
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(' ');
    svg.append(svgEl('polyline', { points }));

    svg.append(svgEl('circle', {
      cx: (pad + (values.length - 1) * step).toFixed(1),
      cy: (h - pad - ((last - min) / span) * (h - 2 * pad)).toFixed(1),
      r: 2,
    }));

    return svg;
  }

  function trendDelta(values) {
    const first = values[0];
    const last = values[values.length - 1];
    const pct = ((last - first) / first) * 100;
    const magnitude = Math.abs(pct).toFixed(1);
    const sign = magnitude === '0.0' ? '' : (pct > 0 ? '+' : '−');
    return `${sign}${magnitude}% vs wk 1`;
  }

  function footnote(marker) {
    return el('sup', { class: 'fn' }, marker);
  }

  function fillAll(selector, text) {
    document.querySelectorAll(selector).forEach((node) => {
      node.textContent = text;
    });
  }

  function renderEngagementHead(data) {
    const { firm, meta } = data;
    document.title = `${firm.name} — AI Spend & Efficiency — Klade`;
    document.getElementById('firm-name').textContent = firm.name;
    document.getElementById('engagement-meta').textContent =
      `${firm.type} · ${integer.format(firm.headcount)} people · ${firm.location} — ` +
      `observation window ${fmtWindow(meta.window)} (${meta.window.days} days)`;

    const chips = [];
    if (meta.as_of) chips.push({ text: `Data through ${fmtDate(meta.as_of, true)}` });
    if (meta.next_audit) chips.push({ text: `Next monthly audit: ${fmtDate(meta.next_audit, true)}`, accent: true });
    chips.push({ text: `Methodology v${meta.methodology_version}` });
    document.getElementById('status-chips').append(
      ...chips.map((c) => el('li', { class: `chip${c.accent ? ' chip-accent' : ''}` }, c.text)));
  }

  function stat(label, value, sub, opts) {
    const valueEl = el('p', { class: `stat-value${opts && opts.red ? ' neg' : ''}` }, value);
    const subEl = el('p', { class: 'stat-sub' }, sub);
    if (opts && opts.marker) subEl.append(' ', footnote(opts.marker));
    return el('div', { class: 'stat' }, el('p', { class: 'stat-label' }, label), valueEl, subEl);
  }

  function renderStats(data) {
    const total = data.spend_summary.total_usd;
    const wasteTotal = data.waste_findings.reduce((sum, f) => sum + f.amount_usd, 0);
    const unvaluedTotal = data.unvalued.reduce((sum, u) => sum + u.spend_usd, 0);
    const measured = data.workflows.length;
    const mapped = measured + data.unvalued.length;
    const wastePct = ((wasteTotal / total) * 100).toFixed(1);
    const bench = data.benchmark;

    const grid = document.getElementById('stat-grid');
    grid.append(
      stat(
        'Fully-loaded AI spend',
        usdWhole.format(total),
        `USD · ${data.meta.window.days}-day window · metered inference + seat licenses`,
        { marker: '1' },
      ),
      stat(
        'Tier 1 hard waste identified',
        usdWhole.format(wasteTotal),
        `${wastePct}% of fully-loaded spend · measured, not modeled`,
        { red: true },
      ),
      stat(
        'Workflows measured',
        `${measured} of ${mapped}`,
        `output counted in a system of record · ${data.unvalued.length} unvalued — spend reported, no ratio`,
      ),
      stat(
        'Benchmark peer set',
        `n = ${integer.format(bench.n)}`,
        `${bench.peer_set_label} · “${bench.disclosure}”`,
      ),
    );

    document.getElementById('overview-footnotes').append(
      el('li', null,
        'Sourced from provider admin APIs and invoices — per-user tokens, costs, and model tiers; ' +
        `metadata only. Excludes ${usdWhole.format(unvaluedTotal)} of spend on unvalued workflows, reported separately below.`),
    );
  }

  // Bar with only the top corners rounded; a rect rx would round the baseline corners too.
  function barPath(x, top, width, base, radius) {
    const r = Math.min(radius, (base - top) / 2, width / 2);
    return `M${x.toFixed(1)},${base.toFixed(1)}` +
      `V${(top + r).toFixed(1)}` +
      `Q${x.toFixed(1)},${top.toFixed(1)} ${(x + r).toFixed(1)},${top.toFixed(1)}` +
      `H${(x + width - r).toFixed(1)}` +
      `Q${(x + width).toFixed(1)},${top.toFixed(1)} ${(x + width).toFixed(1)},${(top + r).toFixed(1)}` +
      `V${base.toFixed(1)}Z`;
  }

  function renderWeeklySpend(data) {
    const ws = data.spend_summary.weekly_spend;
    const weeks = ws.weeks;
    const ann = ws.annotation;
    document.getElementById('spend-basis').textContent = ws.basis;

    // Fixed viewBox; the SVG scales proportionally to the panel width.
    const W = 720;
    const H = 206;
    const left = 34;
    const right = W - 8;
    const base = 176;
    const top = 26;
    const yMax = 8000;
    const slot = (right - left) / weeks.length;
    const y = (v) => base - (v / yMax) * (base - top);

    const svg = svgEl('svg', {
      class: 'weekly-chart',
      viewBox: `0 0 ${W} ${H}`,
      role: 'img',
      'aria-label': `Weekly fully-loaded AI spend, ${weeks.length} weeks, USD`,
    });

    for (const gv of [2000, 4000, 6000]) {
      const gy = y(gv).toFixed(1);
      svg.append(
        svgEl('line', { class: 'grid-line', x1: left, x2: right, y1: gy, y2: gy }),
        svgEl('text', {
          class: 'axis-num', x: left - 8, y: (y(gv) + 3).toFixed(1), 'text-anchor': 'end',
        }, `$${gv / 1000}k`));
    }

    weeks.forEach((v, i) => {
      svg.append(svgEl('path', {
        class: 'bar',
        d: barPath(left + i * slot + 1, y(v), slot - 2, base, 2),
      }, svgEl('title', null,
        `Week of ${fmtDate(weekStartISO(data.meta.window.start, i), true)}: ${usdWhole.format(v)}`)));
    });

    svg.append(svgEl('line', { class: 'base-line', x1: left, x2: right, y1: base, y2: base }));

    for (const i of [0, 4, 8, 12]) {
      if (i >= weeks.length) continue;
      svg.append(svgEl('text', {
        class: 'axis-num', x: (left + i * slot + slot / 2).toFixed(1), y: 194, 'text-anchor': 'middle',
      }, `wk ${i + 1}`));
    }

    for (const i of new Set([ann.week_index, weeks.length - 1])) {
      svg.append(svgEl('text', {
        class: 'val', x: (left + i * slot + slot / 2).toFixed(1), y: (y(weeks[i]) - 5).toFixed(1),
        'text-anchor': 'middle',
      }, usdWhole.format(weeks[i])));
    }

    const spikeLeft = left + ann.week_index * slot + 1;
    const spikeRight = spikeLeft + slot - 2;
    const markerY = (y(weeks[ann.week_index]) - 18).toFixed(1);
    svg.append(
      svgEl('line', { class: 'spike-line', x1: spikeLeft.toFixed(1), x2: spikeRight.toFixed(1), y1: markerY, y2: markerY }),
      svgEl('text', {
        class: 'spike-label', x: spikeRight.toFixed(1), y: (Number(markerY) - 8).toFixed(1), 'text-anchor': 'end',
      }, `${ann.label} · +${usdWhole.format(ann.amount_usd)}`));

    document.getElementById('weekly-chart').append(svg);
  }

  function renderUsageMix(data) {
    const ut = data.spend_summary.usage_types;
    document.getElementById('mix-basis').textContent = ut.basis;
    const total = ut.rows.reduce((sum, r) => sum + r.usd, 0);
    const max = Math.max(...ut.rows.map((r) => r.usd));
    const wrap = document.getElementById('usage-mix');

    ut.rows.forEach((r, index) => {
      // Left end stays square: the small rect covers the rx rounding on that side.
      const bar = svgEl('svg', { class: `mix-bar mix-c${index}`, height: 11, 'aria-hidden': 'true' },
        svgEl('rect', { width: '100%', height: 11, rx: 2 }),
        svgEl('rect', { width: 3, height: 11 }));
      bar.style.width = `${((r.usd / max) * 100).toFixed(1)}%`;

      wrap.append(el('div', { class: 'mix-row' },
        el('div', null,
          el('p', { class: 'mix-type' }, r.type),
          el('p', { class: 'mix-desc' }, r.desc)),
        el('div', null, bar),
        el('div', { class: 'mix-value' }, usdWhole.format(r.usd),
          el('span', { class: 'cell-sub' }, `${((r.usd / total) * 100).toFixed(1)}% of metered`))));
    });
  }

  function renderPrograms(data) {
    const rows = [...data.spend_summary.by_program].sort((a, b) => b.usd - a.usd);
    const total = data.spend_summary.total_usd;

    const thead = el('thead', null, el('tr', null,
      el('th', { scope: 'col' }, 'Program'),
      el('th', { scope: 'col' }, 'Type'),
      el('th', { scope: 'col' }, 'Owner'),
      el('th', { scope: 'col', class: 'num' }, 'Keys'),
      el('th', { scope: 'col', class: 'num' }, 'Spend (USD, window)'),
      el('th', { scope: 'col', class: 'num' }, 'Share'),
    ));

    const tbody = el('tbody', null, ...rows.map((r) => {
      const share = (r.usd / total) * 100;
      const shareBar = el('span', { class: 'share-bar', 'aria-hidden': 'true' });
      shareBar.style.width = `${Math.max(2, share * 0.6).toFixed(1)}px`;
      return el('tr', null,
        el('th', { scope: 'row' }, r.program,
          r.note ? el('span', { class: 'cell-sub program-note' }, r.note) : null),
        el('td', null, r.type),
        el('td', null, r.owner),
        el('td', { class: 'num' }, integer.format(r.keys)),
        el('td', { class: 'num' }, usdWhole.format(r.usd)),
        el('td', { class: 'num share-cell' }, shareBar, `${share.toFixed(1)}%`));
    }));

    const tfoot = el('tfoot', null, el('tr', null,
      el('td', { colspan: '4' }, 'Fully-loaded AI spend — window'),
      el('td', { class: 'num' }, usdWhole.format(total)),
      el('td', { class: 'num' }, '100%')));

    document.getElementById('programs-table').append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Spend by subscription and API key'),
        thead, tbody, tfoot));
  }

  function renderTopSeats(data) {
    const ts = data.spend_summary.top_seats;
    document.getElementById('people-basis').textContent =
      `Median active seat: ${usdWhole.format(ts.median_seat_usd)} / window`;

    const thead = el('thead', null, el('tr', null,
      el('th', { scope: 'col' }, 'Person'),
      el('th', { scope: 'col' }, 'Top program'),
      el('th', { scope: 'col', class: 'num' }, 'Window spend (USD)'),
      el('th', { scope: 'col', class: 'num' },
        el('abbr', { title: 'Week-over-week change in spend' }, 'WoW')),
    ));

    // Spend movement is not judged: WoW deltas render in plain ink, signed, uncolored.
    const signed = (p) => (p > 0 ? `+${p}%` : p < 0 ? `−${Math.abs(p)}%` : '0%');

    const tbody = el('tbody', null, ...ts.rows.map((r) =>
      el('tr', null,
        el('th', { scope: 'row', class: 'seat-name' }, r.name,
          el('span', { class: 'cell-sub' }, `${r.title} · ${r.team}`)),
        el('td', null, r.top_program),
        el('td', { class: 'num' }, usdWhole.format(r.usd)),
        el('td', { class: 'num' }, signed(r.wow_pct)))));

    document.getElementById('seats-table').append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Top seats by metered spend'),
        thead, tbody));
  }

  function miniTable(rows) {
    return el('table', { class: 'mini' },
      el('tbody', null,
        ...rows.map(([label, value]) =>
          el('tr', null, el('th', { scope: 'row' }, label), el('td', { class: 'num' }, value)))));
  }

  function renderComposition(data) {
    const ss = data.spend_summary;
    const months = data.meta.window.days / 30;
    const unvaluedTotal = data.unvalued.reduce((sum, u) => sum + u.spend_usd, 0);
    const idleSeats = ss.seats.provisioned - ss.seats.active;

    document.getElementById('comp-provider-body').append(
      miniTable(ss.by_provider.map((p) => [p.provider, usdWhole.format(p.usd)])));
    document.getElementById('comp-tier-body').append(
      miniTable(ss.by_model_tier.map((t) => [t.tier, usdWhole.format(t.usd)])));
    document.getElementById('comp-seats-body').append(
      miniTable([
        ['Provisioned', `${integer.format(ss.seats.provisioned)} seats`],
        ['Active in window', `${integer.format(ss.seats.active)} seats`],
        ['Idle', `${integer.format(idleSeats)} seats`],
        ['License cost', `${usdWhole.format(ss.seats.monthly_cost_usd)} per seat per month`],
      ]));
    document.getElementById('comp-person-body').append(
      miniTable([
        ['All-in AI spend',
          `${usdWhole.format((ss.total_usd + unvaluedTotal) / data.firm.headcount / months)} per person per month`],
        ['Fully-loaded, active seats',
          `${usdWhole.format(ss.total_usd / ss.seats.active / months)} per seat per month`],
        ['Idle seat cost',
          `${usdWhole.format(idleSeats * ss.seats.monthly_cost_usd * months)} per quarter — see waste ledger`],
      ]));

    document.getElementById('overview-footnotes').append(
      el('li', null,
        'Firm-level averages over the window; the per-person figure includes unvalued-workflow spend. ' +
        'Per-seat figures are cost accounting only; no output, ratio, or score is attributed to individuals (Methodology §7).'),
    );
  }

  function renderRatioExplainer(data) {
    const wf = data.workflows.find((w) => w.tier3.priced);
    const section = document.getElementById('ratio');
    if (!wf) {
      section.hidden = true;
      return;
    }
    const attr = attributionLabel(wf.tier3.attribution_method);
    document.getElementById('ratio-intro').textContent =
      `One measured workflow — ${wf.name}, ${wf.team} team — traced from spend telemetry to ratio. ` +
      'Every figure below renders from the same data file as the rest of this report.';

    const steps = [
      {
        label: 'Fully-loaded AI spend',
        value: usdWhole.format(wf.spend.fully_loaded_usd),
        sub: `metered inference ${usdWhole.format(wf.spend.inference_usd)} + seat allocation ${usdWhole.format(wf.spend.seat_alloc_usd)}, window`,
      },
      {
        label: 'Counted output',
        value: `${integer.format(wf.window_output_count)} ${wf.output_unit}`,
        sub: `counted in ${wf.system_of_record} — a system of record independent of the AI tooling`,
      },
      {
        label: 'Tier 2 · cost per output',
        value: usdCents.format(wf.tier2.cost_per_output_usd),
        sub: `baseline ${usdCents.format(wf.tier2.baseline_cost_per_output_usd)} · ${ordinal(wf.tier2.benchmark_percentile)} percentile in peer set`,
      },
      {
        label: 'Tier 3 · Klade Ratio',
        value: ratioRange(wf.tier3),
        sub: `attributable priced output ÷ fully-loaded cost · ${attr.short} · ${attr.confidence}`,
        accent: true,
      },
    ];

    const list = document.getElementById('ratio-steps');
    steps.forEach((step, index) => {
      if (index) list.append(el('li', { class: 'ratio-step-arrow', 'aria-hidden': 'true' }, '→'));
      list.append(el('li', { class: `ratio-step${step.accent ? ' accent' : ''}` },
        el('p', { class: 'stat-label' }, step.label),
        el('p', { class: 'ratio-step-value' }, step.value),
        el('p', { class: 'stat-sub' }, step.sub)));
    });
  }

  function renderWasteLedger(data) {
    const workflowNames = new Map(data.workflows.map((w) => [w.id, w.name]));
    const findings = [...data.waste_findings].sort((a, b) => b.amount_usd - a.amount_usd);
    const total = findings.reduce((sum, f) => sum + f.amount_usd, 0);

    const thead = el('thead', null, el('tr', null,
      el('th', { scope: 'col' }, 'Finding'),
      el('th', { scope: 'col' }, 'Workflow'),
      el('th', { scope: 'col' }, 'Mechanism'),
      el('th', { scope: 'col' }, 'Status / remediation'),
      el('th', { scope: 'col', class: 'num' }, 'Amount (USD)'),
    ));

    const tbody = el('tbody', null, ...findings.map((f) => {
      const amount = el('td', { class: 'num' },
        el('span', { class: 'waste-amount' }, usdWhole.format(f.amount_usd)),
        el('span', { class: 'cell-sub' }, periodLabel(f.period)));
      return el('tr', null,
        el('th', { scope: 'row' }, f.type),
        el('td', null, f.workflow_id ? workflowNames.get(f.workflow_id) || f.workflow_id : 'Firm-wide'),
        el('td', null, f.description),
        el('td', null, f.status),
        amount);
    }));

    const tfoot = el('tfoot', null, el('tr', null,
      el('td', { colspan: '4' }, 'Total identified in window ', footnote('1')),
      el('td', { class: 'num' }, el('span', { class: 'waste-amount' }, usdWhole.format(total))),
    ));

    document.getElementById('waste-table').append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Tier 1 waste findings'),
        thead, tbody, tfoot));

    document.getElementById('waste-footnotes').append(
      el('li', null,
        'Tier 1 amounts are arithmetic on observed telemetry; no attribution model is involved (Methodology §3). ' +
        `The ${data.meta.window.days}-day window approximates one quarter; the total mixes quarterly-rate findings with one-time findings.`),
    );
  }

  function detailBlock(heading, ...children) {
    return el('div', { class: 'detail-block' }, el('h4', null, heading), ...children);
  }

  function kv(pairs) {
    const dl = el('dl', { class: 'kv' });
    for (const [term, value] of pairs) {
      dl.append(el('dt', null, term), el('dd', null, value));
    }
    return dl;
  }

  function workflowDetail(wf) {
    const spendTiers = wf.spend.by_tier
      .map((t) => `${t.tier} ${usdWhole.format(t.usd)}`)
      .join(' · ');

    const telemetry = detailBlock('Spend telemetry — window',
      kv([
        ['Tokens in', `${oneDecimal.format(wf.spend.tokens_in_m)} M`],
        ['Tokens out', `${oneDecimal.format(wf.spend.tokens_out_m)} M`],
        ['Metered inference', usdWhole.format(wf.spend.inference_usd)],
        ['Seat allocation', usdWhole.format(wf.spend.seat_alloc_usd)],
        ['By model tier', spendTiers],
      ]),
      el('p', { class: 'detail-source' },
        'Source: provider admin APIs — tokens, costs, model tiers. Metadata only; prompt and completion content is never accessed.'));

    const output = detailBlock('Output — system of record',
      kv([
        ['System of record', wf.system_of_record],
        ['Window output', `${integer.format(wf.window_output_count)} ${wf.output_unit}`],
        ['Baseline', `${integer.format(wf.baseline_output_count)} ${wf.output_unit}`],
        ['Cost per output', usdCents.format(wf.tier2.cost_per_output_usd)],
      ]));

    let tier3Block;
    if (wf.tier3.priced) {
      const attr = attributionLabel(wf.tier3.attribution_method);
      tier3Block = detailBlock('Tier 3 — value attribution',
        kv([
          ['Method', `${wf.tier3.attribution_method} — ${attr.confidence}`],
          ['Attributable output', `${usdWhole.format(wf.tier3.attributable_output_usd_low)} – ${usdWhole.format(wf.tier3.attributable_output_usd_high)} (window)`],
          ['Klade Ratio', `${ratioRange(wf.tier3)} — range, not a point`],
        ]),
        el('ul', null, ...wf.tier3.assumptions.map((a) => el('li', null, a))));
    } else {
      tier3Block = detailBlock('Tier 3 — value attribution',
        el('p', { class: 'detail-note' },
          'No Tier 3 ratio is offered: Tier 3 requires output priced in a system of record and at least 50 output units in the window (Methodology §2, §3, §5).'));
    }

    const grid = el('div', { class: 'detail-grid' }, telemetry, output, tier3Block);
    const cell = el('td', { colspan: '8' }, grid);
    if (wf.notes) cell.append(el('p', { class: 'detail-note' }, `Note — ${wf.notes}`));
    return cell;
  }

  function renderWorkflows(data) {
    const bench = data.benchmark;

    const thead = el('thead', null, el('tr', null,
      el('th', { scope: 'col' }, 'Workflow'),
      el('th', { scope: 'col' }, 'Output — window'),
      el('th', { scope: 'col', class: 'num' }, 'Fully-loaded spend (USD) ', footnote('1')),
      el('th', { scope: 'col', class: 'num' }, 'Cost per output (USD)'),
      el('th', { scope: 'col', class: 'num tier-col' }, 'Tier 1 · hard waste'),
      el('th', { scope: 'col', class: 'tier-col' }, 'Tier 2 · vs benchmark ', footnote('2')),
      el('th', { scope: 'col', class: 'tier-col' }, 'Tier 3 · Klade Ratio ', footnote('3')),
      el('th', { scope: 'col' }, 'Cost per output, 13 wk ', footnote('4')),
    ));

    const tbody = el('tbody');
    data.workflows.forEach((wf, index) => {
      const detailId = `wf-detail-${index}`;

      const toggle = el('button', {
        class: 'row-toggle', type: 'button',
        'aria-expanded': 'false', 'aria-controls': detailId,
      }, wf.name);
      const nameCell = el('th', { scope: 'row' }, toggle,
        el('span', { class: 'cell-sub' }, `${wf.team} · ${wf.system_of_record}`));

      const outputCell = el('td', { class: 'num' },
        `${integer.format(wf.window_output_count)} ${wf.output_unit}`,
        el('span', { class: 'cell-sub' }, `baseline ${integer.format(wf.baseline_output_count)}`));

      const spendCell = el('td', { class: 'num' }, usdWhole.format(wf.spend.fully_loaded_usd));
      const costCell = el('td', { class: 'num' }, usdCents.format(wf.tier2.cost_per_output_usd));

      const tier1Cell = wf.tier1_waste_usd > 0
        ? el('td', { class: 'num tier-cell' },
            el('span', { class: 'waste-amount' }, usdWhole.format(wf.tier1_waste_usd)),
            el('span', { class: 'cell-sub' }, 'see ledger'))
        : el('td', { class: 'num tier-cell muted' }, '—');

      const tier2Cell = el('td', { class: 'tier-cell' },
        `${ordinal(wf.tier2.benchmark_percentile)} percentile`,
        el('span', { class: 'cell-sub' }, `${wf.tier2.vs_baseline_multiple.toFixed(2)}× vs own baseline`));

      let tier3Cell;
      if (wf.tier3.priced) {
        const attr = attributionLabel(wf.tier3.attribution_method);
        tier3Cell = el('td', { class: 'tier-cell' },
          el('strong', null, ratioRange(wf.tier3)),
          el('span', { class: 'cell-sub' }, `${attr.short} · ${attr.confidence}`));
      } else {
        tier3Cell = el('td', { class: 'tier-cell muted' }, '—',
          el('span', { class: 'cell-sub' }, 'not priced'));
      }

      const trendCell = el('td', null,
        sparkline(wf.trend_weekly_cost_per_output),
        el('span', { class: 'cell-sub' }, trendDelta(wf.trend_weekly_cost_per_output)));

      const row = el('tr', { class: 'wf-row' },
        nameCell, outputCell, spendCell, costCell, tier1Cell, tier2Cell, tier3Cell, trendCell);
      const detailRow = el('tr', { class: 'wf-detail', id: detailId, hidden: '' },
        workflowDetail(wf));

      row.addEventListener('click', () => {
        const expanded = detailRow.hidden;
        detailRow.hidden = !expanded;
        toggle.setAttribute('aria-expanded', String(expanded));
      });

      tbody.append(row, detailRow);
    });

    document.getElementById('workflows-table').append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Measured workflows with tiered results'),
        thead, tbody));

    document.getElementById('workflows-footnotes').append(
      el('li', null,
        'Fully-loaded spend = metered inference + seat-license allocation attributable to the workflow over the window. Source: provider admin APIs and invoices; metadata only.'),
      el('li', null,
        `Percentile within peer set “${bench.peer_set_label}” (n = ${integer.format(bench.n)}); “${bench.disclosure}.” The multiple compares baseline cost per output to window cost per output; values below 1.00× indicate a worsening vs. baseline.`),
      el('li', null,
        'Every Tier 3 value is an interval bracketing the attribution method applied conservatively vs. neutrally (Methodology §3); a single-point score is not offered. Methods and assumptions are listed in each row’s expanded detail.'),
      el('li', null,
        'Weekly cost per output over the final 13 weeks of the window; Δ compares week 13 to week 1.'),
    );
  }

  function renderUnvalued(data) {
    const total = data.unvalued.reduce((sum, u) => sum + u.spend_usd, 0);

    const thead = el('thead', null, el('tr', null,
      el('th', { scope: 'col' }, 'Workflow'),
      el('th', { scope: 'col' }, 'Team'),
      el('th', { scope: 'col' }, 'Reason'),
      el('th', { scope: 'col', class: 'num' }, 'Spend (USD, window)'),
    ));

    const tbody = el('tbody', null, ...data.unvalued.map((u) =>
      el('tr', null,
        el('th', { scope: 'row' }, u.name),
        el('td', null, u.team),
        el('td', null, u.reason, u.note ? el('span', { class: 'cell-sub' }, u.note) : null),
        el('td', { class: 'num' }, usdWhole.format(u.spend_usd)))));

    const tfoot = el('tfoot', null, el('tr', null,
      el('td', { colspan: '3' }, 'Spend on unvalued workflows — no ratio offered'),
      el('td', { class: 'num' }, usdWhole.format(total))));

    document.getElementById('unvalued-table').append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Unvalued workflow spend'),
        thead, tbody, tfoot));
  }

  function render(data) {
    fillAll('.js-demo-notice', data.meta.demo_notice);
    fillAll('.js-methodology-version', data.meta.methodology_version);
    renderEngagementHead(data);
    renderStats(data);
    renderWeeklySpend(data);
    renderUsageMix(data);
    renderPrograms(data);
    renderTopSeats(data);
    renderComposition(data);
    renderRatioExplainer(data);
    renderWasteLedger(data);
    renderWorkflows(data);
    renderUnvalued(data);
  }

  function showLoadError(message) {
    const box = document.getElementById('load-error');
    box.textContent = message;
    box.hidden = false;
  }

  fetch('data/firm_data.json')
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then(render)
    .catch(() => {
      showLoadError(
        'Could not load data/firm_data.json. Serve the demo/ directory over HTTP (for example: python3 -m http.server) and reload — browsers block local file fetches.');
    });
})();
