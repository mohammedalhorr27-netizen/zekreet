// ================= view state =================
const V = {
  tab: 'climb', route: 'list', pid: null, mirror: false,
  f: { angle: 'board', gmin: 0, gmax: 17, sort: 'grade', q: '', auto: true, unsent: false, holds: [], mirrorHolds: false, list: null, style: '' },
  pick: false,  // choosing holds on the board for hold search
  wall: null,   // { queue: [pid], idx, title, tries, mirror } while the wall view is open
  hang: null,   // the hang timer while it runs (strength.js)
  routine: null, // the warm-up routine while it runs (strength.js)
  inst: null,   // install mode on the Board tab: { i } (install.js)
  ledck: null,  // LED check on the Board tab: { n, auto, speed, str } (install.js)
  edit: { id: null, roles: new Map(), undo: [], meta: null },
  bt: { color: 'family', mine: 'sent', fams: new Set(Object.keys(ZK.FAM)), grades: new Set([0, 1, 2, 3, 4]), sel: null, gal: false },
};
const isDesk = () => matchMedia('(min-width: 900px)').matches;
const fmtG = g => g < -0.5 ? 'V0−' : 'V' + Math.max(0, Math.round(g));
const gradeOptions = (sel, from = 0, to = 17) => GRADES.filter(g => g >= from && g <= to).map(g => `<option value="${g}"${g === sel ? ' selected' : ''}>V${g} (${ZK.fontLabel(g)})</option>`).join('');
const angleOptions = sel => (ANGLES.includes(sel) || sel == null ? ANGLES : [...ANGLES, sel].sort((a, b) => a - b)).map(a => `<option value="${a}"${a === sel ? ' selected' : ''}>${a}°</option>`).join('');
const roleCounts = list => { const c = { 12: 0, 13: 0, 14: 0, 15: 0 }; for (const o of list) c[o.role]++; return c; };
const countText = c => { const p = []; if (c[12]) p.push(tp('{n} start|{n} starts', c[12])); if (c[13]) p.push(tp('{n} hand|{n} hands', c[13])); if (c[14]) p.push(tp('{n} finish|{n} finishes', c[14])); if (c[15]) p.push(tp('{n} foot|{n} feet', c[15])); return p.length ? joinList(p) : t('No holds yet'); };
const notesText = n => n.map(tnum).join(DOT()) + END(); // the setter's notes from the grade estimate, e.g. "One long reach."
const legendHTML = () => `<div class="legend"><span class="s"><i></i><span>${t('Start')}</span></span><span class="h"><i></i><span>${t('Hand')}</span></span><span class="f"><i></i><span>${t('Finish')}</span></span><span class="o"><i></i><span>${t('Foot')}</span></span></div>`;

