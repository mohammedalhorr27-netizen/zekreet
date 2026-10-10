// ================= progress: stats, charts, sessions, history (per climber) =================
// Charts are plain SVG, drawn from the logbook each render. Tap (or hover, or focus) a mark to read its value
// in the line under the chart; every chart also opens as a table.
const dOf = s => new Date(s + 'T12:00:00');
const ymd = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const monKey = s => s.slice(0, 7);
function weekStart(s) { const d = dOf(s), wd = (d.getDay() + 6) % 7; d.setDate(d.getDate() - wd); return ymd(d); } // Monday
const shortDay = s => { const d = dOf(s); return d.getDate() + ' ' + monthShort(d.getMonth()); };
// whole-number axis for counts: a step of 1, 2, 5, 10, 20, 50… with at most five steps
function countAxis(v) { let step = 1; for (const s of [1, 2, 5, 10, 20, 50, 100, 200, 500]) { step = s; if (Math.ceil(v / s) <= 5) break; } const max = Math.max(step, Math.ceil(v / step) * step); return { max, step }; }
// a bar with a 4 px rounded data end and a square base
function barPath(x, y, w, h, r = 4, horizontal = false) {
  if (h <= 0 || w <= 0) return '';
  if (horizontal) { r = Math.min(r, w, h / 2); return `M${x} ${y}H${x + w - r}Q${x + w} ${y} ${x + w} ${y + r}V${y + h - r}Q${x + w} ${y + h} ${x + w - r} ${y + h}H${x}Z`; }
  r = Math.min(r, h, w / 2);
  return `M${x} ${y + h}V${y + r}Q${x} ${y} ${x + r} ${y}H${x + w - r}Q${x + w} ${y} ${x + w} ${y + r}V${y + h}Z`;
}
const tipAttr = tip => `data-tip="${esc(tip)}" tabindex="0" role="img" aria-label="${esc(tip)}"`;

// ---- chart 1: hardest send each month (line) ----
function chartHardest(rows) {
  const now = new Date(), months = [];
  for (let k = 11; k >= 0; k--) { const d = new Date(now.getFullYear(), now.getMonth() - k, 15); months.push(ymd(d).slice(0, 7)); }
  const by = new Map(months.map(m => [m, { m, hard: null, n: 0 }]));
  for (const r of rows) if (r.p && (r.e.sent || r.e.flash)) { const b = by.get(monKey(r.e.date)); if (b) { b.n++; const g = gradeOf(r.p); b.hard = b.hard == null ? g : Math.max(b.hard, g); } }
  const pts = [...by.values()], have = pts.filter(b => b.hard != null);
  if (!have.length) return null;
  const W = 360, H = 176, L = 36, R = 16, T = 18, B = 26, pw = W - L - R, ph = H - T - B;
  const lo = Math.max(0, Math.min(...have.map(b => b.hard)) - 1), hi = Math.max(lo + 3, Math.max(...have.map(b => b.hard)) + 1);
  const X = i => L + (i + 0.5) * pw / 12, Y = g => T + ph - (g - lo) / (hi - lo) * ph;
  const step = hi - lo > 8 ? 2 : 1;
  let grid = ''; for (let g = lo; g <= hi; g += step) grid += `<line x1="${L}" x2="${W - R}" y1="${Y(g)}" y2="${Y(g)}" class="cg"/><text x="${L - 6}" y="${Y(g) + 3.5}" class="ct" text-anchor="end">V${g}</text>`;
  let xl = ''; pts.forEach((b, i) => { if (i % 2 === 1 || i === 11) xl += `<text x="${X(i)}" y="${H - 8}" class="ct" text-anchor="middle">${monthShort(+b.m.slice(5) - 1)}</text>`; });
  let path = '', open = false; // the line breaks across months with no sends
  pts.forEach((b, i) => { if (b.hard == null) { open = false; return; } path += (open ? 'L' : 'M') + X(i) + ' ' + Y(b.hard); open = true; });
  const peak = Math.max(...have.map(b => b.hard)), lastI = pts.map(b => b.hard != null).lastIndexOf(true);
  let dots = '', labels = '';
  pts.forEach((b, i) => {
    if (b.hard == null) return;
    const tip = t('{month} {year}: hardest send V{g}, {sends}', { month: monthShort(+b.m.slice(5) - 1), year: b.m.slice(0, 4), g: b.hard, sends: tp('{n} send|{n} sends', b.n) });
    dots += `<g class="hit" ${tipAttr(tip)}><rect x="${X(i) - pw / 24}" y="${T}" width="${pw / 12}" height="${ph}" fill="transparent"/><circle cx="${X(i)}" cy="${Y(b.hard)}" r="4.5" class="cdot"/></g>`;
  });
  const peakI = pts.findIndex(b => b.hard === peak);
  labels += `<text x="${X(lastI)}" y="${Y(pts[lastI].hard) - 10}" class="cv" text-anchor="middle">V${pts[lastI].hard}</text>`;
  if (peakI !== lastI) labels += `<text x="${X(peakI)}" y="${Y(peak) - 10}" class="cv" text-anchor="middle">V${peak}</text>`;
  const table = `<table class="ctable"><tr><th>${t('Month')}</th><th>${t('Hardest')}</th><th>${t('Sends')}</th></tr>${pts.slice().reverse().map(b => `<tr><td>${monthShort(+b.m.slice(5) - 1)} ${b.m.slice(0, 4)}</td><td>${b.hard == null ? '–' : 'V' + b.hard}</td><td>${b.n}</td></tr>`).join('')}</table>`;
  return chartCard(t('Hardest send each month'), t('Last 12 months, any angle'),
    `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Hardest send each month')}">${grid}<line x1="${L}" x2="${W - R}" y1="${T + ph}" y2="${T + ph}" class="ca"/>${xl}<path d="${path}" class="cline"/>${dots}${labels}</svg>`, table);
}

