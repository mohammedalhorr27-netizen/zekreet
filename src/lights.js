// ================= board lights: Bluetooth LE to the LED controller (firmware/) =================
// The controller only lights LED numbers. This file decides which LEDs and colours from what is on screen: the problem
// open (mirrored too), wall view and sessions (dimmed while resting), the Set tab, hold search and a hold picked on the
// Board tab. Other screens leave the last problem lit, so you can browse without the board going dark.
// Protocol v1, the same as firmware/src/protocol.h:
//   frame = 0x01, length, checksum (~sum of payload bytes), 0x02, payload, 0x03
//   'S' flags {LED lo, hi, r, g, b}...   show (flags: 1 = first part, 2 = last part)     'C' all off
//   'B' level  brightness 0-255     'O' minutes  idle off, 0 = never     'T' pattern  test     'I'  info, reply 'i' ...
// Firmware updates over Bluetooth (controller firmware 1.1) are in ota.js; LB below carries them too.
// The Zekreet Laser controller (laser/, app 2.5) answers on the same service with the same frames. Its info reply has
// features bit 1 set; then the app sends 'R' (holes with their role, so the laser can draw a shape per role) instead
// of 'S', the board angle ('A'), and the calibration commands ('K') from the Line up the laser sheet. laser/src/laser.h
// has the full list.
const LED_SVC = '6b5a0001-2e1f-4c7a-9d3b-5a454b524545';
const LED_RX = '6b5a0002-2e1f-4c7a-9d3b-5a454b524545';
const LED_TX = '6b5a0003-2e1f-4c7a-9d3b-5a454b524545';
const LED_PER_FRAME = 47;          // 2 + 47 x 5 = 237 bytes, under the 255-byte frame limit

function ledFrame(payload) {
  let sum = 0; for (const b of payload) sum += b;
  return [1, payload.length, (~sum) & 255, 2, ...payload, 3];
}
// the bytes that light exactly these LEDs ([{ led, rgb: [r, g, b] }]); an empty list turns everything off
function ledShowBytes(list) {
  if (!list.length) return Uint8Array.from(ledFrame([0x43]));
  const out = [];
  for (let i = 0; i < list.length; i += LED_PER_FRAME) {
    const part = list.slice(i, i + LED_PER_FRAME), p = [0x53, (i === 0 ? 1 : 0) | (i + LED_PER_FRAME >= list.length ? 2 : 0)];
    for (const o of part) p.push(o.led & 255, o.led >> 8, o.rgb[0], o.rgb[1], o.rgb[2]);
    out.push(...ledFrame(p));
  }
  return Uint8Array.from(out);
}
const ledCmd = (...payload) => Uint8Array.from(ledFrame(payload));

// ---- the laser: 'R' flags {hole lo, hi, code}...; code = 1 start, 2 hand, 3 finish, 4 foot, 5 mark, + 0x80 dashed ----
const LASER_PER_FRAME = 80;        // 2 + 80 x 3 = 242 bytes
const laserCode = (role, dim) => ({ 12: 1, 13: 2, 14: 3, 15: 4 }[role] || 5) | (dim ? 0x80 : 0);
function laserShowBytes(list) {    // [{ led, code }]
  if (!list.length) return Uint8Array.from(ledFrame([0x43]));
  const out = [];
  for (let i = 0; i < list.length; i += LASER_PER_FRAME) {
    const part = list.slice(i, i + LASER_PER_FRAME), p = [0x52, (i === 0 ? 1 : 0) | (i + LASER_PER_FRAME >= list.length ? 2 : 0)];
    for (const o of part) p.push(o.led & 255, o.led >> 8, o.code);
    out.push(...ledFrame(p));
  }
  return Uint8Array.from(out);
}
const s8 = v => Math.max(-127, Math.min(127, Math.round(v))) & 255;
const laserCalBytes = {   // laser.h, 'K'
  start: angle => ledCmd(0x4B, 0, angle), select: i => ledCmd(0x4B, 2, i), fill: () => ledCmd(0x4B, 3), save: () => ledCmd(0x4B, 4),
  stop: () => ledCmd(0x4B, 5), nudge: (i, dx, dy) => ledCmd(0x4B, 7, i, s8(dx), s8(dy)), flip: axis => ledCmd(0x4B, 8, axis),
};
const laserTuneBytes = (id, v) => ledCmd(0x51, id, v & 255, v >> 8);

