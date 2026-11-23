// ================= board lights: firmware updates over Bluetooth (controller firmware 1.1 and newer) =================
// Sends a new firmware image to the LED controller. The messages are in firmware/src/ota.h (the controller's side):
//   control  app: 0x01 BEGIN size u32, chunk u16 · 0x03 END md5[16] · 0x04 ABORT
//            controller: 0x81 READY chunk u16, window u8 · 0x82 ACK offset u32 · 0x84 RESEND offset u32 · 0x83 OK
//                        · 0x8F ERROR code
//   data     seq u16, then `chunk` bytes of the image (the last piece can be shorter)
// The app keeps at most `window` pieces unacknowledged, so the controller's queue never overflows, whether each write
// is confirmed (the phone app) or not. Everything above "the update screen" has no DOM in it: firmware/test/ota_e2e.cjs
// runs it against the controller's own state machine, and scripts/check.mjs against a fake controller in the page.
const OTA_SVC = '6b5a0010-2e1f-4c7a-9d3b-5a454b524545';
const OTA_CTL = '6b5a0011-2e1f-4c7a-9d3b-5a454b524545';
const OTA_DATA = '6b5a0012-2e1f-4c7a-9d3b-5a454b524545';
const OTA_MSG = { BEGIN: 1, END: 3, ABORT: 4, READY: 0x81, ACK: 0x82, OK: 0x83, RESEND: 0x84, ERROR: 0x8F };
const OTA_ERR = ['error', 'size', 'begin', 'write', 'short', 'md5', 'image', 'timeout', 'state', 'message', 'resends', 'aborted']; // ota.h E_*
const OTA_APP_MAX = 0x330000;      // the controller's slot for a new app (default_8MB.csv), 3.2 MB
const OTA_TIMES = { reply: 8000, ack: 6000, verify: 20000, resends: 60 };   // ms to wait, and how many go-backs

// MD5 (RFC 1321) of a Uint8Array, as 16 bytes. The controller checks the whole image against it before switching.
function otaMd5(data) {
  const K = new Int32Array(64), R = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
  for (let i = 0; i < 64; i++) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 2 ** 32);
  const n = data.length, words = (((n + 8) >> 6) + 1) << 4, M = new Int32Array(words);
  for (let i = 0; i < n; i++) M[i >> 2] |= data[i] << ((i & 3) << 3);
  M[n >> 2] |= 0x80 << ((n & 3) << 3);
  M[words - 2] = (n * 8) | 0; M[words - 1] = Math.floor(n / 0x20000000);   // length in bits
  let a0 = 0x67452301, b0 = 0xefcdab89 | 0, c0 = 0x98badcfe | 0, d0 = 0x10325476;
  for (let o = 0; o < words; o += 16) {
    let a = a0, b = b0, c = c0, d = d0;
    for (let i = 0; i < 64; i++) {
      let f, g;
      if (i < 16) { f = (b & c) | (~b & d); g = i; }
      else if (i < 32) { f = (d & b) | (~d & c); g = (5 * i + 1) & 15; }
      else if (i < 48) { f = b ^ c ^ d; g = (3 * i + 5) & 15; }
      else { f = c ^ (b | ~d); g = (7 * i) & 15; }
      const x = (a + f + K[i] + M[o + g]) | 0, s = R[((i >> 4) << 2) | (i & 3)];
      a = d; d = c; c = b; b = (b + ((x << s) | (x >>> (32 - s)))) | 0;
    }
    a0 = (a0 + a) | 0; b0 = (b0 + b) | 0; c0 = (c0 + c) | 0; d0 = (d0 + d) | 0;
  }
  const out = new Uint8Array(16);
  [a0, b0, c0, d0].forEach((v, k) => { for (let j = 0; j < 4; j++) out[k * 4 + j] = (v >>> (j * 8)) & 255; });
  return out;
}

