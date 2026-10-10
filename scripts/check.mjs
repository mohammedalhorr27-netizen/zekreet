// npm run check: builds the app, checks the translations and the board-lights encoder, then runs the web build in a
// headless Edge or Chrome (scripts/cdp.mjs, nothing to install) through the main paths of every screen, in every
// language. Prints one line per check and exits with 1 if anything failed. Run it before every APK or store upload.
//   node scripts/check.mjs           everything
//   node scripts/check.mjs backup    only the checks whose name contains "backup"
//   node scripts/check.mjs --draft   while building: missing translations are listed but don't fail
//   node scripts/check.mjs sync      only sync between phones (needs Java and firebase-tools, see scripts/sync-check.mjs)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch, serve } from './cdp.mjs';
import { syncChecks } from './sync-check.mjs';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const draft = process.argv.includes('--draft'), only = process.argv.slice(2).find(a => !a.startsWith('--')) || '';
const results = [];
const report = (name, err, ms, soft) => {
  if (err && soft && draft) { console.log('note ' + name + ': ' + String(err).split('\n')[0].slice(0, 160)); return; }
  results.push({ name, err }); console.log((err ? 'FAIL ' : 'ok   ') + name + (ms != null ? ` (${ms} ms)` : '') + (err ? '\n     ' + String(err).split('\n').slice(0, 6).join('\n     ') : '')); };

// ---- checks that run in node ----
function nodeChecks() {
  try { execFileSync(process.execPath, [path.join(root, 'build.mjs')], { stdio: 'pipe' }); report('build'); } catch (e) { report('build', e.stderr ? e.stderr.toString() : e.message); process.exit(1); }
  try {
    const out = execFileSync(process.execPath, [path.join(root, 'scripts', 'i18n.mjs')], { stdio: 'pipe' }).toString();
    const bad = out.split('\n').filter(l => /^[a-z]{2}: /.test(l) && !/: (\d+)\/\1 translated, 0 unused, 0 problems/.test(l));
    report('translations complete', bad.length ? bad.join('\n') : null, null, true);
  } catch (e) { report('translations complete', e.message); }
  try { // the app must still send exactly the bytes the controller firmware was tested with (firmware/test)
    const src = fs.readFileSync(path.join(root, 'src', 'lights.js'), 'utf8');
    const enc = new Function(src.split('// ---- the Bluetooth link')[0] + '\nreturn { ledShowBytes };')();
    const lit = n => Array.from({ length: n }, (_, i) => ({ led: (i * 37 + 5) % 463, rgb: [(i * 7) % 256, 255 - i, (i * 13) % 256] }));
    const want = fs.readFileSync(path.join(root, 'firmware', 'test', 'vectors.txt'), 'utf8').split('\n');
    const hex = b => Array.from(b).map(x => x.toString(16)).join(' ');
    const got = { problem8: hex(enc.ledShowBytes(lit(8))), big120: hex(enc.ledShowBytes(lit(120))), clear: hex(enc.ledShowBytes([])) };
    const diff = Object.entries(got).filter(([k, v]) => !want.includes(k + ' ' + v)).map(([k]) => k);
    report('board lights speak the firmware’s protocol', diff.length ? 'changed: ' + diff.join(', ') : null);
  } catch (e) { report('board lights speak the firmware’s protocol', e.message); }
}