// ---- the Bluetooth link: the phone app (native.js) or Web Bluetooth in Chrome ----
const LB = {
  web: null,
  nat: () => (NATIVE && window.ZK_NATIVE && window.ZK_NATIVE.ble) || null,
  // Web Bluetooth works in Chrome on a computer or Android, not inside another page (such as claude.ai)
  webOk: () => !!(navigator.bluetooth && window.isSecureContext && window.top === window),
  available() { return !!(this.nat() || this.webOk()); },
  strings: () => ({ scanning: t('Looking for the board lights…'), cancel: t('Cancel'), availableDevices: t('Board lights nearby'), noDeviceFound: t('No board lights found') }),
  async pick() {
    if (this.nat()) return this.nat().pick(LED_SVC, this.strings());
    const d = await navigator.bluetooth.requestDevice({ filters: [{ services: [LED_SVC] }], optionalServices: [OTA_SVC] }); // the update service (ota.js)
    this.web = { d }; return { id: d.id, name: d.name || '' };
  },
  async connect(id, onGone) {
    if (this.nat()) return this.nat().connect(id, onGone);
    const w = this.web; if (!w) throw new Error('pick first');
    w.d.addEventListener('gattserverdisconnected', () => { if (this.web === w) onGone(); }, { once: true });
    w.ota = null;   // the update service's characteristics belong to one connection
    const svc = await (await w.d.gatt.connect()).getPrimaryService(LED_SVC);
    w.rx = await svc.getCharacteristic(LED_RX); w.tx = await svc.getCharacteristic(LED_TX);
  },
  async notify(fn) {
    if (this.nat()) return this.nat().notify(LED_SVC, LED_TX, fn);
    await this.web.tx.startNotifications();
    this.web.tx.addEventListener('characteristicvaluechanged', e => { const v = e.target.value; fn(new Uint8Array(v.buffer, v.byteOffset, v.byteLength)); });
  },
  async write(bytes) {
    if (this.nat()) return this.nat().write(LED_SVC, LED_RX, bytes);
    for (let i = 0; i < bytes.length; i += 20) await this.web.rx.writeValueWithResponse(bytes.slice(i, i + 20));
  },
  async disconnect() {
    if (this.nat()) return this.nat().disconnect();
    const w = this.web; this.web = null;
    if (w && w.d.gatt.connected) w.d.gatt.disconnect();
  },
  // firmware updates (ota.js): notifications from the update service's control characteristic go to fn
  async otaOpen(fn) {
    this.otaNote = fn;
    const relay = b => { if (this.otaNote) this.otaNote(b); };
    if (this.nat()) return this.nat().notify(OTA_SVC, OTA_CTL, relay);
    const w = this.web;
    if (w.ota) return;
    const svc = await w.d.gatt.getPrimaryService(OTA_SVC);
    w.ota = { ctl: await svc.getCharacteristic(OTA_CTL), data: await svc.getCharacteristic(OTA_DATA) };
    w.ota.ctl.addEventListener('characteristicvaluechanged', e => { const v = e.target.value; relay(new Uint8Array(v.buffer, v.byteOffset, v.byteLength)); });
    await w.ota.ctl.startNotifications();
  },
  // every control message fits in 20 bytes and every piece in one packet, so the bridge never splits them
  otaCtl(bytes) { return this.nat() ? this.nat().write(OTA_SVC, OTA_CTL, bytes) : this.web.ota.ctl.writeValueWithResponse(bytes); },
  otaData(bytes) { return this.nat() ? this.nat().write(OTA_SVC, OTA_DATA, bytes) : this.web.ota.data.writeValueWithResponse(bytes); },
  // the biggest piece the app offers: one packet on the phone (MTU - 3, less 2 for the piece number); Web Bluetooth
  // doesn't tell the MTU, so the controller cuts it down to what the connection carries (READY)
  otaMax() { return this.nat() ? this.nat().chunk - 2 : 240; },
  async otaFast(on) { if (this.nat() && this.nat().fast) await this.nat().fast(on).catch(() => {}); },
};

