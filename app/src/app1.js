'use strict';
// ================= error log (app 2.0) =================
// Anything that goes wrong is kept (the last 20, in localStorage 'zk2.errors', not in backups) so Settings can copy a
// report the owner can send. Set up first, so errors while the app starts are caught too.
const ERRLOG = { list: (() => { try { return JSON.parse(localStorage.getItem('zk2.errors') || '[]'); } catch (e) { return []; } })() };
function logError(msg, stack) {
  const e = { at: new Date().toISOString(), msg: String(msg).slice(0, 300), stack: String(stack || '').split('\n').slice(0, 4).join(' | ').slice(0, 500),
    where: typeof V !== 'undefined' ? V.tab + (V.wall ? '/wall' : '') : 'start' };
  ERRLOG.list.push(e); ERRLOG.list = ERRLOG.list.slice(-20);
  try { localStorage.setItem('zk2.errors', JSON.stringify(ERRLOG.list)); } catch (err) { /* full */ }
}
window.addEventListener('error', e => logError(e.message, e.error && e.error.stack));
window.addEventListener('unhandledrejection', e => logError('Promise: ' + ((e.reason && e.reason.message) || e.reason), e.reason && e.reason.stack));
// ================= helpers =================
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SVGNS = 'http://www.w3.org/2000/svg';
const BW = ZK.BOARD.w, BH = ZK.BOARD.h;
const uid = () => 'u' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const today = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const fmtDate = s => { try { return new Date(s + 'T12:00:00').toLocaleDateString(numLoc(), { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }).replace('Sept', 'Sep'); } catch (e) { return s; } };
const clone = o => JSON.parse(JSON.stringify(o));
const ANGLES = [0, 10, 20, 30, 40];   // the board's five settings (app 2.2; up to 2.1 the app also offered 5° steps)
const nearAngle = x => ANGLES.reduce((b, a) => Math.abs(a - x) < Math.abs(b - x) ? a : b); // ties go to the flatter angle
const GRADES = Array.from({ length: 18 }, (_, i) => i);

