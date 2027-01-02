// ================= board tools: install mode and LED check (app 2.0) =================
// Both live on the Board tab and use the light protocol as it is (lights.js: 'S' show, 'T' test), so no new firmware.
// Install mode steps through the 180 holds in mounting order (bottom row first, left to right, like the install sheet):
// the screen shows the hold, its spot, turn and fixing; the board lights that hole in the hold's face colour. Tapping a
// hole on the screen jumps to it. LED check walks the LEDs in wiring order one at a time (by hand or on its own) and
// shows which hole each should sit under, or lights a whole string of 50 to check its power and data line.
const INSTALL_ORDER = ZK.placed.slice().sort((a, b) => a.y - b.y || a.x - b.x);
const LED_STRING = 50, LED_STRINGS = Math.ceil(ZK.LED_COUNT / LED_STRING);
const hexRGB = h => { const n = parseInt(h.replace('#', ''), 16); return [n >> 16, n >> 8 & 255, n & 255]; };
let ledWalk = 0;

// ---- install mode ----
function installStart(i) { V.ledck = null; V.inst = { i: Math.max(0, Math.min(INSTALL_ORDER.length - 1, i != null ? i : (UI.instAt || 0))) }; V.bt.sel = null; render(true); }
function installGo(i) { if (!V.inst) return; V.inst.i = Math.max(0, Math.min(INSTALL_ORDER.length - 1, i)); UI.instAt = V.inst.i; saveUI(); render(); }
function viewInstall() {
  const i = V.inst.i, hole = INSTALL_ORDER[i], h = hole.hold, F = ZK.FAM[h.fam];
  const row = Math.round(hole.y / 200), inRow = INSTALL_ORDER.filter(x => Math.round(x.y / 200) === row), k = inRow.indexOf(hole) + 1;
  return `<div class="panel-in">
  <div class="pv-nav"><button class="btn ghost" data-act="installEnd">${ICON.left}${t('Board')}</button><span class="spacer"></span><span class="muted small" dir="ltr">${i + 1} / ${INSTALL_ORDER.length}</span></div>
  <p class="eyebrow">${t('Install mode · row {r}, hold {k} of {n} from the left', { r: row, k, n: inRow.length })}</p>
  <div class="instcard card"><div class="row"><span class="swatchbig" style="${famSw(F)}"></span><div><h2 class="ph">${h.id} · ${hole.label}</h2><div class="sub">${esc(holdName(h))} · ${t(F.name)}</div></div></div>
    <dl class="kv" style="margin-top:10px">
      <dt>${t('Position')}</dt><dd>${t('{spot}, {x} mm from the left edge, {y} mm up from the bottom edge', { spot: hole.label, x: hole.x, y: hole.y })}</dd>
      <dt>${t('Turn')}</dt><dd>${t('Grip edge at {clock} ({pull})', { clock: tnum(ZK.clock(h.rot)), pull: lc(t(ZK.pullName(h.rot, h.cls))) })}</dd>
      <dt>${h.screwOn ? t('Fixing') : t('Bolt')}</dt><dd>${fixText(h)}</dd>
      ${h.screwOn ? '' : `<dt>${t('Anti-spin')}</dt><dd>${h.pins ? t('Pins: {n} × 6 × {len} mm countersunk wood screws', { n: h.pins, len: h.pinLen }) : h.screw ? t('5 × {n} mm countersunk wood screw', { n: h.screw }) : t('None, bolt only')}</dd>`}
    </dl></div>
  <div class="instnav"><button class="btn" data-act="installStep" data-d="-1" ${i ? '' : 'disabled'}>${ICON.left}${t('Back')}</button><button class="btn primary" data-act="installStep" data-d="1" ${i < INSTALL_ORDER.length - 1 ? '' : 'disabled'}>${t('Next hold')}${ICON.right}</button></div>
  <p class="small muted">${lightsOn() ? (isLaser() ? t('The laser rings this hole.') : t('The board lights this hole in the hold’s colour.')) : t('Connect the board lights and the board shows each hole as you go.')} ${t('Tap any hole on the board to jump to it.')}</p>
  <label class="field"><span>${t('Jump to a hold')}</span><select id="instJump">${INSTALL_ORDER.map((x, j) => `<option value="${j}"${j === i ? ' selected' : ''}>${x.hold.id} · ${x.label}</option>`).join('')}</select></label>
</div>`;
}