// ================= shell =================
let rq = 0;
function scheduleRender() { if (!rq) rq = requestAnimationFrame(() => { rq = 0; render(); }); }
function layoutFor() {
  if (V.wall || V.hang) return 'wall';
  if (V.tab === 'climb') return V.route === 'problem' || V.pick ? 'split' : 'panel';
  if (V.tab === 'set') return 'setter';
  if (V.tab === 'board') return 'split';
  return 'panel';
}
function render(resetScroll) {
  const app = $('.app');
  const prevLayout = app.dataset.layout;
  app.dataset.layout = layoutFor();
  for (const b of $$('.tabs button')) b.setAttribute('aria-current', b.dataset.tab === V.tab ? 'page' : 'false');
  $('#gearBtn').setAttribute('aria-pressed', V.tab === 'more');
  $('#angleBtn span').textContent = S.set.angle + '°';
  $('#who').innerHTML = `<b>${esc(initials(cn(me())))}</b><span>${esc(cn(me()))}</span>`;
  const panel = $('#panel');
  const html = V.wall ? viewWall() : V.hang ? viewHang()
    : V.tab === 'climb' ? (V.route === 'problem' ? viewProblem() : V.pick ? viewPick() : viewClimb())
    : V.tab === 'train' ? (V.routine ? viewRoutine() : viewTrain())
    : V.tab === 'set' ? viewSet() : V.tab === 'log' ? viewProgress() : V.tab === 'board' ? (V.inst ? viewInstall() : V.ledck ? viewLedCheck() : viewBoardTab()) : viewMore();
  panel.innerHTML = html;
  if (resetScroll) panel.scrollTop = 0;
  boardState();
  lightsUpdate(); // the board lights follow what's on screen
  if (prevLayout !== app.dataset.layout) requestAnimationFrame(() => Board.fit());
  document.body.classList.toggle('walling', !!(V.wall || V.hang)); // toasts sit above the wall buttons
  if (V.wall || V.hang) document.documentElement.style.setProperty('--wallpanel-h', panel.offsetHeight + 'px');
  renderSync();
  if (NATIVE) window.ZK_NATIVE.keepAwake(app.dataset.layout !== 'panel' || !!S.active || !!V.routine || otaBusy()); // screen stays on while a board, a session or a firmware update is showing
  tickTimer();
}
function renderSync() {
  const el = $('#sync'); if (!el) return;
  el.dataset.s = S.cloud;
  const waiting = [...S.pending].some(k => !(S.db && S.db.refused && S.db.refused.has(k)));
  const txt = { local: NATIVE ? t('On this phone') : t('This device'), connecting: t('Connecting'), cloud: waiting ? t('Saving') : t('Synced'), readonly: t('Read-only'), offline: t('Offline'), error: t('Sync error') }[S.cloud];
  el.querySelector('span').textContent = txt;
  el.title = inGroup() ? (S.cloud === 'offline' ? t('Offline: changes wait on this phone') : S.cloud === 'error' ? t('The sync service turned this phone away. Copy a report from Help and send it.') : t('Synced with your board group')) // a board group (cloud.js)
    : S.cloud === 'cloud' ? t('Problems and your logbook are saved to your Claude account') : S.cloud === 'readonly' ? t('You can view shared problems but not change them') : t('Saved in this browser only');
  groupLine();
}
function boardState() {
  let rings = [], cls = null, paint = 'family', tag = '', sel = null, heat = null;
  if (V.hang) { // the two holds of a hang
    rings = [V.hang.a, V.hang.b].map(id => ({ hole: ZK.holeById.get(id), role: ZK.ROLE.hand }));
    cls = id => id === V.hang.a || id === V.hang.b ? '' : ' dim';
  } else if (V.wall) {
    const p = getProblem(V.wall.queue[V.wall.idx]);
    if (p) {
      rings = ZK.parse(wallFrames(p));
      const on = new Set(rings.map(o => o.hole.id));
      cls = id => on.has(id) ? '' : ' dim';
    }
  } else if (V.tab === 'climb' && V.pick) {
    sel = V.f.holds.map(id => ZK.holeById.get(id));
  } else if (V.tab === 'climb' && V.route === 'problem') {
    const p = getProblem(V.pid);
    if (p) {
      rings = ZK.parse(V.mirror ? ZK.mirrorFrames(p.frames) : p.frames);
      const on = new Set(rings.map(o => o.hole.id));
      if (S.set.dim) cls = id => on.has(id) ? '' : ' dim';
      tag = V.mirror ? t('Mirrored') : '';
    }
  } else if (V.tab === 'set') {
    rings = [...V.edit.roles].map(([id, role]) => ({ hole: ZK.holeById.get(id), role }));
  } else if (V.tab === 'board') {
    paint = V.bt.color;
    let used = null;
    if (paint === 'mine') { // your climbing: how many of your sent (or unsent) problems use each hold
      const st = holdStats(me().id), k = V.bt.mine, max = Math.max(0, ...[...st.values()].map(s => s[k]));
      heat = new Map(); used = new Set();
      for (const [id, s] of st) if (s[k]) { heat.set(id, s[k] / max); used.add(id); }
    }
    cls = id => { const h = ZK.holeById.get(id).hold, fl = careOf(h.id) ? ' flagged' : ''; if (!(V.bt.fams.has(h.fam) && V.bt.grades.has(h.g))) return ' off' + fl; return (used && !used.has(id) ? ' dim' : '') + fl; };
    sel = V.bt.sel ? ZK.holeById.get(V.bt.sel) : null;
    const tb = toolsBoard(); if (tb) { paint = 'family'; heat = null; sel = tb.sel; const c0 = cls; cls = tb.cls || (id => c0(id).replace(' off', '')); }
  }
  Board.paint(paint, S.set.angle, heat);
  Board.classes(cls);
  Board.rings(rings);
  Board.select(sel);
  Board.labels(!!S.set.labels);
  $('#stageTag').textContent = tag;
}

