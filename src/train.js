// ================= training sessions, wall view, rest timer =================
// A session is a plan of problems (a queue) climbed in wall view, with rest times between tries or rounds.
// Every logbook entry made while a session runs carries its id (sid), so Progress can add it up later.
const SESSION_TYPES = {
  warmup: { name: N('Warm-up'), rest: 0, rounds: 1, line: N('Four easy problems to get moving, from V0 up to three grades below your level. No timer.') },
  limit: { name: N('Limit'), rest: 180, rounds: 1, line: N('Your projects plus problems at your level and one above. Rest three minutes between tries. About 45 minutes.') },
  fourx4: { name: N('4×4'), rest: 240, rounds: 4, line: N('Four problems about two grades below your level, climbed back to back. Four rounds, four minutes rest between rounds.') },
  pyramid: { name: N('Pyramid'), rest: 120, rounds: 1, line: N('Ten problems building up to your level: four at three grades below, three at two below, two at one below, one at your level. Two minutes rest.') },
  grip: { name: N('Grip school'), rest: 120, rounds: 1, line: N('Six problems made mostly of one kind of hold, your weakest unless you pick another: two a grade below your level, three at it, one above. Two minutes rest.') },
  steeper: { name: N('Steeper repeats'), rest: 180, rounds: 1, line: N('Problems you’ve sent, climbed 5–10° steeper than they were set. Same moves, more load. Three minutes rest.') },
  feet: { name: N('Silent feet'), rest: 90, rounds: 1, line: N('Five problems a grade below your level where only the marked feet count. Place each foot once, without a sound.') },
  test: { name: N('Test day'), rest: 180, rounds: 1, line: N('Four new problems one grade above your level, each in a different style. Make your first go on each a flash attempt.') },
  tech: { name: N('Technique drill'), rest: 90, rounds: 1, line: N('Easy problems climbed with one technique rule.') }, // the drills are in tech.js
  free: { name: N('Free climb'), rest: 0, rounds: 1, line: N('No plan. Times the session and keeps everything you log from any screen.') },
};
const stName = T => t(T.name), stLine = T => t(T.line);
const TYPE_ORDER = ['warmup', 'limit', 'grip', 'fourx4', 'pyramid', 'steeper', 'test', 'free']; // Silent feet is with the technique drills
// a session's name, with the hold style for grip school ("Grip school: pockets") and the drill for technique sessions
const sessName = (type, style) => type === 'grip' && STYLE_INFO[style] ? t('Grip school: {style}', { style: lc(t(STYLE_INFO[style].name)) })
  : type === 'tech' && DRILLS[style] ? t(DRILLS[style].name) : stName(SESSION_TYPES[type] || SESSION_TYPES.free);

// ---- your level: the hardest grade you sent lately, or the level you set yourself ----
function autoLevel() {
  const sends = myEntries().filter(r => r.p && (r.e.sent || r.e.flash));
  if (!sends.length) return null;
  const since = new Date(Date.now() - 60 * 864e5).toISOString().slice(0, 10);
  const recent = sends.filter(r => r.e.date >= since);
  return Math.max(...(recent.length ? recent : sends).map(r => gradeOf(r.p)));
}
function myLevel() { const c = me(); if (c.level != null) return c.level; const a = autoLevel(); return a == null ? 2 : a; }
function levelWhy() {
  const c = me(); if (c.level != null) return t('set by you');
  const a = autoLevel(); if (a == null) return t('a starting guess until you log some sends');
  const since = new Date(Date.now() - 60 * 864e5).toISOString().slice(0, 10);
  return myEntries().some(r => r.p && (r.e.sent || r.e.flash) && r.e.date >= since) ? t('your hardest send in the last 60 days') : t('your hardest send so far');
}