// ---- LED check ----
function ledckStart() { V.inst = null; V.ledck = { n: 0, auto: false, speed: 2, str: null }; V.bt.sel = null; render(true); }
function ledckGo(n) { const c = V.ledck; if (!c) return; c.str = null; c.n = (n + ZK.LED_COUNT) % ZK.LED_COUNT; render(); }
function ledckAuto(on) {
  const c = V.ledck; if (!c) return; c.auto = on; clearInterval(ledWalk);
  if (on) ledWalk = setInterval(() => { if (!V.ledck || !V.ledck.auto) { clearInterval(ledWalk); return; } ledckGo(V.ledck.n + 1); }, 1000 / c.speed);
  render();
}
function viewLedCheck() {
  if (isLaser()) return viewLaserCheck();
  const c = V.ledck, hole = ZK.holeByLed[c.n], on = lightsOn(), s = Math.floor(c.n / LED_STRING);
  return `<div class="panel-in">
  <div class="pv-nav"><button class="btn ghost" data-act="ledckEnd">${ICON.left}${t('Board')}</button></div>
  <p class="eyebrow">${t('LED check')}</p>
  ${on ? '' : `<p class="warn">${t('Connect the board lights to run the check. Until then this shows which hole each LED belongs to.')}</p><button class="btn" data-act="lights">${ICON.bulb}${t('Connect')}</button>`}
  ${c.str != null ? `<div class="instcard card"><h2 class="ph">${t('String {s}', { s: c.str + 1 })}</h2><p class="small">${t('LEDs {a} to {b} are lit dim white. A string that stays dark, or goes dark part way, has a power or data fault at that point.', { a: c.str * LED_STRING + 1, b: Math.min(ZK.LED_COUNT, (c.str + 1) * LED_STRING) })}</p></div>`
    : `<div class="instcard card"><h2 class="ph" dir="ltr">LED ${c.n + 1} / ${ZK.LED_COUNT}</h2>
    <p class="small">${hole.hold ? t('Under {hold} at {spot}. Check the lit LED sits just below that hold.', { hold: hole.hold.id, spot: hole.label }) : t('Under the empty hole {spot}. Check the lit LED sits just below that hole.', { spot: hole.label })}</p>
    <p class="small muted">${joinList([t('string {s}', { s: s + 1 }), c.n % LED_STRING === 0 ? t('power goes in here') : ''])}</p></div>`}
  <div class="instnav"><button class="btn" data-act="ledckStep" data-d="-1">${ICON.left}${t('Back')}</button><button class="btn" data-act="ledckAuto">${c.auto ? t('Stop') : ICON.play + t('Walk on its own')}</button><button class="btn primary" data-act="ledckStep" data-d="1">${t('Next LED')}${ICON.right}</button></div>
  <div class="field"><span>${t('Speed')}</span><div class="seg">${[1, 2, 5].map(v => `<button aria-pressed="${c.speed === v}" data-act="ledckSpeed" data-v="${v}" dir="ltr">${v}/s</button>`).join('')}</div></div>
  <div class="field"><span>${t('Light a whole string')}</span><div class="chips">${Array.from({ length: LED_STRINGS }, (_, k) => `<button class="chip" data-act="ledckString" data-v="${k}" aria-pressed="${c.str === k}">${k + 1}</button>`).join('')}</div></div>
  <div class="row wrap" style="margin-top:12px"><button class="btn" data-act="ledTest" ${on ? '' : 'disabled'}>${t('Sweep test')}</button><button class="btn" data-act="ledckWhite" ${on ? '' : 'disabled'}>${t('All white')}</button><button class="btn" data-act="ledOff" ${on ? '' : 'disabled'}>${t('Lights off')}</button></div>
  <p class="small muted" style="margin-top:8px">${t('All white runs every LED at the power limit. Check the power supply stays cool, then turn the lights off.')}</p>
</div>`;
}
// With the laser (app 2.5) the same walk rings each hole in turn, to check the laser is lined up everywhere; there are
// no strings to check, and "every hole" draws them page by page.
function viewLaserCheck() {
  const c = V.ledck, hole = ZK.holeByLed[c.n];
  return `<div class="panel-in">
  <div class="pv-nav"><button class="btn ghost" data-act="ledckEnd">${ICON.left}${t('Board')}</button></div>
  <p class="eyebrow">${t('Laser check')}</p>
  <div class="instcard card"><h2 class="ph">${hole.label}</h2>
    <p class="small">${t('The laser draws a ring round {spot}. Check the hole sits in the middle of the ring.', { spot: hole.label })}${hole.hold ? ' ' + t('The hold there is {hold}.', { hold: hole.hold.id }) : ''}</p>
    <p class="small muted">${laserReady(S.set.angle) ? '' : t('Nothing is drawn at {a}° until the laser is lined up for that angle.', { a: S.set.angle })}</p></div>
  <div class="instnav"><button class="btn" data-act="ledckStep" data-d="-1">${ICON.left}${t('Back')}</button><button class="btn" data-act="ledckAuto">${c.auto ? t('Stop') : ICON.play + t('Walk on its own')}</button><button class="btn primary" data-act="ledckStep" data-d="1">${t('Next hole')}${ICON.right}</button></div>
  <div class="field"><span>${t('Speed')}</span><div class="seg">${[1, 2, 5].map(v => `<button aria-pressed="${c.speed === v}" data-act="ledckSpeed" data-v="${v}" dir="ltr">${v}/s</button>`).join('')}</div></div>
  <div class="row wrap" style="margin-top:12px"><button class="btn" data-act="ledTest">${t('Test the laser')}</button><button class="btn" data-act="ledckWhite">${t('Every hole')}</button><button class="btn" data-act="ledOff">${t('Lights off')}</button></div>
</div>`;
}
// what the board lights show for these tools (lights.js asks this first on the Board tab)
function toolsLights() {
  if (V.tab !== 'board') return null;
  if (V.inst) { const hole = INSTALL_ORDER[V.inst.i]; return { list: [{ led: hole.led, role: 0, rgb: hexRGB(ZK.FAM[hole.hold.fam].hex) }] }; }
  if (V.ledck) {
    const c = V.ledck;
    if (c.str != null) return { list: Array.from({ length: Math.min(LED_STRING, ZK.LED_COUNT - c.str * LED_STRING) }, (_, k) => ({ led: c.str * LED_STRING + k, role: 0 })), dim: true };
    return { list: [{ led: c.n, role: 0 }] };
  }
  return null;
}
// the board on screen for these tools (app3.js boardState)
function toolsBoard() {
  if (V.inst) { const cur = INSTALL_ORDER[V.inst.i]; const done = new Set(INSTALL_ORDER.slice(0, V.inst.i + 1).map(h => h.id)); return { sel: cur, cls: id => done.has(id) ? '' : ' dim' }; }
  if (V.ledck) { const c = V.ledck; if (c.str != null) return { sel: ZK.holeByLed.slice(c.str * LED_STRING, (c.str + 1) * LED_STRING).filter(Boolean), cls: null }; return { sel: ZK.holeByLed[c.n], cls: null }; }
  return null;
}
function toolsSection() {
  return `<h3 class="h2">${t('Board tools')}</h3>
  <div class="tcards">
    <button class="tcard" data-act="installStart"><span class="num" aria-hidden="true">${ICON.holds}</span><span class="tn">${t('Install mode')}<small dir="ltr">${UI.instAt ? (UI.instAt + 1) + ' / ' + INSTALL_ORDER.length : ''}</small></span><span class="tl">${t('Mount the holds one by one. Each step shows the hold, where it goes and how it turns, and lights its hole on the board.')}</span></button>
    <button class="tcard" data-act="ledckStart"><span class="num" aria-hidden="true">${ICON.bulb}</span>${isLaser() ? `<span class="tn">${t('Laser check')}</span><span class="tl">${t('Walk through all {n} holes to check the laser rings each one in the right place.', { n: ZK.LED_COUNT })}</span>`
      : `<span class="tn">${t('LED check')}</span><span class="tl">${t('Walk through all {n} LEDs to find a dead one or one under the wrong hole, or light a whole string to check its wiring.', { n: ZK.LED_COUNT })}</span>`}</button>
  </div>`;
}

const INSTALL_ACTIONS = {
  installStart() { installStart(); },
  installEnd() { V.inst = null; render(true); lightsClear(); },
  installStep(el) { installGo(V.inst.i + (+el.dataset.d)); },
  ledckStart() { ledckStart(); },
  ledckEnd() { ledckAuto(false); V.ledck = null; render(true); lightsClear(); },
  ledckStep(el) { ledckGo(V.ledck.n + (+el.dataset.d)); },
  ledckAuto() { ledckAuto(!V.ledck.auto); },
  ledckSpeed(el) { V.ledck.speed = +el.dataset.v; if (V.ledck.auto) ledckAuto(true); else render(); },
  ledckString(el) { const c = V.ledck; ledckAuto(false); c.str = c.str === +el.dataset.v ? null : +el.dataset.v; render(); },
  ledckWhite() { if (lightsOn()) { Lights.key = null; lightsSend(ledCmd(0x54, 1), isLaser()); } },
};
