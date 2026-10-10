// ================= board groups: sync between phones (app 2.2) =================
// Phones that join the same board group keep the same problems, logbooks, climbers, lists, projects, beta, sessions,
// plans, hang ladders, hold-care reports and video links. The group lives in the owner's Google Firebase project (Cloud
// Firestore with anonymous sign-in, set up with SYNC.md). build.mjs puts cloud-config.json into the app as CLOUD_CFG
// (null without it: no sync, and Settings says so) and the Firebase SDK into its own script (src/firebase.mjs), which
// is loaded only once this phone is in a group. The claude.ai page keeps using Claude's storage instead (app1.js).
// The engine in app1.js does the queueing and merging; this file adds the Firebase side, the kinds only groups sync
// (CLOUD_EXTRA) and the Settings section.
// The group code is the key: 24 random letters and digits, and anyone with it can read and change the group
// (firestore.rules). Everything stays on the phone as before; the group is a copy every phone merges with.
//   boards/{g}                  { app, v, createdAt }: the group exists
//   boards/{g}/problems/{pid}   a problem as in S.mine; the newest updatedAt wins
//   boards/{g}/logs/{pid}       { pid, e: { entryId: entry as JSON }, updatedAt }: every climber's entries on that problem.
//                               Written as a merge, so entries added on two phones at once are both kept.
//   boards/{g}/{coll}/{id}      { id, v: the item as JSON, at } or { id, del: true, at }: CLOUD_EXTRA; the newest at wins
// Every write also sets ts to the server's time, so a phone only asks for what changed since it last looked.
// This phone's part, in localStorage zk2.cloud (not in backups): { group, seen: { coll: ms }, meta: { key: [hash, at] } }.
// meta is what each CLOUD_EXTRA item looked like when it was last sent or received: saveExtras() calls cloudDiff(), which
// stamps and queues whatever differs, so every change anywhere in the app is synced without each place knowing about it.

const CL = { st: null, fb: null, busy: false, server: false, inflight: 0, err: null, libP: null };
const groupsOn = () => !!CLOUD_CFG && !window.claude; // this build can sync (and isn't the claude.ai page)
const inGroup = () => groupsOn() && !!(CL.st && CL.st.group); // (a build without cloud-config.json leaves the group alone)
const clSave = () => LS.set('cloud', CL.st);
const GROUP_ABC = '0123456789abcdefghjkmnpqrstvwxyz'; // Crockford's base 32: no i, l, o or u to misread
function newGroupId() { return Array.from(crypto.getRandomValues(new Uint8Array(24)), x => GROUP_ABC[x & 31]).join(''); } // 120 random bits
function parseGroupCode(s) {
  s = String(s || '').trim().toLowerCase().replace(/^zkg1:/, '').replace(/[\s-]+/g, '').replace(/[il]/g, '1').replace(/o/g, '0');
  return /^[0-9a-hjkmnp-tv-z]{24}$/.test(s) ? s : null;
}
const groupShow = g => g.match(/.{4}/g).join(' ');
const groupQR = g => 'zkg1:' + g; // what the QR code holds; the scanner and Import know it
const timed = (p, ms = 20000) => Promise.race([p, new Promise((_, j) => setTimeout(() => j(Object.assign(new Error('No answer from the sync service'), { code: 'unavailable' })), ms))]);
const okId = id => typeof id === 'string' && id.length > 0 && id.length < 200 && !id.includes('/') && id !== '.' && id !== '..' && !/^__.*__$/.test(id);

// ---- what groups sync besides problems and logbooks: key letter -> collection, where it lives in S, a sanity check ----
const xObj = (coll, get, more) => Object.assign({ coll, all: () => Object.entries(get()), get: id => get()[id],
  put(id, v) { if (v == null) delete get()[id]; else get()[id] = v; } }, more);
const xArr = (coll, get, more) => Object.assign({ coll, all: () => get().map(x => [x.id, x]), get: id => get().find(x => x.id === id),
  put(id, v) { const a = get(), i = a.findIndex(x => x.id === id); if (v == null) { if (i >= 0) a.splice(i, 1); } else if (i >= 0) a[i] = v; else a.push(v); } }, more);
