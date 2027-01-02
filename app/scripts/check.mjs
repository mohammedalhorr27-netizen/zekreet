// npm run check: builds the app, checks the translations and the board-lights encoder, then runs the web build in a
// headless Edge or Chrome (scripts/cdp.mjs, nothing to install) through the main paths of every screen, in every
// language. Prints one line per check and exits with 1 if anything failed. Run it before every APK or store upload.
//   node scripts/check.mjs           everything
//   node scripts/check.mjs backup    only the checks whose name contains "backup"
//   node scripts/check.mjs --draft   while building: missing translations are listed but don't fail
//   node scripts/check.mjs sync      only sync between phones (needs Java and firebase-tools, see scripts/sync-check.mjs)
import { execFileSync } from 'node:child_process';
import crypto from 'node:crypto';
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
  try { // firmware updates (ota.js): the MD5 the controller checks the image with must be the real MD5
    const src = fs.readFileSync(path.join(root, 'src', 'ota.js'), 'utf8').split('// ---- the update screen')[0];
    const O = new Function(src + '\nreturn { otaMd5 };')();
    const bad = [0, 1, 55, 56, 63, 64, 65, 1000, 4096, 100003, 522768].filter(n => {
      const b = crypto.randomBytes(n);
      return Buffer.from(O.otaMd5(new Uint8Array(b))).toString('hex') !== crypto.createHash('md5').update(b).digest('hex');
    });
    report('firmware update MD5 matches node’s', bad.length ? 'wrong for sizes ' + bad.join(', ') : null);
  } catch (e) { report('firmware update MD5 matches node’s', e.message); }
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
    A.tourGo({ dataset: { v: 3 } }); A.tourAngle({ dataset: { v: '30' } }); $('#tourLevel').value = '3';
    A.tourGo({ dataset: { v: 4 } }); A.tourGo({ dataset: { v: 5 } }); if (!$('.tourtabs li')) return 'no tab tour';
    A.tourDone();
    if (!S.set.onboarded || me().name !== 'Mo' || me().height !== 181 || S.set.angle !== 30 || me().level !== 3) return 'tour answers not kept: ' + JSON.stringify([me().name, me().height, S.set.angle, me().level]);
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
  'filter by hold type': `
    V.tab = 'climb'; V.route = 'list'; V.f.angle = 'any'; render(true);
    const all = filtered().length, parts = [...document.querySelectorAll('[data-in="fstyle"] option')].map(o => o.value).filter(Boolean);
    let sum = 0; for (const v of parts) { const el = $('[data-in="fstyle"]'); el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })); const n = filtered().length; if (!n || n >= all) return v + ' shows ' + n + ' of ' + all; if (filtered().some(p => styleOf(p).main !== v)) return v + ' lets others through'; sum += n; }
    V.f.style = ''; V.f.angle = 'board'; render(true); if (sum !== all) return 'types add up to ' + sum + ', not ' + all;`,
  'an untested hold set says so': `
    if (!ZK.SET.unrated) return; V.tab = 'board'; render(true);
    if (!$('#panel').textContent.includes(t('Not tested for climbing yet'))) return 'no note on the Board tab';
    V.bt.sel = ZK.placed.find(h => h.hold.bolt).id; render(true); if (/\\d Nm/.test($('#panel .holdcard').textContent)) return 'a torque is shown';
    V.bt.sel = null; V.tab = 'climb'; render(true);`,
  'every hold on the board has its picture': `
    const bad = [];
    for (const x of ZK.placed) { const u = holdPic(x.hold.shape || x.hold.id), i = new Image(); i.src = u; try { await i.decode(); } catch (e) { bad.push(x.hold.id); } }
    return bad.length ? bad.length + ' without a picture, such as ' + bad.slice(0, 5).join(', ') : null;`,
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
    const last = Math.ceil(ZK.LED_COUNT / 50) - 1; A.ledckString({ dataset: { v: last } }); tl = toolsLights(); if (tl.list.length !== ZK.LED_COUNT - 50 * last) return 'last string size ' + tl.list.length;
    A.ledckEnd(); V.tab = 'climb'; render(true);`,
  // ota.js against a pretend controller in the page: it answers like firmware/src/ota.h (READY, an ACK every 4 pieces,
  // RESEND for a gap, OK or an error at the end), restarts with the new version, and can misbehave on purpose
  'board lights: firmware update over Bluetooth': `
    const bad = [], sleep = ms => new Promise(r => setTimeout(r, ms));
    const until = async (f, ms = 5000) => { for (let w = 0; w < ms && !f(); w += 20) await sleep(20); return f(); };
    // an ESP32-S3 app image like PlatformIO makes: header, one segment with the name tag in it, checksum, SHA-256
    const mkImg = async (ver, chip = 9, n = 30000) => {
      const b = new Uint8Array(((24 + 8 + n) | 15) + 1 + 32), end = b.length - 32;
      b[0] = 0xE9; b[1] = 1; b[2] = 2; b[3] = 0x3f; b[12] = chip; b[23] = 1; b[24] = 0x20; b[27] = 0x3c; b[28] = n & 255; b[29] = n >> 8 & 255; b[30] = n >> 16;
      for (let i = 0; i < n; i++) b[32 + i] = (i * 7 + 3) & 255;
      if (ver) { const tag = 'ZKLEDFW:' + ver; for (let i = 0; i < tag.length; i++) b[132 + i] = tag.charCodeAt(i); b[132 + tag.length] = 0; }
      let s = 0xEF; for (let i = 32; i < 32 + n; i++) s ^= b[i]; b[end - 1] = s;
      b.set(new Uint8Array(await crypto.subtle.digest('SHA-256', b.slice(0, end))), end);
      return b;
    };
    const le32 = v => [v & 255, v >> 8 & 255, v >> 16 & 255, v >>> 24];
    const fake = { ver: '1.1.0', next: '1.2.0', img: [], aborts: 0, mode: '', drop: -1, during: 0, after: 0 };
    const notify = b => setTimeout(() => fake.note && fake.note(Uint8Array.from(b)), 1);
    const info = () => { const p = fake.ver.split('.').map(Number); return ledFrame(fake.old ? [0x69, 1, 0, 207, 1, 102, 30, 70] : [0x69, p[0], p[1], 207, 1, 102, 30, 70, p[2], 1]); };
    fake.ctl = b => {
      if (b[0] === 1) {
        fake.size = b[1] | b[2] << 8 | b[3] << 16 | b[4] << 24; fake.chunk = Math.min(b[5] | b[6] << 8, 100); fake.idx = 0; fake.img = [];
        if (fake.mode === 'stale') { notify([0x8F, 11]); notify([0x82, 0, 4, 0, 0]); }   // the last try's ABORT reply and a late ACK
        notify([0x81, fake.chunk, 0, 8]);
      }
      else if (b[0] === 3) {
        const got = Uint8Array.from(fake.img), md5 = otaMd5(got);
        if (fake.mode === 'md5' || got.length !== fake.size || !md5.every((x, i) => x === b[1 + i])) notify([0x8F, 5]);
        else { notify([0x83]); setTimeout(() => { fake.ver = fake.next; fake.gone(); }, 30); }   // restarts into the new firmware
      } else if (b[0] === 4) { fake.aborts++; notify([0x8F, 11]); }
    };
    fake.data = b => {
      const seq = b[0] | b[1] << 8;
      if (seq === fake.drop) { fake.drop = -1; return; }   // lost on the way
      if (seq !== fake.idx) { if (seq > fake.idx && !fake.asked) { fake.asked = true; notify([0x84, ...le32(fake.idx * fake.chunk)]); } return; }
      fake.asked = false; for (let i = 2; i < b.length; i++) fake.img.push(b[i]); fake.idx++;
      const off = fake.img.length;
      if (fake.mode === 'badack' && fake.idx === 3) return notify([0x82, ...le32(off + 7)]);   // an offset that can't be right
      if (fake.mode === 'gone' && fake.idx === 20) { setTimeout(() => fake.gone(), 1); return; }
      if (fake.mode === 'cancel' && fake.idx === 20) setTimeout(() => A.otaCancel(), 1);
      if (fake.idx % 4 === 0 || off === fake.size) notify([0x82, ...le32(off)]);
    };
    const saved = Object.assign({}, LB), savedWait = Object.assign({}, OTA_WAIT);
    Object.assign(LB, {
      available: () => true, nat: () => null, web: { d: {} },
      pick: async () => ({ id: 'fake', name: 'Zekreet LEDs' }),
      connect: async (id, onGone) => { fake.gone = onGone; },
      notify: async fn => { fake.lightNote = fn; },
      write: async b => {
        const n = b.length; if (n >= 6 && b[n - 2] === 0x49 && b[n - 6] === 1) setTimeout(() => fake.lightNote(Uint8Array.from(info())), 1);
        if (b[4] === 0x53) { if (otaBusy()) fake.during++; else fake.after++; }
      },
      otaOpen: async fn => { fake.note = fn; }, otaFast: async () => {}, otaMax: () => 238,
      otaCtl: async b => fake.ctl(b), otaData: async b => fake.data(b),
    });
    Object.assign(OTA_WAIT, { down: 2000, boot: 20, retry: 20, tries: 3, info: 1000 });
    try {
      S.set.ledDev = null; await lightsConnect({ quiet: true });
      if (!(await until(() => Lights.info))) return 'no info reply';
      if (Lights.info.fw !== '1.1.0' || !Lights.info.ota) bad.push('info reply read as ' + JSON.stringify(Lights.info));
      sheetLights(); if (!$('[data-act="otaOpen"]')) bad.push('no Update the controller button'); if (!$('#sheet').textContent.includes('1.1.0')) bad.push('version not shown');
      A.open({ dataset: { id: allProblems()[0].id } });   // a problem on screen, so the board lights have something to show
      A.otaOpen(); if (!$('#otaFile')) bad.push('no file picker');
      // files that are refused, and a full USB image whose app part is used
      const good = await mkImg('1.2.0'), junk = new Uint8Array(40000).map((x, i) => i * 13 & 255), broken = good.slice(); broken[5000] ^= 1;
      const shaBad = good.slice(); shaBad[shaBad.length - 1] ^= 1;
      for (const [b, want] of [[junk, 'magic'], [good.slice(0, 20000), 'damaged'], [await mkImg('1.2.0', 0), 'chip'], [await mkImg(null), 'notours'], [broken, 'damaged'], [shaBad, 'damaged']]) {
        const r = await otaCheck(b); if (r.err !== want) bad.push('file that is ' + want + ' read as ' + (r.err || 'good'));
      }
      const full = new Uint8Array(0x10000 + good.length).fill(255); full[0] = 0xE9; full[0x8000] = 0xAA; full[0x8001] = 0x50; full.set(good, 0x10000);
      const rf = await otaCheck(full); if (rf.err || rf.app.length !== good.length || rf.version !== '1.2.0') bad.push('full image: app part not found');
      await otaPickFile(new File([junk], 'photo.bin')); if (!$('#sheet .warn')) bad.push('no message for a wrong file');
      const run = async (mode, extra) => {
        fake.mode = mode || ''; Object.assign(fake, extra || {}); fake.during = fake.after = 0;
        if (!lightsOn()) await lightsConnect({ quiet: true });
        await otaPickFile(new File([good], 'zekreet-leds-1.2.0.bin'));
        if (OTA.st !== 'confirm' || !$('[data-act="otaGo"]') || !$('#sheet').textContent.includes('1.2.0')) return 'no confirmation step for 1.2.0';
        A.otaGo(); if (OTA.st !== 'send' || !$('#otaBar')) return 'no progress screen';
        render(); lightsUpdate(true);   // the screen changing must not drive the lights now
        await until(() => !otaBusy(), 8000);
        if (fake.during) return 'the lights were driven during the update';
        return null;
      };
      const sheetHas = k => $('#sheet').textContent.includes(t(k));
      let e = await run();
      if (e || OTA.st !== 'done') bad.push('update: ' + (e || OTA.st + ' ' + OTA.err));
      else {
        if (fake.img.length !== good.length || !fake.img.every((x, i) => x === good[i])) bad.push('the controller got a different image');
        if (OTA.after !== '1.2.0' || !$('#sheet').textContent.includes(t('Done. The controller now runs firmware {v}.', { v: '1.2.0' }))) bad.push('new version not shown after the restart: ' + OTA.after);
      }
      e = await run('', { drop: 7 }); if (e || OTA.st !== 'done') bad.push('lost piece: ' + (e || OTA.st + ' ' + OTA.err));
      e = await run('stale'); if (e || OTA.st !== 'done') bad.push('answers left over from the last try: ' + (e || OTA.st + ' ' + OTA.err));
      let ab = fake.aborts; e = await run('badack');
      if (e || OTA.st !== 'fail' || OTA.err !== 'badack') bad.push('bad ACK: ' + (e || OTA.st + ' ' + OTA.err));
      if (fake.aborts !== ab + 1) bad.push('no ABORT after a bad ACK');
      if (!sheetHas('Nothing changed: the controller keeps its old firmware.')) bad.push('no "nothing changed" message');
      if (!fake.after) bad.push('the lights did not come back after a failed update');
      e = await run('md5'); if (e || OTA.st !== 'fail' || OTA.err !== 'md5' || !sheetHas('The firmware got damaged on the way.')) bad.push('MD5 error: ' + (e || OTA.st + ' ' + OTA.err));
      e = await run('gone'); if (e || OTA.st !== 'fail' || OTA.err !== 'gone' || !sheetHas('The Bluetooth connection dropped.')) bad.push('link lost: ' + (e || OTA.st + ' ' + OTA.err));
      ab = fake.aborts; e = await run('cancel');
      if (e || OTA.st !== 'fail' || OTA.err !== 'cancel' || fake.aborts !== ab + 1 || !sheetHas('You cancelled the update.')) bad.push('cancel: ' + (e || OTA.st + ' ' + OTA.err));
      // a controller still on 1.0 has no update service: the sheet says to use USB once
      fake.old = true; lightsReply(Uint8Array.from(info())); sheetLights();
      if ($('[data-act="otaOpen"]') || !$('#sheet').textContent.includes(t('Firmware {v} can’t be updated from the app. Put firmware 1.1 or newer on the controller over USB once; after that, updates come through the app.', { v: '1.0' }))) bad.push('firmware 1.0 not explained');
    } finally {
      Object.assign(LB, saved); Object.assign(OTA_WAIT, savedWait);
      Lights.st = 'off'; Lights.info = null; S.set.ledDev = null; OTA.st = 'idle'; OTA.pick = null; closeSheet(); V.route = 'list'; render(true);
    }
    return bad.length ? bad.join('\\n') : null;`,
  // the Zekreet Laser (lights.js, app 2.5) against a pretend laser controller: info with the laser bit, holes sent with
  // their roles ('R'), the board angle ('A'), the Line up the laser sheet ('K'), tuning ('Q'), replies cut in pieces,
  // laser firmware files, and the Board tab's laser check
  'board lights: laser': `
    const bad = [], sleep = ms => new Promise(r => setTimeout(r, ms));
    const until = async (f, ms = 3000) => { for (let w = 0; w < ms && !f(); w += 20) await sleep(20); return f(); };
    const frames = b => { const out = []; for (let i = 0; i + 4 < b.length;) { if (b[i] !== 1) { i++; continue; } const n = b[i + 1]; out.push(Array.from(b.slice(i + 4, i + 4 + n))); i += n + 5; } return out; };
    const fake = { got: [], calMask: 5, angle: 20, pts: Array.from({ length: 9 }, (_, i) => [1000 + (i % 3) * 1000, 800 + Math.floor(i / 3) * 1200]), sel: 0, split: false };
    const send = p => { const f = ledFrame(p); if (fake.split) { setTimeout(() => fake.note(Uint8Array.from(f.slice(0, 9))), 1); setTimeout(() => fake.note(Uint8Array.from(f.slice(9))), 5); } else setTimeout(() => fake.note(Uint8Array.from(f)), 1); };
    const kReply = res => { const p = [0x6B, res, fake.angle, fake.calMask, fake.sel]; for (const [u, v] of fake.pts) p.push(u & 255, u >> 8, v & 255, v >> 8); send(p); };
    fake.handle = p => {
      fake.got.push(p);
      if (p[0] === 0x49) send([0x69, 2, 0, 207, 1, 102, 15, 0, 0, 3, fake.calMask, fake.angle]);
      if (p[0] === 0x41) fake.angle = p[1];
      if (p[0] === 0x51 && p[1] === 0xFF) send([0x71, 32, 78, 80, 0, 22, 0, 180, 0, 6, 0, 3, 0, 1, 0, 76, 4]);
      if (p[0] === 0x4B) {
        const sub = p[1];
        if (sub === 0) { fake.angle = p[2]; fake.sel = 0; kReply(0); }
        else if (sub === 2) { fake.sel = p[2]; kReply(0); }
        else if (sub === 7) { fake.sel = p[2]; const dx = p[3] << 24 >> 24, dy = p[4] << 24 >> 24; fake.pts[fake.sel][0] += dx; fake.pts[fake.sel][1] += dy; fake.lastNudge = [dx, dy]; kReply(0); }
        else if (sub === 4) { if (fake.refuse) kReply(2); else { fake.calMask |= 1 << Math.round(fake.angle / 10); kReply(1); } }
        else if (sub === 5) kReply(3);
        else kReply(0);
      }
    };
    const saved = Object.assign({}, LB), savedAngle = S.set.angle;
    Object.assign(LB, {
      available: () => true, nat: () => null, web: { d: {} },
      pick: async () => ({ id: 'laser', name: 'Zekreet Laser' }),
      connect: async (id, onGone) => { fake.gone = onGone; },
      notify: async fn => { fake.note = fn; },
      write: async b => { for (const p of frames(b)) fake.handle(p); },
    });
    const last = c => [...fake.got].reverse().find(p => p[0] === c);
    try {
      S.set.angle = 20; S.set.ledDev = null; S.set.ledAuto = true;
      await lightsConnect({ quiet: true });
      if (!(await until(() => isLaser()))) return 'laser not recognised from the info reply';
      if (Lights.info.fw !== '2.0.0' || Lights.info.calMask !== 5) bad.push('info read as ' + JSON.stringify(Lights.info));
      await until(() => last(0x41));
      if (!last(0x41) || last(0x41)[1] !== 20) bad.push('board angle not sent');
      // a problem on screen goes out as 'R' with a shape code per role, never as 'S'
      const p = allProblems().find(x => x.frames && /r12/.test(x.frames) && /r15/.test(x.frames) && /r14/.test(x.frames)) || allProblems()[0];
      fake.got = []; A.open({ dataset: { id: p.id } }); lightsUpdate(true);
      await until(() => last(0x52));
      const r = last(0x52), want = lightsTarget().list;
      if (!r) bad.push('no R frame for a problem');
      else {
        if (fake.got.some(q => q[0] === 0x53)) bad.push('S frame sent to the laser');
        const got = new Map(); for (let i = 2; i + 2 < r.length; i += 3) got.set(r[i] | r[i + 1] << 8, r[i + 2]);
        const codes = { 12: 1, 13: 2, 14: 3, 15: 4 };
        const wrong = want.filter(o => got.get(o.led) !== codes[o.role]);
        if (wrong.length || got.size !== want.length) bad.push('R holes/roles wrong: ' + wrong.length + ' of ' + want.length + ', got ' + got.size);
        if (r[1] !== 3) bad.push('R flags ' + r[1]);
      }
      // the encoder splits big lists at 80 holes a frame, first and last part flagged
      const big = frames(laserShowBytes(Array.from({ length: 170 }, (_, i) => ({ led: i, code: 2 }))));
      if (big.length !== 3 || big[0][1] !== 1 || big[1][1] !== 0 || big[2][1] !== 2 || big[2].length !== 2 + 10 * 3) bad.push('R parts wrong: ' + big.map(f => f[1] + '/' + f.length).join(' '));
      if (laserCode(13, true) !== 0x82 || laserCode(0) !== 5) bad.push('role codes wrong');
      // changing the board angle sends it, and an angle without calibration is flagged
      S.set.angle = 10; render(); lightsUpdate();
      await until(() => last(0x41) && last(0x41)[1] === 10);
      if (fake.angle !== 10) bad.push('new angle not sent');
      sheetLights();
      if (!$('#sheet').textContent.includes(t('Nothing is drawn at {a}° until the laser is lined up for that angle.', { a: 10 }))) bad.push('no warning for an angle that is not lined up');
      if ($('#ledBright')) bad.push('brightness shown for the laser');
      if (!$('#sheet').textContent.includes(t('Lined up for: {list}.', { list: '0°, 20°' }))) bad.push('lined-up angles not listed');
      // Line up the laser: start, select, nudge (big steps), refused save, good save
      A.laserCal();
      await until(() => last(0x4B) && last(0x4B)[1] === 0);
      if (!$('.lzgrid') || $$('.lzpt').length !== 9) bad.push('no calibration sheet');
      if (last(0x4B)[2] !== 10) bad.push('calibration started for the wrong angle');
      await until(() => Lights.tune);
      if (!Lights.tune || Lights.tune.radius !== 80) bad.push('tuning not read: ' + JSON.stringify(Lights.tune));
      fake.split = true;   // replies now come in two notifications each
      A.laserSel({ dataset: { v: 8 } }); A.laserStep({ dataset: { v: 40 } }); A.laserNudge({ dataset: { x: 1, y: 0 } }); A.laserNudge({ dataset: { x: 0, y: -1 } });
      await until(() => fake.lastNudge && fake.lastNudge[1] === -40);
      if (fake.sel !== 8 || fake.pts[8][0] !== 3040 || fake.pts[8][1] !== 3160) bad.push('nudges: ' + fake.pts[8] + ' sel ' + fake.sel);
      await until(() => Lights.cal && Lights.cal.sel === 8);
      if (!$('.lzpt[data-v="8"][aria-pressed="true"]') || !$('.lzpt[data-v="8"].done')) bad.push('selected cross not shown');
      // a tuning slider sends 'Q'
      const sl = $('.lztune[data-key="settle"]'); sl.value = 12; sl.dispatchEvent(new Event('change', { bubbles: true }));
      await until(() => last(0x51) && last(0x51)[1] === 4);
      if (!last(0x51) || last(0x51)[1] !== 4 || last(0x51)[2] !== 12) bad.push('tuning not sent');
      fake.refuse = true; A.laserSave();
      await until(() => Lights.cal && Lights.cal.msg);
      if (!$('#lzMsg') || $('#lzMsg').hidden) bad.push('refused save not explained');
      fake.refuse = false; A.laserSave();
      await until(() => !Lights.cal);
      if (Lights.cal || !(Lights.info.calMask & 2)) bad.push('save not taken: ' + Lights.info.calMask);
      // while lining up, the screen doesn't drive the laser; after it, it does again
      fake.got = []; lightsUpdate(true); await until(() => last(0x52));
      if (!last(0x52)) bad.push('shows did not come back after lining up');
      // Cancel sends 'K' 5 and gives the board back
      A.laserCal(); await until(() => Lights.cal && last(0x4B) && last(0x4B)[1] === 0); closeSheet();
      await until(() => last(0x4B) && last(0x4B)[1] === 5);
      if (Lights.cal || last(0x4B)[1] !== 5) bad.push('cancel did not stop lining up');
      fake.split = false;
      // laser firmware files: classic ESP32 with ZKLASER is taken, the LED controller's is refused
      const mkImg = async (tag, chip) => {
        const n = 20000, b = new Uint8Array(((24 + 8 + n) | 15) + 1 + 32), end = b.length - 32;
        b[0] = 0xE9; b[1] = 1; b[12] = chip; b[23] = 1; b[28] = n & 255; b[29] = n >> 8 & 255;
        for (let i = 0; i < n; i++) b[32 + i] = (i * 5 + 1) & 255;
        for (let i = 0; i < tag.length; i++) b[200 + i] = tag.charCodeAt(i);
        let s = 0xEF; for (let i = 32; i < 32 + n; i++) s ^= b[i]; b[end - 1] = s;
        b.set(new Uint8Array(await crypto.subtle.digest('SHA-256', b.slice(0, end))), end);
        return b;
      };
      const ok = await otaCheck(await mkImg('ZKLASER:2.0.1', 0)), led = await otaCheck(await mkImg('ZKLEDFW:1.2.0', 9)), wrongTag = await otaCheck(await mkImg('ZKLEDFW:1.2.0', 0));
      if (ok.err || ok.version !== '2.0.1') bad.push('laser firmware refused: ' + ok.err);
      if (led.err !== 'chip') bad.push('LED firmware not refused for the laser: ' + (led.err || 'taken'));
      if (wrongTag.err !== 'notours') bad.push('wrong tag read as ' + (wrongTag.err || 'good'));
      // the Board tab: laser check instead of LED strings
      V.tab = 'board'; render(true);
      if (!$('#panel').textContent.includes(t('Laser check'))) bad.push('no Laser check card');
      A.ledckStart(); if (!$('.instcard') || !$('.instcard').textContent.includes(ZK.holeByLed[0].label) || $('[data-act="ledckString"]')) bad.push('laser check view wrong');
      fake.got = []; A.ledckWhite(); await until(() => last(0x54));
      if (!last(0x54) || last(0x54)[1] !== 1) bad.push('every hole test not sent');
      A.ledckEnd(); V.tab = 'climb';
      // the link drops while lining up: the sheet closes
      A.laserCal(); await until(() => Lights.cal); fake.gone();
      if (Lights.cal || (sheetOpen() && SH.laserCal)) bad.push('calibration sheet left open after the link dropped');
    } finally {
      Object.assign(LB, saved); S.set.angle = savedAngle;
      Lights.st = 'off'; Lights.info = null; Lights.cal = null; S.set.ledDev = null; if (sheetOpen()) closeSheet(); V.route = 'list'; V.tab = 'climb'; render(true);
    }
    return bad.length ? bad.join('\\n') : null;`,
  // app 2.5: the phone app finds the laser by itself (no list), and reconnects when a route is on screen
  'board lights: connects on its own': `
    const bad = [], sleep = ms => new Promise(r => setTimeout(r, ms));
    const until = async (f, ms = 3000) => { for (let w = 0; w < ms && !f(); w += 20) await sleep(20); return f(); };
    const fake = { finds: 0, picks: 0, connects: 0, here: true };
    const saved = Object.assign({}, LB);
    Object.assign(LB, {
      available: () => true, web: { d: {} },
      nat: () => ({ find: async () => { fake.finds++; return fake.here ? { id: 'laser-1', name: 'Zekreet Laser' } : null; } }),
      pick: async () => { fake.picks++; return { id: 'x', name: 'other' }; },
      connect: async (id, onGone) => { fake.connects++; fake.id = id; fake.gone = onGone; if (!fake.here) throw new Error('timeout'); },
      notify: async fn => { fake.note = fn; },
      write: async b => { if (b.includes(0x49)) setTimeout(() => fake.note(Uint8Array.from(ledFrame([0x69, 2, 0, 207, 1, 102, 15, 0, 0, 3, 1, 0]))), 1); },
      disconnect: async () => {},
    });
    try {
      S.set.ledDev = null; S.set.ledAuto = true; S.set.ledAutoConnect = true; Lights.tried = 0;
      // nothing saved yet: no connecting on its own (no Bluetooth prompt for people without a board)
      V.tab = 'climb'; A.open({ dataset: { id: allProblems()[0].id } }); render();
      await sleep(50);
      if (fake.finds || fake.connects) bad.push('connected before the owner ever asked');
      // tapping the bulb finds the laser by itself, no list
      A.lights(); await until(() => lightsOn());
      if (!lightsOn() || fake.picks || fake.finds !== 1 || fake.id !== 'laser-1' || !S.set.ledDev || S.set.ledDev.id !== 'laser-1') bad.push('bulb did not find and connect the laser: ' + JSON.stringify(fake));
      // the link drops; with a route on screen it comes back by itself (after the retry wait)
      Lights.retry = 3; fake.gone(); await until(() => Lights.st === 'off');   // the 3 quick retries after a drop are used up
      Lights.tried = 0; lightsUpdate();
      await until(() => lightsOn(), 800);
      if (!lightsOn() || fake.connects !== 2) bad.push('did not reconnect with a route on screen');
      // not more often than every 20 s
      Lights.retry = 3; fake.gone(); await until(() => Lights.st === 'off'); fake.here = false; Lights.tried = 0;
      lightsUpdate(); await until(() => Lights.st === 'off' && fake.connects === 3);
      const c = fake.connects; lightsUpdate(); lightsUpdate(); await sleep(50);
      if (fake.connects !== c) bad.push('retried straight away');
      // switched off in the sheet: no connecting on its own
      sheetLights(); const box = $('#ledAutoConnect'); if (!box) bad.push('no Connect on its own switch');
      else { box.checked = false; box.dispatchEvent(new Event('change', { bubbles: true })); }
      fake.here = true; Lights.tried = 0; lightsUpdate(); await sleep(50);
      if (fake.connects !== c) bad.push('connected with Connect on its own off');
      closeSheet();
    } finally {
      Object.assign(LB, saved); S.set.ledAutoConnect = true; S.set.ledDev = null;
      Lights.st = 'off'; Lights.info = null; Lights.tried = 0; if (sheetOpen()) closeSheet(); V.route = 'list'; render(true);
    }
    return bad.length ? bad.join('\\n') : null;`,
  // bugs found in the 2.5 bug hunt, so they stay fixed
  'fixed: double tap on Save, log toast, deleted problems, setter name': `
    const bad = [], sleep = ms => new Promise(r => setTimeout(r, ms));
    if (sheetOpen()) closeSheet();
    const p = ZK_STARTERS.find(x => x.angle === S.set.angle), count = () => (S.logs.get(p.id) || { entries: [] }).entries.filter(e => !e.del).length;
    // a quick double tap on Save: the second tap lands on the sheet sliding away and must do nothing
    V.tab = 'climb'; V.pid = p.id; V.route = 'problem'; render(true);
    const seen = []; const tOrig = window.toast; window.toast = m => { seen.push(m); tOrig(m); };
    let n0 = count(); A.log(); A.lRes({ dataset: { v: 'flash' } });
    const save = $('#sheet [data-act="saveLog"]'); save.click(); save.click();
    if (count() !== n0 + 1) bad.push('double tap on Save logged ' + (count() - n0) + ' entries');
    if (!$('#sheet').inert) bad.push('a closed sheet can still be tapped');
    if (S.logs.has(undefined) || S.logs.has('undefined')) bad.push('an entry was saved with no problem');
    if ((S.logs.get(p.id).entries.slice(-1)[0] || {}).tries == null) bad.push('logged an entry without tries');
    // the toast says what was logged
    if ($('#toast').textContent !== t('Flash logged')) bad.push('toast after a flash: ' + $('#toast').textContent + ' (all: ' + seen.join(' | ') + ')');
    A.log(); A.lRes({ dataset: { v: 'tried' } }); A.saveLog();
    if ($('#toast').textContent !== t('Session logged')) bad.push('toast after still trying: ' + $('#toast').textContent);
    // a session whose sent problems were all deleted shows no grade, not V-Infinity
    const q = { id: uid(), name: 'Gone soon', grade: 3, angle: S.set.angle, frames: p.frames, feet: 'follow', setter: '', createdAt: Date.now() }; putProblem(q);
    const sess = { id: uid(), cid: me().id, type: 'free', angle: S.set.angle, startedAt: Date.now() - 3600e3, endedAt: Date.now() - 60e3, queue: [q.id], rounds: 1 };
    S.sessions.push(sess); addEntry(q.id, { sent: true, tries: 1, angle: S.set.angle, sid: sess.id });
    const dq = clone(S.mine.get(q.id)); dq.deleted = true; putProblem(dq);
    if (/Infinity/.test(sessionRow(sess))) bad.push('session row shows V-Infinity');
    // wall view skips a deleted problem instead of closing
    openWall([q.id, p.id], 0, 'x', 'list'); render(true);
    if (!V.wall || V.wall.queue[V.wall.idx] !== p.id) bad.push('wall view did not skip the deleted problem');
    if (V.wall) closeWall();
    openWall([q.id], 0, 'x', 'list'); render(true); if (V.wall) bad.push('wall view stayed open with nothing to show');
    S.sessions = S.sessions.filter(x => x.id !== sess.id);
    // a problem saved before the climber has a name reads "by you" in each language, never the English word
    const old = { ...p, id: uid(), setter: 'You', auto: false }; putProblem(old);
    S.set.lang = 'ar'; applyLang(); V.pid = old.id; V.route = 'problem'; render(true);
    if ($('#panel').textContent.includes('You')) bad.push('English "You" shown in Arabic');
    S.set.lang = 'en'; applyLang(); V.route = 'list'; render(true);
    return bad.length ? bad.join('\\n') : null;`,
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