// ================= climb: list =================
function filtered() {
  const f = V.f, q = f.q.trim().toLowerCase();
  let a = allProblems();
  if (f.angle === 'board') a = a.filter(p => p.angle === S.set.angle);
  a = a.filter(p => { const g = gradeOf(p); return g >= f.gmin && g <= f.gmax; });
  if (!f.auto) a = a.filter(p => !p.auto);
  if (f.unsent) a = a.filter(p => !['sent', 'flash'].includes(statusOf(p.id)));
  if (f.list === 'projects') { const ids = S.projects[me().id] || []; a = a.filter(p => ids.includes(p.id)); }
  else if (f.list) { const l = S.lists.find(x => x.id === f.list); const ids = l ? l.pids : []; a = a.filter(p => ids.includes(p.id)); }
  if (f.style) a = a.filter(p => styleOf(p).main === f.style); // app 2.7: by hold type
  if (f.holds.length) a = a.filter(p => usesHolds(p, f.holds, f.mirrorHolds));
  if (q) a = a.filter(p => (pname(p) + ' ' + p.name + ' ' + (p.setter || '') + ' ' + (p.notes || '')).toLowerCase().includes(q));
  const byName = (x, y) => pname(x).localeCompare(pname(y), LN.loc);
  const sorts = {
    grade: (x, y) => gradeOf(x) - gradeOf(y) || x.angle - y.angle || byName(x, y),
    hard: (x, y) => gradeOf(y) - gradeOf(x) || y.angle - x.angle || byName(x, y),
    new: (x, y) => (y.createdAt || 0) - (x.createdAt || 0) || byName(x, y),
    name: byName,
    rating: (x, y) => starsOf(y.id) - starsOf(x.id) || gradeOf(x) - gradeOf(y) || byName(x, y),
  };
  // inside a list, "List order" keeps the order problems were added in
  if (f.list && f.sort === 'list') { const ids = listIds(f.list); return a.sort((x, y) => ids.indexOf(x.id) - ids.indexOf(y.id)); }
  return a.sort(sorts[f.sort] || sorts.grade);
}
// who set it; problems saved before app 2.5 without a name kept the English word 'You'
const setterName = p => p.setter && p.setter !== 'You' ? p.setter : t('you');
const listIds = k => k === 'projects' ? (S.projects[me().id] || []) : ((S.lists.find(x => x.id === k) || { pids: [] }).pids);
// does a problem use every one of these holes? (optionally counting its mirror image too)
function usesHolds(p, ids, mirror) {
  const on = new Set(ZK.parse(p.frames).map(o => o.hole.id));
  if (ids.every(id => on.has(id))) return true;
  return !!mirror && ids.every(id => on.has(ZK.holeById.get(id).mirror));
}
function rowHTML(p) {
  const st = statusOf(p.id), stars = starsOf(p.id), proj = isProject(p.id);
  const vt = voteText(p), g = gradeOf(p);
  const byTxt = p.auto ? (vt ? t('auto-set') : t('auto-set, estimated grade')) : t('by {name}', { name: bdi(setterName(p)) });
  const by = joinList([byTxt, vt]);
  return `<li><button data-act="open" data-id="${p.id}"><span class="g gnum">V${g}<small>${ZK.fontLabel(g)}</small></span>`
    + `<span class="t"><b>${proj ? `<i class="proj" aria-label="${t('Project')}">${ICON.starOn}</i>` : ''}${esc(pname(p))}</b><span>${deg(p.angle)}${SEP()}${by}${p.benchmark ? `<span class="tag">${t('Benchmark')}</span>` : ''}</span></span>`
    + `<span>${st ? `<span class="st ${st}">${st === 'flash' ? t('Flashed') : st === 'sent' ? t('Sent') : t('Tried')}</span>` : ''}${stars ? `<div class="stars" aria-label="${tp('{n} star|{n} stars', stars)}">${'★'.repeat(stars)}</div>` : ''}</span></button></li>`;
}
function listBody() {
  const list = filtered();
  if (!list.length) {
    const why = V.f.angle === 'board' && allProblems().some(p => p.angle !== S.set.angle)
      ? t('Nothing is set at {a}° yet in this grade range.', { a: S.set.angle }) : t('No problems match these filters.');
    return `<div class="empty"><p>${why}</p><div class="row wrap" style="justify-content:center;gap:8px">`
      + (V.f.angle === 'board' ? `<button class="btn" data-act="fAngle" data-v="any">${t('Show every angle')}</button>` : '')
      + `<button class="btn primary" data-act="autoNew">${ICON.wand}${t('Auto-set one')}</button></div></div>`;
  }
  return `<ul class="plist">${list.map(rowHTML).join('')}</ul>`;
}
function holdsText(ids) {
  if (ids.length === 1) { const h = ZK.holeById.get(ids[0]); return t('Uses {hold} at {spot}', { hold: h.hold.id, spot: h.label }); }
  return t('Uses all {n} holds: {list}', { n: ids.length, list: ids.map(id => ZK.holeById.get(id).label).join(SEP()) });
}
const smallIcon = (svg, n = 14) => svg.replace('<svg', `<svg width="${n}" height="${n}"`);
function listChips() {
  const f = V.f, np = (S.projects[me().id] || []).length;
  const chips = [`<button class="chip" aria-pressed="${!f.list}" data-act="fList" data-v="">${t('All')}</button>`,
    `<button class="chip" aria-pressed="${f.list === 'projects'}" data-act="fList" data-v="projects">${smallIcon(ICON.starOn)}${t('Projects')}${np ? ' · ' + np : ''}</button>`]
    .concat(S.lists.map(l => `<button class="chip" aria-pressed="${f.list === l.id}" data-act="fList" data-v="${l.id}">${esc(l.name)} · ${l.pids.length}</button>`));
  chips.push(`<button class="chip ghostchip" data-act="newList">${smallIcon(ICON.plus)}${t('New list')}</button>`);
  if (canScan()) chips.push(`<button class="chip ghostchip" data-act="scan">${smallIcon(ICON.qr)}${t('Scan a code')}</button>`); // app 2.0: import a problem from another phone's QR code
  return `<div class="chips scrollx" role="group" aria-label="${t('Lists')}">${chips.join('')}</div>`;
}
function listTools() {
  const f = V.f; if (!f.list) return '';
  const n = filtered().length, l = f.list === 'projects' ? null : S.lists.find(x => x.id === f.list);
  const empty = f.list === 'projects' ? t('Star a problem as a project and it shows up here.') : t('Open a problem, tap More, then Add to a list.');
  return `<div class="listtools">${n ? `<button class="btn primary" data-act="playList">${ICON.play}${tp('Climb it in wall view|Climb all {n} in wall view', n)}</button>` : `<p class="small muted">${empty}</p>`}
    ${l ? `<span class="spacer"></span><button class="btn ghost" data-act="shareList">${ICON.share}${t('Share')}</button><button class="btn ghost" data-act="renameList">${ICON.edit}${t('Rename')}</button><button class="btn ghost danger" data-act="deleteList" aria-label="${t('Delete list')}">${ICON.clear}</button>` : ''}</div>`;
}
function viewClimb() {
  const f = V.f, total = allProblems().length, n = filtered().length;
  const holdChip = f.holds.length ? `<div class="row wrap"><button class="chip" aria-pressed="true" data-act="pickHolds">${smallIcon(ICON.holds, 15)}${esc(f.mirrorHolds ? t('{text}, or mirrored', { text: holdsText(f.holds) }) : holdsText(f.holds))}</button><button class="btn ghost" data-act="fHoldClear">${t('Clear')}</button></div>` : '';
  const sortOpt = (v, txt) => `<option value="${v}"${f.sort === v ? ' selected' : ''}>${txt}</option>`;
  return `<div class="panel-in">
  ${sessionBanner()}${restoreNudge()}
  <div class="listhead"><div><p class="eyebrow" id="count">${t('{n} of {total} shown', { n, total })}</p><h1 class="h1">${t('Problems')}</h1></div><span class="spacer"></span>
    <button class="btn" data-act="surprise" aria-label="${t('Surprise me: open a random problem from this list')}" ${n ? '' : 'disabled'}>${ICON.dice}<span class="hide-s">${t('Surprise me')}</span></button>
    <button class="btn primary" data-act="newProblem">${ICON.plus}${t('Set one')}</button></div>
  ${listChips()}
  ${listTools()}
  <div class="filters">
    <input type="search" placeholder="${t('Search names, setters, notes')}" value="${esc(f.q)}" data-in="q" aria-label="${t('Search problems')}">
    <div class="row wrap">
      <div class="seg"><button aria-pressed="${f.angle === 'board'}" data-act="fAngle" data-v="board">${t('At {a}°', { a: S.set.angle })}</button><button aria-pressed="${f.angle === 'any'}" data-act="fAngle" data-v="any">${t('Any angle')}</button></div>
      <span class="grades"><select data-in="gmin" aria-label="${t('Easiest grade')}">${GRADES.map(g => `<option value="${g}"${g === f.gmin ? ' selected' : ''}>V${g}</option>`).join('')}</select><span class="muted small">${t('to')}</span><select data-in="gmax" aria-label="${t('Hardest grade')}">${GRADES.map(g => `<option value="${g}"${g === f.gmax ? ' selected' : ''}>V${g}</option>`).join('')}</select></span>
    </div>
    <div class="row wrap">
      <select data-in="sort" aria-label="${t('Sort')}">${f.list ? sortOpt('list', t('List order')) : ''}${sortOpt('grade', t('Easiest first'))}${sortOpt('hard', t('Hardest first'))}${sortOpt('rating', t('Best rated'))}${sortOpt('new', t('Newest first'))}${sortOpt('name', t('By name'))}</select>
      <select data-in="fstyle" aria-label="${t('Hold type')}">${[['', t('Any hold type')], ...STYLE_ORDER.filter(k => ZK.placed.some(h => STYLE_CAT[h.hold.cls] === k)).map(k => [k, t(STYLE_INFO[k].name)]), ['mixed', t('Mixed')]].map(([k, n]) => `<option value="${k}"${f.style === k ? ' selected' : ''}>${n}</option>`).join('')}</select>
      <button class="chip" aria-pressed="${f.unsent}" data-act="fUnsent">${t('Not sent yet')}</button>
      <button class="chip" aria-pressed="${f.auto}" data-act="fAuto">${t('Include auto-set')}</button>
      <button class="chip" aria-pressed="${f.holds.length > 0}" data-act="pickHolds">${smallIcon(ICON.holds, 15)}${t('By holds')}</button>
    </div>
    ${holdChip}
  </div>
  <div id="plist">${listBody()}</div>
</div>`;
}