const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
const CLOUD_EXTRA = {
  c: xArr('climbers', () => S.climbers, {
    ok: (v, id) => isObj(v) && v.id === id && typeof v.name === 'string' && v.name.length > 0,
    put(id, v) { if (v == null && S.climbers.length <= 1) return false; CLOUD_EXTRA.c.base(id, v); }, // never the last climber on this phone
    after() { const c = me(); S.set.climber = c.id; S.set.height = c.height; S.set.name = isMeDefault(c) ? '' : c.name; saveSettings(); },
  }),
  s: xArr('lists', () => S.lists, { ok: (v, id) => isObj(v) && v.id === id && typeof v.name === 'string' && Array.isArray(v.pids),
    after() { if (V.f.list && V.f.list !== 'projects' && !S.lists.some(l => l.id === V.f.list)) V.f.list = null; } }),
  j: xObj('projects', () => S.projects, { ok: v => Array.isArray(v) }),
  b: xObj('beta', () => S.beta, { ok: isObj }),
  x: xArr('sessions', () => S.sessions, { ok: (v, id) => isObj(v) && v.id === id && typeof v.type === 'string',
    after() { S.sessions.sort((a, b) => (a.startedAt || 0) - (b.startedAt || 0)); } }),
  n: xObj('plans', () => S.plans, { ok: v => isObj(v) && Array.isArray(v.sessions) }),
  h: xObj('hangs', () => S.hangs, { ok: isObj }),
  k: xObj('care', () => S.care, { ok: v => isObj(v) && typeof v.at === 'number' && !!CARE_ST[v.st], when: v => Math.max(v.at || 0, v.fixed || 0) }), // a report's own time, so the newest report wins
  v: xObj('videos', () => S.videos, { ok: v => Array.isArray(v) }),
};
CLOUD_EXTRA.c.base = xArr('climbers', () => S.climbers).put;

// called by saveExtras(): stamp and queue every item that changed since it was last sent or received
function cloudDiff() {
  if (!inGroup() || CL.st.joining) return; // joining: the group's copies come in first (groupReady)
  const meta = CL.st.meta, now = Date.now(), seen = new Set(); let n = 0;
  for (const [kind, X] of Object.entries(CLOUD_EXTRA)) for (const [id, v] of X.all()) {
    if (v == null || !okId(id)) continue;
    const key = kind + ':' + id, h = hashStr(JSON.stringify(v)), m = meta[key]; seen.add(key);
    if (m && m[0] === h) continue;
    meta[key] = [h, Math.max((X.when && X.when(v)) || now, m ? m[1] + 1 : 0)]; S.pending.add(key); n++;
  }
  for (const key of Object.keys(meta)) if (!seen.has(key) && meta[key][0] !== 'del') { meta[key] = ['del', Math.max(now, meta[key][1] + 1)]; S.pending.add(key); n++; }
  if (!n) return;
  clSave(); LS.set('pending', [...S.pending]); flushPending();
}
function extraDoc(kind, id) { // what flushPending writes for a CLOUD_EXTRA key (see cloudDoc in app1.js)
  const key = kind + ':' + id, m = CL.st && CL.st.meta[key]; if (!m) return null;
  const X = CLOUD_EXTRA[kind], v = m[0] === 'del' ? null : X.get(id);
  if (v == null && m[0] !== 'del') return false; // removed but not stamped yet: the next save stamps it
  return { ref: S.db.doc(S.paths.x + X.coll + '/' + id), data: v == null ? { id, del: true, at: m[1] } : { id, v: JSON.stringify(v), at: m[1] } };
}
function mergeExtra(kind, snap) {
  const X = CLOUD_EXTRA[kind], meta = CL.st.meta; let changed = false;
  for (const d of snap.docs) {
    const r = d.data(); if (!r || r.id !== d.id || typeof r.at !== 'number') continue;
    const key = kind + ':' + r.id, m = meta[key];
    if (m && m[1] >= r.at) { if (m[1] > r.at) S.pending.add(key); continue; } // this phone's copy is newer: the group gets it
    if (!m && X.when && CL.st.joining) { const loc = X.get(r.id); if (loc != null && X.when(loc) > r.at) continue; } // a newer hold report here
    let v = null;
    if (!r.del) { try { v = JSON.parse(r.v); } catch (e) { continue; } if (!X.ok(v, r.id)) continue; }
    if (X.put(r.id, v) === false) continue;
    meta[key] = [v == null ? 'del' : hashStr(JSON.stringify(v)), r.at]; S.pending.delete(key); changed = true;
  }
  if (changed) { if (X.after) X.after(); clSave(); saveExtras(); scheduleRender(); }
  flushPending();
}

