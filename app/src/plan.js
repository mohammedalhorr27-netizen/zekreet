// ================= progression: 4-week plans, grade check, route ladders =================
// Built on the session types in train.js and the hold styles in smart.js.
// A plan is a list of sessions for one climber (S.plans[climberId]). A session started from the plan carries
// { plan: { id, i } }, and endSession() ticks it off once something was logged in it.
// Ladders are auto-set problems for one hold style, three per grade at the board's angle. A rung's problems are set
// with fixed seeds and saved the first time someone climbs that rung, so everyone on the phone climbs the same ones.

// a stronger pull than the auto-setter's own styles, so most hand holds come from one kind of hold
const TRAIN_W = {
  crimp: { crimp: 9, edge: 8, jug: 0.5, minijug: 0.6, pinch: 0.4, sloper: 0.4, pocket: 0.4 },
  pinch: { pinch: 10, sloper: 9, jug: 0.5, minijug: 0.6, crimp: 0.4, edge: 0.4, pocket: 0.4 },
  pocket: { pocket: 25, jug: 0.5, minijug: 0.6, crimp: 0.3, edge: 0.3, pinch: 0.3, sloper: 0.3 },
};
const TRAIN_STYLES = ['crimp', 'pinch', 'pocket'].filter(k => ZK.holds.some(h => !h.foot && STYLE_CAT[h.cls] === k)); // Set 04 has no pockets

// trainable hold styles, weakest first: untried ones, then ones with little data, then by hardest send and send rate
function weakStyles(angle = S.set.angle, L = myLevel()) {
  const at = Object.fromEntries(styleProfile(me().id).map(r => [r.s, r]));
  const score = s => { const r = at[s]; if (!r || !r.tried) return -99; if (r.tried < 2) return -50; return (r.hard == null ? -2 : r.hard) + r.sent / r.tried; };
  const ok = TRAIN_STYLES.filter(s => styleFloor(s, angle) <= L + 1); // styles that can be set near your level at this angle
  return (ok.length ? ok : TRAIN_STYLES.slice()).sort((a, b) => score(a) - score(b));
}

// your sends that were set 5–10° below the board's angle, with the grade they come to at this angle:
// the grade you voted, moved by how much harder the model says the steeper angle makes it
const steeperPicks = memo((L, angle) => {
  const H = me().height * 10, out = [];
  for (const p of allProblems()) {
    const d = angle - p.angle;
    if (d < 5 || d > 10 || !['sent', 'flash'].includes(statusOf(p.id))) continue;
    const a = ZK.estimate(p.frames, p.angle, H, p.feet).raw, b = ZK.estimate(p.frames, angle, H, p.feet).raw;
    if (a == null || b == null) continue;
    const g = Math.max(0, Math.min(17, Math.round(gradeOf(p) + b - a)));
    if (g >= L - 1 && g <= L + 2) out.push({ p, g });
  }
  return out.sort((x, y) => Math.abs(x.g - L - 0.5) - Math.abs(y.g - L - 0.5) || x.p.angle - y.p.angle).slice(0, 5);
}, (L, angle) => me().id + '|' + me().height + '|' + L + '|' + angle);

