// npm run shots: store screenshots and graphics, made by the phone build (www/) in a headless Edge or Chrome
// (scripts/cdp.mjs). It fills the app with a demo climber, ten weeks of logbook, a plan and hang tests, then captures:
//   store/screenshots/play/<lang>/NN-name.png   1080 x 1920 (Google Play phone)
//   store/screenshots/ios/<lang>/NN-name.png    1320 x 2868 (App Store, 6.9-inch iPhone)
//   store/graphics/feature-<lang>.png           1024 x 500 (Google Play feature graphic)
//   store/graphics/play-icon-512.png            512 x 512 (Google Play icon, from assets/icon-only.png)
// Languages: English and Arabic, or the ones given: node scripts/shots.mjs en fr
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch, serve } from './cdp.mjs';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const langs = process.argv.slice(2).length ? process.argv.slice(2) : ['en', 'ar'];
const SIZES = { play: { width: 360, height: 640, deviceScaleFactor: 3 }, ios: { width: 440, height: 956, deviceScaleFactor: 3 } };

// ---- runs in the page: a believable climber ----
const SEED = (lang) => `
  const now = Date.now(), day = 864e5, R = ZK.rng(11), taken = new Set(allProblems().map(p => p.name));
  const at = (d, h) => { const x = new Date(now - d * day); x.setHours(h, 10, 0, 0); return x.getTime(); };
  me().name = ${JSON.stringify(lang === 'ar' ? 'نور' : 'Noor')}; S.set.name = me().name; me().height = 170; S.set.height = 170;
  const mine = [];
  for (const [g, a] of [[2, 25], [3, 25], [3, 25], [4, 25], [4, 25], [4, 25], [5, 25], [5, 25], [5, 25], [6, 25], [3, 30], [4, 30], [5, 30], [3, 20], [4, 20]]) {
    const p = autoSetOne(g, a, R, taken, {}); if (!p) continue;
    p.auto = false; p.setter = me().name; p.tags = []; p.createdAt = now - (80 - mine.length * 4) * day; p.set = ZK.SET.id;
    S.mine.set(p.id, p); mine.push(p);
  }
  const log = (p, e) => { const l = S.logs.get(p.id), entries = l ? l.entries.slice() : []; entries.push(Object.assign({ id: uid(), cid: 'me', tries: 1, sent: false, flash: false, felt: null, stars: 0, note: '', mirrored: false, angle: p.angle }, e)); S.logs.set(p.id, { pid: p.id, entries, updatedAt: now }); };
  const pool = mine.filter(p => p.angle === 25).concat(STARTERS.filter(p => p.angle === 20 && p.grade <= 3));
  const turn = ['limit', 'grip', 'tech', 'fourx4', 'hang', 'pyramid', 'limit', 'tech'];
  let k = 0;
  for (let d = 73; d >= 1; d -= (k % 3 === 2 ? 3 : 2)) {
    const type = turn[k % turn.length], start = at(d, 18); k++;
    if (type === 'hang') { S.sessions.push({ id: uid(), cid: 'me', type: 'hang', style: 'repeat', angle: 25, startedAt: start, endedAt: start + 24 * 6e4, feel: 0, hang: null }); continue; }
    const s = { id: uid(), cid: 'me', type, style: type === 'grip' ? 'crimp' : type === 'tech' ? ['toe', 'smear', 'flag', 'edge'][k % 4] : null, angle: 25, startedAt: start, endedAt: start + 52 * 6e4, queue: [], rounds: 1 };
    if (type === 'tech') s.feel = 2 + (k % 2);
    S.sessions.push(s);
    const lvl = 3 + Math.min(2, Math.floor((72 - d) / 26));
    const near = pool.filter(p => Math.abs(p.grade - lvl) <= 1);
    for (let j = 0; j < 4; j++) {
      const p = near[(k * 3 + j) % near.length], hard = p.grade > lvl, sent = !hard || (k + j) % 3 === 0;
      log(p, { date: ymd(new Date(start)), tries: hard ? 3 + (j % 3) : 1 + (j % 2), sent, flash: sent && !hard && j % 2 === 0, felt: sent && j % 2 ? p.grade : null, stars: sent ? 1 + (j % 3) : 0, sid: s.id });
    }
  }
  const tp0 = hangTestPair(25), pair = hangPairs('crimp', 25)[0] || { a: tp0.a, b: tp0.b, g: 2 };
  for (const s of S.sessions) if (s.type === 'hang') s.hang = { a: pair.a, b: pair.b, g: Math.round(pair.g * 10) / 10, k: 'crimp', feet: 'off', on: 7, off: 3, reps: 6, sets: 4, done: 4, held: 0 };
  [[70, 14], [49, 17], [28, 21], [7, 24]].forEach(([d, held]) => S.sessions.push({ id: uid(), cid: 'me', type: 'hang', style: 'test', angle: 25, startedAt: at(d, 19), endedAt: at(d, 19) + 6e5, hang: { a: tp0.a, b: tp0.b, g: 2, k: 'crimp', feet: 'off', on: 0, off: 0, reps: 1, sets: 1, done: 1, held } }));
  S.sessions.sort((a, b) => a.startedAt - b.startedAt);
  S.hangs.me = { repeat: { k: 'crimp', lvl: 4 }, max: { k: 'crimp', lvl: 2 }, test: tp0 };
  // a training day today, so the Today card has a session
  const wd = new Date().getDay(), pl = makePlan(3, [wd, (wd + 2) % 7, (wd + 4) % 7]); pl.created = ymd(new Date(now - 6 * day)); pl.sessions[0].done = ymd(new Date(now - 4 * day)); pl.sessions[1].done = ymd(new Date(now - 2 * day)); S.plans.me = pl;
  S.lists.push({ id: uid(), name: ${JSON.stringify(lang === 'ar' ? 'دائرة الخميس' : 'Thursday circuit')}, pids: mine.slice(0, 6).map(p => p.id), createdAt: now - 20 * day });
  bkPut({ shared: now - 2 * day }); // a recent copy off the phone, so Progress shows no backup reminder
  saveLocal(); saveExtras(); saveSettings();
  return mine.length;`;