// ---- the adapter: Firestore through the Firebase SDK, shaped like the claude.ai db the engine was written for ----
function fbAdapter() {
  const F = window.ZK_FB, fs = CL.fb.fs, waiting = new Set();
  const db = { parallel: 20, ready: false, refused: new Map(), unsub: [], isRefusal: e => !!e && e.code === 'permission-denied', onError: groupError };
  const write = (path, data) => {
    let p;
    if (path.split('/').slice(-2)[0] === 'logs') { // entries as a map, merged into what's there, so two phones never overwrite each other's
      const e = {}; for (const x of data.entries || []) if (x && x.id) e[x.id] = JSON.stringify(x);
      p = F.setDoc(F.doc(fs, path), { pid: data.pid, updatedAt: data.updatedAt || 0, e, ts: F.serverTimestamp() }, { merge: true });
    } else p = F.setDoc(F.doc(fs, path), Object.assign({}, data, { ts: F.serverTimestamp() }));
    CL.inflight++;
    p.then(() => { CL.inflight--; if (S.db === db) groupOnline(true); }, () => { CL.inflight--; }); // an answer from the server: we're online
    return timed(p);
  };
  const read = (coll, id, o) => { // a document from the group, as the engine wants it (or null to skip it)
    delete o.ts;
    if (coll === 'logs') {
      const entries = []; for (const s of Object.values(o.e || {})) { try { const x = JSON.parse(s); if (x && typeof x.id === 'string' && x.date) entries.push(x); } catch (err) { /* skip */ } }
      return { pid: id, entries, updatedAt: o.updatedAt || 0 };
    }
    if (coll === 'problems') return o.id === id && typeof o.frames === 'string' ? o : null;
    return o;
  };
  db.doc = path => ({ set: data => write(path, data) });
  db.collection = path => ({
    doc: id => db.doc(path + '/' + id),
    onSnapshot(cb, err) {
      const coll = path.split('/').pop(), since = Math.max(0, ((CL.st.seen || {})[coll] || 0) - 60000); // a minute back, to be safe
      const q = since ? F.query(F.collection(fs, path), F.where('ts', '>', F.Timestamp.fromMillis(since))) : F.collection(fs, path);
      let first = true; waiting.add(coll);
      db.unsub.push(F.onSnapshot(q, { includeMetadataChanges: true }, snap => {
        if (S.db !== db) return;
        const server = !snap.metadata.fromCache; groupOnline(server);
        const news = snap.docChanges().length > 0 || (first && server);
        if (first && server) { first = false; waiting.delete(coll); }
        if (news) {
          let top = 0; const docs = [];
          for (const d of snap.docs) {
            const ts = d.get('ts'); if (ts && ts.toMillis) top = Math.max(top, ts.toMillis());
            const o = read(coll, d.id, d.data()); if (o) docs.push({ id: d.id, data: () => o });
          }
          cb({ docs, metadata: { fromCache: since > 0 || snap.metadata.fromCache } }); // an update-only snapshot isn't the whole collection
          if (server && top > ((CL.st.seen || {})[coll] || 0)) { CL.st.seen = Object.assign({}, CL.st.seen, { [coll]: top }); clSave(); }
        }
        if (server && !db.ready && !waiting.size) { db.ready = true; groupReady(); flushPending(); } // every kind has had its first look: send what's waiting
      }, e => { if (S.db === db) err(e); }));
    },
  });
  return db;
}

// Joining a group that already has things in it: where both have a copy of a climber, list, plan… the group's wins (a
// phone coming back after leaving would otherwise put back its old copies). Once every kind has come in, the rest is sent.
function groupReady() {
  if (!CL.st || !CL.st.joining) return;
  delete CL.st.joining; clSave(); cloudDiff();
}