// ---- the 4-week plan ----
const planOf = () => S.plans[me().id] || null;
function makePlan(per, days) {
  const L = myLevel(), w = weakStyles(), w1 = w[0], w2 = w[1] || w[0];
  const s = (type, style) => ({ type, style: style || null, done: null });
  const steep = steeperPicks(L, S.set.angle).length >= 2;
  const dr = planDrills(), tech = i => { const k = dr[i % dr.length]; return DRILLS[k].type ? s(DRILLS[k].type) : s('tech', k); }; // footwork: technique drills (tech.js)
  const weeks = per === 2 ? [[s('limit'), s('grip', w1)], [s('pyramid'), s('fourx4')], [s('limit'), s('grip', w2)], [tech(0), s('test')]]
    : per === 4 ? [[s('limit'), s('grip', w1), s('pyramid'), tech(0)], [s('fourx4'), s('grip', w2), s('limit'), steep ? s('steeper') : tech(2)],
      [s('limit'), s('grip', w1), s('fourx4'), s('pyramid')], [tech(1), s('pyramid'), s('grip', w2), s('test')]]
      : [[s('limit'), s('grip', w1), s('pyramid')], [s('fourx4'), s('grip', w2), steep ? s('steeper') : tech(1)], [s('limit'), s('grip', w1), s('pyramid')], [tech(0), s('pyramid'), s('test')]];
  return { id: uid(), created: today(), level: L, angle: S.set.angle, per, days: days || DEFAULT_DAYS[per], sessions: weeks.flat() };
}
function planTick(s) { // called when a session ends; true if it ticked a plan session
  const pl = S.plans[s.cid]; if (!s.plan || !pl || pl.id !== s.plan.id) return false;
  const x = pl.sessions[s.plan.i]; if (!x || x.done) return false;
  if (!myEntries(s.cid).some(r => r.e.sid === s.id)) return false; // nothing climbed, so it doesn't count
  x.done = today(); return true;
}
const planShort = x => x.type === 'grip' && STYLE_INFO[x.style] ? t(STYLE_INFO[x.style].label) : x.type === 'tech' && DRILLS[x.style] ? t(DRILLS[x.style].name) : stName(SESSION_TYPES[x.type]);
// ---- the planner: training days, today's session, this week ----
// Sessions go on the climber's training days in plan order, starting today. A missed day moves everything to the next
// training day, and a hard session never lands the day after another hard one (a lighter one from the same week goes
// first, or that day becomes a rest day).
const HARD = new Set(['limit', 'test', 'steeper', 'fourx4']);
const DEFAULT_DAYS = { 2: [0, 3], 3: [6, 1, 3], 4: [6, 0, 2, 4] }; // JS weekdays, 0 = Sunday: Qatar's week runs Sunday to Thursday
const planDays = pl => (pl && pl.days && pl.days.length ? pl.days : V.planDays || DEFAULT_DAYS[(pl && pl.per) || 3]).slice().sort((a, b) => a - b);
const addDays = (s, n) => { const d = dOf(s); d.setDate(d.getDate() + n); return ymd(d); };
const dayName = (s, opt = { weekday: 'short' }) => { try { return new Intl.DateTimeFormat(numLoc(), opt).format(dOf(s)); } catch (e) { return s; } };
const weekdayName = wd => dayName(ymd(new Date(2026, 0, 4 + wd))); // 4 Jan 2026 was a Sunday
function planSchedule(pl, from = today()) { // [{ date, i, x }] for every session still to do
  const days = new Set(planDays(pl)), out = [], pend = pl.sessions.map((x, i) => ({ x, i })).filter(o => !o.x.done);
  let lastHard = null;
  for (const x of pl.sessions) if (x.done && HARD.has(x.type) && (!lastHard || x.done > lastHard)) lastHard = x.done;
  let d = pl.sessions.some(x => x.done === from) ? addDays(from, 1) : from; // one plan session a day
  for (let n = 0; pend.length && n < 400; n++, d = addDays(d, 1)) {
    if (!days.has(dOf(d).getDay())) continue;
    let k = 0;
    if (lastHard && addDays(lastHard, 1) === d && HARD.has(pend[0].x.type)) { k = pend.slice(0, pl.per).findIndex(o => !HARD.has(o.x.type)); if (k < 0) continue; }
    const o = pend.splice(k, 1)[0];
    out.push({ date: d, i: o.i, x: o.x });
    if (HARD.has(o.x.type)) lastHard = d;
  }
  return out;
}

