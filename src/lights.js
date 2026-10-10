// ================= board lights: Bluetooth LE to the LED controller (firmware/) =================
// The controller only lights LED numbers. This file decides which LEDs and colours from what is on screen: the problem
// open (mirrored too), wall view and sessions (dimmed while resting), the Set tab, hold search and a hold picked on the
// Board tab. Other screens leave the last problem lit, so you can browse without the board going dark.
// Protocol v1, the same as firmware/src/protocol.h:
//   frame = 0x01, length, checksum (~sum of payload bytes), 0x02, payload, 0x03
//   'S' flags {LED lo, hi, r, g, b}...   show (flags: 1 = first part, 2 = last part)     'C' all off
//   'B' level  brightness 0-255     'O' minutes  idle off, 0 = never     'T' pattern  test     'I'  info, reply 'i' ...
// Firmware updates over Bluetooth (controller firmware 1.1) are in ota.js; LB below carries them too.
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
const Lights = { st: 'off', info: null, key: null, busy: false, next: null, leaving: false, retry: 0, lastList: [] };
const lightsOn = () => Lights.st === 'on';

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
function lightsUpdate(force) {
  if (!lightsOn() || !S.set.ledAuto || otaBusy()) return;   // during a firmware update the board shows its progress
  const tg = lightsTarget(); if (!tg) return;
  const k = (tg.dim ? 'd' : '') + (S.set.cb ? 'c' : '') + tg.list.map(o => o.led + ':' + (o.rgb ? o.rgb.join('.') : o.role)).join(',');
  if (!force && k === Lights.key) return;
  Lights.key = k; Lights.lastList = tg.list;
  const f = tg.dim ? 0.25 : 1;
  lightsSend(ledShowBytes(tg.list.map(o => ({ led: o.led, rgb: (o.rgb || ledRGB(o.role)).map(x => Math.round(x * f)) })))); // o.rgb: a set colour (install mode)
}
function lightsClear() { if (!lightsOn()) return; Lights.key = ''; lightsSend(ledCmd(0x43)); }

// one write at a time; if the screen changes while a write is going, only the newest state is sent next
async function lightsSend(bytes) {
  if (otaBusy()) return;
  if (Lights.busy) { Lights.next = bytes; return; }
  Lights.busy = true;
  try { await LB.write(bytes); } catch (e) { /* a lost link is reported by the disconnect handler */ }
  Lights.busy = false;
  if (Lights.next) { const b = Lights.next; Lights.next = null; lightsSend(b); }
}
// 'i' fwMajor fwMinor countLo countHi brightness idle capAmpsTenths [fwPatch features], inside a frame. Firmware 1.1
// added the last two: the patch number and features bit 0 = it takes updates over Bluetooth (ota.js)
function lightsReply(bytes) {
  if (bytes.length >= 12 && bytes[0] === 1 && bytes[4] === 0x69) {
    const more = bytes[1] >= 10 && bytes.length >= 14;
    Lights.info = { fw: bytes[5] + '.' + bytes[6] + (more ? '.' + bytes[12] : ''), count: bytes[7] | bytes[8] << 8, ota: more && !!(bytes[13] & 1) };
  }
  if (sheetOpen() && SH && SH.lights) sheetLights();
}
const ledSettingsBytes = () => Uint8Array.from([...ledFrame([0x42, Math.round(S.set.ledBright * 2.55)]), ...ledFrame([0x4F, S.set.ledIdle])]);

