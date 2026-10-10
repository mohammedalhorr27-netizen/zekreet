// ================= Phase 2: grades that learn, style profile, circuits, hold stats, beta =================

// ---- a cheap version counter: anything cached below is rebuilt after data changes ----
let DV = 0;
const bumpData = () => { DV++; };
const memo = (fn, keyFn) => { let k = null, v; return (...a) => { const nk = DV + '|' + keyFn(...a); if (nk !== k) { k = nk; v = fn(...a); } return v; }; };

// ---- grade votes: each climber's latest "how hard it felt" is one vote, the setter's grade is another ----
function votesOf(pid) {
  const l = S.logs.get(pid); if (!l) return [];
  const latest = new Map();
  for (const e of l.entries) {
    if (e.del || e.felt == null) continue;
    const c = cidOf(e), prev = latest.get(c);
    if (!prev || (e.date + e.id) > (prev.date + prev.id)) latest.set(c, e);
  }
  return [...latest.values()].map(e => e.felt);
}
// the grade everyone sees: the setter's call, pulled toward the climbers' votes
function gradeOf(p) {
  if (!p) return 0;
  const v = votesOf(p.id); if (!v.length) return p.grade;
  return Math.max(0, Math.min(17, Math.round((p.grade + v.reduce((a, x) => a + x, 0)) / (v.length + 1))));
}
function voteText(p) {
  const n = votesOf(p.id).length; if (!n) return '';
  const g = gradeOf(p), v = votesOf(p.id);
  if (g !== p.grade) return tp('set as V{g}, {n} vote|set as V{g}, {n} votes', n, { g: p.grade });
  return v.every(x => x === p.grade) ? tp('{n} vote agrees|{n} votes agree', n) : tp('{n} vote|{n} votes', n);
}
// quick vote after a send in wall view: Soft, Right or Hard compared with the grade shown
function castVote(d) {
  const w = V.wall, v = w && w.vote; if (!v) return;
  const l = S.logs.get(v.pid); if (!l) return;
  const felt = Math.max(0, Math.min(17, v.g + d));
  putLog(v.pid, l.entries.map(e => e.id === v.eid ? Object.assign({}, e, { felt }) : e));
  w.vote = null; render();
  toast(d < 0 ? t('Logged as soft, V{g}', { g: felt }) : d > 0 ? t('Logged as hard, V{g}', { g: felt }) : t('Logged as V{g}, spot on', { g: felt }));
}

// ---- hold styles: what a problem is made of ----
const STYLE_CAT = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'pinch', pocket: 'pocket', jug: 'jug', minijug: 'jug' }; // by grip class
const STYLE_INFO = {
  crimp: { name: N('Crimps and rails'), label: N('Crimps'), short: N('crimp'), setter: 'crimps' },
  pinch: { name: N('Pinches and slopers'), label: N('Pinch, sloper'), short: N('pinch and sloper'), setter: 'pinches' },
  pocket: { name: N('Pockets'), label: N('Pockets'), short: N('pocket'), setter: 'pockets' },
  jug: { name: N('Jugs'), label: N('Jugs'), short: N('jug'), setter: 'moves' },
};
const STYLE_ORDER = ['crimp', 'pinch', 'pocket', 'jug'];
const gRange = (a, b) => a === b ? 'V' + a : `V${a}–V${b}`;
const styleCache = new Map();
function styleOf(p) { // share of each style among the hand holds; main = the style with 40% or more
  const k = p.id + '|' + p.frames;
  if (styleCache.has(k)) return styleCache.get(k);
  const hands = ZK.parse(p.frames).filter(o => o.role !== ZK.ROLE.foot && !o.hole.hold.foot);
  const shares = { crimp: 0, pinch: 0, pocket: 0, jug: 0 };
  for (const o of hands) shares[STYLE_CAT[o.hole.hold.cls]] += 1 / (hands.length || 1);
  let main = 'mixed', best = 0.4 - 1e-9;
  for (const s of STYLE_ORDER) if (shares[s] > best) { best = shares[s]; main = s; }
  const r = { shares, main }; styleCache.set(k, r); return r;
}