// ---- checks that run in the page (each is the body of an async function; throw or return a string to fail) ----
const PAGE = {
  'starts with no errors': `
    if (!document.querySelector('#tabs button')) return 'no tabs';
    if (!document.querySelector('.bknudge')) return 'no welcome card on a fresh install';`,
  'first-run tour': `
    for (let i = 0; i < 40 && !(SH && SH.tour); i++) await new Promise(r => setTimeout(r, 50));
    if (!SH.tour) return 'the tour did not open on a fresh install';
    A.tourGo({ dataset: { v: 2 } }); $('#tourName').value = 'Mo'; $('#tourHeight').value = '181';
    A.tourGo({ dataset: { v: 3 } }); A.tourAngle({ dataset: { v: '25' } }); $('#tourLevel').value = '3';
    A.tourGo({ dataset: { v: 4 } }); A.tourGo({ dataset: { v: 5 } }); if (!$('.tourtabs li')) return 'no tab tour';
    A.tourDone();
    if (!S.set.onboarded || me().name !== 'Mo' || me().height !== 181 || S.set.angle !== 25 || me().level !== 3) return 'tour answers not kept: ' + JSON.stringify([me().name, me().height, S.set.angle, me().level]);
    S.set.angle = 20; delete me().level; saveSettings(); saveExtras();
    sheetNews(); if (!$('.tourtabs li') || S.set.seenNews !== NEWS_VERSION) return 'what is new'; closeSheet();`,
  'every screen in every language': `
    const bad = [];
    for (const l of LANGS) {
      setLanguage(l.c); MISSING.clear();
      for (const tab of ['climb', 'train', 'set', 'log', 'board', 'more']) { V.tab = tab; V.route = 'list'; render(true); if (!$('#panel').innerHTML.trim()) bad.push(l.c + ' ' + tab + ' empty'); }
      if (MISSING.size && !window.DRAFT) bad.push(l.c + ' missing: ' + [...MISSING].slice(0, 5).join(' | '));
    }
    setLanguage('auto'); V.tab = 'climb'; render(true);
    return bad.length ? bad.join('\\n') : null;`,
  'open and log a problem': `
    const p = allProblems()[0]; A.open({ dataset: { id: p.id } }); if (V.route !== 'problem') return 'problem view did not open';
    A.log(); A.lRes({ dataset: { v: 'flash' } }); A.saveLog();
    if (statusOf(p.id) !== 'flash') return 'not logged';
    V.tab = 'log'; render(true); if (!$('.stats')) return 'progress empty';`,
  'every session type and drill': `
    me().level = 3;
    const types = TYPE_ORDER.filter(k => k !== 'free').map(k => [k, k === 'grip' ? 'crimp' : null]).concat(Object.keys(DRILLS).map(k => [DRILLS[k].type || 'tech', DRILLS[k].type ? null : k]));
    const bad = [];
    for (const [type, style] of types) {
      sheetStart(type, 7, false, { style, plan: null });
      if (!SH.pids.length) { if (type !== 'steeper') bad.push(type + ' ' + (style || '') + ': no problems'); closeSheet(); continue; }
      startSession(); if (!V.wall) { bad.push(type + ': no wall view'); continue; }
      render(); wallFell(); wallSent(); endSession();
      const fb = $('[data-act="techFeel"][data-v="3"]'); if (drillOf(type, style)) { if (!fb) bad.push(type + ' ' + style + ': no rating'); else fb.click(); }
      closeSheet();
    }
    delete me().level; return bad.length ? bad.join('\\n') : null;`,
  '4-week plans for 2, 3 and 4 days': `
    for (const days of [[0, 3], [6, 1, 3], [6, 0, 2, 4]]) {
      V.planDays = days; delete S.plans[me().id]; A.planMake();
      const pl = planOf(); if (!pl || pl.sessions.length !== days.length * 4) return 'plan size for ' + days.length;
      if (!planSchedule(pl).length) return 'empty schedule';
      V.tab = 'train'; render(true);
    }
    delete S.plans[me().id];`,
  'share code round trip': `
    const p = allProblems()[3], code = shareCode(p), before = S.mine.size;
    doImport(code); const q = [...S.mine.values()].pop();
    if (S.mine.size !== before + 1 || q.frames !== ZK.encode(ZK.parse(p.frames))) return 'imported problem differs';`,
  'hold care: report, warn, fix': `
    const p = allProblems()[2], hole = ZK.parse(p.frames)[0].hole;
    sheetCare(hole); A.careSt({ dataset: { v: 'loose' } }); $('#careNote').value = 'wobbles'; A.careSave();
    if (!careWarn(p)) return 'no warning on the problem';
    V.tab = 'board'; render(true); if (!$('.carelist li')) return 'not listed on the Board tab';
    if (!Board.holdEls.get(hole.id).getAttribute('class').includes('flagged')) return 'not outlined on the board';
    A.open({ dataset: { id: p.id } }); if (!$('.carewarn')) return 'no warning in problem view';
    A.careFixed({ dataset: { h: hole.hold.id } }); if (careWarn(p)) return 'still warns after the fix';
    V.tab = 'climb'; V.route = 'list'; render(true);`,
  'hangs: repeaters, max hangs, strength test, warm-up': `
    me().level = 5; const bad = [];
    const run = () => { for (let i = 0; i < 400 && V.hang && V.hang.phase !== 'test'; i++) { V.hang.until = Date.now() - 1; hangTick(); } };
    for (const style of ['repeat', 'max']) {
      const before = hangStep(style); sheetHang(style); A.hangStart();
      if (!V.hang) { bad.push(style + ': did not start'); continue; }
      render(); if (!$('.hangv')) bad.push(style + ': no hang view');
      if (lightsTarget().list.length !== 2) bad.push(style + ': lights should show 2 holds');
      run(); if (V.hang) { bad.push(style + ': did not finish'); continue; }
      const s = S.sessions[S.sessions.length - 1]; if (s.type !== 'hang' || s.hang.done !== before.sets) bad.push(style + ': sets ' + (s.hang && s.hang.done));
      const b = $('[data-act="hangFeel"][data-v="1"]'); if (!b) { bad.push(style + ': no feel buttons'); continue; } b.click();
      if (hangStep(style).lvl !== Math.min(before.lvl + 1, before.of - 1)) bad.push(style + ': did not move up a step');
    }
    sheetHang('test'); A.hangStart(); V.hang.until = Date.now() - 1; hangTick();
    if (!V.hang || V.hang.phase !== 'test') bad.push('test: no count-up'); else { V.hang.t0 = Date.now() - 23400; A.hangLetGo(); }
    const ts = S.sessions[S.sessions.length - 1]; if (ts.style !== 'test' || ts.hang.held !== 23) bad.push('test: held ' + (ts.hang && ts.hang.held)); closeSheet();
    if (!chartStrength()) bad.push('no strength chart');
    V.tab = 'log'; render(true); V.tab = 'train'; render(true);
    A.warmupStart(); if (!$('.routine')) bad.push('warm-up did not open');
    for (let i = 0; i < WARMUP.length; i++) A.rtStep({ dataset: { d: 1 } });
    if (V.routine || !sheetOpen()) bad.push('warm-up did not end'); closeSheet();
    delete me().level; return bad.length ? bad.join('\\n') : null;`,
  'QR code reads back as the share code': `
    const p = allProblems()[5], code = shareCode(p);
    const img = new Image(); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(qrSVG(code, 400));
    await img.decode(); const c = document.createElement('canvas'); c.width = c.height = 400; const x = c.getContext('2d'); x.drawImage(img, 0, 0, 400, 400);
    const r = jsQR(x.getImageData(0, 0, 400, 400).data, 400, 400); if (!r || r.data !== code) return 'decoded: ' + (r && r.data);
    sheetShare(p); if (!$('.qrwrap svg')) return 'no QR in the share sheet'; closeSheet();
    if (!S.mine.size) doImport(code);
    const f = problemsFile([...S.mine.keys()], []); if (!f.problems.length || f.logs) return 'problems file wrong';`,
  'reminders follow the plan and the chosen days': `
    S.set.remindAt = '06:30'; S.set.remindDays = [0, 3];
    let L = remindList(); if (!L.length || L.some(n => n.at <= Date.now())) return 'no-plan list wrong';
    if (L.some(n => ![0, 3].includes(new Date(n.at).getDay()) || new Date(n.at).getHours() !== 6 || new Date(n.at).getMinutes() !== 30)) return 'wrong days or time';
    V.planDays = [6, 1, 3]; A.planMake(); L = remindList();
    const ms = s => { const x = dOf(s.date); x.setHours(6, 30, 0, 0); return x.getTime(); };
    const sch = planSchedule(planOf()).filter(s => ms(s) > Date.now() && ms(s) - Date.now() < 15 * 864e5);
    if (L.length !== Math.min(20, sch.length)) return 'plan list ' + L.length + ' vs ' + sch.length;
    if (!L[0].body.includes(sessName(sch[0].x.type, sch[0].x.style))) return 'no session name: ' + L[0].body;
    if (new Set(L.map(n => n.id)).size !== L.length) return 'ids repeat';
    delete S.plans[me().id]; S.set.remindDays = null;`,
  'board tools: install mode and LED check': `
    V.tab = 'board'; render(true); if (!$('[data-act="installStart"]')) return 'no tools on the Board tab';
    A.installStart(); if (!$('.instcard')) return 'install mode did not open';
    const first = INSTALL_ORDER[V.inst.i]; let tl = toolsLights(); if (tl.list.length !== 1 || tl.list[0].led !== first.led || !tl.list[0].rgb) return 'install lights wrong';
    A.installStep({ dataset: { d: 1 } }); if (toolsLights().list[0].led !== INSTALL_ORDER[V.inst.i].led) return 'next hold not lit';
    Board.onTap(INSTALL_ORDER[40]); if (V.inst.i !== 40) return 'tap did not jump';
    A.installEnd(); A.ledckStart(); if (!$('.instcard')) return 'LED check did not open';
    A.ledckStep({ dataset: { d: -1 } }); if (V.ledck.n !== ZK.LED_COUNT - 1) return 'LED wrap';
    A.ledckString({ dataset: { v: 9 } }); tl = toolsLights(); if (tl.list.length !== ZK.LED_COUNT - 450) return 'string 10 size ' + tl.list.length;
    A.ledckEnd(); V.tab = 'climb'; render(true);`,
  'sync between phones: the Settings section': `
    V.tab = 'more'; render(true);
    if (!CLOUD_CFG && !$('#panel').textContent.includes(t('Sync between phones isn’t set up in this version of the app. Backups and Share my problems still move things from one phone to another.'))) return 'no note that sync isn’t set up';
    if (CLOUD_CFG && !$('[data-act="grpStart"]')) return 'no Start a board group button';
    if (window.ZK_FB) return 'the Firebase SDK was loaded without a board group';
    V.tab = 'climb'; render(true);`,
  'backup and restore into a fresh install': `
    const text = backupText(), o = JSON.parse(text), count = bkCount(o);
    S.mine = new Map(); S.logs = new Map(); S.sessions = []; S.plans = {}; S.climbers = [{ id: 'me', name: 'Me', height: 175 }]; S.set.restoreSeen = false;
    doImport(text);
    if (bkCount(backupData()) !== count) return 'counts differ: ' + bkCount(backupData()) + ' vs ' + count;
    if (S.sessions.length !== o.sessions.length) return 'sessions differ';`,
};