// Which controller the file must be for: the LED controller (ESP32-S3, chip 9, tag ZKLEDFW:) or the laser
// (classic ESP32, chip 0, tag ZKLASER:, laser/). Decided by the controller that is connected.
const otaKind = laser => laser ? { chip: 0, tag: 'ZKLASER:' } : { chip: 9, tag: 'ZKLEDFW:' };
const otaForLaser = () => typeof Lights !== 'undefined' && !!(Lights.info && Lights.info.laser);
// Is this .bin controller firmware? Returns { app, version, sha } (app = the bytes to send) or { err }:
// magic, chip, damaged, big, notours. An ESP32 app image starts 0xE9, segment count; bytes 12-13 are the chip
// (9 = ESP32-S3), byte 23 = 1 when a SHA-256 follows. Then the segments (address u32, length u32, data), a checksum
// byte (0xEF xor every data byte) closing the next 16-byte block, and the 32-byte SHA-256. A merged "full" image
// (the one for USB) has the bootloader at 0, the partition table at 0x8000 and the app at 0x10000: its app is used.
function otaImage(buf, laser = otaForLaser()) {
  const want = otaKind(laser);
  if (buf.length > 0x10020 && buf[0x8000] === 0xAA && buf[0x8001] === 0x50 && buf[0x10000] === 0xE9) buf = buf.subarray(0x10000);
  if (buf.length < 64 || buf[0] !== 0xE9) return { err: 'magic' };
  if ((buf[12] | buf[13] << 8) !== want.chip) return { err: 'chip' };
  const segs = buf[1]; if (!segs || segs > 16) return { err: 'damaged' };
  let pos = 24, sum = 0xEF;
  for (let s = 0; s < segs; s++) {
    if (pos + 8 > buf.length) return { err: 'damaged' };
    const len = (buf[pos + 4] | buf[pos + 5] << 8 | buf[pos + 6] << 16 | buf[pos + 7] << 24) >>> 0;
    pos += 8; if (pos + len > buf.length) return { err: 'damaged' };
    for (let i = pos; i < pos + len; i++) sum ^= buf[i];
    pos += len;
  }
  const end = (pos | 15) + 1, sha = buf[23] === 1, total = end + (sha ? 32 : 0);
  if (total > buf.length || buf[end - 1] !== sum) return { err: 'damaged' };
  if (total > OTA_APP_MAX) return { err: 'big' };
  const app = buf.subarray(0, total), version = otaVersionIn(app, want.tag);
  return version ? { app, version, sha } : { err: 'notours' };
}
// the firmware's name tag (FW_ID in firmware/src/main.cpp, "ZKLEDFW:1.1.0", or laser/src/main.cpp, "ZKLASER:2.0.0"):
// proves it's ours and gives the version
function otaVersionIn(b, name = 'ZKLEDFW:') {
  const tag = Array.from(name, ch => ch.charCodeAt(0));
  next: for (let i = b.indexOf(90); i >= 0 && i + 9 < b.length; i = b.indexOf(90, i + 1)) {
    for (let k = 1; k < tag.length; k++) if (b[i + k] !== tag[k]) continue next;
    let v = ''; for (let j = i + tag.length; j < i + 30 && j < b.length && (b[j] === 46 || (b[j] >= 48 && b[j] <= 57)); j++) v += String.fromCharCode(b[j]);
    if (/^\d+\.\d+\.\d+$/.test(v)) return v;
  }
  return null;
}
// otaImage plus the SHA-256 at the end, where the browser can work it out (Web Crypto needs https or the phone app)
async function otaCheck(buf, laser = otaForLaser()) {
  const r = otaImage(buf, laser); if (r.err || !r.sha) return r;
  const subtle = typeof crypto !== 'undefined' && crypto.subtle; if (!subtle) return r;
  const n = r.app.length - 32, got = new Uint8Array(await subtle.digest('SHA-256', r.app.slice(0, n)));
  return got.every((x, i) => x === r.app[n + i]) ? r : { err: 'damaged' };
}
const otaVer = v => String(v || '0').split('.').map(x => +x || 0).concat([0, 0, 0]).slice(0, 3);
const otaCmp = (a, b) => { const x = otaVer(a), y = otaVer(b); for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i]; return 0; };