// ---- your grade model: how the app's estimates compare with the grades you felt ----
const estCache = new Map();
function estRaw(p, angle, mirrored, heightCm) {
  const k = p.id + '|' + (p.updatedAt || 0) + '|' + angle + '|' + (mirrored ? 1 : 0) + '|' + heightCm + '|' + p.feet;
  if (!estCache.has(k)) estCache.set(k, ZK.estimate(mirrored ? ZK.mirrorFrames(p.frames) : p.frames, angle, heightCm * 10, p.feet).raw);
  return estCache.get(k);
}
const SHRINK = 2; // a couple of pretend "spot on" votes, so one odd log doesn't swing the model
const gradeModel = memo(cid => {
  const c = S.climbers.find(x => x.id === cid) || me(), latest = new Map();
  for (const r of myEntries(cid)) if (r.p && r.e.felt != null) { const prev = latest.get(r.pid); if (!prev || (r.e.date + r.e.id) > (prev.e.date + prev.e.id)) latest.set(r.pid, r); }
  const pairs = [];
  for (const r of latest.values()) { const raw = estRaw(r.p, r.e.angle, r.e.mirrored, c.height); if (raw != null) pairs.push({ d: r.e.felt - raw, st: styleOf(r.p).main }); }
  const n = pairs.length, off = n ? pairs.reduce((a, x) => a + x.d, 0) / (n + SHRINK) : 0, by = {};
  for (const s of STYLE_ORDER) { const ps = pairs.filter(x => x.st === s); by[s] = { n: ps.length, off: (ps.reduce((a, x) => a + x.d, 0) + SHRINK * off) / (ps.length + SHRINK) }; }
  return { n, off, by };
}, cid => cid + '|' + (S.climbers.find(x => x.id === cid) || me()).height);
const MODEL_MIN = 3; // felt grades needed before estimates are adjusted for you
function myOffset(p) {
  const m = gradeModel(me().id); if (m.n < MODEL_MIN) return null;
  const st = styleOf(p).main, s = m.by[st];
  return s && s.n ? s.off : m.off;
}
const signGrades = x => { const a = Math.abs(x); return tp('{n} grade|{n} grades', a, { n: a < 0.05 ? '0' : fmtNum(a) }); };
function modelSentence(m) {
  if (m.n < MODEL_MIN) return '';
  if (Math.abs(m.off) < 0.35) return t('The app’s estimates match how problems feel to you.');
  return m.off > 0 ? t('Problems feel about {x} harder to you than the app estimates.', { x: signGrades(m.off) }) : t('Problems feel about {x} easier to you than the app estimates.', { x: signGrades(m.off) });
}