// ---- the screens: each sets the app up, returns nothing ----
const SCREENS = [
  ['01-climb', `V.tab = 'climb'; V.route = 'list'; render(true);`],
  ['02-problem', `const p = [...S.mine.values()].filter(p => p.angle === 25 && p.grade === 4)[0]; A.open({ dataset: { id: p.id } });`],
  ['03-today', `V.tab = 'train'; render(true);`],
  ['04-wall', `V.tab = 'train'; render(true); sheetStart('limit', 5, false, { plan: null }); startSession();`],
  ['05-hangs', `endSession(); closeSheet(); sheetHang('repeat'); A.hangStart(); V.hang.phase = 'hang'; V.hang.until = Date.now() + 5200; V.hang.rep = 3; V.hang.set = 2; render(); clearInterval(hangTimer);`],
  ['06-drill', `V.hang = null; render(true); V.tab = 'train'; render(true); sheetStart('tech', 3, false, { style: 'toe', plan: null });`],
  ['07-progress', `closeSheet(); V.tab = 'log'; render(true);`],
  ['08-board', `V.tab = 'board'; V.bt.sel = INSTALL_ORDER[60].id; render(true);`],
];

async function shootLang(page, url, lang) {
  await page.goto(url);
  await page.eval(`localStorage.clear(); localStorage.setItem('zk2.settings', JSON.stringify({ onboarded: true, seenNews: '2.0', restoreSeen: true, angle: 25, lang: '${lang}', palette: 'maroon', mode: 'dark', ledAuto: true }));`);
  await page.goto(url);
  await page.eval(SEED(lang));
  for (const [kind, size] of Object.entries(SIZES)) {
    await page.send('Emulation.setDeviceMetricsOverride', Object.assign({ mobile: true }, size));
    await page.goto(url);
    await page.eval('await document.fonts.ready; await new Promise(r => setTimeout(r, 400));');
    const dir = path.join(root, 'store', 'screenshots', kind, lang); fs.mkdirSync(dir, { recursive: true });
    for (const [name, js] of SCREENS) {
      await page.eval(js + `\n await new Promise(r => setTimeout(r, 350)); Board.fit(); $('#toast').classList.remove('on'); await new Promise(r => setTimeout(r, 250));`);
      const shot = await page.send('Page.captureScreenshot', { format: 'png' });
      fs.writeFileSync(path.join(dir, name + '.png'), Buffer.from(shot.data, 'base64'));
    }
    console.log(`${kind} ${lang}: ${SCREENS.length} screenshots`);
  }
  // Google Play feature graphic: the brand, a line, and the board with a problem on it
  await page.send('Emulation.setDeviceMetricsOverride', { width: 1024, height: 500, deviceScaleFactor: 1, mobile: false });
  await page.goto(url);
  await page.eval(`await document.fonts.ready; const p = [...S.mine.values()].filter(p => p.angle === 25 && p.grade === 5)[0]; A.open({ dataset: { id: p.id } }); await new Promise(r => setTimeout(r, 300));
    const svg = $('#board').cloneNode(true); svg.removeAttribute('id'); svg.setAttribute('viewBox', '-60 -40 2920 4030'); svg.style.cssText = 'height:460px;width:auto;';
    const o = document.createElement('div'); o.style.cssText = 'position:fixed;inset:0;z-index:99;background:#1A0D10;display:flex;align-items:center;gap:40px;padding:0 56px;direction:ltr';
    o.innerHTML = '<div style="flex:1;display:grid;gap:14px;color:#F4ECDE"><svg style="width:96px;height:96px"><use href="#zk-logo"/></svg><div class="wm" style="font-size:58px;line-height:1"><b style="color:#F4ECDE">Zekreet</b><i style="color:#E8D5B0">Board</i></div>'
      + '<div style="font:700 italic 30px var(--display);text-transform:uppercase;color:#E8D5B0;letter-spacing:.02em">${lang === 'ar' ? '' : 'Train on your own board'}</div>'
      + '${lang === 'ar' ? '<div lang="ar" dir="rtl" style="font:700 40px Reem Kufi, sans-serif;color:#E8D5B0;text-align:left">درّب على لوحتك الخاصة</div>' : ''}</div>';
    const box = document.createElement('div'); box.style.cssText = 'height:500px;display:flex;align-items:center;background:#2A1519;padding:0 26px;border-left:4px solid #8A1538'; box.appendChild(svg); o.appendChild(box);
    document.body.appendChild(o); await new Promise(r => setTimeout(r, 300));`);
  const gdir = path.join(root, 'store', 'graphics'); fs.mkdirSync(gdir, { recursive: true });
  const fg = await page.send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(gdir, `feature-${lang}.png`), Buffer.from(fg.data, 'base64'));
  console.log(`feature graphic ${lang}`);
}

const srv = await serve(path.join(root, 'www')), page = await launch();
const errors = []; page.on('Runtime.exceptionThrown', p => errors.push(p.exceptionDetails.exception ? p.exceptionDetails.exception.description : p.exceptionDetails.text));
try { for (const l of langs) await shootLang(page, srv.url + 'index.html', l); }
finally { await page.close(); srv.close(); }
try { // the Play icon from the app icon source, with sharp (installed with @capacitor/assets)
  const sharp = (await import('sharp')).default;
  await sharp(path.join(root, 'assets', 'icon-only.png')).resize(512, 512).flatten({ background: '#8A1538' }).png().toFile(path.join(root, 'store', 'graphics', 'play-icon-512.png'));
  console.log('play icon 512');
} catch (e) { console.log('Play icon skipped: ' + e.message); }
if (errors.length) { console.log('Page errors:\n' + errors.slice(0, 5).join('\n')); process.exit(1); }