// ---- finger load: tries on problems near your limit, this week against the four before ----
const loadWeeks = memo((cid, L) => {
  const ws = weekStart(today()), weeks = [];
  for (let k = 15; k >= 0; k--) weeks.push(addDays(ws, -7 * k));
  const by = new Map(weeks.map(w => [w, 0]));
  for (const r of myEntries(cid)) { if (!r.p || gradeOf(r.p) < L - 1) continue; const w = weekStart(r.e.date); if (by.has(w)) by.set(w, by.get(w) + (r.e.tries || 0)); }
  for (const s of S.sessions) { // hangs load the fingers too: a set of repeaters counts as two hard tries, a max hang or a test as one
    if (s.cid !== cid || s.type !== 'hang' || !s.hang) continue; const w = weekStart(new Date(s.startedAt).toISOString().slice(0, 10));
    if (by.has(w)) by.set(w, by.get(w) + (s.style === 'test' ? 1 : (s.hang.done || 0) * (s.style === 'repeat' ? 2 : 1)));
  }
  return weeks.map((w, i) => { const prev = weeks.slice(Math.max(0, i - 4), i).map(x => by.get(x)), sum = prev.reduce((a, b) => a + b, 0); return { w, n: by.get(w), avg: prev.length === 4 && sum > 0 ? sum / 4 : null }; }); // no average before there's anything to average
}, (cid, L) => cid + '|' + L + '|' + today());
function loadNow() { // 'new' until there are a few weeks to compare with
  const wk = loadWeeks(me().id, myLevel()), cur = wk[wk.length - 1], prev = wk.slice(-5, -1);
  const ready = prev.filter(b => b.n > 0).length >= 2 && cur.avg >= 5;
  const r = ready ? cur.n / cur.avg : 0;
  return { n: cur.n, avg: Math.round(cur.avg || 0), level: !ready ? 'new' : r > 1.5 ? 'high' : r > 1.25 ? 'up' : 'ok' };
}
function loadLine() {
  const ld = loadNow();
  if (ld.level === 'new') return `<p class="small muted load">${t('Hard tries this week: {n}. After a few weeks of logging, the app warns you when a week jumps well above your usual.', { n: ld.n })}</p>`;
  const msg = ld.level === 'high' ? t('That’s a big jump. Fingers adapt slower than muscles, so keep the rest of this week easy: Silent feet, a Pyramid or a rest day.')
    : ld.level === 'up' ? t('A bit above your usual. Fine for one week, but don’t stack two in a row.') : '';
  return `<div class="load ${ld.level}"><p class="small"><b>${t('Hard tries this week: {n}. Your usual: {avg} a week.', { n: ld.n, avg: ld.avg })}</b>${msg ? ' ' + msg : ''}</p></div>`;
}
function chartLoad(rows) { // Progress: hard tries per week with the 4-week average before each week
  const L = myLevel(), wk = loadWeeks(me().id, L).slice(-12);
  if (!wk.some(b => b.n)) return null;
  const W = 360, H = 176, Lm = 30, R = 10, T = 14, B = 26, pw = W - Lm - R, ph = H - T - B;
  const ax = countAxis(Math.max(...wk.map(b => Math.max(b.n, b.avg || 0)))), Y = v => T + ph - v / ax.max * ph, sw = pw / 12, bw = Math.min(22, sw - 6);
  let grid = ''; for (let v = 0; v <= ax.max; v += ax.step) grid += `<line x1="${Lm}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="cg"/><text x="${Lm - 6}" y="${Y(v) + 3.5}" class="ct" text-anchor="end">${v}</text>`;
  let bars = '', xl = '', line = '', open = false;
  wk.forEach((b, i) => {
    const cx = Lm + (i + 0.5) * sw, avg = b.avg == null ? null : Math.round(b.avg * 10) / 10;
    const tip = avg == null ? t('Week of {day}: {tries}', { day: shortDay(b.w), tries: tp('{n} hard try|{n} hard tries', b.n) }) : t('Week of {day}: {tries}, 4-week average {avg}', { day: shortDay(b.w), tries: tp('{n} hard try|{n} hard tries', b.n), avg: fmtNum(avg) });
    bars += `<g class="hit" ${tipAttr(tip)}><rect x="${cx - sw / 2}" y="${T}" width="${sw}" height="${ph}" fill="transparent"/><path d="${barPath(cx - bw / 2, Y(b.n), bw, T + ph - Y(b.n))}" class="cbar${avg != null && b.n > 1.5 * avg && avg >= 5 ? '' : ' ctx'}"/></g>`;
    if (avg == null) open = false; else { line += (open ? 'L' : 'M') + cx + ' ' + Y(avg); open = true; }
    if (i % 3 === 2) xl += `<text x="${cx}" y="${H - 8}" class="ct" text-anchor="middle">${shortDay(b.w)}</text>`;
  });
  const legend = `<div class="clegend"><span><i class="sw ctx"></i>${t('Hard tries')}</span><span><i class="sw"></i>${t('Big jump')}</span><span><i class="sw lnk"></i>${t('4-week average')}</span></div>`;
  const table = `<table class="ctable"><tr><th>${t('Week of')}</th><th>${t('Hard tries')}</th><th>${t('4-week average')}</th></tr>${wk.slice().reverse().map(b => `<tr><td>${shortDay(b.w)}</td><td>${b.n}</td><td>${b.avg == null ? '–' : fmtNum(b.avg)}</td></tr>`).join('')}</table>`;
  return chartCard(t('Finger load'), t('Tries each week on problems a grade below your level or harder. The line is your average over the four weeks before. Weeks far above it are when fingers get hurt.'),
    legend + `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Finger load')}">${grid}${bars}<path d="${line}" class="cline dashed"/><line x1="${Lm}" x2="${W - R}" y1="${T + ph}" y2="${T + ph}" class="ca"/>${xl}</svg>`, table);
}