// ---- chart 2: tries and sends per week (grouped columns) ----
function chartWeekly(rows) {
  const weeks = [], ws = weekStart(today());
  for (let k = 11; k >= 0; k--) { const d = dOf(ws); d.setDate(d.getDate() - 7 * k); weeks.push(ymd(d)); }
  const by = new Map(weeks.map(w => [w, { w, tries: 0, sends: 0 }]));
  for (const r of rows) { const b = by.get(weekStart(r.e.date)); if (!b) continue; b.tries += r.e.tries || 0; if (r.e.sent || r.e.flash) b.sends++; }
  const pts = [...by.values()];
  if (!pts.some(b => b.tries)) return null;
  const W = 360, H = 176, L = 30, R = 10, T = 14, B = 26, pw = W - L - R, ph = H - T - B;
  const ax = countAxis(Math.max(...pts.map(b => b.tries))), max = ax.max, Y = v => T + ph - v / max * ph;
  const sw = pw / 12, bw = Math.min(24, (sw - 6) / 2);
  let grid = ''; for (let v = 0; v <= max; v += ax.step) grid += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="cg"/><text x="${L - 6}" y="${Y(v) + 3.5}" class="ct" text-anchor="end">${v}</text>`;
  let bars = '', xl = '';
  pts.forEach((b, i) => {
    const cx = L + (i + 0.5) * sw;
    const tip = t('Week of {day}: {tries}, {sends}', { day: shortDay(b.w), tries: tp('{n} try|{n} tries', b.tries), sends: tp('{n} send|{n} sends', b.sends) });
    bars += `<g class="hit" ${tipAttr(tip)}><rect x="${cx - sw / 2}" y="${T}" width="${sw}" height="${ph}" fill="transparent"/>`
      + `<path d="${barPath(cx - bw - 1, Y(b.tries), bw, T + ph - Y(b.tries))}" class="cbar ctx"/><path d="${barPath(cx + 1, Y(b.sends), bw, T + ph - Y(b.sends))}" class="cbar"/></g>`;
    if (i % 3 === 2) xl += `<text x="${cx}" y="${H - 8}" class="ct" text-anchor="middle">${shortDay(b.w)}</text>`;
  });
  const legend = `<div class="clegend"><span><i class="sw ctx"></i>${t('Tries')}</span><span><i class="sw"></i>${t('Sends')}</span></div>`;
  const table = `<table class="ctable"><tr><th>${t('Week of')}</th><th>${t('Tries')}</th><th>${t('Sends')}</th></tr>${pts.slice().reverse().map(b => `<tr><td>${shortDay(b.w)}</td><td>${b.tries}</td><td>${b.sends}</td></tr>`).join('')}</table>`;
  return chartCard(t('Tries and sends each week'), t('Last 12 weeks, weeks start on Monday'),
    legend + `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Tries and sends each week')}">${grid}${bars}<line x1="${L}" x2="${W - R}" y1="${T + ph}" y2="${T + ph}" class="ca"/>${xl}</svg>`, table);
}