async function lightsConnect(opt = {}) {
  if (!LB.available() || Lights.st === 'connecting') return;
  Lights.st = 'connecting'; Lights.leaving = false; renderLights();
  try {
    let dev = S.set.ledDev;
    // the phone app reconnects by id; Chrome needs its picker, except straight after a firmware update (opt.again)
    if (opt.pick || !dev || (!LB.nat() && !(opt.again && LB.web))) { dev = await LB.pick(); S.set.ledDev = dev; saveSettings(); }
    await LB.connect(dev.id, lightsGone);
    await LB.notify(lightsReply);
    Lights.st = 'on'; Lights.key = null; Lights.retry = 0;
    await LB.write(Uint8Array.from([...ledSettingsBytes(), ...ledCmd(0x49)]));
    if (!opt.quiet) toast(t('Board lights connected: {name}', { name: iso(dev.name || 'Zekreet LEDs') }));
    renderLights(); lightsUpdate(true);
  } catch (e) {
    Lights.st = 'off'; renderLights();
    const msg = String((e && e.message) || e);
    if (opt.quiet || /cancel/i.test(msg)) return;
    toast(e && e.code === 'off' ? t('Bluetooth is off. Turn it on and try again.') : /no device|not found/i.test(msg) ? t('No board lights found. The controller shows up as Zekreet LEDs when it has power.') : t('Couldn’t reach the board lights. Check the controller has power and is close by.'));
  }
}
// the link dropped: say so, then try again a few times in the background (the phone app only)
function lightsGone() {
  const was = Lights.st; Lights.st = 'off'; Lights.busy = false; Lights.next = null; renderLights();
  if (otaLinkGone()) return;   // a firmware update was running, or the controller is restarting into the new one
  if (Lights.leaving || was !== 'on') return;
  toast(t('Board lights disconnected'));
  if (LB.nat() && S.set.ledDev && Lights.retry < 3) { const wait = [2000, 5000, 10000][Lights.retry++]; setTimeout(() => { if (Lights.st === 'off') lightsConnect({ quiet: true }); }, wait); }
}
async function lightsDisconnect() {
  Lights.leaving = true;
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
  const s = S.set, dev = s.ledDev, on = lightsOn();
  const status = on ? t('Connected to {name}.', { name: bdi(dev && dev.name || 'Zekreet LEDs') }) + (Lights.info ? ' ' + t('Firmware {v}, {n} LEDs.', { v: Lights.info.fw, n: Lights.info.count }) : '')
    : Lights.st === 'connecting' ? t('Connecting…') : dev ? t('Not connected. Last used: {name}.', { name: bdi(dev.name || 'Zekreet LEDs') }) : t('Not connected yet.');
  const idle = [15, 30, 60, 0].map(m => `<option value="${m}"${s.ledIdle === m ? ' selected' : ''}>${m ? tp('{n} minute|{n} minutes', m) : t('Never')}</option>`).join('');
  openSheet(`<h2>${t('Board lights')}</h2><p class="small muted">${status}</p>
  <label class="toggle"><span><b>${t('Change the lights with the app')}</b><p>${t('The board shows what’s on screen: the problem you open (mirrored too), wall view and sessions, the Set tab and hold search.')}</p></span><span class="switch"><input type="checkbox" id="ledAuto" ${s.ledAuto ? 'checked' : ''}><i></i></span></label>
  <label class="field"><span>${t('Brightness')} · <output id="ledBrightOut">${s.ledBright}%</output></span><input type="range" id="ledBright" min="5" max="100" step="5" value="${s.ledBright}"></label>
  <label class="field"><span>${t('Turn off after')}</span><select id="ledIdle">${idle}</select></label>
  <div class="row wrap" style="margin-top:12px">
    <button class="btn" data-act="ledShow" ${on ? '' : 'disabled'}>${t('Show what’s on screen')}</button>
    <button class="btn" data-act="ledTest" ${on ? '' : 'disabled'}>${t('Test lights')}</button>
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
    if (el.id === 'ledIdle') { S.set.ledIdle = +el.value; saveSettings(); if (lightsOn()) lightsSend(ledSettingsBytes()); }
    if (el.id === 'otaFile') otaPickFile(el.files && el.files[0]);   // ota.js
  });
  document.addEventListener('input', e => {
    if (e.target.id !== 'ledBright') return;
    S.set.ledBright = +e.target.value; $('#ledBrightOut').textContent = S.set.ledBright + '%';
    saveSettings(); if (lightsOn()) lightsSend(ledSettingsBytes());
  });
  // the phone app reconnects to the last controller on its own, at start and when it comes back to the front
  if (LB.nat() && S.set.ledDev) {
    setTimeout(() => lightsConnect({ quiet: true }), 600);
    window.ZK_NATIVE.onResume(() => { if (Lights.st === 'off' && S.set.ledDev) lightsConnect({ quiet: true }); });
  }
  Object.assign(A, LIGHT_ACTIONS, OTA_ACTIONS);
}
// tap the bulb: connect when off, otherwise open the Board lights sheet
const LIGHT_ACTIONS = {
  lights() { if (otaBusy()) sheetOta(); else if (Lights.st === 'off') lightsConnect(); else sheetLights(); },
  lightsSheet() { sheetLights(); },
  ledConnect() { lightsConnect(); },
  ledPick() { lightsConnect({ pick: true }); },
  ledDisconnect() { lightsDisconnect(); },
  ledShow() { const was = S.set.ledAuto; S.set.ledAuto = true; lightsUpdate(true); S.set.ledAuto = was; },
  ledTest() { if (lightsOn()) { Lights.key = null; lightsSend(ledCmd(0x54, 0)); } },
  ledOff() { lightsClear(); },
};