const dayChips = days => `<div class="chips daychips">${[1, 2, 3, 4, 5, 6, 0].map(wd => `<button class="chip" data-act="planDay" data-v="${wd}" aria-pressed="${days.includes(wd)}">${weekdayName(wd)}</button>`).join('')}</div>`;
function weekStrip(pl, sch) {
  const ws = weekStart(today()), td = today(), busy = !!S.active;
  return `<div class="wstrip" role="list">${[0, 1, 2, 3, 4, 5, 6].map(k => {
    const d = addDays(ws, k), done = pl.sessions.find(x => x.done === d), pln = !done && sch.find(s => s.date === d);
    const name = done ? sessName(done.type, done.style) : pln ? sessName(pln.x.type, pln.x.style) : t('Rest');
    const mark = done ? ICON.check : pln ? `<i class="dot${HARD.has(pln.x.type) ? ' hard' : ''}"></i>` : '<i class="dash"></i>';
    const inner = `<span class="dn">${dayName(d)}</span><b dir="ltr">${dOf(d).getDate()}</b>${mark}`;
    return pln && !busy ? `<button class="wd${d === td ? ' today' : ''}${d < td ? ' past' : ''}" role="listitem" data-act="planGo" data-i="${pln.i}" title="${esc(name)}" aria-label="${esc(dayName(d, { weekday: 'long' }) + ': ' + name)}">${inner}</button>`
      : `<span class="wd${d === td ? ' today' : ''}${done ? ' done' : ''}${d < td ? ' past' : ''}" role="listitem" title="${esc(name)}" aria-label="${esc(dayName(d, { weekday: 'long' }) + ': ' + name)}">${inner}</span>`;
  }).join('')}</div>`;
}
// today in the plan: 'go' (a session is due today), 'done' (one was done today) or 'rest'; app 2.0's Today card shows it
function planToday(pl) {
  const sch = planSchedule(pl), td = today(), first = sch[0], doneToday = pl.sessions.find(x => x.done === td);
  return { kind: first && first.date === td ? 'go' : doneToday ? 'done' : 'rest', first, doneToday,
    nextLine: first && first.date !== td ? `<p class="small">${t('Next: {day}, {type}', { day: dayName(first.date, { weekday: 'long', day: 'numeric', month: 'short' }), type: sessName(first.x.type, first.x.style) })}</p>` : '' };
}
function planHeadHTML(pl) {
  const d = planToday(pl), busy = !!(S.active || V.hang), ld = loadNow();
  if (d.kind === 'go') {
    const x = d.first.x, easier = ld.level === 'high' && HARD.has(x.type);
    return `<h2 class="ph">${t('Today: {type}', { type: sessName(x.type, x.style) })}</h2><p class="small muted">${x.type === 'tech' && DRILLS[x.style] ? t(DRILLS[x.style].line) : stLine(SESSION_TYPES[x.type])}</p>
    <button class="btn primary block" style="margin-top:10px" data-act="planGo" data-i="${d.first.i}" ${busy ? 'disabled' : ''}>${ICON.play}${t('Start this session')}</button>
    ${easier ? `<button class="btn block" style="margin-top:8px" data-act="startType" data-v="feet" ${busy ? 'disabled' : ''}>${t('Silent feet instead')}</button>` : ''}`;
  }
  if (d.kind === 'done') return `<h2 class="ph">${t('Done for today')}</h2><p class="small muted">${sessName(d.doneToday.type, d.doneToday.style)}</p>${d.nextLine}`;
  return `<h2 class="ph">${t('Rest day')}</h2>${d.nextLine}${d.first ? `<button class="btn" style="margin-top:8px" data-act="planGo" data-i="${d.first.i}" ${busy ? 'disabled' : ''}>${ICON.play}${t('Start it now')}</button>` : ''}`;
}
function planCard(withHead = true) { // withHead false: the Train tab's Today card already shows today's session
  const pl = planOf(), L = myLevel(), busy = !!S.active;
  if (!pl) {
    const days = planDays(null);
    return `<section class="card plan"><p class="eyebrow">${t('4-week plan')}</p><h2 class="ph">${t('V{a} to V{b}', { a: L, b: L + 1 })}</h2>
  <p class="small">${t('Three building weeks, then a lighter fourth week that ends with a test day. Limit sessions above your level, grip school on your weakest hold style, power endurance and footwork. Every session picks or sets its problems from your holds at your board angle.')}</p>
  <div class="field"><span>${t('Training days')}</span>${dayChips(days)}</div>
  <p class="small muted">${t('Pick the days you can train. The plan puts its sessions on them in order, moves a missed one to your next training day, and never puts two hard days in a row.')}</p>
  <button class="btn primary block" style="margin-top:10px" data-act="planMake">${ICON.train}${t('Build my plan')}</button></section>`;
  }
  const next = pl.sessions.findIndex(x => !x.done), per = pl.per;
  let weeks = '';
  for (let w = 0; w < 4; w++) {
    weeks += `<div class="pweek"><span class="eyebrow">${t('Week {n}', { n: w + 1 })}</span><div class="chips">${pl.sessions.slice(w * per, (w + 1) * per).map((x, j) => {
      const i = w * per + j;
      return `<button class="pchip${x.done ? ' done' : i === next ? ' next' : ''}" data-act="planGo" data-i="${i}" ${busy ? 'disabled' : ''}>${x.done ? ICON.check : ''}${planShort(x)}</button>`;
    }).join('')}</div></div>`;
  }
  if (next < 0) {
    return `<section class="card plan"><p class="eyebrow">${t('4-week plan')}</p><h2 class="ph">${t('Plan done')}</h2>
  <p class="small">${t('All {n} sessions done. Look at the grade check below, then build the next plan. It reads your logbook again, so it aims at whatever is now your weakest hold style.', { n: pl.sessions.length })}</p>
  <div class="pweeks">${weeks}</div><button class="btn primary block" data-act="planMake">${ICON.train}${t('Build the next plan')}</button></section>`;
  }
  const sch = planSchedule(pl);
  return `<section class="card plan"><p class="eyebrow">${t('Week {w} of 4 · session {i} of {n}', { w: Math.floor(next / per) + 1, i: next % per + 1, n: per })}</p>
  ${withHead ? planHeadHTML(pl) : ''}
  ${pl.level !== L ? `<p class="small warn">${t('This plan was built for V{g}. Your level is V{l} now, so a new plan would fit better.', { g: pl.level, l: L })}</p>` : ''}
  ${withHead ? loadLine() : ''}
  <h3 class="h2">${t('This week')}</h3>${weekStrip(pl, sch)}<p class="small muted wleg"><i class="dot hard"></i>${t('Hard session')}<i class="dot"></i>${t('Lighter session')}</p>
  <h3 class="h2">${t('The 4 weeks')}</h3><div class="pweeks">${weeks}</div>
  <details class="pdays"><summary class="small">${t('Training days: {days}', { days: planDays(pl).map(weekdayName).join(SEP()) })}</summary>${dayChips(planDays(pl))}
  <p class="small muted">${t('Pick the days you can train. The plan puts its sessions on them in order, moves a missed one to your next training day, and never puts two hard days in a row.')}</p></details>
  <p class="small muted">${t('Do a Warm-up session first. Tap any session to do it out of order.')}</p>
  <button class="btn ghost" data-act="planNew">${t('New plan')}</button></section>`;
}