// ---- style profile (per climber) ----
const styleProfile = memo(cid => {
  const byPid = new Map();
  for (const r of myEntries(cid)) { if (!r.p) continue; const b = byPid.get(r.pid) || { p: r.p, sent: false }; if (r.e.sent || r.e.flash) b.sent = true; byPid.set(r.pid, b); }
  const rows = STYLE_ORDER.map(s => ({ s, tried: 0, sent: 0, hard: null }));
  const at = Object.fromEntries(rows.map(r => [r.s, r]));
  for (const b of byPid.values()) {
    const st = styleOf(b.p).main; if (!at[st]) continue;
    const r = at[st]; r.tried++;
    if (b.sent) { r.sent++; const g = gradeOf(b.p); r.hard = r.hard == null ? g : Math.max(r.hard, g); }
  }
  return rows;
}, cid => cid);
function weakestStyle(rows) { // the trainable style you're furthest behind in; an untried style counts first
  const cands = rows.filter(r => r.s !== 'jug');
  const untried = cands.find(r => r.tried === 0); if (untried) return untried;
  const scored = cands.filter(r => r.tried >= 2).map(r => ({ r, score: (r.hard == null ? -2 : r.hard) + r.sent / r.tried }));
  if (scored.length < 2) return null;
  scored.sort((a, b) => a.score - b.score); return scored[0].r;
}
function chartStyles(rows) {
  if (!rows.some(r => r.tried)) return null;
  const W = 360, rowH = 34, L = 132, R = 92, H = rows.length * rowH + 6, pw = W - L - R;
  let s = '';
  rows.forEach((r, i) => {
    const y = 3 + i * rowH, rate = r.tried ? r.sent / r.tried : 0, w = rate * pw, name = t(STYLE_INFO[r.s].name);
    const tip = r.tried ? t('{name}: {rest}', { name, rest: joinList([t('sent {a} of {b} ({p}%)', { a: r.sent, b: r.tried, p: Math.round(rate * 100) }), r.hard != null ? t('hardest V{g}', { g: r.hard }) : '']) }) : t('{name}: not tried yet', { name });
    s += `<g class="hit" ${tipAttr(tip)}><rect x="0" y="${y}" width="${W}" height="${rowH}" fill="transparent"/><text x="${L - 10}" y="${y + rowH / 2 + 4}" class="ct strong" text-anchor="end">${esc(t(STYLE_INFO[r.s].label))}</text>`
      + `<rect x="${L}" y="${y + 9}" width="${pw}" height="${rowH - 18}" rx="4" class="ctrack"/>`
      + (w > 0 ? `<path d="${barPath(L, y + 9, w, rowH - 18, 4, true)}" class="cbar"/>` : '')
      + `<text x="${L + pw + 8}" y="${y + rowH / 2 + 4}" class="cv">${r.tried ? `${r.sent}/${r.tried}${r.hard != null ? ' · V' + r.hard : ''}` : '–'}</text></g>`;
  });
  const table = `<table class="ctable"><tr><th>${t('Style')}</th><th>${t('Tried')}</th><th>${t('Sent')}</th><th>${t('Hardest')}</th></tr>${rows.map(r => `<tr><td>${esc(t(STYLE_INFO[r.s].name))}</td><td>${r.tried}</td><td>${r.sent}</td><td>${r.hard == null ? '–' : 'V' + r.hard}</td></tr>`).join('')}</table>`;
  const weak = weakestStyle(rows), L2 = myLevel();
  let tipBox = '';
  if (weak) {
    const fl = styleFloor(weak.s, S.set.angle), from = Math.max(Math.max(0, L2 - 2), fl), to = Math.max(L2, from), sh = t(STYLE_INFO[weak.s].short);
    const line1 = weak.tried ? t('{name} are your weakest style so far.', { name: t(STYLE_INFO[weak.s].name) }) : t('You haven’t tried a {style} problem yet.', { style: sh });
    const line2 = fl > L2 ? t('At {a}°, problems made mostly of {style} holds start around V{fl}.', { a: S.set.angle, style: sh, fl }) : '';
    tipBox = `<div class="suggest"><p class="small">${line1}${line2 ? ' ' + line2 : ''}</p><button class="btn primary" data-act="styleCircuit" data-s="${weak.s}">${ICON.wand}${t('Set a {style} circuit, {range}', { style: sh, range: gRange(from, to) })}</button></div>`;
  }
  return chartCard(t('Sends by hold style'), t('Share of problems sent. A problem counts toward a style when at least 40% of its hand holds are that type.'),
    `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Sends by hold style')}">${s}</svg>`, table, true).replace('</section>', tipBox + '</section>');
}
function chartModel(m) {
  const head = `<section class="card chart"><h3>${t('How grades fit you')}</h3>`;
  if (m.n < MODEL_MIN) return head + `<p class="small muted">${t('After a send in wall view, tap Soft, Right or Hard. Once you’ve rated {min} problems, the app adjusts its grade estimates to you. {n} of {min} so far.', { min: MODEL_MIN, n: m.n })}</p></section>`;
  const rows = [{ k: t('All problems'), n: m.n, off: m.off }].concat(STYLE_ORDER.filter(s => m.by[s].n >= 2).map(s => ({ k: t(STYLE_INFO[s].label), n: m.by[s].n, off: m.by[s].off })));
  const W = 360, rowH = 30, L = 132, R = 16, pw = W - L - R, mid = L + pw / 2, max = Math.max(1.5, ...rows.map(r => Math.abs(r.off))), X = v => mid + v / max * pw / 2;
  let s = `<line x1="${mid}" x2="${mid}" y1="0" y2="${rows.length * rowH + 4}" class="ca"/>`;
  rows.forEach((r, i) => {
    const y = 2 + i * rowH, x = X(r.off), harder = r.off >= 0;
    const tip = (harder ? t('{k}: feels {x} harder than estimated, from {rated}', { k: r.k, x: signGrades(r.off), rated: tp('{n} rated problem|{n} rated problems', r.n) }) : t('{k}: feels {x} easier than estimated, from {rated}', { k: r.k, x: signGrades(r.off), rated: tp('{n} rated problem|{n} rated problems', r.n) }));
    s += `<g class="hit" ${tipAttr(tip)}><rect x="0" y="${y}" width="${W}" height="${rowH}" fill="transparent"/><text x="${L - 10}" y="${y + rowH / 2 + 4}" class="ct strong" text-anchor="end">${esc(r.k)}</text>`
      + (Math.abs(x - mid) > 0.5 ? `<path d="${barPath(Math.min(x, mid), y + 8, Math.abs(x - mid), rowH - 16, 3, true)}" class="cbar${harder ? '' : ' ctx'}"${harder ? '' : ` transform="rotate(180 ${(x + mid) / 2} ${y + rowH / 2})"`}/>` : '')
      + `<text x="${harder ? Math.max(x, mid) + 6 : Math.min(x, mid) - 6}" y="${y + rowH / 2 + 4}" class="cv" text-anchor="${harder ? 'start' : 'end'}">${(r.off >= 0 ? '+' : '−') + fmtNum(Math.abs(r.off))}</text></g>`;
  });
  const H = rows.length * rowH + 22;
  s += `<text x="${L}" y="${H - 4}" class="ct">${t('easier')}</text><text x="${W - R}" y="${H - 4}" class="ct" text-anchor="end">${t('harder')}</text>`;
  const table = `<table class="ctable"><tr><th>${t('Problems')}</th><th>${t('Rated')}</th><th>${t('Difference')}</th></tr>${rows.map(r => `<tr><td>${esc(r.k)}</td><td>${r.n}</td><td>${(r.off >= 0 ? '+' : '−') + fmtNum(Math.abs(r.off))}</td></tr>`).join('')}</table>`;
  return chartCard(t('How grades fit you'), modelSentence(m) + ' ' + t('Estimates in problem view are adjusted by these amounts.'), `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('How grades fit you')}">${s}</svg>`, table);
}