// ---- state ----
const Lights = { st: 'off', info: null, key: null, busy: false, next: null, must: [], leaving: false, retry: 0, lastList: [], rx: [], angleSent: null, cal: null, tune: null };
const lightsOn = () => Lights.st === 'on';
const isLaser = () => !!(Lights.info && Lights.info.laser);
const laserReady = a => isLaser() && !!(Lights.info.calMask & (1 << Math.round(a / 10)));

// role colours as the app draws them (colour-blind set too), stretched to full LED strength
function ledRGB(role) {
  if (!role) return [255, 255, 255];
  const v = getComputedStyle(document.documentElement).getPropertyValue({ 12: '--start', 13: '--hand', 14: '--finish', 15: '--foot' }[role]).trim() || '#ffffff';
  const n = parseInt(v.replace('#', ''), 16), c = [n >> 16, n >> 8 & 255, n & 255], m = Math.max(1, ...c);
  return c.map(x => Math.round(x * 255 / m));
}
// what the screen shows right now, as [{ led, role }] (role 0 = white); null = leave the board as it is
function lightsTarget() {
  const fromFrames = frames => ZK.parse(frames).map(o => ({ led: o.hole.led, role: o.role }));
  const tools = toolsLights(); if (tools) return tools; // install mode, LED check (install.js)
  if (V.hang) return { list: [V.hang.a, V.hang.b].map(id => ({ led: ZK.holeById.get(id).led, role: ZK.ROLE.hand })), dim: V.hang.paused != null || !['hang', 'test'].includes(V.hang.phase) };
  if (V.wall) { const p = getProblem(V.wall.queue[V.wall.idx]); return p ? { list: fromFrames(wallFrames(p)), dim: !!V.timer } : null; }
  if (V.tab === 'climb' && V.pick) return { list: V.f.holds.map(id => ({ led: ZK.holeById.get(id).led, role: 0 })) };
  if (V.tab === 'climb' && V.route === 'problem') { const p = getProblem(V.pid); return p ? { list: fromFrames(V.mirror ? ZK.mirrorFrames(p.frames) : p.frames) } : null; }
  if (V.tab === 'set') return { list: [...V.edit.roles].map(([id, role]) => ({ led: ZK.holeById.get(id).led, role })) };
  if (V.tab === 'board' && V.bt.sel) return { list: [{ led: ZK.holeById.get(V.bt.sel).led, role: 0 }] };
  return null;
}
// called after every render and when a rest starts or ends
// App 2.5: the phone app connects on its own. Once it has connected to a controller (or the owner tapped the bulb),
// it reconnects at start, on resume and whenever a route is on screen and the link is down, at most every 20 s, so
// opening a problem is enough to light the board. "Connect on its own" in Board lights turns this off.
const LIGHTS_RETRY_MS = 20000;
function lightsAuto() {
  if (!LB.nat() || !S.set.ledAuto || S.set.ledAutoConnect === false || !S.set.ledDev || otaBusy()) return;
  if (Lights.st !== 'off' || Date.now() - (Lights.tried || 0) < LIGHTS_RETRY_MS) return;
  if (!lightsTarget()) return;
  lightsConnect({ quiet: true, search: Lights.failed >= 2 });   // the id stopped working twice: look for it again
}
function lightsUpdate(force) {
  if (!lightsOn()) return lightsAuto();
  if (otaBusy()) return;   // during a firmware update the board shows its progress
  const laser = isLaser();
  if (laser && Lights.angleSent !== S.set.angle) { Lights.angleSent = S.set.angle; lightsSend(ledCmd(0x41, S.set.angle), true); laserAngleNote(); }
  if (!S.set.ledAuto || Lights.cal) return;   // lining up the laser: the crosses stay on the board
  const tg = lightsTarget(); if (!tg) return;
  const k = (laser ? 'L' : '') + (tg.dim ? 'd' : '') + (S.set.cb ? 'c' : '') + tg.list.map(o => o.led + ':' + (o.rgb ? o.rgb.join('.') : o.role)).join(',');
  if (!force && k === Lights.key) return;
  Lights.key = k; Lights.lastList = tg.list;
  if (laser) return lightsSend(laserShowBytes(tg.list.map(o => ({ led: o.led, code: laserCode(o.rgb ? 0 : o.role, tg.dim) }))));
  const f = tg.dim ? 0.25 : 1;
  lightsSend(ledShowBytes(tg.list.map(o => ({ led: o.led, rgb: (o.rgb || ledRGB(o.role)).map(x => Math.round(x * f)) })))); // o.rgb: a set colour (install mode)
}
function lightsClear() { if (!lightsOn()) return; Lights.key = ''; lightsSend(ledCmd(0x43)); }