// ---- chart 3: sends by board angle (bars) ----
function chartAngles(rows) {
  const by = new Map();
  for (const r of rows) { const a = r.e.angle; const b = by.get(a) || { a, sends: 0, tries: 0, hard: null }; b.tries += r.e.tries || 0; if ((r.e.sent || r.e.flash) && r.p) { b.sends++; const g = gradeOf(r.p); b.hard = b.hard == null ? g : Math.max(b.hard, g); } by.set(a, b); }
  const pts = [...by.values()].sort((x, y) => x.a - y.a);
  if (!pts.length) return null;
  const W = 360, rowH = 30, L = 40, R = 118, H = pts.length * rowH + 8, pw = W - L - R, max = Math.max(1, ...pts.map(b => b.sends));
  let s = '';
  pts.forEach((b, i) => {
    const y = 4 + i * rowH, w = b.sends / max * pw;
    const tip = b.a + '°: ' + joinList([tp('{n} send|{n} sends', b.sends), b.hard != null ? t('hardest V{g}', { g: b.hard }) : '', tp('{n} try|{n} tries', b.tries)]);
    s += `<g class="hit" ${tipAttr(tip)}><rect x="0" y="${y}" width="${W}" height="${rowH}" fill="transparent"/><text x="${L - 8}" y="${y + rowH / 2 + 4}" class="ct strong" text-anchor="end">${b.a}°</text>`
      + (w > 0 ? `<path d="${barPath(L, y + 7, w, rowH - 14, 4, true)}" class="cbar"/>` : '')
      + `<text x="${L + w + 8}" y="${y + rowH / 2 + 4}" class="cv">${b.sends ? `${b.sends} · V${b.hard}` : t('no sends yet')}</text></g>`;
  });
  s += `<line x1="${L}" x2="${L}" y1="0" y2="${H}" class="ca"/>`;
  const table = `<table class="ctable"><tr><th>${t('Angle')}</th><th>${t('Sends')}</th><th>${t('Hardest')}</th><th>${t('Tries')}</th></tr>${pts.map(b => `<tr><td>${b.a}°</td><td>${b.sends}</td><td>${b.hard == null ? '–' : 'V' + b.hard}</td><td>${b.tries}</td></tr>`).join('')}</table>`;
  return chartCard(t('Sends by board angle'), t('Number of sends and the hardest one at each angle'), `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Sends by board angle')}">${s}</svg>`, table, true);
}
function chartCard(title, sub, body, table, rows) { // rows: the marks are rows (sideways bars) rather than points or columns
  return `<section class="card chart"><h3>${esc(title)}</h3><p class="small muted">${esc(sub)}</p>${body}<p class="ctip small" aria-live="polite">${rows ? t('Tap a row to read it.') : t('Tap a point or bar to read it.')}</p><details><summary class="small">${t('Show as a table')}</summary>${table}</details></section>`;
}
function initChartTips() { // one delegated listener: tap, hover or keyboard focus shows the value under the chart
  const show = e => { const g = e.target.closest && e.target.closest('[data-tip]'); if (!g) return; const c = g.closest('.chart'); if (!c) return;
    c.querySelector('.ctip').textContent = g.dataset.tip; c.querySelectorAll('.hit.on').forEach(x => x.classList.remove('on')); g.classList.add('on'); };
  document.addEventListener('click', show); document.addEventListener('pointerover', e => { if (e.pointerType === 'mouse') show(e); }); document.addEventListener('focusin', show);
}

