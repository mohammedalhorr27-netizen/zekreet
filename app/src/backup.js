// ================= automatic backups (app 1.9) =================
// The logbook lives only on the phone, and uninstalling the app wipes it. So the phone app saves a backup file by itself
// a few seconds after every change and when you leave the app: one file a day, the newest BK_KEEP kept, in
// Documents/Zekreet (ZK_NATIVE.backup in native.js). The files are the same version-3 backup as Download backup, so
// Import reads them, and after a reinstall the file picker finds them in Documents/Zekreet.
// Two guards: a day's file is never overwritten by a backup with less in it (a fresh install, or data the phone lost),
// and tidying up never deletes the biggest file. Automatic files don't help when the phone itself is lost, so every
// BK_REMIND days the Progress tab asks for a copy off the phone (Download backup through the share sheet).
const BK_KEEP = 10, BK_WAIT = 6000, BK_REMIND = 14;
const BK = { timer: 0, busy: false, again: false, day: null, name: null };
const bkMeta = () => LS.get('backup', {}) || {}; // { at, name, where, hash, err, shared, snooze }; not part of backups
const bkPut = o => LS.set('backup', Object.assign(bkMeta(), o));
const canAutoBackup = () => NATIVE && !!(window.ZK_NATIVE && window.ZK_NATIVE.backup);
// anything worth keeping? A fresh install has only settings.
const hasData = () => S.mine.size > 0 || S.logs.size > 0 || S.sessions.length > 0 || S.climbers.length > 1 || Object.keys(S.plans).length > 0;
function backupData() { // everything a backup holds (version 3; versions 1 and 2 still import)
  return { problems: [...S.mine.values()], logs: [...S.logs.values()], settings: S.set, climbers: S.climbers, lists: S.lists, projects: S.projects, sessions: S.sessions, beta: S.beta, videos: S.videos, plans: S.plans, care: S.care, hangs: S.hangs };
}
const backupText = (o = backupData(), pretty = false) => JSON.stringify(Object.assign({ app: 'zekreet-board', v: 3, exported: new Date().toISOString() }, o), null, pretty ? 1 : 0);
// problems plus logbook entries: it only grows, since deleting keeps a mark instead of removing anything
const bkCount = o => ((o && o.problems) || []).length + ((o && o.logs) || []).reduce((a, l) => a + ((l && l.entries) || []).length, 0);
const hhmm = () => { const d = new Date(); return String(d.getHours()).padStart(2, '0') + String(d.getMinutes()).padStart(2, '0'); };

// called by every save (app1.js); the backup is written once things go quiet
function autoBackupSoon(wait = BK_WAIT) {
  if (!canAutoBackup() || S.set.autoBackup === false) return;
  clearTimeout(BK.timer); BK.timer = setTimeout(autoBackup, wait);
}
async function autoBackup() {
  clearTimeout(BK.timer); BK.timer = 0;
  if (!canAutoBackup() || S.set.autoBackup === false || !hasData()) return;
  if (BK.busy) { BK.again = true; return; }
  BK.busy = true;
  try {
    const o = backupData(), hash = String(hashStr(JSON.stringify(o)));
    if (bkMeta().hash === hash) return; // nothing changed since the last one
    const name = await bkName(bkCount(o));
    const r = await window.ZK_NATIVE.backup.write(name, backupText(o), name.replace('.json', '-' + hhmm() + '.json'));
    BK.name = r.name; // the rest of today's backups go to the file that worked
    bkPut({ at: Date.now(), name: r.name, where: r.where, hash, err: 0 });
    bkTidy();
  } catch (e) { bkPut({ err: Date.now() }); }
  finally {
    BK.busy = false; bkShowLine();
    if (BK.again) { BK.again = false; autoBackupSoon(1000); }
  }
}
// today's file, unless it already holds more than this backup would: then a file of its own for the rest of the day
async function bkName(n) {
  const day = today();
  if (BK.day === day && BK.name) return BK.name;
  BK.day = day; BK.name = null;
  const name = 'zekreet-auto-backup-' + day + '.json';
  for (const where of ['docs', 'data']) {
    let old = null;
    try { old = JSON.parse(await window.ZK_NATIVE.backup.read(name, where)); } catch (e) { continue; } // not there, or not ours
    if (bkCount(old) > n) return name.replace('.json', '-' + hhmm() + '.json');
    break;
  }
  return name;
}
async function bkTidy() { // keep the newest BK_KEEP automatic backups, and always the biggest one
  try {
    const files = await window.ZK_NATIVE.backup.list(); if (files.length <= BK_KEEP) return;
    const big = files.reduce((a, f) => f.size > a.size ? f : a, files[0]);
    for (const f of files.slice(BK_KEEP)) if (f !== big) await window.ZK_NATIVE.backup.remove(f.name, f.where);
  } catch (e) { /* tidy up next time */ }
}