// ---- circuit builder: auto-set a list sized to a session ----
const CIRCUIT_STYLES = [['mixed', N('Mixed')], ['crimps', N('Crimps')], ['pinches', N('Pinches and slopers')], ['pockets', N('Pockets')], ['moves', N('Big moves')]];
const SETTER_CAT = { crimps: 'crimp', pinches: 'pinch', pockets: 'pocket' }; // auto-setter style -> hold style
// the easiest grade at which a problem can be mostly one style: about a grade above that style's easiest hold
// (Set 01 ASA v6 at 20°: pinches and slopers are rated from V1, pockets from V2, edges and crimps from V2)
function styleFloor(cat, angle) {
  let g = 99; for (const h of ZK.holds) if (!h.foot && !h.low && STYLE_CAT[h.cls] === cat) g = Math.min(g, ZK.handGrade(h, angle));
  return g === 99 ? 0 : Math.max(0, Math.ceil(g + 1 - 1e-9));
}
function sheetCircuit(pre) {
  const L = myLevel(), st = Object.assign({ style: 'mixed', count: 6, from: Math.max(0, L - 2), to: L, angle: S.set.angle }, pre || {});
  const cat = SETTER_CAT[st.style];
  if (cat) { const fl = styleFloor(cat, st.angle); if (st.from < fl) { st.from = Math.min(12, fl); st.to = Math.max(st.to, st.from); } }
  openSheet(`<h2>${t('Make a circuit')}</h2><p class="small muted">${t('The auto-setter makes a new set of problems, spread across the grades you pick, and saves them as a list you can climb in wall view.')}</p>
  <div class="field"><span>${t('Problems')}</span><div class="stepper"><button data-act="ciCount" data-d="-1" aria-label="${t('Fewer problems')}">−</button><output id="ciCount">${st.count}</output><button data-act="ciCount" data-d="1" aria-label="${t('More problems')}">+</button></div></div>
  <div class="row"><label class="field" style="flex:1"><span>${t('From')}</span><select id="ciFrom">${gradeOptions(st.from, 0, 12)}</select></label><label class="field" style="flex:1"><span>${t('To')}</span><select id="ciTo">${gradeOptions(st.to, 0, 12)}</select></label><label class="field" style="flex:1"><span>${t('Angle')}</span><select id="ciAngle">${angleOptions(st.angle)}</select></label></div>
  <div class="field"><span>${t('Style')}</span><div class="chips">${CIRCUIT_STYLES.map(([v, label]) => `<button class="chip" data-act="ciStyle" data-v="${v}" aria-pressed="${v === st.style}">${t(label)}</button>`).join('')}</div></div>
  <label class="field"><span>${t('List name')}</span><input type="text" id="ciName" maxlength="40" placeholder="${t('Name it, or leave blank')}"></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="makeCircuit">${ICON.wand}${t('Make it')}</button></div>`, st);
}
function makeCircuit() {
  const st = SH; let from = +$('#ciFrom').value, to = +$('#ciTo').value; const angle = +$('#ciAngle').value, n = st.count;
  if (from > to) [from, to] = [to, from];
  const taken = new Set(allProblems().map(p => p.name)), made = [];
  const nameFor = base => { let nm = base; for (const r of ['II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']) { if (!taken.has(nm)) break; nm = base + ' ' + r; } if (taken.has(nm)) nm = base + ' ' + Date.now().toString(36).slice(-3); taken.add(nm); return nm; };
  for (let i = 0; i < n; i++) {
    const g = Math.round(from + (to - from) * (n === 1 ? 1 : i / (n - 1)));
    // several tries per slot; keep the one closest in grade with the most holds in the chosen style
    const cat = SETTER_CAT[st.style]; let r = null, best = -1;
    for (let k = 0; k < (cat ? 8 : 3); k++) {
      const x = ZK.generate({ grade: g, angle, height: me().height * 10, style: st.style, seed: (Math.random() * 1e9) | 0 });
      if (!x || Math.abs(x.grade - g) > 1) continue;
      const share = cat ? styleOf({ id: 'tmp' + k + '_' + i, frames: x.frames }).shares[cat] : 0, score = share - Math.abs(x.grade - g) * 0.25;
      if (score > best) { best = score; r = x; }
      if (!cat) break;
    }
    if (!r) continue;
    made.push({ id: uid(), name: nameFor(t(r.name)), grade: r.grade, angle, frames: r.frames, feet: r.feet, notes: '', tags: ['circuit', st.style], setter: 'Zekreet auto-setter', auto: true, set: ZK.SET.id, createdAt: Date.now() + i });
  }
  if (!made.length) { toast(t('Nothing fits V{from}–V{to} at {a}°. Try a steeper angle or easier grades.', { from, to, a: angle })); return; }
  for (const p of made) { S.mine.set(p.id, p); S.pending.add('p:' + p.id); }
  saveLocal(); flushPending();
  const styleName = t(CIRCUIT_STYLES.find(x => x[0] === st.style)[1]);
  const name = (($('#ciName').value || '').trim() || joinList([styleName + ' ' + gRange(from, to), angle + '°'])).slice(0, 40);
  const l = { id: uid(), name, pids: made.map(p => p.id), createdAt: Date.now() };
  S.lists.push(l); saveExtras(); closeSheet();
  V.tab = 'climb'; V.route = 'list'; V.pick = false; V.f.prevAngle = V.f.list ? V.f.prevAngle : V.f.angle; V.f.list = l.id; V.f.sort = 'list'; V.f.angle = 'any'; V.f.gmin = 0; V.f.gmax = 17;
  const cat2 = SETTER_CAT[st.style], inStyle = cat2 ? made.filter(p => styleOf(p).main === cat2).length : made.length;
  render(true);
  toast([tp('Made {n} problem in {name}|Made {n} problems in {name}', made.length, { name: iso(name) }), made.length < n ? t('{n} didn’t fit at {a}°', { n: n - made.length, a: angle }) : '',
    cat2 && inStyle < made.length ? t('{n} are mostly {style} holds; try harder grades for more', { n: inStyle, style: t(STYLE_INFO[cat2].short) }) : ''].filter(Boolean).join(DOT()));
}