// Sends one image (otaImage().app). link: { ctl(bytes), data(bytes), maxChunk } (confirmed writes, promises).
// Pass the controller's notifications to note(bytes). on.progress(bytesWritten, size). The promise resolves when the
// controller says OK (verified and set to boot) and rejects with an Error whose .code is a word: a controller error
// (OTA_ERR), noreply, badack, resends, gone (the link dropped) or cancel. The caller then sends ABORT.
function otaSend(link, app, on = {}) {
  const T = Object.assign({}, OTA_TIMES, on.times), size = app.length, md5 = otaMd5(app);
  const st = { chunk: 0, win: 0, acked: 0, next: 0, sent: 0, goBacks: 0, ready: false, ok: false, err: null };
  let wake = null;
  const kick = () => { const w = wake; wake = null; if (w) w(); };
  const fail = code => { if (!st.err) st.err = code; kick(); };
  const u32 = (b, i) => (b[i] | b[i + 1] << 8 | b[i + 2] << 16 | b[i + 3] << 24) >>> 0;
  function note(b) {
    if (!b || !b.length) return;
    const k = b[0];
    // the controller answers in order, so anything before READY is left over from an earlier try (the reply to its
    // ABORT, an ACK for an old piece): only READY, or an error BEGIN itself can cause (size, flash, message), counts
    if (!st.ready && k !== OTA_MSG.READY && !(k === OTA_MSG.ERROR && [1, 2, 9].includes(b[1]))) return;
    if (k === OTA_MSG.READY && b.length >= 4) { st.chunk = b[1] | b[2] << 8; st.win = b[3]; st.ready = true; if (st.chunk < 16 || !st.win) return fail('badack'); }
    else if ((k === OTA_MSG.ACK || k === OTA_MSG.RESEND) && b.length >= 5) {
      const off = u32(b, 1);
      // an offset the controller can't have: past what was sent, or not on a piece boundary
      if (!st.chunk || off > st.sent || (off % st.chunk && off !== size)) return fail('badack');
      if (off > st.acked) st.acked = off;
      if (k === OTA_MSG.RESEND) { st.next = Math.ceil(off / st.chunk); if (++st.goBacks > T.resends) return fail('resends'); }
      else st.next = Math.max(st.next, Math.ceil(st.acked / st.chunk));
      if (on.progress) on.progress(st.acked, size);
    } else if (k === OTA_MSG.OK) st.ok = true;
    else if (k === OTA_MSG.ERROR) return fail(OTA_ERR[b[1]] || 'error');
    kick();
  }
  const check = () => { if (st.err) { const e = new Error('Firmware update: ' + st.err); e.code = st.err; throw e; } };
  // waits for the next notification; false after ms with none
  const wait = ms => new Promise(r => { const tm = setTimeout(() => { wake = null; r(false); }, ms); wake = () => { clearTimeout(tm); r(true); }; });
  const until = async (done, ms) => { while (!done()) { check(); if (!(await wait(ms)) && !done()) fail('noreply'); } check(); };
  const send = async (f, bytes) => { try { await f(bytes); } catch (e) { fail('gone'); } check(); };
  async function run() {
    const begin = new Uint8Array(7); begin[0] = OTA_MSG.BEGIN;
    for (let i = 0; i < 4; i++) begin[1 + i] = (size >>> (8 * i)) & 255;
    begin[5] = link.maxChunk & 255; begin[6] = link.maxChunk >> 8;
    await send(link.ctl, begin);
    await until(() => st.ready, T.reply);
    const pieces = Math.ceil(size / st.chunk);
    while (st.acked < size) {
      check();
      const base = Math.floor(st.acked / st.chunk);
      if (st.next < pieces && st.next - base < st.win) {   // room in the window: send the next piece
        const i = st.next++, from = i * st.chunk, piece = app.subarray(from, Math.min(size, from + st.chunk));
        const pk = new Uint8Array(2 + piece.length); pk[0] = i & 255; pk[1] = (i >> 8) & 255; pk.set(piece, 2);
        st.sent = Math.max(st.sent, from + piece.length);
        await send(link.data, pk);
        continue;
      }
      // window full or all sent: wait for an ACK; with none for a while, go back to the last one and send again
      if (!(await wait(T.ack))) { check(); st.next = base; if (++st.goBacks > T.resends) fail('noreply'); }
    }
    const end = new Uint8Array(17); end[0] = OTA_MSG.END; end.set(md5, 1);
    await send(link.ctl, end);
    await until(() => st.ok, T.verify);
  }
  return { note, promise: run(), cancel: () => fail('cancel'), gone: () => fail('gone'), md5, st };
}

