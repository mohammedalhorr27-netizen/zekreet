// A headless Edge or Chrome driven over the DevTools protocol, plus a tiny static file server.
// Used by scripts/check.mjs (tests) and scripts/shots.mjs (store screenshots). Nothing to install: it uses the browser
// that's already on the computer (Edge on Windows, Chrome on a Mac or Linux), or the one in the CHROME environment variable.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';

export function findBrowser() {
  const c = [process.env.CHROME,
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'];
  const f = c.find(p => p && fs.existsSync(p));
  if (!f) throw new Error('No Edge or Chrome found. Set the CHROME environment variable to the browser’s path.');
  return f;
}

export function serve(dir) { // resolves to { url, close }
  const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.svg': 'image/svg+xml' };
  const srv = http.createServer((req, res) => {
    const p = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
    if (!p.startsWith(path.resolve(dir))) { res.writeHead(403); return res.end(); }
    fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); res.end(d); });
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r({ url: `http://127.0.0.1:${srv.address().port}/`, close: () => srv.close() })));
}

export async function launch() { // resolves to a page: { send, eval, on, close, events }
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'zk-browser-'));
  const proc = spawn(findBrowser(), ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dataDir}`, '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--disable-gpu', '--mute-audio', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
  let port = null;
  for (let i = 0; i < 100 && !port; i++) { // the browser writes its port into DevToolsActivePort
    await new Promise(r => setTimeout(r, 100));
    try { port = +fs.readFileSync(path.join(dataDir, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch (e) { /* not yet */ }
  }
  if (!port) { proc.kill(); throw new Error('The browser didn’t start.'); }
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const ws = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = () => j(new Error('No DevTools connection')); });
  let id = 0; const waiting = new Map(), handlers = new Map();
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (d.id && waiting.has(d.id)) { const w = waiting.get(d.id); waiting.delete(d.id); d.error ? w.j(new Error(d.error.message)) : w.r(d.result); }
    else if (d.method && handlers.has(d.method)) for (const f of handlers.get(d.method)) f(d.params);
  };
  const send = (method, params = {}) => new Promise((r, j) => { const i = ++id; waiting.set(i, { r, j }); ws.send(JSON.stringify({ id: i, method, params })); });
  const on = (method, f) => { if (!handlers.has(method)) handlers.set(method, []); handlers.get(method).push(f); };
  const page = {
    send, on,
    // runs an async function body in the page and returns its JSON result; page exceptions become errors here
    async eval(body) {
      const r = await send('Runtime.evaluate', { expression: `(async () => { ${body} })()`, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text);
      return r.result.value;
    },
    async goto(url) {
      const loaded = new Promise(r => on('Page.loadEventFired', r));
      await send('Page.navigate', { url }); await loaded;
    },
    async close() { try { ws.close(); } catch (e) { /* gone */ } proc.kill(); await new Promise(r => setTimeout(r, 300)); try { fs.rmSync(dataDir, { recursive: true, force: true }); } catch (e) { /* locked, left in temp */ } },
  };
  await send('Page.enable'); await send('Runtime.enable');
  return page;
}