// ---- connection state ----
function groupOnline(on) {
  CL.server = on;
  if (!S.db || S.cloud === 'error') return;
  const was = S.cloud;
  if (on && was !== 'cloud') { S.cloud = 'cloud'; CL.err = null; renderSync(); if (was === 'offline') flushPending(); }
  else if (!on && (was === 'cloud' || was === 'connecting')) { S.cloud = 'offline'; renderSync(); }
}
function groupError(e) { // errors from Firestore (listeners and writes); true: handled here, not by the claude.ai rules in cloudError
  const code = e && e.code;
  if (code === 'unavailable' || code === 'deadline-exceeded') { if (S.db && S.cloud !== 'error') S.cloud = 'offline'; return true; }
  if (code === 'resource-exhausted') { if (S.cloud !== 'offline') toast(t('The board group has used up today’s free sync. Changes stay on this phone and go out later.')); S.cloud = 'offline'; return true; }
  if (code === 'permission-denied' || code === 'unauthenticated') { S.cloud = 'error'; CL.err = code; }
  logError('Sync: ' + (code || '') + ' ' + ((e && e.message) || e));
  return true;
}
function loadCloudLib() { // the Firebase SDK: inline in the web page (not run until now), a file next to the phone app's page
  if (window.ZK_FB) return Promise.resolve();
  return CL.libP || (CL.libP = new Promise((res, rej) => {
    const s = document.createElement('script'), inline = document.getElementById('zkFirebase');
    if (inline) { s.textContent = inline.textContent; document.head.appendChild(s); return window.ZK_FB ? res() : rej(new Error('Sync library missing')); }
    s.src = 'zk-firebase.js'; s.onload = () => res(); s.onerror = () => { CL.libP = null; rej(new Error('Sync library missing')); };
    document.head.appendChild(s);
  }));
}
async function groupAuth() { // the SDK, then this phone's anonymous user (kept on the phone, so it's the same one every time)
  await loadCloudLib();
  if (!CL.fb) CL.fb = window.ZK_FB.start(CLOUD_CFG);
  CL.uid = await timed(window.ZK_FB.signIn(CL.fb.auth));
}
async function groupConnect() { // at start, and again after a failed start once the phone is back online
  if (!groupsOn() || !inGroup() || CL.busy || S.db) return;
  CL.busy = true; S.cloud = 'connecting'; renderSync();
  try { await groupAuth(); } catch (e) { CL.busy = false; S.cloud = 'offline'; renderSync(); if (e && e.code !== 'unavailable' && !/network/i.test(String(e && (e.code || e.message)))) logError('Sync sign-in: ' + ((e && (e.code || e.message)) || e)); return; }
  CL.busy = false;
  if (inGroup() && !S.db) groupListen();
}
function groupListen() {
  const base = 'boards/' + CL.st.group;
  S.db = fbAdapter(); S.paths = { p: base + '/problems', l: base + '/logs', lp: '', x: base + '/' };
  S.uid = null; S.canWrite = true; S.cloud = 'connecting'; CL.err = null; // in a group everyone can edit every problem
  S.db.collection(S.paths.p).onSnapshot(mergeProblems, cloudError);
  S.db.collection(S.paths.l).onSnapshot(mergeLogs, cloudError);
  for (const [k, X] of Object.entries(CLOUD_EXTRA)) S.db.collection(base + '/' + X.coll).onSnapshot(snap => mergeExtra(k, snap), cloudError);
  renderSync();
}
function groupStop() {
  if (S.db && S.db.unsub) for (const f of S.db.unsub) { try { f(); } catch (e) { /* gone */ } }
  S.db = null; S.paths = null; S.cloud = 'local';
}
function groupLoad() { // loadState(): this phone's group, if it's in one
  CL.st = LS.get('cloud', null);
  if (CL.st && (!CL.st.group || typeof CL.st.meta !== 'object' || typeof CL.st.seen !== 'object')) CL.st = CL.st.group ? Object.assign({ meta: {}, seen: {} }, CL.st) : null;
}
function groupInit() { // end of init(): connect
  if (!groupsOn()) return;
  window.addEventListener('offline', () => { if (S.db && S.cloud === 'cloud') { S.cloud = 'offline'; renderSync(); } });
  window.addEventListener('online', groupWake);
  groupConnect();
}
function groupWake() { // back online, or the app came back to the front
  if (!groupsOn() || !inGroup()) return;
  if (!S.db) { groupConnect(); return; }
  if (S.cloud === 'error') { groupStop(); groupConnect(); return; } // a listener stopped: start over
  if (S.cloud === 'offline' && CL.server && navigator.onLine !== false) { S.cloud = 'cloud'; renderSync(); }
  flushPending();
}