// one write at a time; if the screen changes while a write is going, only the newest state is sent next. Commands
// that must all arrive (`must`: the board angle, calibration, settings) queue up and go first, in order.
async function lightsSend(bytes, must) {
  if (otaBusy()) return;
  if (must) Lights.must.push(bytes); else Lights.next = bytes;
  if (Lights.busy) return;
  Lights.busy = true;
  while (lightsOn() && (Lights.must.length || Lights.next)) {
    let b;
    if (Lights.must.length) b = Lights.must.shift(); else { b = Lights.next; Lights.next = null; }
    try { await LB.write(b); } catch (e) { /* a lost link is reported by the disconnect handler */ }
  }
  Lights.busy = false;
}
// Notifications carry frames; a long one (the laser's calibration reply) may come in pieces, so bytes are collected
// until a whole frame with a good checksum is there.
function lightsReply(bytes) {
  const r = Lights.rx; for (const b of bytes) r.push(b);
  if (r.length > 1024) r.length = 0;
  for (;;) {
    const s = r.indexOf(1); if (s < 0) { r.length = 0; break; }
    if (s) r.splice(0, s);
    if (r.length < 4) break;
    const n = r[1]; if (r.length < n + 5) break;
    let sum = 0; for (let i = 4; i < 4 + n; i++) sum += r[i];
    if (r[3] !== 2 || r[n + 4] !== 3 || ((~sum) & 255) !== r[2]) { r.shift(); continue; }
    lightsMsg(r.slice(4, 4 + n)); r.splice(0, n + 5);
  }
  if (sheetOpen() && SH && SH.lights) sheetLights();
}
// 'i' fwMajor fwMinor countLo countHi brightness idle capAmpsTenths [fwPatch features [calMask angle]]. Firmware 1.1
// added the patch number and features (bit 0 = updates over Bluetooth, ota.js); the laser sets bit 1 and adds which
// angles are lined up (bit k = k x 10 degrees) and the angle it has.
// 'k' result angle calMask sel {u lo, hi, v lo, hi} x 9: the laser's calibration (result 1 saved, 2 refused, 3 stopped).
// 'q' 8 x u16: the laser's tuning (laser.h, Tune).
function lightsMsg(p) {
  if (p[0] === 0x69 && p.length >= 8) {
    const more = p.length >= 10, was = isLaser();
    Lights.info = { fw: p[1] + '.' + p[2] + (more ? '.' + p[8] : ''), count: p[3] | p[4] << 8, ota: more && !!(p[9] & 1), laser: more && !!(p[9] & 2),
      calMask: p.length >= 12 ? p[10] : 0, angle: p.length >= 12 ? p[11] : null };
    if (Lights.info.laser && !was) { Lights.angleSent = null; Lights.key = null; lightsUpdate(true); laserAngleNote(); }
  } else if (p[0] === 0x6B && p.length >= 41) {
    if (Lights.info) Lights.info.calMask = p[3];
    const c = Lights.cal; if (!c) return;
    c.sel = p[4];
    if (p[1] === 1) { Lights.cal = null; c.saved = true; closeSheet(); toast(t('Saved. The laser is lined up for {a}°.', { a: p[2] })); sheetLights(); Lights.key = null; lightsUpdate(true); }
    else if (p[1] === 2) { c.msg = t('Those crosses don’t keep the board’s shape: two may be swapped, or one is far off. Check them and save again.'); laserCalPaint(); }
    else laserCalPaint();
  } else if (p[0] === 0x71 && p.length >= 17) {
    const v = i => p[1 + i * 2] | p[2 + i * 2] << 8;
    Lights.tune = { pps: v(0), radius: v(1), spacing: v(2), jumpStep: v(3), settle: v(4), corner: v(5), shift: v(6), maxPoints: v(7) };
    if (Lights.cal) laserTunePaint();
  }
}
// the board's angle has no calibration yet: say so once per angle and connection
function laserAngleNote() {
  if (!isLaser() || laserReady(S.set.angle) || Lights.noted === S.set.angle) return;
  Lights.noted = S.set.angle;
  toast(t('The laser isn’t lined up for {a}° yet. Line it up in Board lights.', { a: S.set.angle }));
}
const ledSettingsBytes = () => Uint8Array.from([...ledFrame([0x42, Math.round(S.set.ledBright * 2.55)]), ...ledFrame([0x4F, S.set.ledIdle])]);