// ---- grade check: is a grade really yours? ----
const cruxCache = new Map();
function cruxCat(p) { // the hold style of a problem's hardest hand hold at its angle
  const k = p.angle + '|' + p.frames; if (cruxCache.has(k)) return cruxCache.get(k);
  let b = null;
  for (const o of ZK.parse(p.frames)) { const h = o.hole.hold; if (o.role === ZK.ROLE.foot || h.foot || h.low) continue; const g = ZK.handGrade(h, p.angle); if (!b || g > b.g) b = { g, c: STYLE_CAT[h.cls] }; }
  const c = b ? b.c : null; cruxCache.set(k, c); return c;
}
// a grade counts as solid with 3 different sends at it or harder, the crux on 2 kinds of hold (from V2 up; the
// easiest holds are all jugs), and 3 flashes at the grade below
const gradeCheck = memo(cid => {
  const by = new Map();
  for (const r of myEntries(cid)) { if (!r.p) continue; const b = by.get(r.pid) || { p: r.p, sent: false, flash: false }; if (r.e.sent || r.e.flash) b.sent = true; if (r.e.flash) b.flash = true; by.set(r.pid, b); }
  const sends = [...by.values()].filter(b => b.sent).map(b => ({ g: gradeOf(b.p), c: cruxCat(b.p), flash: b.flash }));
  const need = g => {
    const at = sends.filter(x => x.g >= g), kinds = [...new Set(at.map(x => x.c).filter(Boolean))];
    const items = [{ k: 'send', n: Math.min(3, at.length), of: 3 }];
    if (g >= 2) items.push({ k: 'kinds', n: Math.min(2, kinds.length), of: 2, kinds });
    items.push({ k: 'flash', n: Math.min(3, sends.filter(x => x.flash && x.g >= Math.max(0, g - 1)).length), of: 3 });
    return { items, ok: items.every(i => i.n >= i.of) };
  };
  let solid = -1; while (solid < 16 && need(solid + 1).ok) solid++;
  return Object.assign({ solid, next: solid + 1 }, need(solid + 1));
}, cid => cid);
function gradeCheckCard() {
  const c = gradeCheck(me().id), T = c.next;
  const label = i => i.k === 'send' ? t('Send 3 different V{g} problems', { g: T }) : i.k === 'kinds' ? t('Send V{g} with the hardest move on 2 kinds of hold', { g: T }) : t('Flash 3 V{g} problems', { g: Math.max(0, T - 1) });
  const rows = c.items.map(i => `<li class="${i.n >= i.of ? 'ok' : ''}"><span>${label(i)}${i.k === 'kinds' && i.kinds.length ? `<small>${t('So far: {list}', { list: joinList(i.kinds.map(k => lc(t(STYLE_INFO[k].name)))) })}</small>` : ''}</span><b dir="ltr">${i.n >= i.of ? ICON.check : ''}${i.n}/${i.of}</b><span class="pbar"><i style="width:${i.n / i.of * 100}%"></i></span></li>`).join('');
  return `<section class="card gcheck"><p class="eyebrow">${t('Grade check')}</p><h2 class="ph">${c.solid >= 0 ? t('Solid at V{g}', { g: c.solid }) : t('No solid grade yet')}</h2>
  <p class="small muted">${t('A grade is yours once you’ve sent three different problems at it, with the hardest move on two kinds of hold, and you can flash the grade below. To lock in V{g}:', { g: T })}</p>
  <ul class="glist">${rows}</ul></section>`;
}

