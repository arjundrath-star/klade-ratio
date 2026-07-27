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

  // View state. Everything recomputes in memory from the loaded data file.
  const LAST_N_WEEKS = 4;
  const state = {
    data: null,
    windowMode: 'full', // 'full' | 'last4'
    openWorkflows: new Set(),
    openPrograms: new Set(),
    sorts: {}, // tableKey -> { key, dir }
  };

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

  function weekEndISO(startIso, index) {
    const d = new Date(`${startIso}T00:00:00Z`);
    d.setUTCDate(d.getUTCDate() + index * 7 + 6);
    return d.toISOString().slice(0, 10);
  }

  function periodLabel(period) {
    return period === 'quarterly' ? 'per quarter' : period;
  }

  function sum(values) {
    return values.reduce((total, v) => total + v, 0);
  }

  function lastN(values) {
    return values.slice(-LAST_N_WEEKS);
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

  /* ---------- Shared tooltip (one element, hover + keyboard focus) ---------- */

  const tip = el('div', { class: 'tip', role: 'tooltip', hidden: '' });
  document.body.append(tip);

  function showTip(target, lines) {
    tip.textContent = '';
    lines.forEach((line, index) => {
      tip.append(el('span', { class: `tip-line${line.strong ? ' tip-strong' : ''}${line.red ? ' tip-red' : ''}` }, line.text));
      void index;
    });
    tip.hidden = false;
    const r = target.getBoundingClientRect();
    const tipRect = tip.getBoundingClientRect();
    let left = r.left + r.width / 2 - tipRect.width / 2 + window.scrollX;
    left = Math.max(8, Math.min(left, window.scrollX + document.documentElement.clientWidth - tipRect.width - 8));
    let top = r.top + window.scrollY - tipRect.height - 8;
    if (top < window.scrollY + 4) top = r.bottom + window.scrollY + 8;
    tip.style.left = `${left.toFixed(0)}px`;
    tip.style.top = `${top.toFixed(0)}px`;
  }

  function hideTip() {
    tip.hidden = true;
  }

  function attachTip(target, linesFn) {
    target.addEventListener('mouseenter', () => showTip(target, linesFn()));
    target.addEventListener('mouseleave', hideTip);
    target.addEventListener('focus', () => showTip(target, linesFn()));
    target.addEventListener('blur', hideTip);
  }

  document.addEventListener('scroll', hideTip, { passive: true });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') hideTip();
  });

  /* ---------- CSV export (built client-side from the loaded JSON) ---------- */

  function csvCell(value) {
    const s = String(value == null ? '' : value);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }

  function downloadCSV(filename, header, rows) {
    const csv = [header, ...rows].map((r) => r.map(csvCell).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
    const a = el('a', { href: url, download: filename });
    document.body.append(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function addExport(sectionId, filename, buildFn) {
    const head = document.querySelector(`#${sectionId} .panel-head`);
    if (!head) return;
    const btn = el('button', { class: 'csv-btn', type: 'button' }, 'Export CSV');
    btn.addEventListener('click', () => {
      const { header, rows } = buildFn();
      downloadCSV(filename, header, rows);
    });
    head.append(btn);
  }

  /* ---------- Sortable table headers ---------- */

  // c.numeric drives the default sort direction; c.numClass drives the .num alignment class
  // so text columns that sort numerically keep their current left alignment.
  function sortableHeader(tableKey, columns, onSort) {
    return el('thead', null, el('tr', null, ...columns.map((c) => {
      const th = el('th', { scope: 'col', class: c.numClass ? 'num' : '' });
      if (c.extraClass) th.className = `${th.className} ${c.extraClass}`.trim();
      if (!c.sortKey) {
        th.append(...c.content());
        return th;
      }
      const active = state.sorts[tableKey] && state.sorts[tableKey].key === c.sortKey
        ? state.sorts[tableKey] : null;
      if (active) th.setAttribute('aria-sort', active.dir === 'asc' ? 'ascending' : 'descending');
      const btn = el('button', { class: 'sort-btn', type: 'button' }, ...c.content(),
        el('span', { class: 'sort-mark', 'aria-hidden': 'true' },
          active ? (active.dir === 'asc' ? '▲' : '▼') : ''));
      btn.addEventListener('click', () => {
        const current = state.sorts[tableKey];
        const dir = current && current.key === c.sortKey && current.dir === (c.numeric ? 'desc' : 'asc')
          ? (c.numeric ? 'asc' : 'desc')
          : (c.numeric ? 'desc' : 'asc');
        state.sorts[tableKey] = { key: c.sortKey, dir };
        onSort();
      });
      th.append(btn);
      return th;
    })));
  }

  function applySort(tableKey, rows, accessors) {
    const sort = state.sorts[tableKey];
    if (!sort) return rows;
    const accessor = accessors[sort.key];
    const sorted = [...rows].sort((a, b) => {
      const va = accessor(a);
      const vb = accessor(b);
      const cmp = typeof va === 'number' ? va - vb : String(va).localeCompare(String(vb));
      return sort.dir === 'asc' ? cmp : -cmp;
    });
    return sorted;
  }

  /* ---------- Window (period) helpers ---------- */

  function isLast4() {
    return state.windowMode === 'last4';
  }

  function periodWeekIndices(weekCount) {
    const start = isLast4() ? weekCount - LAST_N_WEEKS : 0;
    return { start, end: weekCount };
  }

  function periodDates(data) {
    const weekCount = data.spend_summary.weekly_spend.weeks.length;
    const { start } = periodWeekIndices(weekCount);
    return {
      start: weekStartISO(data.meta.window.start, start),
      end: data.meta.window.end,
    };
  }

  function periodShort(data) {
    if (!isLast4()) return `${data.meta.window.days}-day window`;
    const p = periodDates(data);
    return `last 4 weeks (${fmtDate(p.start)} – ${fmtDate(p.end)})`;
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

  /* ---------- Window control ---------- */

  function renderWindowControl() {
    const wrap = document.getElementById('window-control');
    wrap.textContent = '';
    wrap.append(
      el('span', { class: 'window-label', id: 'window-label' }, 'Analysis window'),
      ...[['full', 'Full window'], ['last4', 'Last 4 weeks']].map(([mode, label]) => {
        const btn = el('button', {
          class: `win-btn${state.windowMode === mode ? ' active' : ''}`,
          type: 'button',
          'aria-pressed': String(state.windowMode === mode),
        }, label);
        btn.addEventListener('click', () => {
          if (state.windowMode === mode) return;
          state.windowMode = mode;
          renderWindowControl();
          renderStats(state.data);
          renderWeeklySpend(state.data);
          renderUsageMix(state.data);
          renderPrograms(state.data);
        });
        return btn;
      }),
      el('span', { class: 'window-note' },
        'Recomputed in the browser from the weekly splits in the data file. Waste findings, ratios, and benchmarks are stated at window level.'));
  }

  function stat(label, value, sub, opts) {
    const valueEl = el('p', { class: `stat-value${opts && opts.red ? ' neg' : ''}` }, value);
    const subEl = el('p', { class: 'stat-sub' }, sub);
    if (opts && opts.marker) subEl.append(' ', footnote(opts.marker));
    return el('div', { class: 'stat' }, el('p', { class: 'stat-label' }, label), valueEl, subEl);
  }

  function renderStats(data) {
    const weeks = data.spend_summary.weekly_spend.weeks;
    const total = data.spend_summary.total_usd;
    const wasteTotal = data.waste_findings.reduce((s, f) => s + f.amount_usd, 0);
    const unvaluedTotal = data.unvalued.reduce((s, u) => s + u.spend_usd, 0);
    const measured = data.workflows.length;
    const mapped = measured + data.unvalued.length;
    const bench = data.benchmark;

    const grid = document.getElementById('stat-grid');
    grid.textContent = '';

    let spendStat;
    let wasteStat;
    if (isLast4()) {
      const periodTotal = sum(lastN(weeks));
      const p = periodDates(data);
      spendStat = stat(
        'Fully-loaded AI spend',
        usdWhole.format(periodTotal),
        `USD · last 4 weeks (${fmtDate(p.start)} – ${fmtDate(p.end)}) · metered inference + seat licenses`,
        { marker: '1' },
      );
      const oneTime = data.waste_findings.filter((f) => f.period === 'one-time');
      const oneTimeTotal = oneTime.reduce((s, f) => s + f.amount_usd, 0);
      wasteStat = stat(
        'Tier 1 waste, events in period',
        usdWhole.format(oneTimeTotal),
        `${oneTime.map((f) => f.type.toLowerCase()).join(', ')} · rate-based findings are stated per quarter · see ledger`,
        { red: true },
      );
    } else {
      const wastePct = ((wasteTotal / total) * 100).toFixed(1);
      spendStat = stat(
        'Fully-loaded AI spend',
        usdWhole.format(total),
        `USD · ${data.meta.window.days}-day window · metered inference + seat licenses`,
        { marker: '1' },
      );
      wasteStat = stat(
        'Tier 1 hard waste identified',
        usdWhole.format(wasteTotal),
        `${wastePct}% of fully-loaded spend · measured, not modeled`,
        { red: true },
      );
    }

    grid.append(
      spendStat,
      wasteStat,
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

    const notes = document.getElementById('overview-footnotes');
    if (!notes.childElementCount) {
      notes.append(
        el('li', null,
          'Sourced from provider admin APIs and invoices — per-user tokens, costs, and model tiers; ' +
          `metadata only. Excludes ${usdWhole.format(unvaluedTotal)} of spend on unvalued workflows, reported separately below.`),
      );
    }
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
    const { start: periodStart } = periodWeekIndices(weeks.length);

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
      const weekStart = weekStartISO(data.meta.window.start, i);
      const weekEnd = weekEndISO(data.meta.window.start, i);
      const delta = i > 0 ? v - weeks[i - 1] : null;
      const label = `Week ${i + 1}, ${fmtDate(weekStart, true)} to ${fmtDate(weekEnd, true)}: ${usdWhole.format(v)}` +
        (delta === null ? '' : `, ${delta >= 0 ? 'up' : 'down'} ${usdWhole.format(Math.abs(delta))} vs prior week`) +
        (i === ann.week_index ? `. ${ann.label}, +${usdWhole.format(ann.amount_usd)}` : '');
      const bar = svgEl('path', {
        class: `bar${i < periodStart ? ' dim' : ''}`,
        d: barPath(left + i * slot + 1, y(v), slot - 2, base, 2),
        tabindex: '0',
        role: 'img',
        'aria-label': label,
      });
      attachTip(bar, () => {
        const lines = [
          { text: `Week ${i + 1} · ${fmtDate(weekStart)} – ${fmtDate(weekEnd)}` },
          { text: usdWhole.format(v), strong: true },
        ];
        if (delta !== null) {
          const sign = delta >= 0 ? '+' : '−';
          lines.push({ text: `${sign}${usdWhole.format(Math.abs(delta))} vs prior week` });
        }
        if (i === ann.week_index) {
          lines.push({ text: `${ann.label} · +${usdWhole.format(ann.amount_usd)}`, red: true });
        }
        return lines;
      });
      svg.append(bar);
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

    const holder = document.getElementById('weekly-chart');
    holder.textContent = '';
    holder.append(svg);
  }

  function renderUsageMix(data) {
    const ut = data.spend_summary.usage_types;
    const wrap = document.getElementById('usage-mix');
    wrap.textContent = '';

    const rows = ut.rows.map((r) => ({
      ...r,
      period_usd: r.weekly_usd && isLast4() ? sum(lastN(r.weekly_usd)) : r.usd,
    }));
    const total = sum(rows.map((r) => r.period_usd));
    const max = Math.max(...rows.map((r) => r.period_usd));

    document.getElementById('mix-basis').textContent = isLast4()
      ? `metered inference USD, ${periodShort(data)}`
      : ut.basis;

    rows.forEach((r, index) => {
      // Left end stays square: the small rect covers the rx rounding on that side.
      const share = (r.period_usd / total) * 100;
      const bar = svgEl('svg', {
        class: `mix-bar mix-c${index}`, height: 11, tabindex: '0', role: 'img',
        'aria-label': `${r.type}: ${usdWhole.format(r.period_usd)}, ${share.toFixed(1)}% of metered inference`,
      },
        svgEl('rect', { width: '100%', height: 11, rx: 2 }),
        svgEl('rect', { width: 3, height: 11 }));
      bar.style.width = `${((r.period_usd / max) * 100).toFixed(1)}%`;

      attachTip(bar, () => [
        { text: r.type },
        { text: usdWhole.format(r.period_usd), strong: true },
        { text: `${share.toFixed(1)}% of metered inference · ${periodShort(data)}` },
      ]);

      wrap.append(el('div', { class: 'mix-row' },
        el('div', null,
          el('p', { class: 'mix-type' }, r.type),
          el('p', { class: 'mix-desc' }, r.desc)),
        el('div', null, bar),
        el('div', { class: 'mix-value' }, usdWhole.format(r.period_usd),
          el('span', { class: 'cell-sub' }, `${share.toFixed(1)}% of metered`))));
    });
  }

  /* ---------- Programs table: sortable, window-aware, with drill-ins ---------- */

  function programMiniTrend(row, data) {
    const weekly = row.weekly_usd;
    const ann = data.spend_summary.weekly_spend.annotation;
    const linked = row.waste_finding_ids || [];
    const w = 260;
    const h = 46;
    const base = 40;
    const max = Math.max(...weekly);
    const slot = w / weekly.length;
    const svg = svgEl('svg', {
      class: 'prog-trend', viewBox: `0 0 ${w} ${h}`, role: 'img',
      'aria-label': `Weekly spend, ${weekly.length} weeks: ${usdWhole.format(weekly[0])} in week 1 to ${usdWhole.format(weekly[weekly.length - 1])} in week ${weekly.length}; peak ${usdWhole.format(max)}`,
    });
    weekly.forEach((v, i) => {
      const barH = Math.max(1.5, (v / max) * (base - 4));
      const spike = linked.includes('wf-002') && i === ann.week_index;
      svg.append(svgEl('rect', {
        class: `prog-trend-bar${spike ? ' spike' : ''}`,
        x: (i * slot + 1).toFixed(1),
        y: (base - barH).toFixed(1),
        width: (slot - 2).toFixed(1),
        height: barH.toFixed(1),
      }));
    });
    svg.append(svgEl('line', { class: 'base-line', x1: 0, x2: w, y1: base, y2: base }));
    return svg;
  }

  function programDetail(row, data) {
    const weekly = row.weekly_usd;
    const weeks = data.spend_summary.weekly_spend.weeks;
    const peakIdx = weekly.indexOf(Math.max(...weekly));
    const provider = data.spend_summary.by_provider.find((p) => p.provider === row.program);

    const spendPairs = [
      ['Average per week', usdWhole.format(sum(weekly) / weekly.length)],
      ['Peak week', `${usdWhole.format(weekly[peakIdx])} · wk ${peakIdx + 1}, ${fmtDate(weekStartISO(data.meta.window.start, peakIdx))}`],
      ['Last 4 weeks', usdWhole.format(sum(lastN(weekly)))],
      ['Share of window spend', `${((row.usd / data.spend_summary.total_usd) * 100).toFixed(1)}%`],
    ];
    if (provider && provider.seats_usd > 0) {
      spendPairs.push(['Seat licenses included', `${usdWhole.format(provider.seats_usd)} of ${usdWhole.format(row.usd)}`]);
    }

    const trendBlock = el('div', { class: 'detail-block' },
      el('h4', null, 'Weekly spend, window'),
      programMiniTrend(row, data),
      kv(spendPairs));

    const factsBlock = el('div', { class: 'detail-block' },
      el('h4', null, 'Program facts'),
      kv([
        ['Type', row.type],
        ['Owner', row.owner],
        ['Keys', integer.format(row.keys)],
      ]),
      row.note ? el('p', { class: 'detail-note' }, `Note: ${row.note}`) : null);

    const linked = (row.waste_finding_ids || [])
      .map((id) => data.waste_findings.find((f) => f.id === id))
      .filter(Boolean);
    const wasteBlock = el('div', { class: 'detail-block' },
      el('h4', null, 'Waste ledger findings'),
      linked.length
        ? el('ul', null, ...linked.map((f) => el('li', null,
            el('span', { class: 'waste-amount' }, usdWhole.format(f.amount_usd)),
            ` · ${f.type}, ${periodLabel(f.period)}. `,
            el('a', { href: '#waste' }, 'See ledger'))))
        : el('p', { class: 'detail-note' }, 'No ledger findings reference this program.'));

    const cell = el('td', { colspan: '6' },
      el('div', { class: 'detail-grid' }, trendBlock, factsBlock, wasteBlock));
    return cell;
  }

  function renderPrograms(data) {
    const holder = document.getElementById('programs-table');
    holder.textContent = '';

    document.querySelector('#programs .panel-basis').textContent = isLast4()
      ? `USD, ${periodShort(data)} · reconciled to the weekly splits`
      : 'USD, window · reconciled to the fully-loaded total';

    const weeks = data.spend_summary.weekly_spend.weeks;
    const periodTotal = isLast4() ? sum(lastN(weeks)) : data.spend_summary.total_usd;

    const baseRows = [...data.spend_summary.by_program].sort((a, b) => b.usd - a.usd);
    const models = baseRows.map((r) => ({
      row: r,
      period_usd: r.weekly_usd && isLast4() ? sum(lastN(r.weekly_usd)) : r.usd,
    }));

    const sorted = applySort('programs', models, {
      program: (m) => m.row.program,
      type: (m) => m.row.type,
      owner: (m) => m.row.owner,
      keys: (m) => m.row.keys,
      usd: (m) => m.period_usd,
      share: (m) => m.period_usd,
    });

    const thead = sortableHeader('programs', [
      { sortKey: 'program', content: () => ['Program'] },
      { sortKey: 'type', content: () => ['Type'] },
      { sortKey: 'owner', content: () => ['Owner'] },
      { sortKey: 'keys', numeric: true, numClass: true, content: () => ['Keys'] },
      { sortKey: 'usd', numeric: true, numClass: true, content: () => [isLast4() ? 'Spend (USD, last 4 wk)' : 'Spend (USD, window)'] },
      { sortKey: 'share', numeric: true, numClass: true, content: () => ['Share'] },
    ], () => renderPrograms(data));

    const tbody = el('tbody');
    sorted.forEach((m) => {
      const r = m.row;
      const share = (m.period_usd / periodTotal) * 100;
      const shareBar = el('span', { class: 'share-bar', 'aria-hidden': 'true' });
      shareBar.style.width = `${Math.max(2, share * 0.6).toFixed(1)}px`;

      const detailId = `program-detail-${r.program.replace(/[^a-z0-9]+/gi, '-').toLowerCase()}`;
      const isOpen = state.openPrograms.has(r.program);
      const toggle = el('button', {
        class: 'row-toggle', type: 'button',
        'aria-expanded': String(isOpen), 'aria-controls': detailId,
      }, r.program);

      const rowEl = el('tr', { class: 'wf-row' },
        el('th', { scope: 'row' }, toggle,
          r.note ? el('span', { class: 'cell-sub program-note' }, r.note) : null),
        el('td', null, r.type),
        el('td', null, r.owner),
        el('td', { class: 'num' }, integer.format(r.keys)),
        el('td', { class: 'num' }, usdWhole.format(m.period_usd)),
        el('td', { class: 'num share-cell' }, shareBar, `${share.toFixed(1)}%`));

      const detailRow = el('tr', { class: 'wf-detail', id: detailId }, programDetail(r, data));
      if (!isOpen) detailRow.hidden = true;

      rowEl.addEventListener('click', () => {
        const nowOpen = detailRow.hidden;
        detailRow.hidden = !nowOpen;
        toggle.setAttribute('aria-expanded', String(nowOpen));
        if (nowOpen) state.openPrograms.add(r.program);
        else state.openPrograms.delete(r.program);
      });

      tbody.append(rowEl, detailRow);
    });

    const tfoot = el('tfoot', null, el('tr', null,
      el('td', { colspan: '4' },
        isLast4() ? 'Fully-loaded AI spend, last 4 weeks' : 'Fully-loaded AI spend — window'),
      el('td', { class: 'num' }, usdWhole.format(periodTotal)),
      el('td', { class: 'num' }, '100%')));

    holder.append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Spend by subscription and API key'),
        thead, tbody, tfoot));
  }

  /* ---------- Top seats: sortable ---------- */

  function renderTopSeats(data) {
    const ts = data.spend_summary.top_seats;
    document.getElementById('people-basis').textContent =
      `Median active seat: ${usdWhole.format(ts.median_seat_usd)} / window`;

    const holder = document.getElementById('seats-table');
    holder.textContent = '';

    const sorted = applySort('seats', ts.rows, {
      name: (r) => r.name,
      program: (r) => r.top_program,
      usd: (r) => r.usd,
      wow: (r) => r.wow_pct,
    });

    const thead = sortableHeader('seats', [
      { sortKey: 'name', content: () => ['Person'] },
      { sortKey: 'program', content: () => ['Top program'] },
      { sortKey: 'usd', numeric: true, numClass: true, content: () => ['Window spend (USD)'] },
      { sortKey: 'wow', numeric: true, numClass: true, content: () => [
        el('abbr', { title: 'Week-over-week change in spend' }, 'WoW')] },
    ], () => renderTopSeats(data));

    // Spend movement is not judged: WoW deltas render in plain ink, signed, uncolored.
    const signed = (p) => (p > 0 ? `+${p}%` : p < 0 ? `−${Math.abs(p)}%` : '0%');

    const tbody = el('tbody', null, ...sorted.map((r) =>
      el('tr', null,
        el('th', { scope: 'row', class: 'seat-name' }, r.name,
          el('span', { class: 'cell-sub' }, `${r.title} · ${r.team}`)),
        el('td', null, r.top_program),
        el('td', { class: 'num' }, usdWhole.format(r.usd)),
        el('td', { class: 'num' }, signed(r.wow_pct)))));

    holder.append(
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
    const unvaluedTotal = data.unvalued.reduce((s, u) => s + u.spend_usd, 0);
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
    const total = findings.reduce((s, f) => s + f.amount_usd, 0);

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
    const holder = document.getElementById('workflows-table');
    holder.textContent = '';

    const sorted = applySort('workflows', data.workflows, {
      name: (w) => w.name,
      output: (w) => w.window_output_count,
      spend: (w) => w.spend.fully_loaded_usd,
      cpo: (w) => w.tier2.cost_per_output_usd,
      tier1: (w) => w.tier1_waste_usd,
      tier2: (w) => w.tier2.benchmark_percentile,
      tier3: (w) => (w.tier3.priced ? w.tier3.ratio_low : -1),
      trend: (w) => {
        const t = w.trend_weekly_cost_per_output;
        return (t[t.length - 1] - t[0]) / t[0];
      },
    });

    const thead = sortableHeader('workflows', [
      { sortKey: 'name', content: () => ['Workflow'] },
      { sortKey: 'output', numeric: true, numClass: true, content: () => ['Output — window'] },
      { sortKey: 'spend', numeric: true, numClass: true, content: () => ['Fully-loaded spend (USD) ', footnote('1')] },
      { sortKey: 'cpo', numeric: true, numClass: true, content: () => ['Cost per output (USD)'] },
      { sortKey: 'tier1', numeric: true, numClass: true, extraClass: 'tier-col', content: () => ['Tier 1 · hard waste'] },
      { sortKey: 'tier2', numeric: true, extraClass: 'tier-col', content: () => ['Tier 2 · vs benchmark ', footnote('2')] },
      { sortKey: 'tier3', numeric: true, extraClass: 'tier-col', content: () => ['Tier 3 · Klade Ratio ', footnote('3')] },
      { sortKey: 'trend', numeric: true, content: () => ['Cost per output, 13 wk ', footnote('4')] },
    ], () => renderWorkflows(data));

    const tbody = el('tbody');
    sorted.forEach((wf) => {
      const detailId = `wf-detail-${wf.id}`;
      const isOpen = state.openWorkflows.has(wf.id);

      const toggle = el('button', {
        class: 'row-toggle', type: 'button',
        'aria-expanded': String(isOpen), 'aria-controls': detailId,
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
      const detailRow = el('tr', { class: 'wf-detail', id: detailId },
        workflowDetail(wf));
      if (!isOpen) detailRow.hidden = true;

      row.addEventListener('click', () => {
        const nowOpen = detailRow.hidden;
        detailRow.hidden = !nowOpen;
        toggle.setAttribute('aria-expanded', String(nowOpen));
        if (nowOpen) state.openWorkflows.add(wf.id);
        else state.openWorkflows.delete(wf.id);
      });

      tbody.append(row, detailRow);
    });

    holder.append(
      el('table', null,
        el('caption', { class: 'visually-hidden' }, 'Measured workflows with tiered results'),
        thead, tbody));

    const notes = document.getElementById('workflows-footnotes');
    if (!notes.childElementCount) {
      notes.append(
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
  }

  function renderUnvalued(data) {
    const total = data.unvalued.reduce((s, u) => s + u.spend_usd, 0);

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

  /* ---------- CSV exports, one per data panel ---------- */

  function registerExports(data) {
    const meta = data.meta;
    const weeks = data.spend_summary.weekly_spend.weeks;
    const weekHeaders = weeks.map((_, i) => `wk${i + 1}_usd`);

    addExport('spend', 'klade-weekly-spend.csv', () => ({
      header: ['week', 'week_start', 'fully_loaded_usd'],
      rows: weeks.map((v, i) => [i + 1, weekStartISO(meta.window.start, i), v.toFixed(2)]),
    }));

    addExport('mix', 'klade-usage-mix.csv', () => ({
      header: ['type', 'description', 'window_usd', ...weekHeaders],
      rows: data.spend_summary.usage_types.rows.map((r) => [
        r.type, r.desc, r.usd.toFixed(2), ...(r.weekly_usd || []).map((v) => v.toFixed(2)),
      ]),
    }));

    addExport('programs', 'klade-programs.csv', () => ({
      header: ['program', 'type', 'owner', 'keys', 'window_usd', ...weekHeaders],
      rows: data.spend_summary.by_program.map((r) => [
        r.program, r.type, r.owner, r.keys, r.usd.toFixed(2),
        ...(r.weekly_usd || []).map((v) => v.toFixed(2)),
      ]),
    }));

    addExport('people', 'klade-top-seats.csv', () => ({
      header: ['name', 'title', 'team', 'top_program', 'window_usd', 'wow_pct'],
      rows: data.spend_summary.top_seats.rows.map((r) => [
        r.name, r.title, r.team, r.top_program, r.usd.toFixed(2), r.wow_pct,
      ]),
    }));

    addExport('waste', 'klade-waste-ledger.csv', () => {
      const names = new Map(data.workflows.map((w) => [w.id, w.name]));
      return {
        header: ['finding', 'workflow', 'description', 'status', 'period', 'amount_usd'],
        rows: data.waste_findings.map((f) => [
          f.type,
          f.workflow_id ? names.get(f.workflow_id) || f.workflow_id : 'Firm-wide',
          f.description, f.status, f.period, f.amount_usd.toFixed(2),
        ]),
      };
    });

    addExport('workflows', 'klade-workflows.csv', () => ({
      header: ['workflow', 'team', 'system_of_record', 'window_output', 'output_unit',
        'fully_loaded_usd', 'cost_per_output_usd', 'tier1_waste_usd',
        'tier2_percentile', 'tier2_vs_baseline_multiple',
        'tier3_ratio_low', 'tier3_ratio_high', 'tier3_attribution'],
      rows: data.workflows.map((w) => [
        w.name, w.team, w.system_of_record, w.window_output_count, w.output_unit,
        w.spend.fully_loaded_usd.toFixed(2), w.tier2.cost_per_output_usd.toFixed(2),
        w.tier1_waste_usd.toFixed(2),
        w.tier2.benchmark_percentile, w.tier2.vs_baseline_multiple.toFixed(2),
        w.tier3.priced ? w.tier3.ratio_low.toFixed(1) : '',
        w.tier3.priced ? w.tier3.ratio_high.toFixed(1) : '',
        w.tier3.priced ? w.tier3.attribution_method : 'not priced',
      ]),
    }));

    addExport('unvalued', 'klade-unvalued.csv', () => ({
      header: ['workflow', 'team', 'reason', 'window_usd'],
      rows: data.unvalued.map((u) => [u.name, u.team, u.reason, u.spend_usd.toFixed(2)]),
    }));
  }

  function render(data) {
    state.data = data;
    fillAll('.js-demo-notice', data.meta.demo_notice);
    fillAll('.js-methodology-version', data.meta.methodology_version);
    const refreshed = document.getElementById('last-refreshed');
    if (refreshed && data.meta.as_of) {
      refreshed.textContent = `Last data refresh: ${fmtDate(data.meta.as_of, true)}.`;
    }
    renderEngagementHead(data);
    renderWindowControl();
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
    registerExports(data);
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