// ---- the update screen ----
// From the Board lights sheet: a firmware file that comes with the phone app (build.mjs copies src/firmware/
// zekreet-leds-<version>.bin into www/firmware and sets FW_BUNDLED), or one the climber picks. Then a confirmation, the
// progress (the board lights pause and the screen stays on), and the reconnect that shows the new version.
const OTA = { st: 'idle', pick: null, run: null, err: null, t0: 0, done: 0, size: 0, down: false, before: '', after: '' };
const OTA_RATE = 5000;             // bytes a second, for the estimate before it starts
const otaBusy = () => ['send', 'verify', 'restart'].includes(OTA.st);
const otaSleep = ms => new Promise(r => setTimeout(r, ms));
const OTA_WAIT = { down: 10000, boot: 3000, retry: 3000, tries: 6, info: 3000 };   // the restart, in ms (check.mjs shortens them)

function otaFileError(code) {
  const laser = otaForLaser();
  return { magic: t('That isn’t a firmware file for the controller.'), chip: laser ? t('That firmware is for a different controller. The laser controller is an ESP32; zekreet-leds files are for the LED controller.') : t('That firmware is for a different chip. The controller is an ESP32-S3.'),
    damaged: t('That file is damaged or cut short. Copy it again and try once more.'), big: t('That file is too big for the controller.'),
    notours: laser ? t('That firmware isn’t for the Zekreet laser.') : t('That firmware isn’t for the Zekreet board lights, or is older than 1.1.'), read: t('Couldn’t read that file') }[code] || t('Couldn’t read that file');
}
function otaFailText(code) {
  return { gone: t('The Bluetooth connection dropped.'), noreply: t('The controller stopped answering.'), timeout: t('The controller stopped answering.'),
    md5: t('The firmware got damaged on the way.'), image: t('The controller says this firmware won’t run on it.'), size: t('That file is too big for the controller.'),
    write: t('The controller couldn’t write to its memory.'), begin: t('The controller couldn’t write to its memory.'), cancel: t('You cancelled the update.') }[code]
    || t('Something went wrong talking to the controller.');
}
const otaTime = s => s < 60 ? tp('{n} second|{n} seconds', Math.max(5, Math.ceil(s / 5) * 5)) : tp('{n} minute|{n} minutes', Math.ceil(s / 60));