// ================= climb: problem =================
function viewProblem() {
  const p = getProblem(V.pid);
  if (!p) { V.route = 'list'; return viewClimb(); }
  const frames = V.mirror ? ZK.mirrorFrames(p.frames) : p.frames;
  const P = ZK.parse(frames), c = roleCounts(P);
  const Hc = S.set.height * 10;
  const off = myOffset(p), personal = off != null; // your grade model, once you've rated enough problems
  const est = [0, 10, 20, 30, 40].map(a => { const e = ZK.estimate(frames, a, Hc, p.feet); if (personal && e.raw != null) e.grade = Math.round(Math.max(0, Math.min(17, e.raw + off))); return { a, e }; });
  const here = ZK.estimate(frames, p.angle, Hc, p.feet); if (personal && here.raw != null) here.grade = Math.round(Math.max(0, Math.min(17, here.raw + off)));
  const g = gradeOf(p), vt = voteText(p);
  const entries = logOf(p.id).slice().reverse();
  const felt = entries.filter(e => e.felt != null);
  const feltAvg = felt.length ? Math.round(felt.reduce((a, e) => a + e.felt, 0) / felt.length) : null;
  const list = filtered(); let idx = list.findIndex(x => x.id === p.id);
  const nav = idx >= 0 && list.length > 1;
  const proj = isProject(p.id);
  const by = p.auto ? t('auto-set by the Zekreet setter') : t('set by {name}', { name: bdi(setterName(p)) });
  const estTxt = personal ? t('Estimated for {name}: {h} cm, adjusted by {adj} from the grades you rated', { name: bdi(cn(me())), h: S.set.height, adj: (off >= 0 ? '+' : '−') + fmtNum(Math.abs(off)) }) : t('Model estimate for a {h} cm climber', { h: S.set.height });
  const estEnd = p.auto ? (vt ? t('Climbers’ votes put it at V{g}.', { g }) : t('This grade is the estimate until climbers vote on it.'))
    : t('The setter called it V{g}; the model says {est} at {a}°.', { g: p.grade, est: here.grade == null ? '–' : 'V' + here.grade, a: p.angle });
  return `<div class="panel-in">
  <div class="pv-nav"><button class="btn ghost" data-act="back">${ICON.left}${t('Problems')}</button><span class="spacer"></span>
    ${nav ? `<button class="btn ghost" data-act="step" data-d="-1" aria-label="${t('Previous problem')}">${ICON.left}</button><span class="muted small" dir="ltr">${idx + 1} / ${list.length}</span><button class="btn ghost" data-act="step" data-d="1" aria-label="${t('Next problem')}">${ICON.right}</button>` : ''}</div>
  <div class="pv-head"><div class="g gnum">V${g}<small>${ZK.fontLabel(g)}</small></div>
    <div><h2>${esc(pname(p))}</h2><p>${deg(p.angle)}${SEP()}${by}${p.benchmark ? `<span class="tag">${t('Benchmark')}</span>` : ''}</p>${vt ? `<p class="eyebrow" style="margin-top:4px">${t('Grade from votes · {votes}', { votes: esc(vt) })}</p>` : ''}</div></div>
  <div class="actions five">
    <button class="btn primary" data-act="wallOne">${ICON.wall}${t('Wall view')}</button>
    <button class="btn" data-act="log">${ICON.check}${t('Log')}</button>
    <button class="btn" data-act="project" aria-pressed="${proj}">${proj ? ICON.starOn : ICON.star}${t('Project')}</button>
    <button class="btn" data-act="mirror" aria-pressed="${V.mirror}">${ICON.mirror}${t('Mirror')}</button>
    <button class="btn" data-act="problemMore">${ICON.moreH}${t('More')}</button>
  </div>
  ${legendHTML()}
  ${careWarn(p, V.mirror)}
  <p class="small muted" style="margin-top:8px">${countText(c)}${DOT()}${p.feet === 'open' ? t('Feet: any hold on the board.') : t('Feet: only holds marked in this problem, hand holds included.')}</p>
  ${p.notes ? `<h3 class="h2">${t('Notes')}</h3><p class="note">${esc(p.notes)}</p>` : ''}
  ${betaHTML(p)}
  <h3 class="h2">${personal ? t('How the angle changes it, for you') : t('How the angle changes it')}</h3>
  <div class="angles">${est.map(({ a, e }) => `<div class="${a === p.angle ? 'on' : ''}"><b>${e.grade == null ? '–' : 'V' + e.grade}</b>${a}°</div>`).join('')}</div>
  <p class="small muted" style="margin-top:8px">${joinList([estTxt, V.mirror ? t('mirrored') : ''])}${DOT()}${estEnd}${here.notes.length ? ' ' + notesText(here.notes) : ''}</p>
  ${feltAvg != null ? `<p class="small" style="margin-top:6px">${t('You logged it as V{g} on average.', { g: feltAvg })}</p>` : ''}
  <h3 class="h2">${t('Your ascents')}</h3>
  ${entries.length ? `<ul class="hist">${entries.map(e => `<li><span>${fmtDate(e.date)}</span><b>${e.flash ? t('Flashed') : e.sent ? t('Sent') : t('Tried')}</b><span class="muted small">${joinList([tp('{n} try|{n} tries', e.tries), e.angle !== p.angle ? deg(e.angle) : '', e.felt != null ? t('felt V{g}', { g: e.felt }) : ''])}</span><span class="spacer"></span>${e.stars ? `<span class="stars">${'★'.repeat(e.stars)}</span>` : ''}<button data-act="delEntry" data-id="${e.id}" aria-label="${t('Delete this entry')}">${ICON.close.replace('<svg', '<svg width="16" height="16"')}</button></li>`).join('')}</ul>`
    : `<p class="muted small">${t('Nothing logged yet. Tap Log after a session on it.')}</p>`}
  ${canEditProblem(p) ? `<hr class="sep"><button class="btn danger" data-act="deleteProblem">${ICON.clear}${t('Delete problem')}</button>` : ''}
</div>`;
}
