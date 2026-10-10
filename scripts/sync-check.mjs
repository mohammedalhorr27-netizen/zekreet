// The sync check (app 2.2), run by scripts/check.mjs: two copies of the web app, each in its own headless browser,
// share a board group through the Firebase emulators (Firestore and Auth on this computer, with firestore.rules), so
// nothing goes to the real Firebase project. It needs Java and firebase-tools; without them it's skipped with a note,
// so `npm run check` still passes. To run it on a computer that has Java:
//   npm install --no-save firebase-tools     (about 300 MB in node_modules; or: npm install -g firebase-tools)
//   npm run check sync
// The first run downloads the Firestore emulator (about 60 MB, kept in the user's .cache/firebase folder).
import { spawn, spawnSync, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { launch, serve } from './cdp.mjs';

const win = process.platform === 'win32';
const q = a => win && /[\s&()]/.test(a) ? `"${a}"` : a; // Windows runs .cmd files through the shell: quote paths with spaces
function findFirebase(root) { // firebase-tools: FIREBASE_TOOLS, this project's node_modules, or one installed for the whole computer
  const local = path.join(root, 'node_modules', '.bin', win ? 'firebase.cmd' : 'firebase');
  for (const c of [process.env.FIREBASE_TOOLS, local, 'firebase']) {
    if (!c) continue;
    try { if (spawnSync(q(c), ['--version'], { stdio: 'pipe', shell: win, timeout: 60000 }).status === 0) return c; } catch (e) { /* not this one */ }
  }
  return null;
}
const hasJava = () => { try { return spawnSync('java', ['-version'], { stdio: 'pipe', timeout: 30000 }).status === 0; } catch (e) { return false; } };
const freePort = () => new Promise(r => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });

// each step is the body of an async function run in page A, page B or both; throw or return a string to fail
const CHECKS = [
  ['sync: start a board group and join it from a second phone', async ({ A, B, ctx }) => {
    ctx.code = await A.eval(`
      if (window.ZK_FB) throw new Error('the Firebase SDK was loaded before joining a group');
      const p = clone(allProblems()[0]); p.id = 'syncp1'; delete p.builtin; p.name = 'Group warm-up'; p.updatedAt = 0; putProblem(p);
      addEntry('syncp1', { sent: true, note: 'from A before the group' });
      S.lists.push({ id: 'synclist', name: 'Group list', pids: ['syncp1'], createdAt: Date.now() }); saveExtras();
      sheetGroupStart(); const nm = $('#grpName'); if (!nm) throw new Error('no name field for a climber still called Me'); nm.value = 'Ana';
      await groupStart();
      if (!inGroup()) throw new Error('not in a group after starting one');
      if (!/^[0-9a-hjkmnp-tv-z]{24}$/.test(CL.st.group)) throw new Error('group id ' + CL.st.group);
      if (me().id === 'me' || me().name !== 'Ana') throw new Error('first climber not given its own id and name: ' + me().id + ' ' + me().name);
      if (!$('.qrbig svg')) throw new Error('no QR code for the group'); closeSheet();
      if (!await until(() => S.db && S.db.ready && S.cloud === 'cloud' && !S.pending.size, 20000)) throw new Error('A did not finish sending: ' + S.cloud + ' pending ' + S.pending.size);
      return CL.st.group;`);
    await B.eval(`
      sheetJoin(''); $('#grpCode').value = ${JSON.stringify(ctx.code)}.toUpperCase().match(/.{4}/g).join('-'); await groupJoin();
      if (!inGroup()) throw new Error('B did not join');
      if (!S.climbers.some(c => c.name === 'Ana') || S.climbers.length !== 1) throw new Error('B should take the group\\'s climbers: ' + S.climbers.map(c => c.name));
      if (!await until(() => getProblem('syncp1') && logOf('syncp1').some(e => e.note === 'from A before the group') && S.lists.some(l => l.id === 'synclist'), 20000)) throw new Error('A\\'s problem, entry or list did not arrive');
      closeSheet();`);
    ctx.cid = await A.eval('return me().id;');
  }],
  ['sync: a new problem, an edit and a delete reach the other phone', async ({ A, B }) => {
    await A.eval(`const p = clone(allProblems()[1]); p.id = 'syncp2'; delete p.builtin; p.name = 'Fresh one'; p.updatedAt = 0; putProblem(p);`);
    await B.eval(`if (!await until(() => getProblem('syncp2') && getProblem('syncp2').name === 'Fresh one')) throw new Error('new problem missing on B');`);
    await A.eval(`const q = clone(S.mine.get('syncp2')); q.name = 'Renamed on A'; putProblem(q);`);
    await B.eval(`if (!await until(() => getProblem('syncp2') && getProblem('syncp2').name === 'Renamed on A')) throw new Error('edit missing on B');`);
    await B.eval(`const q = clone(S.mine.get('syncp2')); q.deleted = true; putProblem(q);`); // B deletes it
    await A.eval(`if (!await until(() => !getProblem('syncp2') && S.mine.get('syncp2').deleted)) throw new Error('delete missing on A');`);
  }],
  ['sync: logbook entries for one climber from two phones merge', async ({ A, B, ctx }) => {
    await B.eval(`useClimber(${JSON.stringify(ctx.cid)}); closeSheet(); if (me().id !== ${JSON.stringify(ctx.cid)}) throw new Error('B could not pick Ana');`);
    await Promise.all([A.eval(`addEntry('syncp1', { tries: 3, note: 'A at the same time' });`), B.eval(`addEntry('syncp1', { tries: 2, note: 'B at the same time' });`)]);
    const want = `until(() => { const n = logOf('syncp1', ${JSON.stringify(ctx.cid)}).map(e => e.note); return n.includes('A at the same time') && n.includes('B at the same time') && n.includes('from A before the group'); })`;
    for (const P of [A, B]) await P.eval(`if (!await ${want}) throw new Error('entries: ' + JSON.stringify(logOf('syncp1').map(e => e.note)));`);
    await B.eval(`const l = S.logs.get('syncp1'); putLog('syncp1', l.entries.map(e => e.note === 'A at the same time' ? Object.assign({}, e, { del: true }) : e));`);
    await A.eval(`if (!await until(() => !logOf('syncp1').some(e => e.note === 'A at the same time'))) throw new Error('deleted entry still on A');`);
  }],
  ['sync: climbers, lists, sessions, plans and hold care', async ({ A, B, ctx }) => {
    await A.eval(`
      S.climbers.push({ id: 'syncc2', name: 'Bo', height: 168, createdAt: Date.now() });
      S.lists.find(l => l.id === 'synclist').name = 'Renamed list';
      S.sessions.push({ id: 'syncs1', cid: ${JSON.stringify(ctx.cid)}, type: 'free', angle: 20, startedAt: Date.now() - 3600e3, endedAt: Date.now() });
      S.projects[${JSON.stringify(ctx.cid)}] = ['syncp1'];
      S.care.H001 = { st: 'loose', note: 'spins', at: Date.now(), by: 'Ana' };
      saveExtras();`);
    await B.eval(`if (!await until(() => S.climbers.some(c => c.id === 'syncc2') && S.lists.some(l => l.name === 'Renamed list') && S.sessions.some(s => s.id === 'syncs1') && (S.projects[${JSON.stringify(ctx.cid)}] || []).includes('syncp1') && S.care.H001 && S.care.H001.note === 'spins'))
      throw new Error('B is missing: ' + JSON.stringify({ climber: S.climbers.map(c => c.name), lists: S.lists.map(l => l.name), sessions: S.sessions.length, care: S.care.H001 }));
      S.climbers = S.climbers.filter(c => c.id !== 'syncc2'); S.lists = S.lists.filter(l => l.id !== 'synclist'); saveExtras();`);
    await A.eval(`if (!await until(() => !S.climbers.some(c => c.id === 'syncc2') && !S.lists.some(l => l.id === 'synclist'))) throw new Error('removals did not reach A');`);
  }],
  ['sync: changes made offline are sent after reconnecting', async ({ A, B, offline }) => {
    await offline(B, true);
    await B.eval(`if (!await until(() => S.cloud === 'offline', 8000)) throw new Error('B does not show offline: ' + S.cloud);
      const p = clone(allProblems()[2]); p.id = 'syncp3'; delete p.builtin; p.name = 'Set offline'; p.updatedAt = 0; putProblem(p);
      addEntry('syncp1', { note: 'logged offline' });
      if (S.pending.size < 2) throw new Error('nothing waiting: ' + [...S.pending]);
      render(); if ($('#sync').dataset.s !== 'offline') throw new Error('indicator');`);
    await A.eval(`await new Promise(r => setTimeout(r, 1500)); if (getProblem('syncp3')) throw new Error('arrived while B was offline?');`);
    await offline(B, false);
    await A.eval(`if (!await until(() => getProblem('syncp3') && logOf('syncp1').some(e => e.note === 'logged offline'), 30000)) throw new Error('offline changes did not arrive');`);
    await B.eval(`if (!await until(() => S.cloud === 'cloud' && !S.pending.size, 20000)) throw new Error('B still waiting: ' + S.cloud + ' ' + [...S.pending]);`);
  }],
  ['sync: a phone that was closed catches up when it opens again', async ({ A, B, offline, reopen }) => {
    await offline(B, true);
    await B.eval(`if (!await until(() => S.cloud === 'offline', 8000)) throw new Error('B does not show offline: ' + S.cloud);
      if (!(CL.st.seen.problems > 0)) throw new Error('B kept no note of what it has seen');
      const p = clone(allProblems()[4]); p.id = 'syncp5'; delete p.builtin; p.name = 'Set before closing'; p.updatedAt = 0; putProblem(p);`);
    await B.send('Page.navigate', { url: 'about:blank' }); await new Promise(r => setTimeout(r, 300)); await offline(B, false); // closed with a change waiting
    await A.eval(`const p = clone(allProblems()[5]); p.id = 'syncp6'; delete p.builtin; p.name = 'Set while B was closed'; p.updatedAt = 0; putProblem(p);
      if (!await until(() => !S.pending.size)) throw new Error('A did not send');`);
    await reopen(B);
    await B.eval(`if (!inGroup()) throw new Error('B forgot its group');
      if (!await until(() => getProblem('syncp6') && S.cloud === 'cloud' && !S.pending.size, 20000)) throw new Error('B did not catch up: ' + S.cloud + ' ' + [...S.pending]);
      if ($('#sync').dataset.s !== 'cloud' || $('#sync span').textContent !== t('Synced')) throw new Error('indicator: ' + $('#sync span').textContent);`);
    await A.eval(`if (!await until(() => getProblem('syncp5'))) throw new Error('the change B made before closing did not arrive');`);
  }],
  ['sync: the rules refuse listing groups, other paths and older copies', async ({ A }) => {
    const r = await A.eval(`
      const F = ZK_FB, fs = CL.fb.fs, g = CL.st.group, out = [];
      const no = async (what, f) => { try { await timed(f(), 8000); out.push(what + ' was allowed'); } catch (e) { if (e.code !== 'permission-denied') out.push(what + ': ' + e.code); } };
      await no('listing groups', () => F.getDocs(F.collection(fs, 'boards')));
      await no('a short group id', () => F.setDoc(F.doc(fs, 'boards/test1/problems/x'), { id: 'x', frames: '', ts: F.serverTimestamp() }));
      await no('an unknown collection', () => F.setDoc(F.doc(fs, 'boards/' + g + '/secrets/x'), { id: 'x', at: 1, v: '1', ts: F.serverTimestamp() }));
      const old = Object.assign({}, S.mine.get('syncp1'), { name: 'stale', updatedAt: 5, ts: F.serverTimestamp() });
      await no('an older copy of a problem', () => F.setDoc(F.doc(fs, 'boards/' + g + '/problems/syncp1'), old));
      await no('a problem without the server time', () => F.setDoc(F.doc(fs, 'boards/' + g + '/problems/syncp9'), { id: 'syncp9', frames: 'p1r12', ts: 5 }));
      await no('deleting', () => F.deleteDoc ? F.deleteDoc(F.doc(fs, 'boards/' + g + '/problems/syncp1')) : Promise.reject({ code: 'permission-denied' }));
      return out;`);
    if (r.length) return r.join('\n');
  }],
  ['sync: the Sync settings in every language', async ({ A }) => {
    return A.eval(`
      const bad = [];
      for (const l of LANGS) {
        setLanguage(l.c); MISSING.clear();
        V.tab = 'more'; render(true); if (!$('#grpLine') || !$('.grpcode')) bad.push(l.c + ': no group in Settings');
        sheetGroupCode(); sheetLeave(); closeSheet();
        if (MISSING.size && !window.DRAFT) bad.push(l.c + ' missing: ' + [...MISSING].slice(0, 4).join(' | '));
      }
      setLanguage('auto'); V.tab = 'climb'; render(true);
      return bad.length ? bad.join('\\n') : null;`);
  }],
  ['sync: leaving stops syncing and keeps everything', async ({ A, B }) => {
    await B.eval(`const n = S.mine.size; sheetLeave(); A.grpLeaveGo();
      if (inGroup() || S.db || S.cloud !== 'local') throw new Error('still connected');
      if (S.mine.size !== n || !getProblem('syncp1')) throw new Error('data lost on leaving');
      const bad = []; for (const l of LANGS) { setLanguage(l.c); MISSING.clear(); V.tab = 'more'; render(true); sheetGroupStart(); sheetJoin(''); closeSheet(); if (MISSING.size && !window.DRAFT) bad.push(l.c + ': ' + [...MISSING][0]); }
      setLanguage('auto'); V.tab = 'climb'; render(true); if (bad.length) throw new Error('missing: ' + bad.join(' | '));`);
    await A.eval(`const p = clone(allProblems()[3]); p.id = 'syncp4'; delete p.builtin; p.updatedAt = 0; putProblem(p);
      if (!await until(() => !S.pending.size)) throw new Error('A did not send');`);
    await B.eval(`await new Promise(r => setTimeout(r, 2500)); if (getProblem('syncp4')) throw new Error('B still receives after leaving');`);
  }],
  ['sync: joining again brings both phones up to date', async ({ A, B, ctx }) => {
    await B.eval(`S.lists.push({ id: 'synclist2', name: 'Made while out', pids: [], createdAt: Date.now() }); saveExtras();
      const n = S.climbers.length; sheetJoin('zkg1:' + ${JSON.stringify(ctx.code)}); await groupJoin();
      if (!inGroup() || S.climbers.length !== n) throw new Error('rejoining changed the climbers: ' + S.climbers.map(c => c.name));
      if (!await until(() => getProblem('syncp4') && S.cloud === 'cloud' && !S.pending.size, 20000)) throw new Error('B did not catch up: ' + S.cloud + ' ' + [...S.pending]);`);
    await A.eval(`if (!await until(() => S.lists.some(l => l.id === 'synclist2'))) throw new Error('the list B made while out did not arrive');`);
  }],
];