async function pageChecks() {
  const dist = path.join(root, 'dist'), srv = await serve(dist), page = await launch();
  const errors = [];
  page.on('Runtime.exceptionThrown', p => errors.push(p.exceptionDetails.exception ? p.exceptionDetails.exception.description : p.exceptionDetails.text));
  page.on('Runtime.consoleAPICalled', p => { if (p.type === 'error') errors.push('console: ' + p.args.map(a => a.value || a.description || '').join(' ')); });
  try {
    await page.send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
    await page.goto(srv.url + 'zekreet-board-web.html');
    await page.eval('window.DRAFT = ' + draft + ';');
    await page.eval('await new Promise(r => setTimeout(r, 300));');
    for (const [name, body] of Object.entries(PAGE)) {
      if (only && !name.includes(only)) continue;
      const t0 = Date.now(); errors.length = 0;
      let err = null;
      try { const r = await page.eval(body); if (r) err = r; } catch (e) { err = e.message; }
      await page.eval('await new Promise(r => setTimeout(r, 50));');
      if (!err && errors.length) err = 'page errors: ' + errors.slice(0, 3).join('\n');
      report(name, err, Date.now() - t0);
    }
  } finally { await page.close(); srv.close(); }
}

nodeChecks();
await pageChecks();
await syncChecks(root, report, only, draft); // app 2.2: two pages sync through the Firebase emulators (skipped without Java and firebase-tools)
const failed = results.filter(r => r.err);
console.log(failed.length ? `\n${failed.length} of ${results.length} checks failed.` : `\nAll ${results.length} checks passed.`);
process.exit(failed.length ? 1 : 0);