async function lightsConnect(opt = {}) {
  if (!LB.available() || Lights.st === 'connecting') return;
  Lights.st = 'connecting'; Lights.leaving = false; Lights.tried = Date.now(); renderLights();
  try {
    let dev = S.set.ledDev;
    // App 2.5: the phone app finds the nearest controller by itself (a Zekreet Laser first), no list to choose from.
    // It reconnects by id after that; "Choose a controller" (opt.pick) still shows the list.
    if (!opt.pick && LB.nat() && LB.nat().find && (!dev || opt.search)) {
      const found = await LB.nat().find(LED_SVC);
      if (found) { dev = found; S.set.ledDev = dev; saveSettings(); }
      else if (opt.quiet) throw new Error('not found');
      else dev = null;
    }
    // Chrome needs its picker, except straight after a firmware update (opt.again)
    if (opt.pick || !dev || (!LB.nat() && !(opt.again && LB.web))) { dev = await LB.pick(); S.set.ledDev = dev; saveSettings(); }
    await LB.connect(dev.id, lightsGone);
    await LB.notify(lightsReply);
    Lights.st = 'on'; Lights.key = null; Lights.retry = 0; Lights.failed = 0; Lights.rx = []; Lights.angleSent = null; Lights.noted = null; Lights.must = [];
    await LB.write(Uint8Array.from([...ledSettingsBytes(), ...ledCmd(0x49)]));
    if (!opt.quiet) toast(t('Board lights connected: {name}', { name: iso(dev.name || 'Zekreet LEDs') }));
    renderLights(); lightsUpdate(true);
  } catch (e) {
    Lights.st = 'off'; Lights.failed = (Lights.failed || 0) + 1; renderLights();
    const msg = String((e && e.message) || e);
    if (opt.quiet || /cancel/i.test(msg)) return;
    toast(e && e.code === 'off' ? t('Bluetooth is off. Turn it on and try again.') : /no device|not found/i.test(msg) ? t('No board lights found. The controller shows up as Zekreet LEDs when it has power.') : t('Couldn’t reach the board lights. Check the controller has power and is close by.'));
  }
}
// the link dropped: say so, then try again a few times in the background (the phone app only)
function lightsGone() {
  const was = Lights.st; Lights.st = 'off'; Lights.busy = false; Lights.next = null; Lights.must = []; renderLights();
  if (Lights.cal) { Lights.cal = null; if (sheetOpen() && SH && SH.laserCal) closeSheet(); }
  if (otaLinkGone()) return;   // a firmware update was running, or the controller is restarting into the new one
  if (Lights.leaving || was !== 'on') return;
  toast(t('Board lights disconnected'));
  if (LB.nat() && S.set.ledDev && Lights.retry < 3) { const wait = [2000, 5000, 10000][Lights.retry++]; setTimeout(() => { if (Lights.st === 'off') lightsConnect({ quiet: true }); }, wait); }
}
async function lightsDisconnect() {
  Lights.leaving = true; Lights.tried = Date.now() + 10 * 60000;   // tapped Disconnect: no reconnecting on its own for 10 minutes
  if (lightsOn()) { try { await LB.write(ledCmd(0x43)); } catch (e) { /* already gone */ } }
  await LB.disconnect(); Lights.st = 'off'; renderLights();
}

