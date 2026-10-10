// ================= sharing: QR codes, the scanner, problems for a friend (app 2.0) =================
// A problem's share code (zk1:…, app5.js) is also shown as a QR code (qrcode-generator, loaded before the app). The
// scanner reads one with the phone's camera inside the app (getUserMedia + jsQR, all on the phone; Android asks for the
// camera the first time) and imports it like a pasted code. "Problems for a friend" is a backup that holds only problems
// and lists, no logbook, settings or climbers; Import merges it like any backup.

// a QR code as an SVG: one path of dark squares on a white background with a quiet zone
function qrSVG(text, size = 260) {
  const qr = qrcode(0, 'M'); qr.addData(text); qr.make();
  const n = qr.getModuleCount(), q = 4, all = n + 2 * q;
  let d = '';
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (qr.isDark(r, c)) d += `M${c + q} ${r + q}h1v1h-1z`;
  return `<svg xmlns="http://www.w3.org/2000/svg" class="qrsvg" viewBox="0 0 ${all} ${all}" width="${size}" height="${size}" shape-rendering="crispEdges" role="img" aria-label="${t('QR code')}"><rect width="${all}" height="${all}" fill="#fff"/><path d="${d}" fill="#000"/></svg>`;
}

// ---- the scanner ----
const canScan = () => !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.isSecureContext && window.top === window);
const SCAN = { stream: null, timer: 0, canvas: null };
function scanStop() {
  clearInterval(SCAN.timer); SCAN.timer = 0;
  if (SCAN.stream) { for (const tr of SCAN.stream.getTracks()) tr.stop(); SCAN.stream = null; }
}
async function sheetScan(group) { // group: scanning a board group's code from Join a board group (cloud.js)
  if (!canScan()) { toast(t('The camera isn’t available here. Paste the code in Import instead.')); return; }
  openSheet(`<h2>${group ? t('Scan the code') : t('Scan a problem')}</h2><p class="small muted">${group ? t('Point the camera at the group’s QR code on the other phone.') : t('Point the camera at the QR code on the other phone. It imports as soon as it’s read.')}</p>
  <div class="scanbox"><video id="scanVideo" playsinline muted autoplay></video><i class="scanframe" aria-hidden="true"></i></div>
  <p class="small" id="scanMsg" aria-live="polite">${t('Starting the camera…')}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn" data-act="import">${ICON.copy}${t('Paste a code instead')}</button></div>`, { scan: true, onClose: scanStop });
  const msg = s => { const el = $('#scanMsg'); if (el) el.textContent = s; };
  try {
    SCAN.stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
  } catch (e) {
    msg(/NotAllowed|Permission|denied/i.test(String(e && (e.name || e.message))) ? t('Zekreet isn’t allowed to use the camera. Allow it in the phone’s settings for Zekreet, or paste the code instead.') : t('The camera couldn’t start. Paste the code instead.'));
    return;
  }
  const video = $('#scanVideo'); if (!video || !SH.scan) { scanStop(); return; }
  video.srcObject = SCAN.stream; try { await video.play(); } catch (e) { /* autoplay starts it */ }
  msg(t('Looking for a code…'));
  SCAN.canvas = SCAN.canvas || document.createElement('canvas');
  const cx = SCAN.canvas.getContext('2d', { willReadFrequently: true });
  let warned = false;
  SCAN.timer = setInterval(() => {
    if (!SH.scan || !video.videoWidth) return;
    const k = Math.min(1, 720 / Math.max(video.videoWidth, video.videoHeight)), w = Math.round(video.videoWidth * k), h = Math.round(video.videoHeight * k);
    SCAN.canvas.width = w; SCAN.canvas.height = h; cx.drawImage(video, 0, 0, w, h);
    const code = jsQR(cx.getImageData(0, 0, w, h).data, w, h, { inversionAttempts: 'dontInvert' });
    if (!code || !code.data) return;
    if (/^zk1:/.test(code.data.trim())) { const txt = code.data.trim(); scanStop(); if (NATIVE) window.ZK_NATIVE.tap(); closeSheet(); doImport(txt); }
    else if (/^zkg1:/i.test(code.data.trim()) && groupsOn()) { const txt = code.data.trim(); scanStop(); if (NATIVE) window.ZK_NATIVE.tap(); closeSheet(); sheetJoin(txt); }
    else if (!warned) { warned = true; msg(t('That QR code isn’t a Zekreet problem.')); }
  }, 220);
}

// ---- problems for a friend: a file with problems and lists only ----
function problemsFile(pids, lists) {
  const ps = pids.map(id => S.mine.get(id)).filter(p => p && live(p));
  return { app: 'zekreet-board', v: 3, kind: 'problems', exported: new Date().toISOString(), problems: ps, lists: lists || [] };
}
async function shareProblems(pids, lists, name) {
  const o = problemsFile(pids, lists);
  if (!o.problems.length && !(o.lists.length && o.lists.some(l => l.pids.length))) { toast(t('There are no problems of your own to share yet. Built-in problems are already on every phone.')); return; }
  if (await download(name, JSON.stringify(o, null, 1))) toast(tp('Shared {n} problem|Shared {n} problems', o.problems.length));
}
async function shareText(title, text) { // the share sheet where there is one, otherwise copy
  if (NATIVE && window.ZK_NATIVE.shareText) { try { await window.ZK_NATIVE.shareText(title, text); return; } catch (e) { if (/cancel/i.test(String(e && e.message))) return; } }
  if (navigator.share) { try { await navigator.share({ title, text }); return; } catch (e) { if (e && e.name === 'AbortError') return; } }
  copyText(text);
}

const SHARE_ACTIONS = {
  scan() { sheetScan(); },
  qrBig() { const p = getProblem(SH.pid); if (!p) return; openSheet(`<h2>${esc(pname(p))}</h2><div class="qrbig">${qrSVG(shareCode(p), 320)}</div><div class="foot"><button class="btn primary" data-act="share">${t('Back')}</button></div>`, { pid: p.id }); },
  shareSend() { const p = getProblem(SH.pid); if (p) shareText(pname(p), problemText(p)); },
  shareMine() { shareProblems([...S.mine.values()].filter(p => live(p) && !p.builtin).map(p => p.id), S.lists.map(l => ({ id: l.id, name: l.name, pids: l.pids.slice(), createdAt: l.createdAt })), 'zekreet-problems-' + today() + '.json'); },
  shareList() {
    const l = S.lists.find(x => x.id === V.f.list); if (!l) return;
    shareProblems(l.pids.filter(id => S.mine.has(id)), [{ id: l.id, name: l.name, pids: l.pids.slice(), createdAt: l.createdAt }], 'zekreet-list-' + l.name.replace(/[^\w؀-ۿ-]+/g, '-').slice(0, 30) + '.json');
  },
};