const I = (d, extra = '') => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${d}</svg>`;
const ICON = {
  climb: I('<path d="M3 20l6-9 4 5 3-4 5 8z"/><circle cx="16.5" cy="6" r="1.6"/>'),
  set: I('<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13 7l4 4"/>'),
  log: I('<path d="M6 3h9l4 4v14H6z"/><path d="M9.5 13.5l2 2 4-4.5"/>'),
  board: I('<rect x="5" y="3" width="14" height="18" rx="1.5"/><circle cx="9" cy="8" r="1"/><circle cx="15" cy="8" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="9" cy="16" r="1"/><circle cx="15" cy="16" r="1"/>'),
  more: I('<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>'),
  angle: I('<path d="M4 20h16"/><path d="M5 20L15 5"/><path d="M10 20a6 6 0 0 0-2-4.4"/>'),
  mirror: I('<path d="M12 3v18"/><path d="M8 7l-4 5 4 5"/><path d="M16 7l4 5-4 5"/>'),
  check: I('<path d="M5 12.5l4.5 4.5L19 7"/>'),
  edit: I('<path d="M4 20h4L19 9l-4-4L4 16z"/>'),
  copy: I('<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>'),
  share: I('<path d="M12 3v12"/><path d="M7.5 7.5L12 3l4.5 4.5"/><path d="M5 13v7h14v-7"/>'),
  qr: I('<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2h-2zM18 18h2v2h-2zM18 14h2M14 19v1"/>'),
  undo: I('<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>', 'class="flip"'),
  clear: I('<path d="M5 7h14"/><path d="M10 7V4h4v3"/><path d="M7 7l1 13h8l1-13"/>'),
  wand: I('<path d="M5 19L15 9"/><path d="M15.5 3l.9 2.3 2.3.9-2.3.9-.9 2.3-.9-2.3-2.3-.9 2.3-.9z"/><path d="M19.5 11.5l.5 1.2 1.2.5-1.2.5-.5 1.2-.5-1.2-1.2-.5 1.2-.5z"/>'),
  save: I('<path d="M5 4h11l3 3v13H5z"/><path d="M8.5 4v5h6V4"/><path d="M8 20v-6h8v6"/>'),
  plus: I('<path d="M12 5v14M5 12h14"/>'),
  minus: I('<path d="M5 12h14"/>'),
  fit: I('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>'),
  left: I('<path d="M15 5l-7 7 7 7"/>', 'class="flip"'),   // the arrows point the other way in right-to-left languages
  right: I('<path d="M9 5l7 7-7 7"/>', 'class="flip"'),
  close: I('<path d="M6 6l12 12M18 6L6 18"/>'),
  down: I('<path d="M12 4v12"/><path d="M7 11l5 5 5-5"/><path d="M5 20h14"/>'),
  cloud: I('<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9.5 4.3 4.3 0 0 0 7 18z"/>'),
  bulb: I('<path d="M9 18h6"/><path d="M10 21h4"/><path d="M8.5 14.5A6 6 0 1 1 15.5 14.5c-.9.8-1.5 1.7-1.5 2.5h-4c0-.8-.6-1.7-1.5-2.5z"/>'),
  train: I('<circle cx="12" cy="13" r="7.5"/><path d="M12 9.5V13l2.5 2"/><path d="M10 2.5h4"/><path d="M12 2.5v3"/>'),
  progress: I('<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M3 20h18"/><path d="M20 20v-4"/>'),
  gear: I('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>'),
  star: I('<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>'),
  starOn: I('<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z" fill="currentColor"/>'),
  list: I('<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>'),
  play: I('<path d="M7 4.5v15l12-7.5z"/>'),
  shuffle: I('<path d="M3 7h3.5c3.5 0 4.5 10 8 10H21"/><path d="M3 17h3.5c1.4 0 2.3-1.6 3.1-3.6M14.4 9.6C15.2 8 16.1 7 17.5 7H21"/><path d="M18 4l3 3-3 3M18 14l3 3-3 3"/>'),
  dice: I('<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="9" cy="9" r="1.1" fill="currentColor"/><circle cx="15" cy="15" r="1.1" fill="currentColor"/><circle cx="15" cy="9" r="1.1" fill="currentColor"/><circle cx="9" cy="15" r="1.1" fill="currentColor"/>'),
  wall: I('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><circle cx="12" cy="12" r="2.2"/>'),
  holds: I('<circle cx="7" cy="8" r="2.5"/><circle cx="16" cy="6.5" r="2"/><circle cx="14" cy="15" r="3"/><circle cx="6.5" cy="17" r="1.8"/>'),
  moreH: I('<circle cx="5.5" cy="12" r="1.3" fill="currentColor"/><circle cx="12" cy="12" r="1.3" fill="currentColor"/><circle cx="18.5" cy="12" r="1.3" fill="currentColor"/>'),
  flag: I('<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>'),
  user: I('<circle cx="12" cy="8" r="4"/><path d="M4 21c1.2-4 4.3-6 8-6s6.8 2 8 6"/>'),
};

// ================= storage =================
const LS = {
  get(k, d) { try { const v = localStorage.getItem('zk2.' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) {
    const str = JSON.stringify(v);
    try { localStorage.setItem('zk2.' + k, str); } catch (e) { /* storage full or blocked */ }
    if (window.ZK_NATIVE) window.ZK_NATIVE.persist('zk2.' + k, str); // phone app: also keep a durable copy
  },
};
const NATIVE = !!(window.ZK_NATIVE && window.ZK_NATIVE.native);
const DEFAULTS = { palette: 'maroon', mode: 'auto', cb: false, dim: true, name: '', height: 175, angle: 20, labels: false, climber: 'me', sound: true, lang: 'auto',
  ledAuto: true, ledAutoConnect: true, ledBright: 40, ledIdle: 30, ledDev: null, // board lights: follow the app, brightness %, minutes to idle-off, last controller
  autoBackup: true, // app 1.9: the phone app saves backup files by itself (backup.js)
  remind: false, remindAt: '17:00', remindDays: null }; // app 2.0: training-day reminders (remind.js)
const S = { set: Object.assign({}, DEFAULTS), mine: new Map(), logs: new Map(), pending: new Set(), db: null, paths: null, uid: null, canWrite: true, cloud: 'local',
  climbers: [], lists: [], projects: {}, sessions: [], active: null, beta: {}, videos: {}, plans: {}, care: {}, hangs: {} };
function loadState() { // runs in init(), after the phone app has restored saved data
  S.set = Object.assign({}, DEFAULTS, LS.get('settings', {}));
  if (!ANGLES.includes(S.set.angle)) S.set.angle = nearAngle(+S.set.angle || 20);
  S.mine = new Map(Object.entries(LS.get('problems', {}) || {}));
  S.logs = new Map(Object.entries(LS.get('logs', {}) || {}));
  S.pending = new Set(LS.get('pending', []) || []);
  S.climbers = LS.get('climbers', null);
  // First run of this version: everything logged so far belongs to the first climber, "me".
  if (!Array.isArray(S.climbers) || !S.climbers.length) S.climbers = [{ id: 'me', name: S.set.name || 'Me', height: S.set.height || 175, createdAt: Date.now() }];
  if (!S.climbers.some(c => c.id === S.set.climber)) S.set.climber = S.climbers[0].id;
  const c = me(); S.set.height = c.height; S.set.name = c.name === 'Me' && !S.set.name ? '' : c.name;
  S.lists = LS.get('lists', []) || [];
  S.projects = LS.get('projects', {}) || {};
  S.sessions = LS.get('sessions', []) || [];
  S.active = LS.get('active', null);
  S.beta = LS.get('beta', {}) || {};     // { climberId: { problemId: note } }
  S.videos = LS.get('videos', {}) || {}; // { problemId: [{ url, label, addedAt, by }] }
  S.plans = LS.get('plans', {}) || {};   // { climberId: 4-week training plan } (plan.js)
  S.care = LS.get('care', {}) || {};     // { holdId: hold-care report } (care.js, app 2.0)
  S.hangs = LS.get('hangs', {}) || {};   // { climberId: { repeat, max: { k, lvl }, test: { a, b } } } (strength.js, app 2.0)
  groupLoad();                           // the board group this phone is in, if any (cloud.js, app 2.2)
}
function saveLocal() { bumpData(); LS.set('problems', Object.fromEntries(S.mine)); LS.set('logs', Object.fromEntries(S.logs)); LS.set('pending', [...S.pending]); autoBackupSoon(); }
function saveSettings() { LS.set('settings', S.set); autoBackupSoon(); remindSoon(); }
function saveExtras() { bumpData(); LS.set('climbers', S.climbers); LS.set('lists', S.lists); LS.set('projects', S.projects); LS.set('sessions', S.sessions); LS.set('active', S.active); LS.set('beta', S.beta); LS.set('videos', S.videos); LS.set('plans', S.plans); LS.set('care', S.care); LS.set('hangs', S.hangs); cloudDiff(); autoBackupSoon(); remindSoon(); }

// ================= climbers =================
const me = () => S.climbers.find(c => c.id === S.set.climber) || S.climbers[0];
const cidOf = e => e.cid || 'me'; // entries logged before climbers existed belong to the first climber
const impCid = id => S.set.meId && (!id || id === 'me') ? S.set.meId : id; // a backup's "me" is this phone's first climber (doImport)
// a climber's name; the first climber starts out as "Me", shown in the current language. Joining a board group gives
// that climber an id of its own (S.set.meId, cloud.js), since every phone starts with a "me".
const isMeDefault = c => c.name === 'Me' && (c.id === 'me' || c.id === S.set.meId);
const cn = c => isMeDefault(c) ? t('Me') : c.name;
// problem names: built-in ones (place names) are translated, names people typed are left alone
// built-in names are places, translated; a repeat carries a number ("Dukhan 3"), which stays as digits in every language
const pname = p => {
  if (!p.builtin) return p.name; const m = /^(.*\S) (\d+)$/.exec(p.name), n = m ? t(m[1]) + ' ' + m[2] : t(p.name);
  return p.retired ? t('{name} (earlier holds)', { name: n }) : n;   // the old libraries share names with the new one
};
const initials = n => (String(n || '?').trim().split(/\s+/).map(w => w[0]).join('').slice(0, 2) || '?').toUpperCase();

// ================= problems =================
const STARTERS = ZK_STARTERS.map(s => ({
  id: s.id, name: s.name, grade: s.grade, angle: s.angle, frames: s.frames, feet: s.feet, notes: '', tags: [s.style], benchmark: !!s.bench,
  setter: 'Zekreet auto-setter', auto: true, builtin: true, createdAt: 0, updatedAt: 0,
}));
// app 2.3: the v8 built-in library, kept out of every list; only sends already logged on it still find their problem
const RETIRED = (typeof ZK_RETIRED === 'undefined' ? [] : ZK_RETIRED).map(s => ({
  id: s.id, name: s.name, grade: s.grade, angle: s.angle, frames: s.frames, feet: s.feet, notes: '', tags: [s.style],
  setter: 'Zekreet auto-setter', auto: true, builtin: true, retired: true, createdAt: 0, updatedAt: 0,
}));
const STARTER_BY_ID = new Map(RETIRED.concat(STARTERS).map(p => [p.id, p]));
// Problems remember the hold set they were set on. Ones from an earlier set (Set 02 Stone, before app 1.5) used
// different holds on the same holes, so they're kept in storage and backups but left out of the app. A set can name
// earlier sets with the same layout (`compat`: Set 01 v9 keeps v8's problems).
const onThisSet = p => p.builtin || p.set === ZK.SET.id || (ZK.SET.compat || []).includes(p.set);
const live = p => p && !p.deleted && onThisSet(p);
function allProblems() { const a = STARTERS.slice(); for (const p of S.mine.values()) if (live(p)) a.push(p); return a; }
function getProblem(id) { return STARTER_BY_ID.get(id) || (live(S.mine.get(id)) ? S.mine.get(id) : null); }
const oldSetCount = () => [...S.mine.values()].filter(p => !p.deleted && !onThisSet(p)).length;
function canEditProblem(p) { return p && !p.builtin && (!p.setterId || !S.uid || p.setterId === S.uid); }
function logOf(pid, cid = me().id) { const l = S.logs.get(pid); return l ? l.entries.filter(e => !e.del && cidOf(e) === cid) : []; }
// every live entry for the current climber, with its problem: the raw material for Progress
function myEntries(cid = me().id) {
  const out = [];
  for (const [pid, l] of S.logs) { const p = getProblem(pid); for (const e of l.entries) if (!e.del && cidOf(e) === cid) out.push({ pid, p, e }); }
  return out;
}
function addEntry(pid, e) { // appends one logbook entry for the current climber
  const l = S.logs.get(pid), entries = l ? l.entries.slice() : [];
  const entry = Object.assign({ id: uid(), date: today(), cid: me().id, tries: 1, sent: false, flash: false, felt: null, stars: 0, note: '', mirrored: false }, e);
  if (S.active && S.active.cid === entry.cid) entry.sid = S.active.id;
  entries.push(entry); putLog(pid, entries); return entry;
}
const isProject = pid => (S.projects[me().id] || []).includes(pid);
function toggleProject(pid) {
  const k = me().id, a = (S.projects[k] || []).slice(), i = a.indexOf(pid);
  if (i >= 0) a.splice(i, 1); else a.push(pid);
  S.projects[k] = a; saveExtras(); return i < 0;
}
function statusOf(pid) {
  const e = logOf(pid); if (!e.length) return null;
  if (e.some(x => x.flash)) return 'flash'; if (e.some(x => x.sent)) return 'sent'; return 'tried';
}
function starsOf(pid) { const e = logOf(pid).filter(x => x.stars); return e.length ? Math.round(e.reduce((a, x) => a + x.stars, 0) / e.length) : 0; }

function putProblem(p) {
  p.updatedAt = Math.max(Date.now(), (p.updatedAt || 0) + 1); if (!p.set) p.set = ZK.SET.id; // an edit always counts as newer than what it changed, even on a phone whose clock is behind
  S.mine.set(p.id, p);
  S.pending.add('p:' + p.id);
  saveLocal(); flushPending();
}
function putLog(pid, entries) {
  const l = { pid, entries, updatedAt: Date.now() };
  S.logs.set(pid, l);
  S.pending.add('l:' + pid);
  saveLocal(); flushPending();
}

// ================= cloud sync =================
// One engine for two backends that look like Firestore: db.collection(path).onSnapshot(onSnap, onErr),
// db.doc(path).set(data) and db.collection(path).doc(id).set(data).
//  - Claude's storage on the claude.ai page (initCloud below): problems shared by everyone with the app, each person's
//    logbook under their own account.
//  - a board group in Google Firebase (cloud.js, app 2.2): the phones that joined one group share everything under
//    boards/{group}/: problems, logbooks and the CLOUD_EXTRA kinds (climbers, lists, projects, beta, sessions, plans,
//    hangs, hold care, videos).
// Changes wait in S.pending ('p:' + problem id, 'l:' + problem id for its logbook, plus the CLOUD_EXTRA keys), which is
// saved with the data, so nothing is lost offline or when the app is closed; flushPending writes them when there's a
// connection. Snapshots merge in: the newest updatedAt wins for a problem, logbook entries are joined by id (a deletion
// wins). S.paths says where each kind lives; S.cloud is local, connecting, cloud, readonly, offline or error.
let flushing = false, flushAgain = false;
async function initCloud() {
  if (!window.claude || typeof window.claude.use !== 'function') return;
  S.cloud = 'connecting'; renderSync();
  let db = null, user = null;
  try { [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]); } catch (e) { db = null; }
  if (!db) { S.cloud = 'local'; renderSync(); return; }
  S.db = db;
  if (user) {
    try { S.uid = await user.id(); } catch (e) { S.uid = null; }
    try { if ((await user.can('data.write')) === false) S.canWrite = false; } catch (e) { /* unknown: keep inputs */ }
  }
  S.paths = { p: 'problems', l: S.uid ? 'data/users/' + S.uid : null, lp: 'log-' };
  S.cloud = S.canWrite ? 'cloud' : 'readonly';
  try { db.collection('problems').onSnapshot(mergeProblems, cloudError); } catch (e) { cloudError(e); }
  if (S.uid) { try { db.collection('data/users/' + S.uid).onSnapshot(mergeLogs, cloudError); } catch (e) { S.uid = null; S.paths.l = null; } }
  renderSync(); flushPending();
}
function mergeProblems(snap) {
  let changed = false;
  for (const d of snap.docs) {
    const data = d.data(); if (!data || !data.id) continue;
    const loc = S.mine.get(d.id);
    if (!loc || (data.updatedAt || 0) > (loc.updatedAt || 0)) { S.mine.set(d.id, clone(data)); S.pending.delete('p:' + d.id); changed = true; }
    else if ((loc.updatedAt || 0) > (data.updatedAt || 0)) S.pending.add('p:' + d.id);
  }
  if (!snap.metadata || !snap.metadata.fromCache) { // the whole collection (a board group's update-only snapshots say fromCache)
    const ids = new Set(snap.docs.map(d => d.id));
    for (const id of S.mine.keys()) if (!ids.has(id)) S.pending.add('p:' + id);
  }
  saveLocal(); if (changed) scheduleRender(); flushPending();
}
function mergeLogs(snap) {
  let changed = false;
  for (const d of snap.docs) {
    const data = d.data(); if (!data || !data.pid) continue;
    const loc = S.logs.get(data.pid);
    const byId = new Map();
    for (const e of (loc ? loc.entries : [])) byId.set(e.id, e);
    let cloudHasAll = true;
    for (const e of (data.entries || [])) { const le = byId.get(e.id); if (!le || (e.del && !le.del)) { byId.set(e.id, clone(e)); changed = true; } }
    for (const e of byId.values()) if (!(data.entries || []).some(x => x.id === e.id && !!x.del === !!e.del)) cloudHasAll = false;
    const entries = [...byId.values()].sort((a, b) => (a.date + a.id).localeCompare(b.date + b.id));
    S.logs.set(data.pid, { pid: data.pid, entries, updatedAt: Math.max(data.updatedAt || 0, loc ? loc.updatedAt || 0 : 0) });
    if (!cloudHasAll) S.pending.add('l:' + data.pid);
  }
  saveLocal(); if (changed) scheduleRender(); flushPending();
}
async function flushPending() {
  if (!S.db || S.db.ready === false || S.cloud === 'offline') return; // a board group waits for its first look at the group, and for a connection
  if (flushing) { flushAgain = true; return; }
  flushing = true;
  try {
    const keys = [...S.pending], n = S.db.parallel || 1; // Claude's storage one at a time
    for (let i = 0; i < keys.length && S.db; i += n) await Promise.all(keys.slice(i, i + n).map(cloudWrite));
  } catch (e) { cloudError(e); }
  finally {
    flushing = false; saveLocal(); renderSync();
    if (flushAgain) { flushAgain = false; setTimeout(flushPending, 30); }
  }
}
// what a queued key writes: { ref, data }; null when there's nothing to write (the key is dropped); false to keep it for later
function cloudDoc(key) {
  const kind = key[0], id = key.slice(2);
  if (!S.db || !S.paths) return false; // left the group meanwhile
  if (S.paths.x && !okId(id)) return null; // a board group can't store an id Firestore doesn't allow (cloud.js)
  if (kind === 'p') { if (!S.canWrite) return false; const p = S.mine.get(id); return p ? { ref: S.db.doc(S.paths.p + '/' + id), data: clone(p) } : null; }
  if (kind === 'l') { if (!S.paths.l) return false; const l = S.logs.get(id); return l ? { ref: S.db.collection(S.paths.l).doc(S.paths.lp + id), data: clone(l) } : null; }
  return S.paths.x && typeof CLOUD_EXTRA !== 'undefined' && CLOUD_EXTRA[kind] ? extraDoc(kind, id) : false;
}
async function cloudWrite(key) {
  const d = cloudDoc(key); if (d === false) return;
  if (!d) { S.pending.delete(key); return; }
  const sent = JSON.stringify(d.data);
  if (S.db.refused && S.db.refused.get(key) === sent) return; // refused once already (below), unchanged since
  try { await d.ref.set(d.data); }
  catch (e) { // a board group's rules refused it (the group has a newer copy, or it's too big): keep the key and don't
    // send this same copy again until the app restarts; a newer copy from the group clears the key (mergeProblems...)
    if (!S.db || !S.db.refused || !S.db.isRefusal(e)) throw e;
    S.db.refused.set(key, sent); logError('Sync refused ' + key + ': ' + (e.code || e.message)); return;
  }
  if (!S.db) return;
  const now = cloudDoc(key);
  if (!now || JSON.stringify(now.data) === sent) S.pending.delete(key); // changed while it was on its way: send it again
}
let retried = false;
function cloudError(e) {
  const code = e && e.code;
  if (S.db && S.db.onError && S.db.onError(e)) { renderSync(); return; } // a board group handles its own errors (cloud.js)
  if (code === 'invalid_argument') { S.canWrite = false; S.cloud = 'readonly'; }
  else if (code === 'quota_exceeded') toast(t('Account storage is full. New problems stay on this device.'));
  else if (code === 'unavailable' && !retried) { retried = true; setTimeout(flushPending, 1500 + Math.random() * 1000); }
  else if (code === 'revoked' || code === 'not_granted' || (code && code.startsWith('capability'))) { S.db = null; S.cloud = 'local'; }
  renderSync();
}
