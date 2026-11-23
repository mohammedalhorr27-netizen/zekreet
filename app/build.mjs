// Builds the app from src/ into:
//   www/index.html            -> the phone app (Capacitor copies www/ into iOS and Android)
//   dist/zekreet-board-web.html -> the single-file web version (the one published on claude.ai)
// Run: npm run build
// Sync between phones (app 2.2, SYNC.md): with a cloud-config.json (the Firebase web config) in the project folder, the
// config goes into the app and the Firebase SDK into its own script, www/zk-firebase.js (inside the web page, kept from
// running until a board group needs it). Without the file the app is built exactly as before and says sync isn't set up.
// For the automatic checks: ZK_CLOUD_CONFIG=<file> uses another config (with emulator addresses), and
// ZK_WEB_OUT=<folder> writes the phone page and the web page into that folder instead of www/ and dist/.
import { build, transformSync } from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const src = f => fs.readFileSync(path.join(root, 'src', f), 'utf8');
const { keys, palettes } = JSON.parse(src('palettes.json'));

// ---- colour themes -> CSS custom properties ----
const block = (vals, scheme) => keys.map((k, i) => `--${k}: ${vals[i]};`).join(' ') + ` color-scheme: ${scheme};`;
const css = [];
css.push(`:root { ${block(palettes.maroon.light, 'light')} }`);
css.push(`@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ${block(palettes.maroon.dark, 'dark')} } }`);
css.push(`:root[data-theme="dark"] { ${block(palettes.maroon.dark, 'dark')} }`);
for (const [name, v] of Object.entries(palettes)) {
  const sel = `:root[data-palette="${name}"]`;
  if (v.one) {
    css.push(`${sel}, ${sel}[data-theme], ${sel}[data-mode] { ${block(v.one, name === 'black' ? 'dark' : 'light')} }`);
    continue;
  }
  css.push(`${sel} { ${block(v.light, 'light')} }`);
  css.push(`@media (prefers-color-scheme: dark) { ${sel}[data-mode="auto"]:not([data-theme="light"]) { ${block(v.dark, 'dark')} } }`);
  css.push(`${sel}[data-mode="auto"][data-theme="dark"], ${sel}[data-mode="dark"] { ${block(v.dark, 'dark')} }`);
}
const themeCss = css.join('\n');
const logo = src('logo.svg').replace(/<!--[\s\S]*?-->\s*/, '').trim(); // the brand mark, used through <use href="#zk-logo">

const headJs = `(function(){try{var s=JSON.parse(localStorage.getItem('zk2.settings')||'{}');var r=document.documentElement;r.dataset.palette=s.palette||'maroon';r.dataset.mode=s.mode||'auto';r.dataset.cb=s.cb?'1':'0';}catch(e){}})();`;
// translations: src/lang/<code>.json, each { "English text": "translation" }
const I18N = {};
for (const f of fs.readdirSync(path.join(root, 'src', 'lang'))) if (/^[a-z]{2}\.json$/.test(f)) I18N[f.slice(0, 2)] = JSON.parse(src('lang/' + f));
const i18nJs = `const I18N = ${JSON.stringify(I18N)};\n` + src('i18n.js');
// app5.js starts the app, so it goes last
// two small libraries from npm, minified into their own script before the app (app 2.0): QR codes to share a problem
// and reading them from the camera. Their licences: assets/THIRD-PARTY.txt
const vendor = f => transformSync(fs.readFileSync(path.join(root, 'node_modules', f), 'utf8'), { minify: true, legalComments: 'none' }).code;
const vendorJs = '/* qrcode-generator (c) Kazuhiko Arase, MIT licence. jsQR (c) Cosmo Wolfe, Apache License 2.0. See assets/THIRD-PARTY.txt */\n'
  + vendor('qrcode-generator/dist/qrcode.js') + '\n' + vendor('jsqr/dist/jsQR.js');