// ---- picking problems for a session ----
function gradePlan(type, L, style, angle = S.set.angle) {
  const c = g => Math.max(0, Math.min(17, g));
  const d = drillOf(type, style); if (d) return Array(d.n).fill(drillGrade(drillKey(type, style), L)); // technique drills, Silent feet
  if (type === 'warmup') { const top = Math.max(0, L - 3); return [c(top - 2), c(top - 1), c(top - 1), c(top)].sort((a, b) => a - b); }
  if (type === 'limit') return [c(L), c(L), c(L), c(L + 1), c(L + 1)];
  if (type === 'fourx4') return [c(L - 2), c(L - 2), c(L - 2), c(L - 2)];
  if (type === 'pyramid') return [c(L - 3), c(L - 3), c(L - 3), c(L - 3), c(L - 2), c(L - 2), c(L - 2), c(L - 1), c(L - 1), c(L)];
  if (type === 'grip') { const fl = STYLE_INFO[style] ? styleFloor(style, angle) : 0; return [L - 1, L - 1, L, L, L, L + 1].map(g => c(Math.max(g, fl))); } // no easier than that style allows
  if (type === 'test') return [c(L + 1), c(L + 1), c(L + 1), c(L + 1)];
  return [];
}
// one new auto-set problem at grade g (not saved), or null. x: { style, weights, cat: the hold style most of its hand holds
// must be, feet: 'follow' for marked feet only, tags, strict: exact grade and style or nothing, prefer(frames): extra penalty
// so the best of n tries wins, such as small footholds for big-toe edging }
function autoSetOne(g, angle, R, taken, x = {}) {
  const H = me().height * 10, n = x.n || (x.cat ? 10 : 1);
  let best = null;
  for (let k = 0; k < n; k++) {
    const r = ZK.generate({ grade: g, angle, height: H, style: x.style || 'mixed', weights: x.weights, seed: Math.floor(R() * 1e9), tries: 140 });
    if (!r) continue;
    const feet = x.feet || r.feet, grade = feet === r.feet ? r.grade : ZK.estimate(r.frames, angle, H, feet).grade;
    if (grade == null || Math.abs(grade - g) > (x.strict ? 0 : 1)) continue;
    const off = (x.cat && styleOf({ id: '~', frames: r.frames }).main !== x.cat ? 2 : 0) + Math.abs(grade - g) + (x.prefer ? x.prefer(r.frames) : 0);
    if (x.strict && off) continue;
    if (!best || off < best.off) best = { r, feet, grade, off };
    if (!off) break;
  }
  if (!best) return null;
  const base = t(best.r.name); let name = base; // place names, in the current language
  for (const nm of ['II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']) { if (!taken.has(name)) break; name = base + ' ' + nm; }
  if (taken.has(name)) name = base + ' ' + Date.now().toString(36).slice(-3);
  taken.add(name);
  return { id: uid(), name, grade: best.grade, angle, frames: best.r.frames, feet: best.feet, notes: '', tags: x.tags || ['session'], setter: 'Zekreet auto-setter', auto: true, set: ZK.SET.id, createdAt: Date.now() };
}
// returns { pids, fresh } where fresh are auto-set problems made for this plan (saved only when the session starts)
function pickSession(type, L, angle, seed, allNew, style) { // allNew: set brand-new problems for every slot; style: grip school's hold style or the drill
  const R = ZK.rng(seed), shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  if (type === 'steeper') { const sp = steeperPicks(L, angle); return { pids: sp.map(x => x.p.id), fresh: [], steep: new Map(sp.map(x => [x.p.id, x])) }; }
  const plan = gradePlan(type, L, style, angle), used = new Set(), pids = [], fresh = [];
  const pool = allProblems().filter(p => p.angle === angle);
  const projects = new Set(S.projects[me().id] || []);
  if (type === 'limit' && !allNew) { // projects first: that's what limit sessions are for
    for (const p of shuffle(pool.filter(p => projects.has(p.id) && gradeOf(p) >= L - 1))) { if (pids.length >= 3) break; pids.push(p.id); used.add(p.id); }
  }
  const sentSet = new Set(pool.filter(p => ['sent', 'flash'].includes(statusOf(p.id))).map(p => p.id));
  const taken = new Set(allProblems().map(p => p.name));
  // what each slot asks for: grip school wants one hold style, silent feet wants marked feet, test day mixes styles
  const weak = type === 'test' ? weakStyles(angle, L)[0] : null, drill = drillOf(type, style);
  const slot = i => drill ? drillSlot(drill, angle) : type === 'grip' && TRAIN_W[style] ? { weights: TRAIN_W[style], cat: style }
    : type === 'test' ? [{}, { style: 'moves' }, weak ? { weights: TRAIN_W[weak], cat: weak } : {}, { weights: TRAIN_W.crimp, cat: 'crimp' }][i % 4] : {};
  const fits = (p, x) => (!x.cat || styleOf(p).main === x.cat) && (!x.feet || p.feet === x.feet) && (!x.small || smallFeetPenalty(p.frames, angle) < 3);
  const newOnly = allNew || type === 'test'; // test day: routes you haven't seen
  plan.slice(pids.length).forEach((g, i) => {
    const x = slot(i);
    let cands = newOnly ? [] : shuffle(pool.filter(p => gradeOf(p) === g && !used.has(p.id) && fits(p, x)));
    if (type === 'limit' || type === 'grip') { const uns = cands.filter(p => !sentSet.has(p.id)); if (uns.length) cands = uns; } // problems you haven't sent yet
    if (x.small) { const pen = p => Math.round(smallFeetPenalty(p.frames, angle) * 2); cands.sort((a, b) => pen(a) - pen(b)); } // smallest footholds first
    let p = cands[0];
    if (!p) { // nothing set at that grade and angle yet: auto-set one
      p = autoSetOne(g, angle, R, taken, x);
      if (p) fresh.push(p);
      else p = pool.filter(q => !used.has(q.id)).sort((a, b) => (fits(a, x) ? 0 : 1) - (fits(b, x) ? 0 : 1) || Math.abs(gradeOf(a) - g) - Math.abs(gradeOf(b) - g))[0]; // too hard for this angle: the closest that exists
    }
    if (p) { used.add(p.id); pids.push(p.id); }
  });
  if (type !== 'limit') { const all = new Map([...pool, ...fresh].map(p => [p.id, p])); pids.sort((a, b) => gradeOf(all.get(a)) - gradeOf(all.get(b))); }
  return { pids, fresh };
}