// ---- starting, joining and leaving ----
// Every phone starts with a climber called "me". In a group those would all be the same climber, so the first climber
// gets an id of its own; S.set.meId remembers it, so backups from before still import into the right logbook (impCid).
function rekeyMe() {
  const from = 'me', c = S.climbers.find(x => x.id === from); if (!c) return;
  const to = uid(); c.id = to; S.set.meId = to;
  for (const [pid, l] of S.logs) if (l.entries.some(e => cidOf(e) === from)) { S.logs.set(pid, Object.assign({}, l, { entries: l.entries.map(e => cidOf(e) === from ? Object.assign({}, e, { cid: to }) : e), updatedAt: Date.now() })); }
  for (const o of [S.projects, S.beta, S.plans, S.hangs]) if (o[from] !== undefined) { o[to] = o[from]; delete o[from]; }
  for (const s of S.sessions) if (s.cid === from) s.cid = to;
  if (S.active && S.active.cid === from) S.active.cid = to;
  if (S.set.climber === from) S.set.climber = to;
}
// the group's climbers (from joining) replace this phone's untouched first climber; meta keeps them from going straight back
function groupBegin(g, name, adopt, join) {
  CL.st = { group: g, seen: {}, meta: {} };
  if (join) CL.st.joining = true;
  if (adopt) {
    const mine = name || me().name;
    S.climbers = adopt.map(a => a.v);
    for (const a of adopt) CL.st.meta['c:' + a.v.id] = [hashStr(JSON.stringify(a.v)), a.at];
    const same = adopt.find(a => sameName(a.v.name, mine));
    S.set.climber = (same || adopt[0]).v.id; S.set.meId = undefined;
    const c = me(); S.set.height = c.height; S.set.name = c.name;
  } else {
    rekeyMe();
    if (name) { me().name = name; S.set.name = name; }
  }
  for (const id of S.mine.keys()) S.pending.add('p:' + id); // everything on this phone goes to the group once
  for (const id of S.logs.keys()) S.pending.add('l:' + id);
  saveSettings(); saveLocal(); saveExtras(); clSave(); // saveExtras queues the rest (cloudDiff)
  groupListen();
}
const sameName = (a, b) => String(a || '').trim().toLowerCase() === String(b || '').trim().toLowerCase();
const failText = e => e && (e.code === 'unavailable' || /network|offline/i.test(String(e.code || e.message))) ? t('Can’t reach the sync service. Check the internet connection and try again.')
  : t('The sync service turned this phone away. Copy a report from Help and send it.');