function sheetOta() {
  const cur = Lights.info ? Lights.info.fw : '?', p = OTA.pick, keep = `<p class="small muted">${t('Keep the phone close to the board and the app open until it finishes.')}</p>`;
  let body = '', foot = `<button class="btn" data-act="closeSheet">${t('Close')}</button>`;
  if (OTA.st === 'send' || OTA.st === 'verify' || OTA.st === 'restart') {
    const pct = OTA.size ? Math.floor(OTA.done * 100 / OTA.size) : 0;
    body = `<p><b>${OTA.st === 'send' ? t('Sending firmware {v}…', { v: p.version }) : OTA.st === 'verify' ? t('Checking the new firmware on the controller…') : t('The controller is restarting with the new firmware…')}</b></p>
    <div class="otabar" dir="ltr"><i id="otaBar" style="width:${OTA.st === 'send' ? pct : 100}%"></i></div>
    <p class="small row" style="justify-content:space-between"><span id="otaPct" dir="ltr">${OTA.st === 'send' ? pct : 100}%</span><span id="otaLeft" class="muted">${otaLeftText()}</span></p>${keep}`;
    foot = OTA.st === 'send' ? `<button class="btn" data-act="otaCancel">${t('Cancel')}</button>` : '';
  } else if (OTA.st === 'done') {
    const same = OTA.after && otaCmp(OTA.after, p.version) === 0;
    body = `<p><b>${!OTA.after ? t('The update is done. Connect again to use the board lights.') : same ? t('Done. The controller now runs firmware {v}.', { v: OTA.after })
      : t('The controller restarted but still runs firmware {v}: the new firmware didn’t start, so it went back to the old one.', { v: OTA.after })}</b></p>`;
    foot = OTA.after ? `<button class="btn primary" data-act="closeSheet">${t('Done')}</button>` : `<button class="btn" data-act="closeSheet">${t('Close')}</button><button class="btn primary" data-act="ledConnect">${t('Connect')}</button>`;
  } else if (OTA.st === 'fail') {
    body = `<p><b>${t('Update stopped')}</b></p><p class="small">${otaFailText(OTA.err)} ${t('Nothing changed: the controller keeps its old firmware.')}</p>`;
    foot += lightsOn() ? `<button class="btn primary" data-act="otaGo">${t('Try again')}</button>` : `<button class="btn primary" data-act="ledConnect">${t('Connect')}</button>`;
  } else if (OTA.st === 'confirm' && p) {
    const c = otaCmp(p.version, cur), mins = Math.max(1, Math.ceil(p.app.length / OTA_RATE / 60));
    body = `<p><b>${t('Send firmware {v} to the controller?', { v: p.version })}</b></p><p class="small">${t('The controller runs firmware {v}.', { v: cur })}
      ${c === 0 ? t('The controller already has this version.') : c < 0 ? t('This is older than the firmware on the controller.') : ''}</p>${keep}
    <p class="small muted">${otaForLaser() ? t('It takes about {time}. The laser stays off while it updates, then the controller restarts.', { time: tp('{n} minute|{n} minutes', mins) }) : t('It takes about {time}. The board shows a blue bar while it updates, then the controller restarts.', { time: tp('{n} minute|{n} minutes', mins) })}</p>
    <p class="small muted">${t('If anything goes wrong, the controller keeps its old firmware.')}</p>`;
    foot = `<button class="btn" data-act="otaBack">${t('Cancel')}</button><button class="btn primary" data-act="otaGo" ${lightsOn() ? '' : 'disabled'}>${t('Start the update')}</button>`;
  } else {   // choose the firmware
    const B = otaBundledFw();
    body = `<p class="small">${t('The controller runs firmware {v}.', { v: cur })}</p>
    ${B ? `<div class="card" style="margin:10px 0"><p class="small">${t('Firmware {v} comes with the app.', { v: B.version })}${otaCmp(B.version, cur) === 0 ? ' ' + t('The controller already has this version.') : ''}</p>
      <button class="btn block" data-act="otaBundled">${t('Use firmware {v}', { v: B.version })}</button></div>` : ''}
    <label class="btn block filebtn">${ICON.down}${t('Choose a firmware file (.bin)')}<input type="file" id="otaFile" accept="${NATIVE ? '.bin,application/octet-stream' : '.bin'}"></label>
    <p class="small muted" style="margin-top:8px">${otaForLaser() ? t('Use the .bin file built for the laser controller, such as zekreet-laser-2.0.0.bin.') : t('Use the .bin file built for the controller, such as zekreet-leds-1.1.0.bin.')}</p>
    ${OTA.err ? `<p class="warn" role="alert">${otaFileError(OTA.err)}</p>` : ''}`;
  }
  openSheet(`<h2>${t('Update the controller')}</h2>${body}<div class="foot">${foot}</div>`, { ota: true, onClose: otaClosed });
}
// the firmware that comes with the phone app for the connected controller (build.mjs), or null
function otaBundledFw() {
  if (otaForLaser()) return typeof FW_BUNDLED_LASER !== 'undefined' ? FW_BUNDLED_LASER : null;
  return typeof FW_BUNDLED !== 'undefined' ? FW_BUNDLED : null;
}
function otaLeftText() {
  if (OTA.st !== 'send' || !OTA.done) return '';
  const secs = (Date.now() - OTA.t0) / 1000; if (secs < 3) return '';
  return t('About {time} left', { time: otaTime((OTA.size - OTA.done) / (OTA.done / secs)) });
}
function otaProgress(done, size) {   // only the bar and the numbers change, so the sheet doesn't jump
  OTA.done = done; OTA.size = size;
  if (!(SH && SH.ota)) return;
  const pct = Math.floor(done * 100 / size), bar = $('#otaBar'), n = $('#otaPct'), left = $('#otaLeft');
  if (bar) bar.style.width = pct + '%'; if (n) n.textContent = pct + '%'; if (left) left.textContent = otaLeftText();
}
function otaClosed() { if (otaBusy()) toast(t('The update goes on. Tap the bulb to see it.')); }
const otaRefresh = () => { if (SH && SH.ota && sheetOpen()) sheetOta(); };

