// ================= sheets & toast =================
let SH = {}; // state of the open sheet
function openSheet(html, state) {
  SH = state || {};
  const sh = $('#sheet');
  sh.innerHTML = '<div class="grab"></div>' + html; sh.inert = false;
  $('#scrim').classList.add('on'); sh.classList.add('on'); sh.scrollTop = 0;
  const f = sh.querySelector('input:not([type=checkbox]),select,textarea,button'); if (f && !('ontouchstart' in window)) setTimeout(() => f.focus({ preventScroll: true }), 60);
}
function closeSheet() { const f = SH.onClose; $('#scrim').classList.remove('on'); $('#sheet').classList.remove('on'); $('#sheet').inert = true; SH = {}; if (f) f(); } // onClose: a sheet that holds something open (the camera). inert: a sheet sliding away can't be tapped (a quick double tap on Save logged twice, the second time with nothing in it)
const sheetOpen = () => $('#sheet').classList.contains('on');
let toastT = 0;
function toast(msg) { const el = $('#toast'); el.textContent = msg; el.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => el.classList.remove('on'), 2600); }

function sheetAngle() {
  openSheet(`<h2>${t('Board angle')}</h2><p class="small muted">${t('Match this to your wall. The problem list, the difficulty colours and the auto-setter all follow it.')}</p>
  <div class="anglegrid">${ANGLES.map(a => `<button data-act="setAngle" data-v="${a}" aria-pressed="${a === S.set.angle}">${a}°</button>`).join('')}</div>`);
}
function sheetLog(p) {
  const st = { pid: p.id, res: 'sent', tries: 1, stars: 0 };
  openSheet(`<h2>${t('Log {name}', { name: bdi(pname(p)) })}</h2><p class="small muted">${joinList([t('V{g} at {a}°', { g: p.grade, a: p.angle }), V.mirror ? t('you climbed it mirrored') : ''])}</p>
  <div class="field"><span>${t('Result')}</span><div class="seg full" id="lRes">${[['flash', t('Flashed')], ['sent', t('Sent')], ['tried', t('Still working')]].map(([v, label]) => `<button data-act="lRes" data-v="${v}" aria-pressed="${v === 'sent'}">${label}</button>`).join('')}</div></div>
  <div class="field"><span>${t('Tries today')}</span><div class="stepper"><button data-act="lTries" data-d="-1" aria-label="${t('Fewer tries')}">−</button><output id="lTries">1</output><button data-act="lTries" data-d="1" aria-label="${t('More tries')}">+</button></div></div>
  <div class="row"><label class="field" style="flex:1"><span>${t('Date')}</span><input type="date" id="lDate" value="${today()}"></label><label class="field" style="flex:1"><span>${t('Board angle')}</span><select id="lAngle">${angleOptions(p.angle)}</select></label></div>
  <label class="field"><span>${t('How hard it felt')}</span><select id="lFelt"><option value="">${t('No opinion')}</option>${gradeOptions(-1)}</select></label>
  <div class="field"><span>${t('How good is it')}</span><div class="starpick">${[1, 2, 3].map(n => `<button data-act="lStar" data-n="${n}" aria-label="${tp('{n} star|{n} stars', n)}">★</button>`).join('')}</div></div>
  <label class="field"><span>${t('Note')}</span><textarea id="lNote" placeholder="${t('Beta, what to try next time')}"></textarea></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="saveLog">${ICON.check}${t('Save to logbook')}</button></div>`, st);
}
function uniqueName(base) {
  const names = new Set(allProblems().map(p => p.name));
  if (!names.has(base)) return base;
  for (const r of ['II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']) if (!names.has(base + ' ' + r)) return base + ' ' + r;
  return base + ' ' + Date.now().toString(36).slice(-3);
}
function freshName() {
  const names = new Set(allProblems().map(p => p.name)), all = ZK.PLACES.map(n => t(n)); // place names, in the current language
  const free = all.filter(n => !names.has(n));
  return free.length ? free[Math.floor(Math.random() * free.length)] : uniqueName(all[Math.floor(Math.random() * all.length)]);
}
function sheetSave() {
  const frames = editFrames(), P = ZK.parse(frames), c = roleCounts(P);
  if (!c[12] || !c[14]) { toast(!c[12] ? t('Mark at least one start hold first') : t('Mark at least one finish hold first')); return; }
  const editing = V.edit.id ? getProblem(V.edit.id) : null, m = V.edit.meta || {};
  const angle = m.angle != null ? m.angle : S.set.angle, feet = m.feet || 'follow';
  const est = ZK.estimate(frames, angle, S.set.height * 10, feet);
  const grade = m.grade != null ? m.grade : est.grade != null ? est.grade : 3;
  openSheet(`<h2>${editing ? t('Save changes') : t('Save problem')}</h2>
  <label class="field"><span>${t('Name')}</span><input type="text" id="sName" maxlength="60" value="${esc(m.name || freshName())}"></label>
  <div class="row"><label class="field" style="flex:1"><span>${t('Grade')}</span><select id="sGrade">${gradeOptions(grade)}</select></label><label class="field" style="flex:1"><span>${t('Angle')}</span><select id="sAngle">${angleOptions(angle)}</select></label></div>
  <p class="small muted" id="sEst">${t('The model estimates {g} at {a}° for your height.', { g: est.grade == null ? '–' : 'V' + est.grade, a: angle })}</p>
  <div class="field"><span>${t('Feet')}</span><div class="seg full">${[['follow', t('Marked holds only')], ['open', t('Any hold')]].map(([v, label]) => `<button data-act="sFeet" data-v="${v}" aria-pressed="${v === feet}">${label}</button>`).join('')}</div></div>
  <label class="field"><span>${t('Notes')}</span><textarea id="sNotes" placeholder="${t('Beta, rules, sit start…')}">${esc(m.notes || '')}</textarea></label>
  <label class="toggle"><span><b>${t('Benchmark')}</b><p>${t('Mark it as a reference problem for its grade.')}</p></span><span class="switch"><input type="checkbox" id="sBench" ${m.benchmark ? 'checked' : ''}><i></i></span></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="doSave">${ICON.save}${t('Save')}</button></div>`, { feet, frames });
}
function sheetAuto() {
  const g = S.set.autoGrade != null ? S.set.autoGrade : 3, st = S.set.autoStyle || 'mixed';
  openSheet(`<h2>${t('Auto-set a problem')}</h2><p class="small muted">${t('Picks a line of holds for your grade and angle, with a start low, a finish on the top rows and feet under the moves. You can change any hold before saving.')}</p>
  <div class="row"><label class="field" style="flex:1"><span>${t('Grade')}</span><select id="aGrade">${gradeOptions(g, 0, 12)}</select></label><label class="field" style="flex:1"><span>${t('Angle')}</span><select id="aAngle">${angleOptions(S.set.angle)}</select></label></div>
  <div class="field"><span>${t('Style')}</span><div class="chips">${CIRCUIT_STYLES.map(([v, label]) => `<button class="chip" data-act="aStyle" data-v="${v}" aria-pressed="${v === st}">${t(label)}</button>`).join('')}</div></div>
  <label class="field"><span>${t('Your height in cm')}</span><input type="number" id="aH" min="120" max="215" value="${S.set.height}" inputmode="numeric"></label>
  <p class="small muted" id="aHint"></p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="runAuto">${ICON.wand}${t('Set it')}</button></div>`, { style: st });
  autoHint();
}
function autoHint() {
  const g = +$('#aGrade').value, a = +$('#aAngle').value, el = $('#aHint'); if (!el) return;
  const hardest = Math.max(...ZK.holds.filter(h => !h.foot && !h.low).map(h => ZK.handGrade(h, a)));
  el.textContent = g > hardest + 2.5 ? t('The hardest holds are about {g} at {a}°. For V{v}, tilt the board steeper.', { g: fmtG(hardest), a, v: g }) : '';
}
const b64e = s => { const b = new TextEncoder().encode(s); let bin = ''; b.forEach(x => bin += String.fromCharCode(x)); return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
const b64d = s => { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; const bin = atob(s); return new TextDecoder().decode(Uint8Array.from(bin, c => c.charCodeAt(0))); };
const shareCode = p => 'zk1:' + b64e(JSON.stringify({ n: p.name, g: p.grade, a: p.angle, f: p.frames, fe: p.feet, nt: p.notes || '', s: p.auto ? 'Zekreet auto-setter' : (p.setter || ''), st: p.set || ZK.SET.id }));
function problemText(p) {
  const P = ZK.parse(p.frames), by = r => P.filter(o => o.role === r).map(o => o.hole.label).join(', ') || '–';
  return `${t('{name}, V{g} ({f}) at {a}° on the Zekreet board, {set}', { name: pname(p), g: p.grade, f: ZK.fontLabel(p.grade), a: p.angle, set: ZK.SET.name })}\n${t('Start:')} ${by(12)}\n${t('Hands:')} ${by(13)}\n${t('Finish:')} ${by(14)}\n${t('Feet:')} ${by(15)}${p.feet === 'open' ? ' ' + t('(any hold is a foot)') : ''}\n${p.notes ? t('Notes:') + ' ' + p.notes + '\n' : ''}${t('Code:')} ${shareCode(p)}\n`;
}
function sheetShare(p) {
  openSheet(`<h2>${t('Share {name}', { name: bdi(pname(p)) })}</h2><p class="small muted">${t('On another phone with Zekreet, tap Scan a code on the Climb tab and point it at this code. Or send it: the message has the code, which pastes into Settings, then Import.')}</p>
  <button class="qrwrap" data-act="qrBig" aria-label="${t('Show the QR code bigger')}">${qrSVG(shareCode(p), 220)}</button>
  <div class="card code" style="margin-top:12px">${esc(shareCode(p))}</div>
  <div class="foot"><button class="btn" data-act="copy" data-what="code">${ICON.copy}${t('Copy code')}</button><button class="btn primary" data-act="shareSend">${ICON.share}${t('Send')}</button></div>`, { pid: p.id });
}
function sheetImport() {
  openSheet(`<h2>${t('Import')}</h2><p class="small muted">${t('Paste a problem code (it starts with zk1:) or the contents of a backup file. You can also pick the backup file itself.')}</p>
  <label class="field"><span>${t('Code or backup')}</span><textarea id="impText" placeholder="zk1:…" dir="ltr"></textarea></label>
  <label class="field"><span>${t('Backup file')}</span><input type="file" id="impFile" accept="${FILE_ACCEPT()}"></label>
  ${canScan() ? `<button class="btn block" style="margin-top:10px" data-act="scan">${ICON.qr}${t('Scan a QR code')}</button>` : ''}
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="doImport">${t('Import')}</button></div>`);
}
function sheetText(filename, text) {
  openSheet(`<h2>${esc(filename)}</h2><p class="small muted">${t('Downloads aren’t available here, so copy the contents instead and paste them into a file.')}</p>
  <textarea readonly style="min-height:220px" class="code" id="txtOut" dir="ltr">${esc(text)}</textarea>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Close')}</button><button class="btn primary" data-act="copy" data-what="txt">${ICON.copy}${t('Copy')}</button></div>`, { text });
}
function sheetConfirm(msg, yes, onYes) { openSheet(`<h2>${esc(msg)}</h2><div class="foot"><button class="btn" data-act="closeSheet">${t('Keep it')}</button><button class="btn primary" data-act="confirmYes">${esc(yes)}</button></div>`, { onYes }); }

async function copyText(txt) {
  if (NATIVE) { try { await window.ZK_NATIVE.copy(txt); toast(t('Copied')); return; } catch (e) { /* fall back */ } }
  try { await navigator.clipboard.writeText(txt); toast(t('Copied')); return; } catch (e) { /* fall back */ }
  const ta = document.createElement('textarea'); ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select();
  let ok = false; try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
  ta.remove(); toast(ok ? t('Copied') : t('Couldn’t copy. Select the text and copy it yourself.'));
}
async function download(filename, text) { // true once the file was saved or handed to another app
  if (NATIVE) { try { await window.ZK_NATIVE.saveFile(filename, text); return true; } catch (e) { if (!/cancel/i.test(String(e && e.message))) sheetText(filename, text); } return false; }
  if (!window.claude || typeof window.claude.use !== 'function') {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' })); a.download = filename; document.body.appendChild(a); a.click(); a.remove(); return true;
  }
  let dl = null; try { dl = await window.claude.use('downloads'); } catch (e) { dl = null; }
  if (dl) {
    try { await dl.save({ filename, data: text }); toast(t('Saved {name}', { name: filename })); return true; }
    catch (e) { if (e && e.code === 'declined') return false; if (e && e.code === 'rate_limited') { toast(t('A save prompt is already open')); return false; } }
  }
  sheetText(filename, text); return false;
}
function doImport(text) {
  text = (text || '').trim(); if (!text) { toast(t('Paste a code or choose a file first')); return; }
  if (/^zkg1:/i.test(text) && groupsOn()) { closeSheet(); sheetJoin(text); return; } // a board group's code (cloud.js)
  try {
    if (/^zk1:/.test(text)) {
      const o = JSON.parse(b64d(text.slice(4).trim()));
      if (!ZK.parse(o.f).length) throw new Error('no holds');
      if ((o.st || 'S02') !== ZK.SET.id && !(ZK.SET.compat || []).includes(o.st)) { toast(t('That code is for a different hold set, so its holds don’t match this board.')); return; }
      const p = { id: uid(), name: uniqueName(String(o.n || t('Imported')).slice(0, 60)), grade: Math.max(0, Math.min(17, +o.g || 0)), angle: +o.a >= 0 && +o.a <= 40 && +o.a % 5 === 0 ? +o.a : 20, frames: ZK.encode(ZK.parse(o.f)), feet: o.fe === 'open' ? 'open' : 'follow', notes: String(o.nt || '').slice(0, 2000), setter: String(o.s || t('Imported')).slice(0, 40), setterId: S.uid || null, tags: [], createdAt: Date.now() };
      putProblem(p); closeSheet(); V.tab = 'climb'; V.route = 'problem'; V.pid = p.id; V.mirror = false; render(true); toast(t('Imported {name}', { name: iso(p.name) })); return;
    }
    const o = JSON.parse(text);
    if (!o || o.app !== 'zekreet-board') throw new Error('not a backup');
    const fresh = !hasData() && o.kind !== 'problems'; // restoring into a new install: take the backup's climbers and settings as well
    let np = 0, nl = 0;
    for (const p of o.problems || []) { if (!p || !p.id || !ZK.parse(p.frames).length) continue; const loc = S.mine.get(p.id); if (!loc || (p.updatedAt || 0) > (loc.updatedAt || 0)) { S.mine.set(p.id, p); S.pending.add('p:' + p.id); np++; } }
    for (const l of o.logs || []) {
      if (!l || !l.pid) continue; const loc = S.logs.get(l.pid), by = new Map((loc ? loc.entries : []).map(e => [e.id, e])); let add = 0;
      for (const e of l.entries || []) if (e && e.id && !by.has(e.id)) { const nc = impCid(e.cid); by.set(e.id, nc && nc !== e.cid ? Object.assign({}, e, { cid: nc }) : e); add++; }
      if (add) { S.logs.set(l.pid, { pid: l.pid, entries: [...by.values()], updatedAt: Date.now() }); S.pending.add('l:' + l.pid); nl += add; }
    }
    const climber = c => ({ id: impCid(c.id), name: String(c.name).slice(0, 40), height: Math.max(100, Math.min(215, +c.height || 170)), createdAt: c.createdAt || Date.now(), level: c.level });
    const theirs = (o.climbers || []).filter(c => c && c.id && c.name);
    if (fresh && theirs.length) {
      S.climbers = theirs.map(climber);
      if (o.settings && typeof o.settings === 'object') { S.set = Object.assign({}, DEFAULTS, o.settings); if (!ANGLES.includes(S.set.angle)) S.set.angle = nearAngle(+S.set.angle || 20); }
      if (!S.climbers.some(c => c.id === S.set.climber)) S.set.climber = S.climbers[0].id;
      const c = me(); S.set.height = c.height; S.set.name = c.name === 'Me' ? '' : c.name;
      applyTheme(); applyLang(); renderChrome();
    } else for (const c of theirs) if (!S.climbers.some(x => x.id === impCid(c.id))) S.climbers.push(climber(c));
    S.set.restoreSeen = true; saveSettings();
    for (const l of o.lists || []) { if (!l || !l.id || !Array.isArray(l.pids)) continue; const loc = S.lists.find(x => x.id === l.id); if (loc) loc.pids = [...new Set([...loc.pids, ...l.pids])]; else S.lists.push({ id: l.id, name: String(l.name || t('List')).slice(0, 40), pids: l.pids.slice(), createdAt: l.createdAt || Date.now() }); }
    for (const [k, a] of Object.entries(o.projects || {})) { const cid = impCid(k); if (Array.isArray(a)) S.projects[cid] = [...new Set([...(S.projects[cid] || []), ...a])]; }
    for (const s of o.sessions || []) if (s && s.id && !S.sessions.some(x => x.id === s.id)) S.sessions.push(s.cid && impCid(s.cid) !== s.cid ? Object.assign({}, s, { cid: impCid(s.cid) }) : s);
    for (const [k, notes] of Object.entries(o.beta || {})) { const cid = impCid(k); if (notes && typeof notes === 'object') { S.beta[cid] = Object.assign({}, S.beta[cid]); for (const [pid, t] of Object.entries(notes)) if (typeof t === 'string' && !S.beta[cid][pid]) S.beta[cid][pid] = t.slice(0, 2000); } }
    for (const [pid, list] of Object.entries(o.videos || {})) if (Array.isArray(list)) { const cur = (S.videos[pid] || []).slice(); for (const v of list) if (v && /^https?:\/\//i.test(v.url || '') && !cur.some(x => x.url === v.url)) cur.push({ url: String(v.url).slice(0, 500), label: String(v.label || '').slice(0, 60), addedAt: v.addedAt || Date.now(), by: String(v.by || '').slice(0, 40) }); if (cur.length) S.videos[pid] = cur; }
    for (const [k, pl] of Object.entries(o.plans || {})) { // training plans: keep yours, add ticks from the backup
      const cid = impCid(k); if (!pl || !pl.id || !Array.isArray(pl.sessions)) continue;
      const cur = S.plans[cid];
      if (!cur) S.plans[cid] = pl; else if (cur.id === pl.id) pl.sessions.forEach((x, i) => { if (x && x.done && cur.sessions[i] && !cur.sessions[i].done) cur.sessions[i].done = x.done; });
    }
    for (const [id, r] of Object.entries(o.care || {})) { // hold reports: the newest report wins, and a fix is never undone
      if (!r || !r.at || !CARE_ST[r.st]) continue;
      const cur = S.care[id];
      if (!cur || r.at > cur.at) S.care[id] = Object.assign({}, r, { fixed: Math.max(r.fixed || 0, (cur && cur.fixed) || 0) || undefined });
      else if ((r.fixed || 0) > (cur.fixed || 0)) cur.fixed = r.fixed;
    }
    for (const [k, h] of Object.entries(o.hangs || {})) if (h && typeof h === 'object' && !S.hangs[impCid(k)]) S.hangs[impCid(k)] = h; // hang ladders: keep yours
    S.sessions.sort((a, b) => a.startedAt - b.startedAt); saveExtras();
    saveLocal(); flushPending(); closeSheet(); render();
    toast(o.kind === 'problems' ? tp('Imported {n} problem|Imported {n} problems', np) : t('Imported {p} and {l}', { p: tp('{n} problem|{n} problems', np), l: tp('{n} logbook entry|{n} logbook entries', nl) }));
  } catch (e) { toast(t('That isn’t a Zekreet code or backup')); }
}

// ================= actions =================
const A = {
  tab(el) { const prev = V.tab; V.tab = el.dataset.tab; V.pick = false; if (V.tab === 'climb' && (prev === 'climb' || !el.closest('.tabs'))) V.route = 'list'; closeSheet(); render(true); },
  settings() { V.tab = 'more'; V.pick = false; closeSheet(); render(true); },
  climbers() { sheetClimbers(); },
  addClimber() { sheetClimbers(); setTimeout(() => { const i = $('#ncName'); if (i) i.focus(); }, 80); },
  useClimber(el) { useClimber(el.dataset.id); },
  saveClimber() { saveClimber(); },
  removeClimber() { removeClimber(); },
  // lists and projects
  fList(el) {
    const v = el.dataset.v || null;
    if (v && !V.f.list) V.f.prevAngle = V.f.angle;
    V.f.list = v;
    if (v) { V.f.angle = 'any'; V.f.sort = 'list'; } else { V.f.angle = V.f.prevAngle || V.f.angle; if (V.f.sort === 'list') V.f.sort = 'grade'; }
    render();
  },
  newList() { sheetNewList(null); },
  newListFor() { sheetNewList(SH.pid); },
  saveList() { saveList(); },
  renameList() { renameList(); },
  doRenameList() { const l = S.lists.find(x => x.id === SH.id), n = ($('#lsName').value || '').trim().slice(0, 40); if (!l || !n) return; l.name = n; saveExtras(); closeSheet(); render(); },
  deleteList() { const l = S.lists.find(x => x.id === V.f.list); if (!l) return; sheetConfirm(t('Delete the list {name}?', { name: iso(l.name) }), t('Delete'), () => { S.lists = S.lists.filter(x => x.id !== l.id); saveExtras(); A.fList({ dataset: { v: '' } }); toast(t('Deleted {name}. Its problems are still there.', { name: iso(l.name) })); }); },
  listToggle(el) { const on = toggleInList(el.dataset.id, SH.pid); const l = S.lists.find(x => x.id === el.dataset.id); sheetProblemMore(getProblem(SH.pid)); toast(on ? t('Added to {name}', { name: iso(l.name) }) : t('Removed from {name}', { name: iso(l.name) })); },
  playList() { const q = filtered().map(p => p.id); if (!q.length) return; const title = V.f.list === 'projects' ? t('Projects') : (S.lists.find(x => x.id === V.f.list) || { name: t('List') }).name; openWall(q, 0, title, 'list'); },
  project() { const on = toggleProject(V.pid); render(); toast(on ? t('Added to your projects') : t('Removed from your projects')); },
  problemMore() { const p = getProblem(V.pid); if (p) sheetProblemMore(p); },
  findSimilar() { const p = getProblem(SH.pid || V.pid); if (!p) return; V.f.holds = ZK.parse(p.frames).filter(o => o.role === ZK.ROLE.start).map(o => o.hole.id); V.f.angle = 'any'; V.f.list = null; V.f.style = ''; V.f.gmin = 0; V.f.gmax = 17; V.tab = 'climb'; V.route = 'list'; closeSheet(); render(true); },
  surprise() { const l = filtered(); if (!l.length) return; const p = l[Math.floor(Math.random() * l.length)]; V.pid = p.id; V.route = 'problem'; V.mirror = false; render(true); toast(t('Try {name}', { name: iso(pname(p)) })); },
  // hold search
  pickHolds() { V.pick = true; V.tab = 'climb'; V.route = 'list'; closeSheet(); render(true); },
  pickDone() { V.pick = false; if (V.f.holds.length) { V.f.angle = 'any'; V.f.list = null; } render(true); },
  unpick(el) { V.f.holds = V.f.holds.filter(id => id !== +el.dataset.id); render(); },
  // wall view
  wallOne() {
    const list = filtered().map(p => p.id); let i = list.indexOf(V.pid); const q = i >= 0 ? list : [V.pid]; if (i < 0) i = 0;
    const title = V.f.list === 'projects' ? t('Projects') : V.f.list ? (S.lists.find(x => x.id === V.f.list) || { name: t('List') }).name : t('Problems');
    openWall(q, i, title, 'problems'); V.wall.mirror = V.mirror; render();
  },
  closeWall() { const w = V.wall; if (!w) return; const pid = w.queue[w.idx], src = w.source; closeWall(); if (src === 'ladder') { V.tab = 'train'; render(true); } else if (src !== 'session') { V.tab = 'climb'; V.route = 'problem'; V.pid = pid; V.mirror = false; render(true); } },
  wallPrev() { wallStep(-1); }, wallNext() { wallStep(1); },
  wallFell() { wallFell(); }, wallSent() { wallSent(); },
  wallMirror() { V.wall.mirror = !V.wall.mirror; render(); },
  restNow() { startRest(S.active && V.wall && V.wall.source === 'session' && S.active.rest ? S.active.rest : 180, t('Rest')); },
  restAdd() { if (V.timer) { V.timer.until += 30000; V.timer.total += 30000; tickTimer(); } },
  restSkip() { V.timer = null; tickTimer(); lightsUpdate(); },
  // sessions
  startType(el) { sheetStart(el.dataset.v, 0, false, { style: el.dataset.s || null, plan: null }); },
  reshuffle() { sheetStart(SH.type, ((Math.random() * 1e9) | 0) + 1); },
  freshPick() { sheetStart(SH.type, ((Math.random() * 1e9) | 0) + 1, true); },
  // Phase 2: grade votes, circuits, hold stats, beta
  vote(el) { castVote(+el.dataset.d); },
  newCircuit() { sheetCircuit(); },
  styleCircuit(el) { const L = myLevel(); sheetCircuit({ style: STYLE_INFO[el.dataset.s].setter, from: Math.max(0, L - 2), to: L }); },
  ciCount(el) { SH.count = Math.max(2, Math.min(15, SH.count + (+el.dataset.d))); $('#ciCount').textContent = SH.count; },
  ciStyle(el) { SH.style = el.dataset.v; $$('[data-act="ciStyle"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === SH.style)); },
  makeCircuit() { makeCircuit(); },
  btMine(el) { V.bt.mine = el.dataset.v; render(); },
  editBeta() { const p = getProblem(V.pid); if (p) sheetBeta(p); },
  saveBeta() {
    const txt = ($('#btText').value || '').trim().slice(0, 2000), k = me().id, pid = SH.pid;
    S.beta[k] = Object.assign({}, S.beta[k]); if (txt) S.beta[k][pid] = txt; else delete S.beta[k][pid];
    saveExtras(); closeSheet(); render(); toast(txt ? t('Beta saved') : t('Beta removed'));
  },
  addVideo() { const p = getProblem(V.pid); if (p) sheetVideo(p); },
  saveVideo() {
    let url = ($('#vdUrl').value || '').trim(); if (url && !/^[a-z]+:\/\//i.test(url)) url = 'https://' + url;
    let ok = false; try { const u = new URL(url); ok = (u.protocol === 'https:' || u.protocol === 'http:') && u.hostname.includes('.'); } catch (e) { ok = false; }
    if (!ok) { toast(t('That doesn’t look like a web link')); return; }
    const pid = SH.pid, list = (S.videos[pid] || []).slice();
    if (list.some(v => v.url === url)) { toast(t('That link is already there')); return; }
    list.push({ url, label: ($('#vdLabel').value || '').trim().slice(0, 60), addedAt: Date.now(), by: me().name });
    S.videos[pid] = list; saveExtras(); closeSheet(); render(); toast(t('Video link added'));
  },
  delVideo(el) { const pid = V.pid, list = (S.videos[pid] || []).slice(); list.splice(+el.dataset.i, 1); if (list.length) S.videos[pid] = list; else delete S.videos[pid]; saveExtras(); render(); toast(t('Link removed')); },
  wallBeta() { const p = getProblem(V.wall.queue[V.wall.idx]); if (p) sheetBetaView(p); },
  stRest(el) { SH.rest = Math.max(30, Math.min(600, SH.rest + (+el.dataset.d))); $('#stRest').textContent = clockText(SH.rest * 1000); },
  stRounds(el) { SH.rounds = Math.max(1, Math.min(8, SH.rounds + (+el.dataset.d))); $('#stRounds').textContent = SH.rounds; },
  startSession() { startSession(); },
  resumeSession() { const a = S.active; if (a && a.queue.length) openWall(a.queue, a.pos || 0, sessName(a.type, a.style), 'session'); },
  endSession() { sheetConfirm(t('End this session?'), t('End session'), () => endSession()); },
  angle() { sheetAngle(); },
  setAngle(el) { S.set.angle = +el.dataset.v; saveSettings(); closeSheet(); render(); toast(t('Board set to {a}°', { a: S.set.angle })); },
  syncInfo() { V.tab = 'more'; render(true); },
  open(el) { V.pid = el.dataset.id; V.route = 'problem'; V.tab = 'climb'; V.mirror = false; render(true); },
  back() { V.route = 'list'; V.mirror = false; render(); },
  step(el) { const l = filtered(), i = l.findIndex(p => p.id === V.pid); if (i < 0) return; V.pid = l[(i + (+el.dataset.d) + l.length) % l.length].id; V.mirror = false; render(true); },
  fAngle(el) { V.f.angle = el.dataset.v; render(); },
  fUnsent() { V.f.unsent = !V.f.unsent; render(); },
  fAuto() { V.f.auto = !V.f.auto; render(); },
  fHoldClear() { V.f.holds = []; render(); },
  newProblem() { if (!V.edit.id && !V.edit.roles.size) loadEditor('', null, null); V.tab = 'set'; render(true); },
  autoNew() { sheetAuto(); },
  log() { const p = getProblem(V.pid); if (p) sheetLog(p); },
  mirror() { V.mirror = !V.mirror; render(); },
  editProblem() { const p = getProblem(V.pid); if (!p) return; loadEditor(p.frames, { name: p.name, grade: p.grade, angle: p.angle, feet: p.feet, notes: p.notes, benchmark: p.benchmark, auto: p.auto, autoFrames: p.auto ? p.frames : null }, p.id); V.tab = 'set'; render(true); },
  copyProblem() { const p = getProblem(V.pid); if (!p) return; loadEditor(V.mirror ? ZK.mirrorFrames(p.frames) : p.frames, { name: uniqueName(pname(p) + (V.mirror ? ' ' + t('mirrored') : '')), angle: p.angle, feet: p.feet, notes: p.notes }, null); V.tab = 'set'; render(true); toast(t('Copied into the setter. Change it, then save.')); },
  share() { const p = getProblem(V.pid); if (p) sheetShare(p); },
  delEntry(el) { const pid = V.pid, l = S.logs.get(pid); if (!l) return; const entries = l.entries.map(e => e.id === el.dataset.id ? { ...e, del: true } : e); putLog(pid, entries); render(); toast(t('Entry removed')); },
  deleteProblem() { const p = getProblem(V.pid); if (!p || !canEditProblem(p)) return; sheetConfirm(t('Delete {name}?', { name: iso(pname(p)) }), t('Delete'), () => { const q = clone(S.mine.get(p.id)); q.deleted = true; putProblem(q); V.route = 'list'; render(true); toast(t('Deleted {name}', { name: iso(pname(p)) })); }); },
  confirmYes() { const f = SH.onYes; closeSheet(); if (f) f(); },
  undo() { const f = V.edit.undo.pop(); if (f == null) return; V.edit.roles = new Map(ZK.parse(f).map(o => [o.hole.id, o.role])); render(); },
  clearEdit() { if (V.edit.roles.size) V.edit.undo.push(editFrames()); V.edit.roles = new Map(); V.edit.id = null; V.edit.meta = null; render(); },
  mirrorEdit() { V.edit.undo.push(editFrames()); V.edit.roles = new Map(ZK.parse(ZK.mirrorFrames(editFrames())).map(o => [o.hole.id, o.role])); render(); },
  saveEdit() { sheetSave(); },
  sFeet(el) { SH.feet = el.dataset.v; $$('[data-act="sFeet"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === SH.feet)); },
  doSave() {
    const name = $('#sName').value.trim(); if (!name) { toast(t('Give it a name')); return; }
    const editing = V.edit.id ? getProblem(V.edit.id) : null, m = V.edit.meta || {};
    const p = editing && canEditProblem(editing) ? clone(editing) : { id: uid(), createdAt: Date.now(), setter: S.set.name || '', setterId: S.uid || null, tags: [] };
    Object.assign(p, { name: name.slice(0, 60), grade: +$('#sGrade').value, angle: +$('#sAngle').value, feet: SH.feet || 'follow', notes: $('#sNotes').value.slice(0, 2000), benchmark: $('#sBench').checked, frames: SH.frames, auto: !!(m.auto && m.autoFrames === SH.frames), deleted: false });
    putProblem(p); closeSheet();
    V.edit = { id: null, roles: new Map(), undo: [], meta: null };
    V.tab = 'climb'; V.route = 'problem'; V.pid = p.id; V.mirror = false; render(true);
    const nm = { name: iso(p.name) };
    toast(S.cloud === 'cloud' ? (editing ? t('Saved changes to {name}', nm) : t('Saved {name}', nm)) : (editing ? t('Saved changes to {name} on this device', nm) : t('Saved {name} on this device', nm)));
  },
  aStyle(el) { SH.style = el.dataset.v; $$('[data-act="aStyle"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === SH.style)); },
  runAuto() {
    const grade = +$('#aGrade').value, angle = +$('#aAngle').value, h = Math.max(120, Math.min(215, +$('#aH').value || 175));
    S.set.height = h; S.set.autoGrade = grade; S.set.autoStyle = SH.style; saveSettings();
    const r = ZK.generate({ grade, angle, height: h * 10, style: SH.style });
    if (!r) { toast(t('No line fits that grade at {a}°. Try another angle or grade.', { a: angle })); return; }
    loadEditor(r.frames, { name: uniqueName(t(r.name)), grade: r.grade, angle, feet: r.feet, auto: true, autoFrames: r.frames }, null);
    closeSheet(); V.tab = 'set'; render(true);
    toast(t('Auto-set V{g} at {a}°. Adjust any hold, then save.', { g: r.grade, a: angle }));
  },
  lRes(el) { SH.res = el.dataset.v; if (SH.res === 'flash') { SH.tries = 1; $('#lTries').textContent = 1; } $$('[data-act="lRes"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === SH.res)); },
  lTries(el) { SH.tries = Math.max(1, Math.min(99, SH.tries + (+el.dataset.d))); if (SH.tries > 1 && SH.res === 'flash') A.lRes({ dataset: { v: 'sent' } }); $('#lTries').textContent = SH.tries; },
  lStar(el) { const n = +el.dataset.n; SH.stars = SH.stars === n ? 0 : n; $$('[data-act="lStar"]').forEach(b => b.classList.toggle('on', +b.dataset.n <= SH.stars)); },
  saveLog() {
    const pid = SH.pid, felt = $('#lFelt').value; if (!pid) return;
    addEntry(pid, { date: $('#lDate').value || today(), angle: +$('#lAngle').value, tries: SH.tries, sent: SH.res !== 'tried', flash: SH.res === 'flash', felt: felt === '' ? null : +felt, stars: SH.stars, note: $('#lNote').value.slice(0, 1000), mirrored: V.mirror });
    const res = SH.res; closeSheet(); render();   // closeSheet empties SH, so read it first
    toast(res === 'tried' ? t('Session logged') : res === 'flash' ? t('Flash logged') : t('Send logged'));
  },
  btFam(el) { const k = el.dataset.k, s = V.bt.fams; if (s.has(k) && s.size === 8) { s.clear(); s.add(k); } else if (s.has(k)) { s.delete(k); if (!s.size) Object.keys(ZK.FAM).forEach(x => s.add(x)); } else s.add(k); render(); },
  btGrade(el) { const g = +el.dataset.g, s = V.bt.grades; if (s.has(g) && s.size === 5) { s.clear(); s.add(g); } else if (s.has(g)) { s.delete(g); if (!s.size) [0, 1, 2, 3, 4].forEach(x => s.add(x)); } else s.add(g); render(); },
  btColor(el) { V.bt.color = el.dataset.v; render(); },
  btGal() { V.bt.gal = !V.bt.gal; render(); },
  btPick(el) { V.bt.sel = +el.dataset.h; render(); $('#panel').scrollTop = 0; },
  closeHold() { if (sheetOpen()) closeSheet(); else { V.bt.sel = null; render(); } },
  holdProblems(el) { V.f.holds = [+el.dataset.h]; V.f.angle = 'any'; V.f.list = null; V.f.style = ''; V.f.gmin = 0; V.f.gmax = 17; V.tab = 'climb'; V.route = 'list'; V.pick = false; closeSheet(); render(true); },
  dlInstall() { download('zekreet-set01-install-sheet.csv', installCSV()); },
  dlLeds() { download('zekreet-led-drill-map.csv', ledCSV()); },
  dlDrill() { download('zekreet-drill-map.csv', drillCSV()); },
  palette(el) { S.set.palette = el.dataset.k; saveSettings(); applyTheme(); render(); },
  mode(el) { S.set.mode = el.dataset.v; saveSettings(); applyTheme(); render(); },
  async dlBackup() { if (await download('zekreet-backup-' + today() + '.json', backupText(undefined, true))) { bkPut({ shared: Date.now(), snooze: 0 }); if (!sheetOpen()) render(); } },
  import() { sheetImport(); },
  async doImport() {
    const f = $('#impFile').files && $('#impFile').files[0];
    if (f) { try { doImport(await f.text()); } catch (e) { toast(t('Couldn’t read that file')); } return; }
    doImport($('#impText').value);
  },
  copy(el) {
    const w = el.dataset.what;
    if (w === 'txt') return copyText(SH.text || '');
    const p = getProblem(SH.pid); if (!p) return;
    copyText(w === 'code' ? shareCode(p) : problemText(p));
  },
  closeSheet() { closeSheet(); },
  zin() { Board.zoomAt(1 / 1.6); }, zout() { Board.zoomAt(1.6); }, zfit() { Board.fit(); },
};
Object.assign(A, PLAN_ACTIONS, TECH_ACTIONS, BACKUP_ACTIONS, START_ACTIONS, CARE_ACTIONS, STRENGTH_ACTIONS, TODAY_ACTIONS, SHARE_ACTIONS, REMIND_ACTIONS, INSTALL_ACTIONS, GROUP_ACTIONS); // plans, grip school and ladders (plan.js), technique drills (tech.js), backups (backup.js)

function applyTheme() {
  const r = document.documentElement;
  r.dataset.palette = S.set.palette; r.dataset.mode = S.set.mode; r.dataset.cb = S.set.cb ? '1' : '0';
  if (NATIVE) requestAnimationFrame(() => { const cs = getComputedStyle(r); window.ZK_NATIVE.theme(cs.colorScheme === 'dark', cs.getPropertyValue('--bg').trim()); });
}

// ================= init =================
// the parts of the page that are built once but hold text, so they're rebuilt when the language changes
const TAB_LIST = [['climb', N('Climb'), 'climb'], ['train', N('Train'), 'train'], ['set', N('Set'), 'set'], ['log', N('Progress'), 'progress'], ['board', N('Board'), 'board']];
function renderChrome() {
  $('#tabs').innerHTML = TAB_LIST.map(([k, label, ic]) => `<button data-act="tab" data-tab="${k}">${ICON[ic]}<span>${t(label)}</span></button>`).join('');
  $('#angleBtn').innerHTML = ICON.angle + '<span>' + S.set.angle + '°</span>';
  $('#zoom').innerHTML = `<button data-act="zin" aria-label="${t('Zoom in')}">${ICON.plus}</button><button data-act="zout" aria-label="${t('Zoom out')}">${ICON.minus}</button><button data-act="zfit" aria-label="${t('Fit board')}">${ICON.fit}</button>`;
  $('#sync').innerHTML = '<i></i><span></span>';
}
function setLanguage(code) {
  S.set.lang = code; saveSettings(); applyLang(); renderChrome();
  if (sheetOpen()) closeSheet();
  V.timer = null; render();
}
function init() {
  loadState();
  applyTheme();
  applyLang();
  $('#gearBtn').innerHTML = ICON.gear;
  renderChrome();
  Board.build();
  Board.onTap = hole => {
    if (V.tab === 'set' && !V.wall) { cycleRole(hole); if (NATIVE) window.ZK_NATIVE.tap(); render(); return; }
    if (V.tab === 'climb' && V.pick && !V.wall) { pickTap(hole); return; }
    if (V.tab === 'board' && V.inst) { const i = INSTALL_ORDER.indexOf(hole); if (i >= 0) installGo(i); return; }
    if (V.tab === 'board' && V.ledck) { ledckAuto(false); ledckGo(hole.led); return; }
    if (V.tab === 'board') { V.bt.sel = V.bt.sel === hole.id ? null : hole.id; render(); if (V.bt.sel) $('#panel').scrollTop = 0; return; }
    openSheet(holdCard(hole));
  };
  document.addEventListener('click', e => {
    const el = e.target.closest('[data-act]'); if (!el || el.disabled) return;
    if (el.closest('#sheet') && !$('#sheet').classList.contains('on')) return;   // a closed sheet sliding away does nothing
    const f = A[el.dataset.act]; if (f) { e.preventDefault(); f(el); }
  });
  $('#scrim').addEventListener('click', closeSheet);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && (sheetOpen() || V.wall || V.pick)) goBack(); });
  document.addEventListener('input', e => {
    const el = e.target;
    if (el.dataset.in === 'q') { V.f.q = el.value; $('#plist').innerHTML = listBody(); $('#count').textContent = t('{n} of {total} shown', { n: filtered().length, total: allProblems().length }); }
    if (el.dataset.set === 'name') { S.set.name = el.value.slice(0, 40); me().name = S.set.name.trim() || 'Me'; saveSettings(); saveExtras(); const w = $('#who'); if (w) w.innerHTML = `<b>${esc(initials(cn(me())))}</b><span>${esc(cn(me()))}</span>`; }
  });
  document.addEventListener('change', e => {
    const el = e.target;
    if (el.dataset.in === 'fstyle') { V.f.style = el.value; render(); }
    if (el.dataset.in === 'gmin' || el.dataset.in === 'gmax') { V.f[el.dataset.in] = +el.value; if (V.f.gmin > V.f.gmax) { if (el.dataset.in === 'gmin') V.f.gmax = V.f.gmin; else V.f.gmin = V.f.gmax; } render(); }
    if (el.dataset.in === 'sort') { V.f.sort = el.value; render(); }
    if (el.id === 'aGrade' || el.id === 'aAngle') autoHint();
    if (el.dataset.in === 'level') { me().level = el.value === 'auto' ? undefined : +el.value; if (me().level === undefined) delete me().level; saveExtras(); render(); }
    if (el.id === 'pickMirror') { V.f.mirrorHolds = el.checked; render(); }
    if (el.id === 'bkFile') { restoreFile(el.files && el.files[0]); return; }
    if (el.id === 'instJump') { installGo(+el.value); return; }
    if (el.id === 'tourLang') { setLanguage(el.value); sheetTour(1); return; }
    if (el.id === 'sAngle' || el.id === 'sGrade') {
      const est = ZK.estimate(SH.frames, +$('#sAngle').value, S.set.height * 10, SH.feet || 'follow');
      $('#sEst').textContent = t('The model estimates {g} at {a}° for your height.', { g: est.grade == null ? '–' : 'V' + est.grade, a: $('#sAngle').value });
    }
    const k = el.dataset.set; if (!k) return;
    if (k === 'lang') { setLanguage(el.value); return; }
    if (el.type === 'checkbox') S.set[k] = el.checked;
    else if (k === 'height') { S.set.height = Math.max(100, Math.min(215, Math.round(+el.value) || 175)); me().height = S.set.height; saveExtras(); }
    else if (k === 'name') { S.set.name = el.value.slice(0, 40); me().name = S.set.name.trim() || 'Me'; saveExtras(); }
    saveSettings(); if (k === 'cb') applyTheme();
    if (k !== 'name') render();
  });
  initChartTips();
  initLights();
  initRemind();
  window.addEventListener('languagechange', () => { if (S.set.lang === 'auto') setLanguage('auto'); }); // the phone's language changed while the app was open
  setInterval(tickTimer, 250);
  render(true);
  startFlow(); // app 2.0: the first-run tour on a new install, or What's new after an update (start.js)
  const old = oldSetCount(); // once: say where the problems set on the previous hold set went
  const stone = [...S.mine.values()].filter(p => !p.deleted && !p.set).length, v6 = [...S.mine.values()].filter(p => !p.deleted && p.set === 'S01').length, sayStone = stone > 0 && !S.set.oldSetNoted;
  if (sayStone) { S.set.oldSetNoted = true; saveSettings(); setTimeout(() => toast(tp('{n} problem was set on the old Set 02 Stone holds. It’s hidden now and kept in your backups.|{n} problems were set on the old Set 02 Stone holds. They’re hidden now and kept in your backups.', stone)), 900); }
  // app 2.1: the v8 holds have a new layout, so problems set on the v6 layout point at the wrong holds
  const sayV6 = v6 > 0 && !S.set.oldV6Noted;
  if (sayV6) { S.set.oldV6Noted = true; saveSettings(); setTimeout(() => toast(tp('{n} problem was set on the old Set 01 v6 layout. It’s hidden now and kept in your backups.|{n} problems were set on the old Set 01 v6 layout. They’re hidden now and kept in your backups.', v6)), sayStone ? 4200 : 900); }
  // app 2.4: Set 01 v10 is a new layout again, so problems set on the v8/v9 layout are hidden too
  const v9 = [...S.mine.values()].filter(p => !p.deleted && (p.set === 'S01v8' || p.set === 'S01v9')).length;
  const before = (sayStone ? 1 : 0) + (sayV6 ? 1 : 0);   // one notice after another, not on top of each other
  if (v9 > 0 && !S.set.oldV9Noted) { S.set.oldV9Noted = true; saveSettings(); setTimeout(() => toast(tp('{n} problem was set on the old Set 01 v9 layout. It’s hidden now and kept in your backups.|{n} problems were set on the old Set 01 v9 layout. They’re hidden now and kept in your backups.', v9)), 900 + 3300 * before); }
  // app 2.6: Set 04 is a new hold set and layout, so problems set on Set 01 v10 are hidden too
  const v10 = [...S.mine.values()].filter(p => !p.deleted && p.set === 'S01v10').length;
  if (v10 > 0 && !S.set.oldV10Noted) { S.set.oldV10Noted = true; saveSettings(); setTimeout(() => toast(tp('{n} problem was set on the old Set 01 v10 layout. It’s hidden now and kept in your backups.|{n} problems were set on the old Set 01 v10 layout. They’re hidden now and kept in your backups.', v10)), 900 + 3300 * (before + (v9 > 0 ? 1 : 0))); }
  // app 2.7: Set 09 is a new hold set, so problems set on Set 04 (either board size) are hidden too
  const s04 = [...S.mine.values()].filter(p => !p.deleted && /^S04v13/.test(p.set || '')).length;
  if (s04 > 0 && !S.set.oldS04Noted) { S.set.oldS04Noted = true; saveSettings(); setTimeout(() => toast(tp('{n} problem was set on the old Set 04 layout. It’s hidden now and kept in your backups.|{n} problems were set on the old Set 04 layout. They’re hidden now and kept in your backups.', s04)), 900 + 3300 * (before + (v9 > 0 ? 1 : 0) + (v10 > 0 ? 1 : 0))); }
  if (NATIVE) {
    window.ZK_NATIVE.hideSplash(); window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);
    window.ZK_NATIVE.onBack(() => { if (!goBack()) window.ZK_NATIVE.minimize(); }); // Android back: close what's on top, else leave the app running
    window.ZK_NATIVE.onResume(() => { tickTimer(); groupWake(); }); // a board group catches up after the app was away
    window.ZK_NATIVE.onPause(() => { if (BK.timer) autoBackup(); }); // leaving the app: write the backup that's waiting now
    autoBackupSoon(3000); // catches changes made just before the app was last closed
  }
  initCloud();
  groupInit(); // app 2.2: sync with the board group this phone is in (cloud.js)
}
// Back (Android button, or Escape on a keyboard) closes whatever is on top. Returns false at the top level.
function goBack() {
  if (sheetOpen()) { closeSheet(); return true; }
  if (V.hang) { A.hangStop(); return true; }
  if (V.routine) { A.rtEnd(); return true; }
  if (V.tab === 'board' && V.inst) { A.installEnd(); return true; }
  if (V.tab === 'board' && V.ledck) { A.ledckEnd(); return true; }
  if (V.wall) { A.closeWall(); return true; }
  if (V.pick) { A.pickDone(); return true; }
  if (V.tab === 'climb' && V.route === 'problem') { A.back(); return true; }
  if (V.tab !== 'climb') { V.tab = 'climb'; V.route = 'list'; render(true); return true; }
  return false;
}
if (NATIVE) window.ZK_NATIVE.restore().catch(() => {}).then(init); else init();