// ---- the Progress tab ----
function viewProgress() {
  const c = me(), rows = myEntries();
  const who = `<p class="eyebrow">${t('{name} · logbook', { name: esc(cn(c)) })}</p>`;
  if (!rows.length) return `<div class="panel-in">${who}<h1 class="h1">${t('Progress')}</h1><div class="empty"><p>${t('Nothing logged yet. Climb a problem in wall view or open one and tap Log.')}</p><div class="row wrap" style="justify-content:center;gap:8px"><button class="btn primary" data-act="tab" data-tab="train">${ICON.train}${t('Start a session')}</button><button class="btn" data-act="tab" data-tab="climb">${ICON.climb}${t('Find a problem')}</button></div></div></div>`;
  const firstSends = new Map();
  for (const r of rows.slice().sort((a, b) => a.e.date.localeCompare(b.e.date))) if ((r.e.sent || r.e.flash) && r.p && !firstSends.has(r.pid)) firstSends.set(r.pid, r);
  const flashed = pid => logOf(pid).some(e => e.flash);
  const flashes = [...firstSends.keys()].filter(flashed).length;
  const hardest = firstSends.size ? Math.max(...[...firstSends.values()].map(r => gradeOf(r.p))) : null;
  const month = today().slice(0, 7), thisMonth = rows.filter(r => r.e.date.startsWith(month) && (r.e.sent || r.e.flash)).length;
  const sessions = S.sessions.filter(s => s.cid === c.id).slice().reverse();
  // pyramid: one send per problem
  const byG = {}, flG = {};
  for (const [pid, r] of firstSends) { const g = gradeOf(r.p); byG[g] = (byG[g] || 0) + 1; if (flashed(pid)) flG[g] = (flG[g] || 0) + 1; }
  const gs = Object.keys(byG).map(Number), top = gs.length ? Math.max(...gs) : 0, maxN = Math.max(1, ...Object.values(byG));
  let pyr = '';
  for (let g = top; g >= 0; g--) { const n = byG[g] || 0, f = flG[g] || 0; pyr += `<div class="r" ${tipAttr(t('V{g}: {n} sent, {f} flashed', { g, n, f }))}><b>V${g}</b><div class="bar"><i style="width:${n / maxN * 100}%"></i><i class="fl" style="width:${f / maxN * 100}%"></i></div><span class="muted">${n}</span></div>`; }
  // history by day
  const byDay = {};
  for (const r of rows) (byDay[r.e.date] = byDay[r.e.date] || []).push(r);
  const hist = Object.keys(byDay).sort().reverse().slice(0, 45).map(d => `<div class="day">${fmtDate(d)}</div><ul class="loglist">${byDay[d].map(r => `<li><button data-act="open" data-id="${r.pid}" ${r.p ? '' : 'disabled'}><span class="g gnum">${r.p ? 'V' + gradeOf(r.p) : '–'}</span><span><b>${r.p ? esc(pname(r.p)) : t('Deleted problem')}</b><br><span class="muted small">${joinList([r.e.angle + '°', tp('{n} try|{n} tries', r.e.tries), r.e.felt != null ? t('felt V{g}', { g: r.e.felt }) : '', r.e.sid ? t('in a session') : ''])}</span></span><span class="st ${r.e.flash ? 'flash' : r.e.sent ? 'sent' : 'tried'}">${r.e.flash ? t('Flashed') : r.e.sent ? t('Sent') : t('Tried')}</span></button></li>`).join('')}</ul>`).join('');
  const charts = [chartHardest(rows), chartWeekly(rows), chartLoad(rows), chartStrength(), chartAngles(rows), chartStyles(styleProfile(c.id)), chartModel(gradeModel(c.id))].filter(Boolean).join('');
  return `<div class="panel-in">${who}<h1 class="h1">${t('Progress')}</h1>${backupNudge()}
  <div class="stats" style="margin-top:14px"><div><b>${firstSends.size}</b><span>${t('Problems sent')}</span></div><div><b>${flashes}</b><span>${t('Flashed')}</span></div><div><b>${hardest == null ? '–' : 'V' + hardest}</b><span>${t('Hardest')}</span></div><div><b>${thisMonth}</b><span>${t('Sends this month')}</span></div></div>
  <div class="charts">${charts}</div>
  ${firstSends.size ? `<section class="card chart"><h3>${t('Sends by grade')}</h3><p class="small muted">${t('Each problem counted once. The lighter part of each bar is flashes.')}</p><div class="pyr" style="margin-top:10px">${pyr}</div><p class="ctip small" aria-live="polite"></p></section>` : ''}
  <h3 class="h2">${t('Sessions')}</h3>
  ${sessions.length ? `<ul class="sesslist">${sessions.slice(0, 30).map(sessionRow).join('')}</ul>` : `<p class="small muted">${t('No sessions yet.')} <button class="linkbtn" data-act="tab" data-tab="train">${t('Start one in Train')}</button></p>`}
  <h3 class="h2">${t('History')}</h3>${hist}</div>`;
}