function busyBtn(on, label) { const b = $('[data-act="grpStartGo"],[data-act="grpJoinGo"]'); if (b) { b.disabled = on; b.textContent = on ? t('Connecting…') : label; } SH.busy = on; }
function nameNeeded() { return isMeDefault(me()); }
function nameField() {
  return `<label class="field"><span>${t('Your name, so the others know who logged what')}</span><input type="text" id="grpName" maxlength="40" placeholder="${t('Your name')}"></label>`;
}
function readName() { // null when a name is needed and missing
  const el = $('#grpName'); if (!el) return '';
  const n = el.value.trim().slice(0, 40); if (!n) { toast(t('Type your name first')); el.focus(); return null; }
  return n;
}
function sheetGroupStart() {
  openSheet(`<h2>${t('Start a board group')}</h2><p class="small muted">${t('Everything on this phone goes into the new group: problems, lists, climbers with their logbooks, sessions and plans. Other phones join with the group’s code.')}</p>
  ${nameNeeded() ? nameField() : ''}
  <p class="small muted">${t('The group is stored with Google Firebase. Leaving it later keeps everything on this phone.')}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="grpStartGo">${t('Start the group')}</button></div>`, { grp: true });
}
async function groupStart() {
  if (SH.busy || inGroup()) return;
  const name = readName(); if (name === null) return;
  busyBtn(true);
  const g = newGroupId();
  try {
    await groupAuth();
    const F = window.ZK_FB;
    await timed(F.setDoc(F.doc(CL.fb.fs, 'boards/' + g), { app: 'zekreet-board', v: 1, createdAt: F.serverTimestamp() }));
  } catch (e) { busyBtn(false, t('Start the group')); toast(failText(e)); if (e && e.code !== 'unavailable') logError('Sync start: ' + ((e && (e.code || e.message)) || e)); return; }
  groupBegin(g, name, null, false);
  render(); sheetGroupCode();
}
function sheetJoin(code) {
  if (!groupsOn()) return;
  if (inGroup()) { toast(t('This phone is already in a board group. Leave it first to join another.')); return; }
  const g = parseGroupCode(code);
  openSheet(`<h2>${t('Join a board group')}</h2><p class="small muted">${t('Scan the code on a phone that’s already in the group (Settings, Show the code), or type it in.')}</p>
  <label class="field"><span>${t('Group code')}</span><input type="text" id="grpCode" class="code" dir="ltr" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="xxxx xxxx xxxx xxxx xxxx xxxx" value="${g ? groupShow(g) : ''}"></label>
  ${canScan() ? `<button class="btn block" style="margin-top:10px" data-act="grpScan">${ICON.qr}${t('Scan the code')}</button>` : ''}
  ${hasData() && nameNeeded() ? nameField() : ''}
  <p class="small muted" style="margin-top:10px">${t('Everything on this phone is added to the group. Nothing here is deleted.')}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="grpJoinGo">${t('Join the group')}</button></div>`, { grp: true });
}
async function groupJoin() {
  if (SH.busy || inGroup()) return;
  const g = parseGroupCode($('#grpCode').value); if (!g) { toast(t('That isn’t a board group code. It has 24 letters and digits.')); return; }
  const name = readName(); if (name === null) return;
  busyBtn(true);
  let theirs = [];
  try {
    await groupAuth();
    const F = window.ZK_FB, fs = CL.fb.fs;
    const head = await timed(F.getDoc(F.doc(fs, 'boards/' + g)));
    if (!head.exists()) { busyBtn(false, t('Join the group')); toast(t('No board group has that code. Check it and try again.')); return; }
    const cs = await timed(F.getDocs(F.collection(fs, 'boards/' + g + '/climbers')));
    for (const d of cs.docs) { const r = d.data(); if (!r || r.del || r.id !== d.id) continue; try { const v = JSON.parse(r.v); if (CLOUD_EXTRA.c.ok(v, d.id)) theirs.push({ v, at: r.at }); } catch (e) { /* skip */ } }
  } catch (e) { busyBtn(false, t('Join the group')); toast(failText(e)); if (e && e.code !== 'unavailable') logError('Sync join: ' + ((e && (e.code || e.message)) || e)); return; }
  theirs.sort((a, b) => (a.v.createdAt || 0) - (b.v.createdAt || 0));
  // a phone with nothing on it takes the group's climbers instead of adding its own empty "Me" (or a namesake)
  const adopt = theirs.length && !hasData() && (isMeDefault(me()) || theirs.some(a => sameName(a.v.name, me().name))) ? theirs : null;
  const same = adopt && theirs.find(a => sameName(a.v.name, me().name));
  groupBegin(g, name, adopt, true);
  closeSheet(); render(true);
  if (adopt && !same) sheetClimbers();
  else toast(same ? t('Joined the board group. You’re climbing as {name}.', { name: iso(cn(me())) }) : t('Joined the board group'));
}
function sheetGroupCode() {
  if (!inGroup()) return;
  const g = CL.st.group;
  openSheet(`<h2>${t('Board group code')}</h2><p class="small muted">${t('On the other phone, open Settings, tap Join a board group and scan this code, or type it in.')}</p>
  <div class="qrbig">${qrSVG(groupQR(g), 260)}</div>
  <div class="card code grpcode" style="margin-top:12px">${groupShow(g)}</div>
  <p class="small muted" style="margin-top:8px">${t('Anyone with this code can see and change everything in the group. Share it only with people who climb on your board.')}</p>
  <div class="foot"><button class="btn" data-act="grpCopy">${ICON.copy}${t('Copy code')}</button><button class="btn primary" data-act="grpSend">${ICON.share}${t('Send')}</button></div>`);
}
function sheetLeave() {
  const n = [...S.pending].filter(k => !(S.db && S.db.refused && S.db.refused.has(k))).length;
  openSheet(`<h2>${t('Leave the board group?')}</h2><p class="small">${t('This phone stops syncing. Everything stays on it, and the other phones keep the group.')}${n ? ' ' + tp('{n} change hasn’t reached the group yet. It stays on this phone.|{n} changes haven’t reached the group yet. They stay on this phone.', n) : ''}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Keep it')}</button><button class="btn primary" data-act="grpLeaveGo">${t('Leave')}</button></div>`);
}
function groupLeave() {
  groupStop(); CL.st = null; LS.set('cloud', null); CL.err = null;
  S.pending.clear(); saveLocal();
  closeSheet(); render(); toast(t('Left the board group. Everything stays on this phone.'));
}