// ---- route ladders ----
const LADDERS = {
  crimp: { name: N('Crimp ladder'), line: N('The hardest moves are on edges and crimps.'), x: { weights: TRAIN_W.crimp, cat: 'crimp' } },
  pinch: { name: N('Pinch and sloper ladder'), line: N('The hardest moves are on pinches and slopers.'), x: { weights: TRAIN_W.pinch, cat: 'pinch' } },
  pocket: { name: N('Pocket ladder'), line: N('The hardest moves are in pockets.'), x: { weights: TRAIN_W.pocket, cat: 'pocket' } },
  moves: { name: N('Big-move ladder'), line: N('Long moves between jugs and bigger holds.'), x: { style: 'moves' } },
};
for (const k of ['crimp', 'pinch', 'pocket']) if (!TRAIN_STYLES.includes(k)) delete LADDERS[k];   // no ladder for a hold style the set doesn't have
const ladLo = (k, a, L) => Math.max(0, L - 1, k === 'moves' ? 0 : styleFloor(k, a)); // the first rung: a grade below you, or the style's easiest
const ladderIndex = memo(() => { // saved ladder problems by style, grade and angle
  const m = new Map();
  for (const p of allProblems()) if (p.ladder) { const k = p.ladder.k + '|' + p.ladder.g + '|' + p.angle; (m.get(k) || m.set(k, []).get(k)).push(p); }
  for (const a of m.values()) a.sort((x, y) => x.ladder.n - y.ladder.n);
  return m;
}, () => '');
function rungState(k, g, a) {
  const ps = ladderIndex().get(k + '|' + g + '|' + a) || [], n = ps.filter(p => ['sent', 'flash'].includes(statusOf(p.id))).length;
  const need = Math.min(2, ps.length || 2); // a rung with fewer than three problems (steep grades for that style) needs fewer sends
  return { ps, n, need, cls: n >= need ? 'done' : n ? 'part' : ps.length ? 'set' : '' };
}
const hashStr = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
function ladderSet(k, g, a) { // the rung's three problems: the saved ones, plus new ones set and saved now
  const have = rungState(k, g, a).ps.slice(), frames = new Set(have.map(p => p.frames)), taken = new Set(allProblems().map(p => p.name));
  for (let n = 0; n < 3; n++) {
    if (have.some(p => p.ladder.n === n)) continue;
    const R = ZK.rng(hashStr([k, g, a, me().height, n].join('|')));
    for (let tryNo = 0; tryNo < 3; tryNo++) {
      const p = autoSetOne(g, a, R, taken, Object.assign({ strict: true, n: 12, tags: ['ladder', k] }, LADDERS[k].x));
      if (!p || frames.has(p.frames)) continue;
      p.ladder = { k, g, n }; frames.add(p.frames); have.push(p);
      S.mine.set(p.id, p); S.pending.add('p:' + p.id);
      break;
    }
  }
  saveLocal(); flushPending();
  return have.sort((x, y) => x.ladder.n - y.ladder.n);
}
function ladderSection() {
  const a = S.set.angle, L = myLevel();
  const rows = Object.keys(LADDERS).map(k => {
    const lo = ladLo(k, a, L), rungs = [0, 1, 2, 3, 4].map(i => `<i class="${rungState(k, lo + i, a).cls}">V${lo + i}</i>`).join('');
    return `<li><button data-act="ladOpen" data-k="${k}"><span class="t"><b>${t(LADDERS[k].name)}</b><span class="muted small">${t(LADDERS[k].line)}</span></span><span class="rungs" dir="ltr">${rungs}</span></button></li>`;
  }).join('');
  return `<p class="small muted">${t('Fixed problems for each hold style, three per grade. Clear a rung by sending two of its three, then move up.')}</p><ul class="ladders">${rows}</ul>`;
}
function sheetLadder(k) {
  const d = LADDERS[k], a = S.set.angle, L = myLevel(), lo = ladLo(k, a, L);
  let next = null;
  const rows = [0, 1, 2, 3, 4, 5].map(i => lo + i).filter(g => g <= 17).map(g => {
    const st = rungState(k, g, a); if (st.n < st.need && next == null) next = g;
    const txt = st.n >= st.need ? t('Cleared') : st.ps.length ? t('{n} of {m} sent', { n: st.n, m: st.ps.length }) : t('Not set yet');
    return `<li class="${st.cls}"><span class="g gnum">V${g}</span><span class="t"><b>${txt}</b>${st.ps.length ? `<span class="muted small">${st.ps.map(p => esc(pname(p))).join(SEP())}</span>` : ''}</span><button class="btn${g === next ? ' primary' : ''}" data-act="ladClimb" data-k="${k}" data-g="${g}">${ICON.wall}${t('Climb')}</button></li>`;
  }).join('');
  const fl = k === 'moves' ? 0 : styleFloor(k, a);
  openSheet(`<h2>${t(d.name)}</h2><p class="small muted">${t(d.line)} ${t('Each rung is three problems at one grade, set from your holds at {a}°. Send two of them to clear the rung.', { a })}</p>
  <ul class="rungl">${rows}</ul>
  ${fl > Math.max(0, L - 1) ? `<p class="small muted">${t('At {a}°, problems made mostly of {style} holds start around V{fl}.', { a, style: t(STYLE_INFO[k].short), fl })}</p>` : ''}
  <div class="foot"><button class="btn primary" data-act="closeSheet">${t('Close')}</button></div>`, { lad: k });
}