// ---- top bar button and the Board lights sheet ----
function renderLights() {
  const b = $('#lightsBtn'); if (!b) return;
  b.hidden = !LB.available();
  b.dataset.s = Lights.st;
  const label = { off: t('Board lights: off'), connecting: t('Board lights: connecting'), on: t('Board lights: on') }[Lights.st];
  b.setAttribute('aria-label', label); b.title = label;
  if (sheetOpen() && SH && SH.lights) sheetLights();
  else if (sheetOpen() && SH && SH.ota && !otaBusy()) sheetOta();   // ota.js: Connect from a failed update enables Try again
}
function sheetLights() {
  const s = S.set, dev = s.ledDev, on = lightsOn(), laser = on && isLaser();
  const status = on ? t('Connected to {name}.', { name: bdi(dev && dev.name || 'Zekreet LEDs') }) + (Lights.info ? ' ' + (laser ? t('Laser firmware {v}.', { v: Lights.info.fw }) : t('Firmware {v}, {n} LEDs.', { v: Lights.info.fw, n: Lights.info.count })) : '')
    : Lights.st === 'connecting' ? t('Connecting…') : dev ? t('Not connected. Last used: {name}.', { name: bdi(dev.name || 'Zekreet LEDs') }) : t('Not connected yet.');
  const idle = [15, 30, 60, 0].map(m => `<option value="${m}"${s.ledIdle === m ? ' selected' : ''}>${m ? tp('{n} minute|{n} minutes', m) : t('Never')}</option>`).join('');
  openSheet(`<h2>${t('Board lights')}</h2><p class="small muted">${status}</p>
  ${LB.nat() ? `<label class="toggle"><span><b>${t('Connect on its own')}</b><p>${t('When the app opens, or a problem is on screen, it connects to the board by itself and shows the route.')}</p></span><span class="switch"><input type="checkbox" id="ledAutoConnect" ${s.ledAutoConnect !== false ? 'checked' : ''}><i></i></span></label>` : ''}
  <label class="toggle"><span><b>${t('Change the lights with the app')}</b><p>${t('The board shows what’s on screen: the problem you open (mirrored too), wall view and sessions, the Set tab and hold search.')}</p></span><span class="switch"><input type="checkbox" id="ledAuto" ${s.ledAuto ? 'checked' : ''}><i></i></span></label>
  ${laser ? laserSection() : `<label class="field"><span>${t('Brightness')} · <output id="ledBrightOut">${s.ledBright}%</output></span><input type="range" id="ledBright" min="5" max="100" step="5" value="${s.ledBright}"></label>`}
  <label class="field"><span>${t('Turn off after')}</span><select id="ledIdle">${idle}</select></label>
  <div class="row wrap" style="margin-top:12px">
    <button class="btn" data-act="ledShow" ${on ? '' : 'disabled'}>${t('Show what’s on screen')}</button>
    <button class="btn" data-act="ledTest" ${on ? '' : 'disabled'}>${laser ? t('Test the laser') : t('Test lights')}</button>
    <button class="btn" data-act="ledOff" ${on ? '' : 'disabled'}>${t('Lights off')}</button>
  </div>
  ${on && Lights.info ? (Lights.info.ota ? `<button class="btn block" style="margin-top:12px" data-act="otaOpen">${ICON.down}${t('Update the controller')}</button>`
    : `<p class="small muted" style="margin-top:12px">${t('Firmware {v} can’t be updated from the app. Put firmware 1.1 or newer on the controller over USB once; after that, updates come through the app.', { v: Lights.info.fw })}</p>`) : ''}
  <div class="foot">${on ? `<button class="btn" data-act="ledDisconnect">${t('Disconnect')}</button>` : `<button class="btn" data-act="ledPick">${t('Choose a controller')}</button>`}<button class="btn primary" data-act="${on ? 'closeSheet' : 'ledConnect'}" ${Lights.st === 'connecting' ? 'disabled' : ''}>${on ? t('Done') : t('Connect')}</button></div>`, { lights: true });
}
function initLights() {
  const b = $('#lightsBtn'); if (!b) return;
  b.innerHTML = ICON.bulb;
  renderLights();
  document.addEventListener('change', e => {
    const el = e.target;
    if (el.id === 'ledAuto') { S.set.ledAuto = el.checked; saveSettings(); if (el.checked) lightsUpdate(true); }
    if (el.id === 'ledAutoConnect') { S.set.ledAutoConnect = el.checked; saveSettings(); if (el.checked) { Lights.tried = 0; lightsUpdate(true); } }
    if (el.id === 'ledIdle') { S.set.ledIdle = +el.value; saveSettings(); if (lightsOn()) lightsSend(ledSettingsBytes()); }
    if (el.id === 'otaFile') otaPickFile(el.files && el.files[0]);   // ota.js
  });
  document.addEventListener('input', e => {
    if (e.target.id !== 'ledBright') return;
    S.set.ledBright = +e.target.value; $('#ledBrightOut').textContent = S.set.ledBright + '%';
    saveSettings(); if (lightsOn()) lightsSend(ledSettingsBytes());
  });
  // the phone app reconnects to the last controller on its own, at start and when it comes back to the front
  if (LB.nat() && S.set.ledDev && S.set.ledAutoConnect !== false) {
    setTimeout(() => lightsConnect({ quiet: true }), 600);
    window.ZK_NATIVE.onResume(() => { if (Lights.st === 'off' && S.set.ledDev && S.set.ledAutoConnect !== false) lightsConnect({ quiet: true }); else if (lightsOn()) lightsUpdate(true); });
  }
  document.addEventListener('change', e => {
    const el = e.target; if (!el.classList || !el.classList.contains('lztune') || !lightsOn()) return;
    const v = +el.value; if (Lights.tune) Lights.tune[el.dataset.key] = v;
    const o = $('#lzOut' + el.dataset.id); if (o) o.textContent = v;
    lightsSend(laserTuneBytes(+el.dataset.id, v), true);
  });
  Object.assign(A, LIGHT_ACTIONS, LASER_ACTIONS, OTA_ACTIONS);
}
// ---- the laser: calibration per board angle ----
function laserSection() {
  const m = Lights.info.calMask || 0, done = [0, 10, 20, 30, 40].filter(a => m & (1 << (a / 10)));
  return `<div class="card" style="margin:10px 0">
    <p class="small">${done.length ? t('Lined up for: {list}.', { list: done.map(a => a + '°').join(', ') }) : t('The laser isn’t lined up yet.')}</p>
    ${laserReady(S.set.angle) ? '' : `<p class="warn">${t('Nothing is drawn at {a}° until the laser is lined up for that angle.', { a: S.set.angle })}</p>`}
    <button class="btn block" data-act="laserCal">${t('Line up the laser for {a}°', { a: S.set.angle })}</button></div>`;
}
const LASER_REF = ['A1', 'G1', 'M1', 'A10', 'G10', 'M10', 'A19', 'G19', 'M19'];   // laser.h calRef(): bottom row first
function laserCalStart() {
  if (!lightsOn() || !isLaser()) return;
  Lights.cal = { angle: S.set.angle, sel: 0, step: 4, done: new Set(), msg: '' };
  lightsSend(laserCalBytes.start(S.set.angle), true);
  lightsSend(ledCmd(0x51, 0xFF), true);   // 'Q' 0xFF: read the tuning
  sheetLaserCal();
}
function sheetLaserCal() {
  const c = Lights.cal; if (!c) return;
  const cell = i => `<button class="lzpt" data-act="laserSel" data-v="${i}" aria-pressed="${c.sel === i}">${LASER_REF[i]}</button>`;
  const arrow = (x, y, ic, label) => `<button class="btn lzarrow" data-act="laserNudge" data-x="${x}" data-y="${y}" aria-label="${label}">${ic}</button>`;
  const T = Lights.tune || { radius: 80, settle: 6, shift: 1 };
  const slider = (id, key, min, max, step, label, help) => `<label class="field"><span>${label} · <output id="lzOut${id}" dir="ltr">${T[key]}</output></span>
    <input type="range" class="lztune" data-id="${id}" data-key="${key}" min="${min}" max="${max}" step="${step}" value="${T[key]}"><small class="muted">${help}</small></label>`;
  openSheet(`<h2>${t('Line up the laser for {a}°', { a: c.angle })}</h2>
  <p class="small">${t('Set the board to {a}° first. The laser draws a cross on nine holes. Move each cross onto the middle of its hole with the arrows; the one you are moving flashes.', { a: c.angle })}</p>
  <div class="lzgrid" dir="ltr">${[6, 7, 8, 3, 4, 5, 0, 1, 2].map(cell).join('')}</div>
  <div class="lzpad" dir="ltr"><span></span>${arrow(0, 1, '↑', t('Move up'))}<span></span>${arrow(-1, 0, '←', t('Move left'))}${arrow(1, 0, '→', t('Move right'))}${arrow(0, -1, '↓', t('Move down'))}</div>
  <div class="seg full" style="margin-top:8px"><button aria-pressed="${c.step === 4}" data-act="laserStep" data-v="4">${t('Small steps')}</button><button aria-pressed="${c.step === 40}" data-act="laserStep" data-v="40">${t('Big steps')}</button></div>
  <p class="small muted" style="margin-top:10px">${t('Quick way: line up the four corners, then fill in the five crosses between them and check those.')}</p>
  <button class="btn block" data-act="laserFill">${t('Fill in the middle crosses from the corners')}</button>
  <p class="small muted" style="margin-top:10px">${t('If the crosses are the board flipped over (A1 on the right, or at the top), swap them:')}</p>
  <div class="row wrap"><button class="btn" data-act="laserFlip" data-v="0">${t('Swap left and right')}</button><button class="btn" data-act="laserFlip" data-v="1">${t('Swap top and bottom')}</button></div>
  <details style="margin-top:12px"><summary>${t('Fine tuning')}</summary>
    ${slider(1, 'radius', 50, 120, 5, t('Ring size (mm)'), t('Rings go round the hold. Make them bigger if they cut across holds.'))}
    ${slider(4, 'settle', 0, 30, 1, t('Lines between holds'), t('Raise this if faint lines join the holds.'))}
    ${slider(6, 'shift', 0, 8, 1, t('Laser timing'), t('Change this if rings have a gap or a tail.'))}
  </details>
  <p class="warn" id="lzMsg" role="alert" ${c.msg ? '' : 'hidden'}>${c.msg}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="laserSave">${t('Save')}</button></div>`, { laserCal: true, onClose: laserCalClosed });
}
// replies change the sheet in place, so it doesn't jump back to the top while you move a cross
function laserCalPaint() {
  const c = Lights.cal; if (!c || !(SH && SH.laserCal)) return;
  document.querySelectorAll('.lzpt').forEach(b => { const i = +b.dataset.v; b.setAttribute('aria-pressed', String(c.sel === i)); b.classList.toggle('done', c.done.has(i)); });
  const m = $('#lzMsg'); if (m) { m.hidden = !c.msg; m.textContent = c.msg || ''; }
}
function laserTunePaint() {
  if (!(SH && SH.laserCal) || !Lights.tune) return;
  document.querySelectorAll('.lztune').forEach(el => { el.value = Lights.tune[el.dataset.key]; const o = $('#lzOut' + el.dataset.id); if (o) o.textContent = el.value; });
}
function laserCalClosed() {
  if (!Lights.cal) return;
  Lights.cal = null;
  if (lightsOn()) { lightsSend(laserCalBytes.stop(), true); Lights.key = null; lightsUpdate(true); }
}
const LASER_ACTIONS = {
  laserCal() { laserCalStart(); },
  laserSel(el) { const c = Lights.cal; if (!c) return; c.sel = +el.dataset.v; lightsSend(laserCalBytes.select(c.sel), true); laserCalPaint(); },
  laserNudge(el) {
    const c = Lights.cal; if (!c) return;
    c.done.add(c.sel); c.msg = '';
    lightsSend(laserCalBytes.nudge(c.sel, +el.dataset.x * c.step, +el.dataset.y * c.step), true); laserCalPaint();
  },
  laserStep(el) { const c = Lights.cal; if (!c) return; c.step = +el.dataset.v; document.querySelectorAll('[data-act="laserStep"]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.v === c.step))); },
  laserFill() { if (Lights.cal) lightsSend(laserCalBytes.fill(), true); },
  laserFlip(el) { if (Lights.cal) lightsSend(laserCalBytes.flip(+el.dataset.v), true); },
  laserSave() { if (Lights.cal) lightsSend(laserCalBytes.save(), true); },
};

// tap the bulb: connect when off, otherwise open the Board lights sheet
const LIGHT_ACTIONS = {
  lights() { if (otaBusy()) sheetOta(); else if (Lights.st === 'off') lightsConnect(); else sheetLights(); },
  lightsSheet() { sheetLights(); },
  ledConnect() { lightsConnect(); },
  ledPick() { lightsConnect({ pick: true }); },
  ledDisconnect() { lightsDisconnect(); },
  ledShow() { const was = S.set.ledAuto; S.set.ledAuto = true; lightsUpdate(true); S.set.ledAuto = was; },
  ledTest() { if (lightsOn()) { Lights.key = null; lightsSend(ledCmd(0x54, 0), isLaser()); } },
  ledOff() { lightsClear(); },
};