async function otaPickFile(f) {
  if (!f) return;
  let buf; try { buf = new Uint8Array(await f.arrayBuffer()); } catch (e) { OTA.err = 'read'; OTA.st = 'idle'; return sheetOta(); }
  otaUse(await otaCheck(buf));
}
function otaUse(r) {
  if (r.err) { OTA.err = r.err; OTA.st = 'idle'; OTA.pick = null; }
  else { OTA.err = null; OTA.st = 'confirm'; OTA.pick = r; }
  sheetOta();
}

// the link for otaSend: the phone bridge or Web Bluetooth (lights.js LB)
async function otaStart() {
  const p = OTA.pick; if (!p || !lightsOn() || otaBusy()) return;
  OTA.st = 'send'; OTA.err = null; OTA.done = 0; OTA.size = p.app.length; OTA.t0 = Date.now(); OTA.before = Lights.info ? Lights.info.fw : '';
  Lights.next = null;
  if (NATIVE) window.ZK_NATIVE.keepAwake(true);
  sheetOta();
  let run = null;
  try {
    await LB.otaOpen(b => { if (run) run.note(b); });
    await LB.otaFast(true);
    run = OTA.run = otaSend({ ctl: b => LB.otaCtl(b), data: b => LB.otaData(b), maxChunk: LB.otaMax() }, p.app, { progress: otaProgress });
    // the last piece is in: the controller checks the image and answers OK or an error
    const watch = setInterval(() => { if (OTA.st === 'send' && run.st.acked >= OTA.size) { OTA.st = 'verify'; otaRefresh(); } }, 200);
    try { await run.promise; } finally { clearInterval(watch); }
  } catch (e) {
    OTA.run = null;
    if (lightsOn()) { try { await LB.otaCtl(Uint8Array.of(OTA_MSG.ABORT)); } catch (x) { /* gone */ } }
    LB.otaFast(false);
    OTA.st = 'fail'; OTA.err = (e && e.code) || 'error';
    otaEnded(); return;
  }
  OTA.run = null; LB.otaFast(false);
  await otaRestart();
}
// OK: the controller restarts into the new firmware. Wait for it to go, give it time to start, then connect again.
async function otaRestart() {
  OTA.st = 'restart'; OTA.after = ''; otaRefresh();
  for (let w = 0; !OTA.down && w < OTA_WAIT.down; w += 100) await otaSleep(100);
  if (OTA.down) {
    await otaSleep(OTA_WAIT.boot);
    for (let i = 0; i < OTA_WAIT.tries && !lightsOn(); i++) {
      Lights.info = null;
      await lightsConnect({ quiet: true, again: true });
      if (!lightsOn()) await otaSleep(OTA_WAIT.retry);
    }
    for (let w = 0; lightsOn() && !Lights.info && w < OTA_WAIT.info; w += 100) await otaSleep(100);
    OTA.after = lightsOn() && Lights.info ? Lights.info.fw : '';
  }
  OTA.st = 'done'; otaEnded();
}
// the update is over, either way: the screen may sleep again and the board lights show what's on screen
function otaEnded() {
  OTA.down = false;
  if (NATIVE) render();   // render() decides keepAwake again
  if (lightsOn()) { Lights.key = null; lightsUpdate(true); }
  renderLights();
  if (sheetOpen() && SH && SH.ota) sheetOta();
  else if (OTA.st === 'done' && OTA.after) toast(t('Done. The controller now runs firmware {v}.', { v: OTA.after }));
  else if (OTA.st === 'fail' && OTA.err !== 'cancel') toast(t('Update stopped'));
}
// lights.js calls this when the link drops; true = the update handles it (no "disconnected" toast, no retries)
function otaLinkGone() {
  if (OTA.st === 'restart') { OTA.down = true; return true; }
  if (OTA.run) { OTA.run.gone(); return true; }
  return false;
}

const OTA_ACTIONS = {
  otaOpen() { if (!otaBusy()) { OTA.st = 'idle'; OTA.err = null; OTA.pick = null; } sheetOta(); },
  otaBundled() {
    const B = otaBundledFw(); if (!B) return;
    fetch(B.file).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => otaCheck(new Uint8Array(b))).then(otaUse)
      .catch(() => otaUse({ err: 'read' }));
  },
  otaBack() { OTA.st = 'idle'; OTA.pick = null; sheetOta(); },
  otaGo() { otaStart(); },
  otaCancel() { if (OTA.run) OTA.run.cancel(); },
};