// ---- how long ago, in the current language ("3 days ago", "yesterday") ----
function ago(ms) {
  const s = Math.max(0, (Date.now() - ms) / 1000);
  if (s < 45) return t('just now');
  const [v, u] = s < 3600 ? [Math.round(s / 60), 'minute'] : s < 86400 ? [Math.round(s / 3600), 'hour'] : [Math.round(s / 86400), 'day'];
  try { return new Intl.RelativeTimeFormat(numLoc(), { numeric: 'auto' }).format(-v, u); }
  catch (e) { return v + ' ' + u + (v === 1 ? '' : 's') + ' ago'; } // very old WebViews
}
const fmtWhen = ms => { try { return new Date(ms).toLocaleString(numLoc(), { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).replace('Sept', 'Sep'); } catch (e) { return new Date(ms).toISOString().slice(0, 16).replace('T', ' '); } };

// ---- Settings: the Saving section ----
function bkLineText() {
  const m = bkMeta();
  if (S.set.autoBackup === false) return t('Automatic backups are off.');
  if (!m.at) return hasData() ? t('No automatic backup yet. The first one is saved a few seconds after a change.') : t('Nothing to back up yet.');
  return t('Last automatic backup: {when}.', { when: ago(m.at) }) + (m.err > m.at ? ' ' + t('The last one couldn’t be saved. The app tries again after your next change.') : '');
}
function bkShowLine() { const el = $('#bkLine'); if (el) el.textContent = bkLineText(); }
function shareLineText() {
  const m = bkMeta();
  if (NATIVE) return m.shared ? t('Last copy off this phone: {when}.', { when: ago(m.shared) }) : t('No copy off this phone yet.');
  return m.shared ? t('Last downloaded backup: {when}.', { when: ago(m.shared) }) : t('No backup downloaded yet.');
}
function backupSettings() {
  let html = '';
  if (canAutoBackup()) {
    const ios = window.ZK_NATIVE.platform === 'ios', own = bkMeta().where === 'data' || (!ios && window.ZK_NATIVE.platform !== 'android');
    html += `<label class="toggle"><span><b>${t('Automatic backups')}</b><p>${t('A few seconds after every change the app saves a backup file by itself: one a day, the last 10 days kept.')} ${ios ? t('They’re in the Files app under On My iPhone, Zekreet. Deleting the app removes them, so download a backup now and then too.') : own ? t('This phone only lets the app keep them in its own folder, which uninstalling removes, so download a backup now and then too.') : t('They go in Documents/Zekreet on this phone and stay there even if you uninstall the app.')}</p></span><span class="switch"><input type="checkbox" data-set="autoBackup" ${S.set.autoBackup !== false ? 'checked' : ''}><i></i></span></label>
    <p class="small bkline" id="bkLine">${esc(bkLineText())}</p>`;
  }
  if (!window.claude) html += `<p class="small bkline">${esc(shareLineText())}</p>`;
  return html;
}

// ---- reminders ----
// Progress tab: every two weeks, if something changed since the last copy off the phone (or download, on the web)
function backupNudge() {
  if (window.claude || (S.cloud !== 'local' && !inGroup()) || !hasData()) return ''; // a board group is no backup: a deletion reaches every phone
  const m = bkMeta(), now = Date.now(), last = m.shared || 0;
  if ((m.snooze && now < m.snooze) || now - last < BK_REMIND * 864e5) return '';
  const changed = [...S.logs.values()].some(l => (l.updatedAt || 0) > last) || [...S.mine.values()].some(p => (p.updatedAt || 0) > last);
  if (!changed) return '';
  const head = NATIVE ? (last ? t('Your last copy off this phone was {when}.', { when: ago(last) }) : t('You haven’t saved a copy off this phone yet.'))
    : (last ? t('Your last backup was {when}.', { when: ago(last) }) : t('You haven’t downloaded a backup yet.'));
  const why = NATIVE ? t('Automatic backups survive an uninstall, but not a lost or broken phone. Send one to Drive, email or a chat with yourself.')
    : t('Everything is saved in this browser only. Clearing it or changing devices loses your logbook.');
  return `<section class="card bknudge"><p class="eyebrow">${t('Backup')}</p><p class="small"><b>${head}</b> ${why}</p>
  <div class="row wrap"><button class="btn primary" data-act="dlBackup">${ICON.down}${t('Download backup')}</button><button class="btn ghost" data-act="bkLater">${t('Later')}</button></div></section>`;
}
// Climb tab on a fresh install: point people who had the app before at their backup
function restoreNudge() {
  if (window.claude || hasData() || S.set.restoreSeen) return '';
  return `<section class="card bknudge"><p class="eyebrow">${t('Welcome')}</p><p class="small"><b>${t('Used Zekreet before?')}</b> ${t('Restore your backup to get your problems, logbook and plans back.')}</p>
  <div class="row wrap"><button class="btn primary" data-act="bkRestore">${ICON.down}${t('Restore a backup')}</button><button class="btn ghost" data-act="bkFresh">${t('Start fresh')}</button></div></section>`;
}

// ---- restoring ----
// the phone's file picker greys out files whose type doesn't match, and backups sent through chats or Drive often come
// back as plain text or "binary", so the phone app accepts those too
const FILE_ACCEPT = () => NATIVE ? '.json,application/json,text/plain,application/octet-stream' : '.json,application/json';
function sheetRestore() {
  openSheet(`<h2>${t('Restore a backup')}</h2><p class="small muted">${t('Restoring adds everything in the backup that isn’t here yet. Nothing here is deleted or changed.')}</p>
  ${canAutoBackup() ? `<h3 class="h2">${t('Automatic backups')}</h3><div id="bkList"><p class="small muted">${t('Looking for backups…')}</p></div>` : ''}
  <h3 class="h2">${t('From a file')}</h3><p class="small muted">${!NATIVE ? t('Pick a backup file you downloaded before.') : window.ZK_NATIVE.platform === 'ios' ? t('Pick a backup you saved to Files, iCloud Drive or Google Drive, or sent to yourself.') : t('After reinstalling the app, pick the newest file in Documents/Zekreet, or a backup you saved to Drive or sent to yourself.')}</p>
  <label class="btn block filebtn">${ICON.down}${t('Choose a backup file')}<input type="file" id="bkFile" accept="${FILE_ACCEPT()}"></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Close')}</button></div>`, { restore: true });
  if (canAutoBackup()) bkFillList();
}
async function bkFillList() {
  let files = []; try { files = await window.ZK_NATIVE.backup.list(); } catch (e) { files = []; }
  const box = () => SH.restore && $('#bkList');
  if (!box()) return;
  if (!files.length) { box().innerHTML = `<p class="small muted">${t('None from this install of the app yet.')}</p>`; return; }
  const rows = [];
  for (const [i, f] of files.entries()) {
    let info;
    try {
      const o = JSON.parse(await window.ZK_NATIVE.backup.read(f.name, f.where));
      const np = (o.problems || []).filter(p => p && !p.deleted).length, ne = (o.logs || []).reduce((a, l) => a + ((l && l.entries) || []).filter(e => e && !e.del).length, 0);
      info = joinList([tp('{n} problem|{n} problems', np), tp('{n} logbook entry|{n} logbook entries', ne)]);
    } catch (e) { info = t('Can’t be read'); }
    rows.push(`<li><span class="t"><b>${esc(fmtWhen(f.mtime || Date.now()))}</b><span class="muted small">${joinList([info, t('{n} KB', { n: Math.max(1, Math.round(f.size / 1024)) })])}</span></span><button class="btn" data-act="bkUse" data-i="${i}">${t('Restore')}</button></li>`);
  }
  if (!box()) return;
  SH.files = files;
  box().innerHTML = `<ul class="bklist">${rows.join('')}</ul>`;
}
async function restoreFile(f) {
  if (!f) return;
  let text = ''; try { text = await f.text(); } catch (e) { toast(t('Couldn’t read that file')); return; }
  doImport(text);
}

// ---- actions (added to A in app5.js) ----
const BACKUP_ACTIONS = {
  bkRestore() { sheetRestore(); },
  async bkUse(el) {
    const f = SH.files && SH.files[+el.dataset.i]; if (!f) return;
    let text = ''; try { text = await window.ZK_NATIVE.backup.read(f.name, f.where); } catch (e) { toast(t('Couldn’t read that file')); return; }
    doImport(text);
  },
  bkLater() { bkPut({ snooze: Date.now() + 7 * 864e5 }); render(); },
  bkFresh() { S.set.restoreSeen = true; saveSettings(); render(); },
};