export async function syncChecks(root, report, only, draft) {
  const todo = CHECKS.filter(([name]) => !only || name.includes(only));
  if (!todo.length) return;
  const java = hasJava(), fb = java ? findFirebase(root) : null;
  if (!java || !fb) {
    console.log(`skip sync between phones (${todo.length} checks): needs ${!java ? 'Java (for the Firebase emulators)' : 'firebase-tools (npm install --no-save firebase-tools)'}. See the top of scripts/sync-check.mjs.`);
    return;
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'zk-sync-'));
  const port = { firestore: await freePort(), ws: await freePort(), auth: await freePort(), hub: await freePort(), logging: await freePort() };
  const host = '127.0.0.1';
  fs.writeFileSync(path.join(tmp, 'firebase.json'), JSON.stringify({
    firestore: { rules: path.join(root, 'firestore.rules') },
    emulators: { firestore: { host, port: port.firestore, websocketPort: port.ws }, auth: { host, port: port.auth }, hub: { host, port: port.hub }, logging: { host, port: port.logging }, ui: { enabled: false }, singleProjectMode: true },
  }));
  fs.writeFileSync(path.join(tmp, 'cloud-config.json'), JSON.stringify({ apiKey: 'demo-key', authDomain: 'demo-zekreet.firebaseapp.com', projectId: 'demo-zekreet', appId: '1:1:web:1',
    emulator: { firestore: `http://${host}:${port.firestore}`, auth: `http://${host}:${port.auth}` } }));
  let emu = null, srv = null, A = null, B = null, log = '';
  const stop = () => {
    if (!emu || emu.exitCode != null) return;
    try { if (win) spawnSync('taskkill', ['/pid', String(emu.pid), '/T', '/F']); else process.kill(-emu.pid, 'SIGINT'); } catch (e) { /* gone */ }
  };
  try {
    const t0 = Date.now();
    emu = spawn(q(fb), ['emulators:start', '--only', 'firestore,auth', '--project', 'demo-zekreet', '--config', q(path.join(tmp, 'firebase.json'))], { cwd: tmp, shell: win, detached: !win, stdio: ['ignore', 'pipe', 'pipe'] });
    const ready = new Promise((res, rej) => {
      const on = d => { log += d; if (/All emulators ready/.test(log)) res(); };
      emu.stdout.on('data', on); emu.stderr.on('data', on);
      emu.on('exit', c => rej(new Error('the emulators stopped (' + c + '):\n' + log.split('\n').slice(-8).join('\n'))));
      setTimeout(() => rej(new Error('the emulators did not start in 3 minutes:\n' + log.split('\n').slice(-8).join('\n'))), 180000);
    });
    await ready;
    // the web page, with the emulators' addresses in its config
    execFileSync(process.execPath, [path.join(root, 'build.mjs')], { stdio: 'pipe', env: Object.assign({}, process.env, { ZK_CLOUD_CONFIG: path.join(tmp, 'cloud-config.json'), ZK_WEB_OUT: path.join(tmp, 'web') }) });
    srv = await serve(path.join(tmp, 'web'));
    const reopen = async p => { // load the app (again): the same browser keeps its storage, like a phone reopening the app
      await p.goto(srv.url + p.file);
      await p.eval(`window.DRAFT = ${!!draft}; window.until = async (f, ms = 15000) => { const t0 = Date.now(); for (;;) { let v = null; try { v = f(); } catch (e) { v = null; } if (v) return v; if (Date.now() - t0 > ms) return null; await new Promise(r => setTimeout(r, 100)); } };
        await new Promise(r => setTimeout(r, 900)); closeSheet();`);
    };
    const open = async file => {
      const p = await launch(), errors = [];
      p.on('Runtime.exceptionThrown', x => errors.push(x.exceptionDetails.exception ? x.exceptionDetails.exception.description : x.exceptionDetails.text));
      p.on('Runtime.consoleAPICalled', x => { const m = x.args.map(a => a.value || a.description || '').join(' '); if (x.type === 'error' && !/@firebase|Firestore|WebChannel|net::ERR/i.test(m)) errors.push('console: ' + m); });
      await p.send('Network.enable');
      await p.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
      p.file = file; p.errors = errors; await reopen(p); return p;
    };
    // A is the single-file web page (the SDK inside it), B the phone app's page (the SDK as zk-firebase.js next to it)
    [A, B] = await Promise.all([open('zekreet-board-web.html'), open('index.html')]);
    console.log(`     (Firebase emulators and two pages ready in ${Date.now() - t0} ms)`);
    const offline = (P, on) => P.send('Network.emulateNetworkConditions', { offline: on, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
    const ctx = {};
    let failedBefore = false;
    for (const [name, run] of CHECKS) {
      if (!todo.some(x => x[0] === name)) continue;
      if (failedBefore) { report(name, 'skipped: an earlier sync check failed'); continue; }
      const t1 = Date.now(); A.errors.length = 0; B.errors.length = 0;
      let err = null;
      try { const r = await run({ A, B, ctx, offline, reopen }); if (r) err = r; } catch (e) { err = e.message; }
      const pe = [...A.errors.map(e => 'A ' + e), ...B.errors.map(e => 'B ' + e)];
      if (!err && pe.length) err = 'page errors: ' + pe.slice(0, 3).join('\n');
      report(name, err, Date.now() - t1);
      if (err) failedBefore = true; // they build on each other
    }
    const elog = await A.eval('return ERRLOG.list.map(e => e.msg);').then(a => a.concat(), () => []);
    if (elog.length) console.log('     error log on A: ' + elog.slice(0, 3).join(' | '));
  } catch (e) {
    report('sync between phones', e.message.split('\n').slice(0, 10).join('\n'));
  } finally {
    for (const P of [A, B]) if (P) await P.close();
    if (srv) srv.close();
    stop();
    await new Promise(r => setTimeout(r, 800));
    try { fs.rmSync(tmp, { recursive: true, force: true }); } catch (e) { /* left in temp */ }
  }
}