// ---- Train tab ----
// App 2.0: a Today card on top, then folding sections. Each section remembers whether it was left open (localStorage
// 'zk2.ui', not in backups); Sessions starts open, the rest closed.
const UI = (() => { try { return JSON.parse(localStorage.getItem('zk2.ui') || '{}'); } catch (e) { return {}; } })();
const saveUI = () => { try { localStorage.setItem('zk2.ui', JSON.stringify(UI)); } catch (e) { /* private mode */ } };
const SECT_OPEN = { sessions: true };
const sect = (k, title, sub, body) => `<details class="sect" data-sect="${k}"${(UI.open && k in UI.open ? UI.open[k] : SECT_OPEN[k]) ? ' open' : ''}><summary><span class="st">${title}</span>${sub ? `<small>${sub}</small>` : ''}</summary><div class="sbody">${body}</div></details>`;
document.addEventListener('toggle', e => { const d = e.target; if (!d.dataset || !d.dataset.sect) return; UI.open = Object.assign({}, UI.open, { [d.dataset.sect]: d.open }); saveUI(); }, true);
const dayOfSession = s => ymd(new Date(s.startedAt));
// what to do today without a plan: technique after a hard day or a heavy week, otherwise the next hard session in turn
function todayPick() {
  const mine = S.sessions.filter(s => s.cid === me().id), td = today(), yest = addDays(td, -1), ld = loadNow();
  const done = mine.filter(s => dayOfSession(s) === td && s.type !== 'free');
  if (done.length) return { done: done[done.length - 1] };
  const hardYest = mine.some(s => dayOfSession(s) === yest && (HARD.has(s.type) || (s.type === 'hang' && s.style !== 'test')));
  if (hardYest || ld.level === 'high') {
    const k = planDrills()[0], d = DRILLS[k];
    return { type: d.type || 'tech', style: d.type ? null : k, why: hardYest ? t('Yesterday was a hard day, so today is for technique.') : t('Your fingers have worked hard this week, so today is for technique.'), light: true };
  }
  const order = ['limit', 'grip', 'fourx4', 'pyramid'], last = mine.slice().reverse().find(s => order.includes(s.type));
  const next = order[last ? (order.indexOf(last.type) + 1) % order.length : 0];
  return { type: next, style: next === 'grip' ? weakStyles()[0] : null, why: last ? t('Last time was {type}, so today is {next}.', { type: lc(sessName(last.type, last.style)), next: lc(sessName(next, next === 'grip' ? weakStyles()[0] : null)) }) : '' };
}
// hangs fit in when you're V4 or up, haven't hung in 3 days and didn't go hard yesterday
function hangsDue(light) {
  if (light || myLevel() < 4 || !hangPairs('crimp').length) return null;
  const last = hangSessions().filter(s => s.style !== 'test').pop();
  if (last && (Date.now() - last.startedAt) < 3 * 864e5) return null;
  return last && last.style === 'repeat' ? 'max' : 'repeat';
}
function todayCard() {
  const pl = planOf(), busy = !!(S.active || V.hang), when = dayName(today(), { weekday: 'long', day: 'numeric', month: 'short' });
  const warm = `<button class="btn" data-act="warmupStart" ${busy ? 'disabled' : ''}>${ICON.train}${t('Warm-up routine')}</button>`;
  if (pl && pl.sessions.some(x => !x.done)) {
    const d = planToday(pl), extra = d.kind === 'rest' ? (() => { const k = planDrills()[0]; return `<p class="small" style="margin-top:8px">${t('Feel like moving? A light option:')} <button class="linkbtn" data-act="techStart" data-k="${k}">${t(DRILLS[k].name)}</button></p>`; })() : '';
    return `<section class="card today"><p class="eyebrow">${when}</p>${planHeadHTML(pl)}${extra}
    <div class="row wrap" style="margin-top:10px">${warm}</div>${loadLine()}</section>`;
  }
  const p = todayPick();
  if (p.done) return `<section class="card today"><p class="eyebrow">${when}</p><h2 class="ph">${t('Done for today')}</h2><p class="small muted">${sessName(p.done.type, p.done.style)}</p><p class="small">${t('Rest well. Fingers grow stronger on the days off.')}</p></section>`;
  const T = SESSION_TYPES[p.type], d = drillOf(p.type, p.style), hd = hangsDue(p.light);
  return `<section class="card today"><p class="eyebrow">${when}</p>
  <h2 class="ph">${t('Today: {type}', { type: sessName(p.type, p.style) })}</h2>
  <p class="small muted">${d ? t(d.line) : stLine(T)}${p.why ? ' ' + p.why : ''}</p>
  <div class="row wrap" style="margin-top:10px"><button class="btn primary" data-act="todayGo" data-v="${p.type}" data-s="${p.style || ''}" ${busy ? 'disabled' : ''}>${ICON.play}${t('Start this session')}</button>${warm}</div>
  ${hd ? `<p class="small" style="margin-top:8px">${t('Also good today:')} <button class="linkbtn" data-act="hangOpen" data-v="${hd}">${t(HANG_TYPES[hd].name)}</button></p>` : ''}
  <p class="small muted" style="margin-top:8px">${t('No plan yet. A 4-week plan picks every session for you and puts them on your training days.')} <button class="linkbtn" data-act="openSect" data-k="plan">${t('Build one')}</button></p>
  ${loadLine()}</section>`;
}
function viewTrain() {
  const L = myLevel(), a = S.active, mine = a && a.cid === me().id, angle = S.set.angle;
  const recent = S.sessions.filter(s => s.cid === me().id).slice(-3).reverse();
  const weak = weakStyles()[0], pl = planOf(), gc = gradeCheck(me().id);
  const cards = TYPE_ORDER.map((k, i) => { const T = SESSION_TYPES[k], g = gradePlan(k, L, weak);
    const range = k === 'steeper' ? t('Your sends') : g.length ? (Math.min(...g) === Math.max(...g) ? 'V' + g[0] : `V${Math.min(...g)}–V${Math.max(...g)}`) : t('Any');
    return `<button class="tcard" data-act="startType" data-v="${k}"${k === 'grip' ? ` data-s="${weak}"` : ''} ${a ? 'disabled' : ''}><span class="num" aria-hidden="true">${i + 1}</span><span class="tn">${sessName(k, k === 'grip' ? weak : null)}<small>${range}</small></span><span class="tl">${stLine(T)}</span></button>`; }).join('');
  const planSub = !pl ? t('Not started') : pl.sessions.every(x => x.done) ? t('Plan done') : (() => { const n = pl.sessions.filter(x => x.done).length; return t('{n} of {m} sessions done', { n, m: pl.sessions.length }); })();
  const lastS = recent[0];
  return `<div class="panel-in">
  <p class="eyebrow">${t('Sessions at {a}°', { a: angle })}</p><h1 class="h1">${t('Train')}</h1>
  ${a ? sessionBanner(true) : todayCard()}
  <div class="levelrow card">
    <div><span class="eyebrow">${t('Your level')}</span><b class="gnum">V${L}</b><span class="muted small">${levelWhy()}</span></div>
    <label class="field" style="margin:0"><span class="sr">${t('Set your level')}</span><select data-in="level" aria-label="${t('Your level')}">
      <option value="auto"${me().level == null ? ' selected' : ''}>${t('Automatic')}</option>${GRADES.map(g => `<option value="${g}"${me().level === g ? ' selected' : ''}>V${g}</option>`).join('')}</select></label>
  </div>
  <div class="sects">
  ${sect('plan', t('4-week plan'), planSub, planCard(!(pl && pl.sessions.some(x => !x.done))))}
  ${sect('check', t('Grade check'), gc.solid >= 0 ? t('Solid at V{g}', { g: gc.solid }) : t('No solid grade yet'), gradeCheckCard())}
  ${sect('sessions', t('Sessions'), t('Problems picked or set around your level at {a}°', { a: angle }), `<div class="tcards">${cards}</div>
    <button class="btn block" style="margin-top:10px" data-act="newCircuit">${ICON.wand}${t('Make a circuit: auto-set a list for today')}</button>
    ${a && !mine ? `<p class="small muted" style="margin-top:8px">${t('One session at a time. End {name}’s session to start a new one.', { name: bdi(climberName(a.cid)) })}</p>` : ''}`)}
  ${sect('tech', t('Technique drills'), t('Footwork and body position'), techSection())}
  ${sect('strength', t('Finger strength'), t('Hangs, a strength test and the warm-up routine'), `<button class="btn block" data-act="warmupStart" ${a ? 'disabled' : ''}>${ICON.train}${t('Warm-up routine, about 5 minutes')}</button>${strengthSection()}`)}
  ${sect('ladders', t('Route ladders at {a}°', { a: angle }), t('Three fixed problems a grade for each hold style'), ladderSection())}
  ${sect('recent', t('Recent sessions'), lastS ? t('Last: {type}, {date}', { type: lastS.type === 'hang' ? t(HANG_TYPES[lastS.style].name) : sessName(lastS.type, lastS.style), date: fmtDate(dayOfSession(lastS)) }) : t('None yet'),
    recent.length ? `<ul class="sesslist">${recent.map(sessionRow).join('')}</ul><button class="btn ghost" data-act="tab" data-tab="log">${t('See all in Progress')}</button>` : `<p class="small muted">${t('Nothing yet. Your first session shows up here.')}</p>`)}
  </div>
</div>`;
}
const TODAY_ACTIONS = {
  todayGo(el) { if (S.active || V.hang) return; sheetStart(el.dataset.v, 0, false, { style: el.dataset.s || null, plan: null }); },
  openSect(el) { const d = $('details[data-sect="' + el.dataset.k + '"]'); if (d) { d.open = true; d.scrollIntoView({ behavior: 'smooth', block: 'start' }); } },
};
const climberName = id => { const c = S.climbers.find(x => x.id === id); return c ? cn(c) : t('Someone'); };
const fmtDur = ms => { const m = Math.max(0, Math.round(ms / 60000)); return m < 60 ? t('{m} min', { m }) : t('{h} h {m} min', { h: Math.floor(m / 60), m: String(m % 60).padStart(2, '0') }); };
const clockText = ms => { const s = Math.max(0, Math.round(ms / 1000)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
function sessionTotals(s) { // added up from the logbook, so deleting an entry fixes the totals
  const rows = myEntries(s.cid).filter(r => r.e.sid === s.id);
  const sends = rows.filter(r => r.e.sent || r.e.flash);
  return { tries: rows.reduce((a, r) => a + (r.e.tries || 0), 0), sends: sends.length, flashes: rows.filter(r => r.e.flash).length,
    hardest: sends.some(r => r.p) ? Math.max(...sends.filter(r => r.p).map(r => gradeOf(r.p))) : null, problems: new Set(rows.map(r => r.pid)).size };   // sends on deleted problems have no grade
}
function sessionRow(s) {
  if (s.type === 'hang') return hangRow(s);
  const tot = sessionTotals(s), T = SESSION_TYPES[s.type] || SESSION_TYPES.free;
  return `<li><span class="sd">${fmtDate(new Date(s.startedAt).toISOString().slice(0, 10))}</span><span class="t"><b>${sessName(s.type, s.style)}</b><span class="muted small">${joinList([deg(s.angle), fmtDur((s.endedAt || Date.now()) - s.startedAt), tp('{n} try|{n} tries', tot.tries), tp('{n} send|{n} sends', tot.sends)])}</span></span><span class="g gnum">${tot.hardest == null ? '–' : 'V' + tot.hardest}</span></li>`;
}
function sessionBanner(big) {
  const a = S.active; if (!a) return '';
  const mine = a.cid === me().id, T = SESSION_TYPES[a.type] || SESSION_TYPES.free, tot = sessionTotals(a);
  if (!mine) return `<div class="sessbar other"><span class="sbt"><b>${t('{name}’s {type} session is running', { name: bdi(climberName(a.cid)), type: lc(sessName(a.type, a.style)) })}</b></span><span class="sbb"><button class="btn" data-act="useClimber" data-id="${a.cid}">${t('Switch')}</button><button class="btn" data-act="endSession">${t('End it')}</button></span></div>`;
  const qn = a.queue.length, plan = qn ? (a.rounds > 1 ? t('{n} problems × {r} rounds', { n: qn, r: a.rounds }) : tp('{n} problem|{n} problems', qn)) : '';
  return `<div class="sessbar${big ? ' big' : ''}"><span class="sbt"><b>${sessName(a.type, a.style)}</b> <span class="muted">·</span> <span id="sessClock" dir="ltr">${clockText(Date.now() - a.startedAt)}</span><br><span class="small muted">${joinList([tp('{n} try|{n} tries', tot.tries), tp('{n} send|{n} sends', tot.sends), plan])}</span></span>
    <span class="sbb">${qn ? `<button class="btn primary" data-act="resumeSession">${ICON.wall}${t('Wall view')}</button>` : ''}<button class="btn" data-act="endSession">${ICON.flag}${t('End')}</button></span></div>`;
}

// ---- starting a session ----
function sheetStart(type, seed, allNew, opt = {}) { // opt: { style } for grip school or the drill, { plan: { id, i } } when started from the 4-week plan
  const T = SESSION_TYPES[type], L = myLevel(), angle = S.set.angle;
  seed = seed || ((Math.random() * 1e9) | 0);
  const prev = SH && SH.type === type ? SH : null;
  const style = type === 'grip' ? (opt.style || (prev && prev.style) || weakStyles(angle, L)[0]) : type === 'tech' ? (opt.style || (prev && prev.style)) : null;
  const drill = drillOf(type, style);
  const plan = opt.plan !== undefined ? opt.plan : prev ? prev.plan : null;
  const pick = type === 'free' ? { pids: [], fresh: [] } : pickSession(type, L, angle, seed, allNew, style);
  const byId = new Map(pick.fresh.map(p => [p.id, p]));
  const P = id => byId.get(id) || getProblem(id);
  const st = { type, seed, style, plan, pids: pick.pids, fresh: pick.fresh, rest: prev ? prev.rest : drill ? drill.rest : T.rest, rounds: prev ? prev.rounds : T.rounds };
  const steep = id => { const x = pick.steep && pick.steep.get(id); return x ? t('set at {a}°, about V{g} at {b}°', { a: x.p.angle, g: x.g, b: angle }) : ''; };
  const rows = pick.pids.map(id => { const p = P(id); return `<li><span class="g gnum">V${gradeOf(p)}</span><span class="t"><b>${isProject(p.id) ? `<i class="proj">${ICON.starOn}</i>` : ''}${esc(pname(p))}</b><span class="muted small">${joinList([steep(id) || (byId.has(id) ? t('new, auto-set for this session') : p.auto ? t('auto-set') : t('by {name}', { name: bdi(p.setter || t('you')) })), ['sent', 'flash'].includes(statusOf(id)) && !steep(id) ? t('sent before') : ''])}</span></span></li>`; }).join('');
  const none = type === 'steeper' ? t('Steeper repeats use problems you’ve sent that were set 5–10° below {a}°. Send some at a lower angle first, or set the board steeper.', { a: angle }) : t('No problems fit at {a}°. Try another angle or level.', { a: angle });
  openSheet(`<h2>${t('{type} at {a}°', { type: sessName(type, style), a: angle })}</h2><p class="small muted">${type === 'tech' ? t(drill.line) : stLine(T)}</p>
  ${drill ? drillHow(drill, angle) + `<h3 class="h2">${t('Problems')}</h3>` : ''}
  ${type === 'grip' ? `<div class="field"><span>${t('Style')}</span><div class="chips">${TRAIN_STYLES.map(k => `<button class="chip" data-act="stStyle" data-v="${k}" aria-pressed="${k === style}">${t(STYLE_INFO[k].label)}</button>`).join('')}</div></div>` : ''}
  ${plan ? `<p class="small"><b>${t('Part of your 4-week plan.')}</b> ${t('It’s ticked off when you end the session.')}</p>` : ''}
  ${type === 'free' ? '' : pick.pids.length ? `<ul class="pickl">${rows}</ul>` : `<p class="warn">${none}</p>`}
  ${type === 'free' || type === 'steeper' ? '' : `<div class="row wrap"><button class="btn" data-act="reshuffle">${ICON.shuffle}${t('Pick others')}</button><button class="btn" data-act="freshPick">${ICON.wand}${t('Set new ones')}</button></div>`}
  ${T.rest ? `<div class="field"><span>${type === 'fourx4' ? t('Rest between rounds') : type === 'limit' ? t('Rest between tries') : t('Rest between problems')}</span><div class="stepper"><button data-act="stRest" data-d="-30" aria-label="${t('Shorter rest')}">−</button><output id="stRest" dir="ltr">${clockText(st.rest * 1000)}</output><button data-act="stRest" data-d="30" aria-label="${t('Longer rest')}">+</button></div></div>` : ''}
  ${type === 'fourx4' ? `<div class="field"><span>${t('Rounds')}</span><div class="stepper"><button data-act="stRounds" data-d="-1" aria-label="${t('Fewer rounds')}">−</button><output id="stRounds">${st.rounds}</output><button data-act="stRounds" data-d="1" aria-label="${t('More rounds')}">+</button></div></div>` : ''}
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="startSession" ${type === 'free' || pick.pids.length ? '' : 'disabled'}>${ICON.play}${t('Start')}</button></div>`, st);
}
function startSession() {
  const st = SH; if (!st || !st.type) return;
  unlockAudio();
  for (const p of st.fresh) if (st.pids.includes(p.id)) { S.mine.set(p.id, p); S.pending.add('p:' + p.id); }
  if (st.fresh.length) { saveLocal(); flushPending(); }
  S.active = { id: uid(), cid: me().id, type: st.type, angle: S.set.angle, startedAt: Date.now(), queue: st.pids.slice(), rounds: st.rounds || 1, round: 1, rest: st.rest || 0 };
  if (st.style) S.active.style = st.style;
  if (st.plan) S.active.plan = st.plan; // ticked off in the plan when the session ends
  saveExtras(); closeSheet();
  if (S.active.queue.length) openWall(S.active.queue, 0, sessName(st.type, st.style), 'session');
  else { V.tab = 'climb'; V.route = 'list'; render(true); }
  toast(t('{type} session started', { type: sessName(st.type, st.style) }));
}
function endSession() {
  const a = S.active; if (!a) return;
  if (V.wall) flushTries();
  const s = Object.assign({}, a, { endedAt: Date.now() }); delete s.restUntil;
  S.sessions.push(s); S.active = null; V.timer = null;
  const ticked = planTick(s); saveExtras();
  const tot = sessionTotals(s);
  V.wall = null; render(true); lightsClear();
  const mins = Math.max(0, Math.round((s.endedAt - s.startedAt) / 60000));
  openSheet(`<h2>${t('{type} done', { type: sessName(s.type, s.style) })}</h2><div class="stats" style="margin-top:12px"><div><b>${mins}</b><span>${tp('Minute|Minutes', mins)}</span></div><div><b>${tot.tries}</b><span>${tp('Try|Tries', tot.tries)}</span></div><div><b>${tot.sends}</b><span>${tp('Send|Sends', tot.sends)}</span></div><div><b>${tot.hardest == null ? '–' : 'V' + tot.hardest}</b><span>${t('Hardest')}</span></div></div>
  <p class="small muted" style="margin-top:12px">${t('Saved to Progress.')} ${ticked ? t('Ticked off in your plan.') + ' ' : ''}${tot.flashes ? t('{n} flashed.', { n: tot.flashes }) + ' ' : ''}${t('Well climbed.')}</p>
  ${drillRateHTML(s)}
  <div class="foot"><button class="btn primary" data-act="closeSheet">${t('Done')}</button></div>`, { sid: s.id });
}

// ---- wall view ----
function openWall(queue, idx, title, source) {
  V.wall = { queue: queue.slice(), idx: idx || 0, title, source, tries: 0, mirror: false };
  if (S.active && source === 'session' && S.active.pos != null) V.wall.idx = Math.min(S.active.pos, queue.length - 1);
  closeSheet(); render(true);
  requestAnimationFrame(() => Board.fit());
}
function closeWall() { flushTries(); V.wall = null; render(true); requestAnimationFrame(() => Board.fit()); }
// tries tapped on a problem but not yet saved become a "Still working" entry when you move on
function flushTries() {
  const w = V.wall; if (!w || !w.tries) return;
  const pid = w.queue[w.idx]; if (!getProblem(pid)) return;
  addEntry(pid, { tries: w.tries, angle: S.set.angle, mirrored: w.mirror });
  toast(t('Logged {tries} on {name}', { tries: tp('{n} try|{n} tries', w.tries), name: iso(pname(getProblem(pid))) }));
  w.tries = 0;
}
function wallStep(d) {
  const w = V.wall; if (!w) return;
  flushTries(); w.mirror = false;
  const a = S.active, n = w.queue.length;
  if (w.source === 'session' && a && a.type === 'fourx4' && d > 0 && w.idx === n - 1) { // end of a round
    if (a.round < a.rounds) { a.round++; w.idx = 0; a.pos = 0; saveExtras(); startRest(a.rest, t('Round {r} of {n} next', { r: a.round, n: a.rounds })); render(); return; }
    toast(t('That was the last round. Tap End when you’re done.')); return;
  }
  w.idx = (w.idx + d + n) % n;
  if (w.source === 'session' && a) { a.pos = w.idx; saveExtras(); }
  render(); requestAnimationFrame(() => Board.fit());
}
function wallFell() {
  const w = V.wall; if (!w) return;
  w.tries++; if (NATIVE) window.ZK_NATIVE.tap();
  const a = S.active;
  if (w.source === 'session' && a && a.type === 'limit' && a.rest) startRest(a.rest, t('Next try'));
  render();
}
function wallSent() {
  const w = V.wall; if (!w) return;
  const pid = w.queue[w.idx], p = getProblem(pid); if (!p) return;
  const first = !logOf(pid).length && w.tries === 0;
  const entry = addEntry(pid, { tries: w.tries + 1, sent: true, flash: first, angle: S.set.angle, mirrored: w.mirror });
  const a = S.active, drill = w.source === 'session' && a ? drillOf(a.type, a.style) : null;
  if (!drill || drill.vote) w.vote = { pid, eid: entry.id, g: gradeOf(p) }; // ask how it felt: that's how grades learn (not when a drill's rule changes how hard it is)
  toast(first ? t('Flash! {name} logged', { name: iso(pname(p)) }) : tp('Sent {name} in {n} try|Sent {name} in {n} tries', w.tries + 1, { name: iso(pname(p)) }));
  w.tries = 0; if (NATIVE) window.ZK_NATIVE.tap();
  if (w.source === 'session' && a) {
    if (a.type === 'fourx4') { wallStep(1); return; }
    if (a.rest && (a.type === 'limit' || a.type === 'pyramid')) startRest(a.rest, t('Next problem'));
  }
  render();
}
function viewWall() {
  const w = V.wall, pid = w.queue[w.idx], p = getProblem(pid);
  if (!p) { // deleted since (here or on another phone): go on to the next problem that's still there, else leave
    const n = w.queue.length; let k = 1; while (k < n && !getProblem(w.queue[(w.idx + k) % n])) k++;
    if (k >= n) { V.wall = null; return viewClimb(); }
    w.idx = (w.idx + k) % n; if (w.source === 'session' && S.active) S.active.pos = w.idx;
    return viewWall();
  }
  const a = S.active, inSess = w.source === 'session' && a;
  const where = inSess && a.type === 'fourx4' ? t('round {r}/{n}, {i}/{m}', { r: a.round, n: a.rounds, i: w.idx + 1, m: w.queue.length }) : t('{i} of {n}', { i: w.idx + 1, n: w.queue.length });
  const st = statusOf(pid);
  const sub = [deg(p.angle) + (w.mirror ? ' ' + t('mirrored') : ''), esc(w.title), where, st === 'sent' || st === 'flash' ? t('sent before') : ''].filter(Boolean).join(' · ');
  return `<div class="wall">
  <div class="wtop">
    <button class="btn ghost icon" data-act="closeWall" aria-label="${t('Close wall view')}">${ICON.close}</button>
    <div class="wtitle"><span class="g gnum">V${gradeOf(p)}</span><span class="wn"><b>${esc(pname(p))}</b><small>${sub}</small></span></div>
    ${w.queue.length > 1 ? `<button class="btn ghost icon" data-act="wallPrev" aria-label="${t('Previous problem')}">${ICON.left}</button><button class="btn ghost icon" data-act="wallNext" aria-label="${t('Next problem')}">${ICON.right}</button>` : ''}
  </div>
  ${wallRule()}${careWarn(p, w.mirror)}
  <div class="wbtns">
    <button class="btn wfell" data-act="wallFell"><span>${t('Fell')}</span><small>${w.tries ? tp('{n} try so far|{n} tries so far', w.tries) : t('add a try')}</small></button>
    <button class="btn primary wsent" data-act="wallSent">${ICON.check}<span>${w.tries ? t('Sent') : logOf(pid).length ? t('Sent first go') : t('Flashed')}</span></button>
  </div>
  ${w.vote && w.vote.pid === pid ? `<div class="wvote" role="group" aria-label="${t('How did it feel')}"><span class="eyebrow">${t('V{g} felt', { g: w.vote.g })}</span><button class="btn" data-act="vote" data-d="-1">${t('Soft')}</button><button class="btn" data-act="vote" data-d="0">${t('Right')}</button><button class="btn" data-act="vote" data-d="1">${t('Hard')}</button></div>` : ''}
  <div class="wmore"><button class="btn ghost" data-act="wallMirror" aria-pressed="${w.mirror}">${ICON.mirror}${t('Mirror')}</button>${betaOf(pid) || videosOf(pid).length ? `<button class="btn ghost" data-act="wallBeta">${ICON.edit}${t('Beta')}</button>` : ''}${inSess ? `<button class="btn ghost" data-act="restNow">${ICON.train}${t('Rest {time}', { time: clockText(a.rest * 1000) })}</button><button class="btn ghost" data-act="endSession">${ICON.flag}${t('End session')}</button>` : `<button class="btn ghost" data-act="restNow">${ICON.train}${t('Rest {time}', { time: '3:00' })}</button>`}</div>
</div>`;
}

// ---- rest timer ----
let audioCtx = null;
function unlockAudio() { try { if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)(); if (audioCtx.state === 'suspended') audioCtx.resume(); } catch (e) { audioCtx = null; } }
function beep() {
  if (!S.set.sound || !audioCtx) return;
  try {
    const t0 = audioCtx.currentTime;
    for (const [dt, f] of [[0, 880], [0.28, 880], [0.56, 1320]]) {
      const o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.frequency.value = f; o.type = 'sine'; o.connect(g); g.connect(audioCtx.destination);
      g.gain.setValueAtTime(0.0001, t0 + dt); g.gain.exponentialRampToValueAtTime(0.4, t0 + dt + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dt + 0.22);
      o.start(t0 + dt); o.stop(t0 + dt + 0.24);
    }
  } catch (e) { /* no sound available */ }
}
function startRest(sec, label) {
  if (!sec) return; unlockAudio();
  V.timer = { until: Date.now() + sec * 1000, total: sec * 1000, label: label || t('Rest') };
  const el = $('#timer'); if (el) delete el.dataset.on; // redraw with the new label
  tickTimer(); lightsUpdate(); // the problem dims on the board while you rest
}
function tickTimer() {
  const el = $('#timer'), c = $('#sessClock');
  if (c && S.active) c.textContent = clockText(Date.now() - S.active.startedAt);
  if (!el) return;
  const tm = V.timer;
  if (!tm) { if (el.dataset.on) { el.innerHTML = ''; delete el.dataset.on; } return; }
  const left = tm.until - Date.now();
  if (left <= 0) {
    V.timer = null; el.innerHTML = ''; delete el.dataset.on; lightsUpdate(); // rest over: full brightness again
    if (NATIVE) window.ZK_NATIVE.buzz(); else if (navigator.vibrate) { try { navigator.vibrate([300, 120, 300]); } catch (e) { /* ignore */ } }
    beep(); toast(tm.label === t('Rest') ? t('Rest over. Climb!') : t('{label}. Climb!', { label: tm.label }));
    return;
  }
  const html = `<div class="tbig" dir="ltr">${clockText(left)}</div><div class="tl">${tm.label === t('Rest') ? t('Rest') : t('Rest · {label}', { label: esc(tm.label) })}</div><div class="tbar"><i style="width:${(1 - left / tm.total) * 100}%"></i></div><div class="tb"><button class="btn" data-act="restAdd">${t('+30 s')}</button><button class="btn" data-act="restSkip">${t('Skip')}</button></div>`;
  if (!el.dataset.on) { el.dataset.on = '1'; el.innerHTML = html; }
  else { el.querySelector('.tbig').textContent = clockText(left); el.querySelector('.tbar i').style.width = (1 - left / tm.total) * 100 + '%'; }
}