// ---- Settings ----
function groupStatusText() {
  const n = [...S.pending].filter(k => !(S.db && S.db.refused && S.db.refused.has(k))).length;
  return S.cloud === 'connecting' ? t('Connecting to the board group…')
    : S.cloud === 'offline' ? t('Offline. Changes are kept on this phone and go to the group when it’s back online.')
    : S.cloud === 'error' ? t('The sync service turned this phone away. Copy a report from Help and send it.')
    : n ? tp('Sending {n} change to the board group…|Sending {n} changes to the board group…', n) : t('In sync with the board group.');
}
function groupSettings() {
  if (window.claude) return ''; // the claude.ai page syncs through Claude's storage
  let html = `<h3 class="h2">${t('Sync between phones')}</h3>`;
  if (!CLOUD_CFG) return html + `<p class="small muted">${t('Sync between phones isn’t set up in this version of the app. Backups and Share my problems still move things from one phone to another.')}</p>`;
  if (!inGroup()) return html + `<p class="small muted">${t('Climb on the same board as someone else, or use two phones? Put them in a board group: problems, lists, climbers and their logbooks, sessions and plans then stay the same on every phone in it.')}</p>
  <div class="row wrap" style="margin-top:10px"><button class="btn primary" data-act="grpStart">${ICON.plus}${t('Start a board group')}</button><button class="btn" data-act="grpJoin">${ICON.qr}${t('Join a board group')}</button></div>`;
  return html + `<p class="small" id="grpLine">${esc(groupStatusText())}</p>
  <div class="card code grpcode" style="margin-top:10px">${groupShow(CL.st.group)}</div>
  <p class="small muted" style="margin-top:8px">${t('Anyone with this code can see and change everything in the group. Share it only with people who climb on your board.')}</p>
  <div class="row wrap" style="margin-top:10px"><button class="btn" data-act="grpShow">${ICON.qr}${t('Show the code')}</button><button class="btn" data-act="grpLeave">${t('Leave the group')}</button></div>`;
}
const groupLine = () => { const el = $('#grpLine'); if (el && inGroup()) el.textContent = groupStatusText(); }; // renderSync keeps it current
const groupReport = () => !CLOUD_CFG ? 'Sync: not in this build' : !inGroup() ? 'Sync: no group' // the full code is a key, so only its start
  : `Sync: group ${CL.st.group.slice(0, 4)}…, ${S.cloud}${CL.err ? ' ' + CL.err : ''}, pending ${S.pending.size}${S.db && S.db.refused && S.db.refused.size ? ' (refused ' + S.db.refused.size + ')' : ''}, project ${CLOUD_CFG.projectId}`;

const GROUP_ACTIONS = {
  grpStart() { sheetGroupStart(); },
  grpStartGo() { groupStart(); },
  grpJoin() { sheetJoin(''); },
  grpJoinGo() { groupJoin(); },
  grpScan() { sheetScan(true); },
  grpShow() { sheetGroupCode(); },
  grpCopy() { if (inGroup()) copyText(groupShow(CL.st.group)); },
  grpSend() { if (inGroup()) shareText(t('Zekreet board group'), t('Join my Zekreet board group with this code: {code}', { code: groupShow(CL.st.group) })); },
  grpLeave() { sheetLeave(); },
  grpLeaveGo() { groupLeave(); },
};