// ---- hold stats: which holds are in your sends, and which are in problems you haven't sent ----
const holdStats = memo(cid => {
  const byPid = new Map();
  for (const r of myEntries(cid)) { if (!r.p) continue; const b = byPid.get(r.pid) || { p: r.p, sent: false, mir: false }; if (r.e.sent || r.e.flash) b.sent = true; if (r.e.mirrored) b.mir = true; byPid.set(r.pid, b); }
  const m = new Map();
  for (const b of byPid.values()) {
    const frames = b.mir ? ZK.mirrorFrames(b.p.frames) : b.p.frames;
    for (const o of ZK.parse(frames)) { const s = m.get(o.hole.id) || { sent: 0, open: 0 }; if (b.sent) s.sent++; else s.open++; m.set(o.hole.id, s); }
  }
  return m;
}, cid => cid);

// ---- beta: your own notes (per climber) and video links (shared) on each problem ----
const betaOf = pid => ((S.beta[me().id] || {})[pid] || '');
const videosOf = pid => S.videos[pid] || [];
const hostOf = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return t('link'); } };
function betaHTML(p) {
  const note = betaOf(p.id), vids = videosOf(p.id);
  return `<h3 class="h2">${t('Beta')}</h3>
  ${note ? `<p class="note">${esc(note)}</p>` : `<p class="small muted">${t('No beta notes from {name} yet.', { name: bdi(cn(me())) })}</p>`}
  ${vids.length ? `<ul class="vids">${vids.map((v, i) => `<li><a href="${esc(v.url)}" target="_blank" rel="noopener noreferrer">${ICON.play}<span><b>${esc(v.label || hostOf(v.url))}</b><small>${esc(hostOf(v.url))}</small></span></a><button class="btn ghost icon" data-act="delVideo" data-i="${i}" aria-label="${t('Remove this link')}">${ICON.close}</button></li>`).join('')}</ul>` : ''}
  <div class="row wrap" style="margin-top:10px"><button class="btn" data-act="editBeta">${ICON.edit}${note ? t('Edit my beta') : t('Add my beta')}</button><button class="btn" data-act="addVideo">${ICON.plus}${t('Add a video link')}</button></div>`;
}
function sheetBeta(p) {
  openSheet(`<h2>${t('Beta for {name}', { name: bdi(pname(p)) })}</h2><p class="small muted">${t('Only {name} sees this note. Moves, foot swaps, what worked.', { name: bdi(cn(me())) })}</p>
  <label class="field"><span>${t('Your beta')}</span><textarea id="btText" maxlength="2000" placeholder="${t('Left heel on the jug, then match…')}">${esc(betaOf(p.id))}</textarea></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="saveBeta">${ICON.save}${t('Save')}</button></div>`, { pid: p.id });
}
function sheetVideo(p) {
  openSheet(`<h2>${t('Add a video link')}</h2><p class="small muted">${t('Paste a link to a video of {name}, from Instagram, YouTube or anywhere else. Everyone on this phone sees the links.', { name: bdi(pname(p)) })}</p>
  <label class="field"><span>${t('Link')}</span><input type="url" id="vdUrl" inputmode="url" placeholder="https://…" autocomplete="off" dir="ltr"></label>
  <label class="field"><span>${t('Label, optional')}</span><input type="text" id="vdLabel" maxlength="60" placeholder="${t('My send, heel-hook beta…')}"></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="saveVideo">${ICON.plus}${t('Add')}</button></div>`, { pid: p.id });
}
function sheetBetaView(p) { // read-only, from wall view
  openSheet(`<h2>${esc(pname(p))}</h2>${betaHTML(p).replace(/<div class="row wrap"[\s\S]*<\/div>$/, '')}<div class="foot"><button class="btn primary" data-act="closeSheet">${t('Close')}</button></div>`);
}