// ---- actions (added to A in app5.js) ----
const PLAN_ACTIONS = {
  planDay(el) { // training days: on the plan, or for the plan about to be built
    const pl = planOf(), wd = +el.dataset.v, cur = planDays(pl), days = cur.includes(wd) ? cur.filter(x => x !== wd) : cur.concat(wd);
    if (!days.length) { toast(t('Keep at least one training day')); return; }
    if (pl) { pl.days = days.sort((a, b) => a - b); saveExtras(); } else V.planDays = days;
    render();
  },
  planMake() {
    const old = planOf(), days = old ? planDays(old) : planDays(null);
    S.plans[me().id] = makePlan(Math.max(2, Math.min(4, days.length)), days); V.planDays = null; saveExtras(); render();
    const n = S.plans[me().id].sessions.length;
    toast(tp('Plan ready: {n} session over 4 weeks|Plan ready: {n} sessions over 4 weeks', n));
  },
  planNew() { sheetConfirm(t('Replace your plan with a new one?'), t('New plan'), () => { V.planDays = planDays(planOf()); delete S.plans[me().id]; saveExtras(); render(); }); },
  planGo(el) { const pl = planOf(), i = +el.dataset.i, x = pl && pl.sessions[i]; if (!x || S.active) return; sheetStart(x.type, 0, false, { style: x.style, plan: { id: pl.id, i } }); },
  stStyle(el) { sheetStart('grip', 0, false, { style: el.dataset.v }); },
  ladOpen(el) { sheetLadder(el.dataset.k); },
  ladClimb(el) {
    const k = el.dataset.k, g = +el.dataset.g, a = S.set.angle, ps = ladderSet(k, g, a);
    if (!ps.length) { toast(t('Couldn’t set V{g} on the {name} at {a}°. Try another board angle.', { g, name: lc(t(LADDERS[k].name)), a })); return; }
    const start = Math.max(0, ps.findIndex(p => !['sent', 'flash'].includes(statusOf(p.id))));
    openWall(ps.map(p => p.id), start, t('{name} V{g}', { name: t(LADDERS[k].name), g }), 'ladder');
    if (ps.length < 3) toast(tp('Only {n} problem fits this rung at {a}°|Only {n} problems fit this rung at {a}°', ps.length, { a }));
  },
};