// ---- sync between phones: the Firebase web config, if there is one ----
function cloudConfig() {
  const test = process.env.ZK_CLOUD_CONFIG, file = test ? path.resolve(test) : path.join(root, 'cloud-config.json');
  if (!fs.existsSync(file)) return null;
  const text = fs.readFileSync(file, 'utf8');
  let o = null;
  try { o = JSON.parse(text); } catch (e) { // or the snippet as the Firebase console shows it: const firebaseConfig = { apiKey: "…", … };
    const m = text.match(/\{[\s\S]*\}/);
    if (m) try { o = JSON.parse(m[0].replace(/^\s*\/\/.*$/gm, '').replace(/([{,]\s*)([A-Za-z_$][\w$]*)\s*:/g, '$1"$2":').replace(/'/g, '"').replace(/,\s*}/g, '}')); } catch (err) { o = null; }
  }
  if (!o || typeof o.apiKey !== 'string' || typeof o.projectId !== 'string' || typeof o.appId !== 'string') {
    throw new Error(`${path.basename(file)} isn't a Firebase web config: it needs apiKey, projectId and appId. See SYNC.md, or delete the file to build without sync.`);
  }
  const keep = {};
  for (const k of ['apiKey', 'authDomain', 'projectId', 'storageBucket', 'messagingSenderId', 'appId']) if (typeof o[k] === 'string') keep[k] = o[k];
  if (test && o.emulator) keep.emulator = o.emulator; // the checks' local Firebase emulators
  return keep;
}
const cloudCfg = cloudConfig();
// the Firebase SDK (Apache License 2.0, see assets/THIRD-PARTY.txt), only for a build with sync
const cloudLib = cloudCfg ? '/* Firebase JavaScript SDK (c) Google LLC, Apache License 2.0; idb (c) Jake Archibald, ISC; re2js (c) Oleksii Vasyliev, MIT. See assets/THIRD-PARTY.txt */\n'
  + (await build({ entryPoints: [path.join(root, 'src', 'firebase.mjs')], bundle: true, format: 'iife', minify: true, target: 'es2020', write: false, legalComments: 'none', logLevel: 'warning' })).outputFiles[0].text.replace(/<\/script/gi, '<\\/script') : '';
const appJs = [i18nJs, `const CLOUD_CFG = ${JSON.stringify(cloudCfg)};`, ...['data.js', 'starters.js', 'core.js', 'app1.js', 'app2.js', 'app3.js', 'app4.js', 'train.js', 'progress.js', 'lists.js', 'smart.js', 'plan.js', 'tech.js', 'strength.js', 'care.js', 'share.js', 'remind.js', 'install.js', 'backup.js', 'start.js', 'lights.js', 'ota.js', 'holdpics.js', 'cloud.js', 'app5.js'].map(src)].join('\n');

// hold pictures: the phone app reads src/holds/*.webp from www/holds; the web build is one file, so it carries them inline
const picDir = path.join(root, 'src', 'holds');
const picFiles = fs.existsSync(picDir) ? fs.readdirSync(picDir).filter(f => /^[A-Z]\d{1,2}\.webp$/.test(f)).sort() : [];
const picsJs = 'const ZK_PICS = ' + JSON.stringify(Object.fromEntries(picFiles.map(f => [f.slice(0, -5), fs.readFileSync(path.join(picDir, f)).toString('base64')]))) + ';';

// Controller firmware that comes with the phone app (ota.js): the newest src/firmware/zekreet-leds-<x.y.z>.bin, if the
// owner put one there, is copied to www/firmware/. The web page has none (it can still pick a file).
const fwDir = path.join(root, 'src', 'firmware');
const fwFiles = (fs.existsSync(fwDir) ? fs.readdirSync(fwDir) : []).map(f => /^zekreet-leds-(\d+)\.(\d+)\.(\d+)\.bin$/.exec(f)).filter(Boolean)
  .sort((a, b) => (+b[1] - +a[1]) || (+b[2] - +a[2]) || (+b[3] - +a[3]));
const fwBundled = fwFiles.length ? { file: 'firmware/' + fwFiles[0][0], version: fwFiles[0].slice(1, 4).join('.') } : null;
// The same for the laser controller (laser/, app 2.5): the newest src/firmware/zekreet-laser-<x.y.z>.bin.
const lzFiles = (fs.existsSync(fwDir) ? fs.readdirSync(fwDir) : []).map(f => /^zekreet-laser-(\d+)\.(\d+)\.(\d+)\.bin$/.exec(f)).filter(Boolean)
  .sort((a, b) => (+b[1] - +a[1]) || (+b[2] - +a[2]) || (+b[3] - +a[3]));
const lzBundled = lzFiles.length ? { file: 'firmware/' + lzFiles[0][0], version: lzFiles[0].slice(1, 4).join('.') } : null;
const fwJs = native => `const FW_BUNDLED = ${JSON.stringify(native ? fwBundled : null)}; const FW_BUNDLED_LASER = ${JSON.stringify(native ? lzBundled : null)};`;

function page({ native }) {
  const fonts = native
    ? `<style>\n${src('fonts.css')}\n</style>`
    : `<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:ital,wght@1,600;1,700&family=JetBrains+Mono:wght@400;500&family=Cairo:wght@700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap" rel="stylesheet">`;
  const viewport = native
    ? 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover'
    : 'width=device-width, initial-scale=1, viewport-fit=cover';
  return `<!DOCTYPE html>
<html lang="en" data-palette="maroon" data-mode="auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="${viewport}">
<title>Zekreet board</title>
${fonts}
<script>${headJs}</script>
<style>
${themeCss}
${src('style.css')}
</style>
</head>
<body${native ? ' class="native"' : ''}>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">${logo}</svg>
<div class="app" data-layout="panel">
  <header class="bar">
    <div class="brand"><svg class="logo" aria-hidden="true"><use href="#zk-logo"/></svg><span class="wm" aria-label="Zekreet Board"><b>Zekreet</b><i>Board</i></span><small>Set 01 ASA v10</small></div>
    <span class="grow"></span>
    <button class="lightsbtn" id="lightsBtn" data-act="lights" data-s="off" hidden></button>
    <button class="sync" id="sync" data-act="syncInfo" data-s="local"></button>
    <button class="who" id="who" data-act="climbers" data-i18n-aria="Who’s climbing"></button>
    <button class="anglebtn" id="angleBtn" data-act="angle" data-i18n-aria="Board angle"></button>
    <button class="gear" id="gearBtn" data-act="settings" data-i18n-aria="Settings"></button>
  </header>
  <main class="main">
    <section class="stage" data-i18n-aria="Board">
      <svg id="board" xmlns="http://www.w3.org/2000/svg" role="img" data-i18n-aria="Zekreet board with Set 01 ASA v10 holds"></svg>
      <div class="stage-tag" id="stageTag"></div>
      <div class="timer" id="timer" role="timer" aria-live="off"></div>
      <div class="zoom" id="zoom"></div>
    </section>
    <section class="panel" id="panel"></section>
  </main>
  <nav class="tabs" id="tabs" data-i18n-aria="Sections"></nav>
</div>
<div class="scrim" id="scrim"></div>
<div class="sheet" id="sheet" role="dialog" aria-modal="true"></div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
${native ? '<script src="native.js"></script>' : ''}
<script>
${vendorJs}
</script>
${native ? '' : `<script>\n${picsJs}\n</script>`}
${cloudLib && !native ? `<script type="text/plain" id="zkFirebase">\n${cloudLib}\n</script>\n` : ''}<script>
${fwJs(native)}
${appJs}
</script>
</body>
</html>
`;
}

// where the phone app goes, and the web page; the checks (ZK_WEB_OUT) put both in one folder of their own
const out = process.env.ZK_WEB_OUT ? path.resolve(process.env.ZK_WEB_OUT) : null, www = out || path.join(root, 'www');
fs.rmSync(path.join(www, 'fonts'), { recursive: true, force: true }); // drop fonts that are no longer used
fs.mkdirSync(path.join(www, 'fonts'), { recursive: true });
for (const f of fs.readdirSync(path.join(root, 'src', 'fonts'))) fs.copyFileSync(path.join(root, 'src', 'fonts', f), path.join(www, 'fonts', f));
fs.rmSync(path.join(www, 'holds'), { recursive: true, force: true });
fs.mkdirSync(path.join(www, 'holds'), { recursive: true });
for (const f of picFiles) fs.copyFileSync(path.join(picDir, f), path.join(www, 'holds', f));
fs.rmSync(path.join(www, 'firmware'), { recursive: true, force: true });
if (fwBundled || lzBundled) fs.mkdirSync(path.join(www, 'firmware'), { recursive: true });
if (fwBundled) fs.copyFileSync(path.join(fwDir, fwFiles[0][0]), path.join(www, fwBundled.file));
if (lzBundled) fs.copyFileSync(path.join(fwDir, lzFiles[0][0]), path.join(www, lzBundled.file));
await build({
  entryPoints: [path.join(root, 'src', 'native.js')],
  bundle: true, format: 'iife', minify: true, target: 'es2020',
  outfile: path.join(www, 'native.js'), logLevel: 'warning',
});
fs.writeFileSync(path.join(www, 'index.html'), page({ native: true }));
if (cloudLib) fs.writeFileSync(path.join(www, 'zk-firebase.js'), cloudLib + '\n');
else fs.rmSync(path.join(www, 'zk-firebase.js'), { force: true }); // left from a build with sync
const web = out ? path.join(out, 'zekreet-board-web.html') : path.join(root, 'dist', 'zekreet-board-web.html');
fs.mkdirSync(path.dirname(web), { recursive: true });
fs.writeFileSync(web, page({ native: false }));
console.log(out ? `Built the phone and web pages in ${out}` + (cloudCfg ? ' with sync' : '')
  : 'Built www/index.html (phone app) and dist/zekreet-board-web.html (web)' + (cloudCfg ? `, with sync between phones (Firebase project ${cloudCfg.projectId})` : ', without sync between phones (no cloud-config.json)')
  + (fwBundled ? `, with controller firmware ${fwBundled.version}` : '') + (lzBundled ? `, with laser firmware ${lzBundled.version}` : ''));
