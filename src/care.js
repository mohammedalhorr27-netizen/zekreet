// ================= hold care (app 2.0) =================
// A climber can report a hold that spins, is loose, cracked or missing. Reports live in S.care (storage key 'care',
// in backups): { holdId: { st, note, at, by, fixed } }. A report is open until it's marked fixed (fixed > at), so an
// older backup can't bring back a hold that was fixed since. Problems that use an open report's hold show a warning in
// problem view and wall view; the Board tab lists the reports, outlines those holds and can light them on the board.
const CARE_ST = { spin: N('Spinning'), loose: N('Loose'), crack: N('Cracked or broken'), missing: N('Missing'), other: N('Something else') };
const CARE_LINE = { // one whole sentence per kind, so every language can phrase it its own way
  spin: N('{hold} at {spot} was reported spinning on {date}.'), loose: N('{hold} at {spot} was reported loose on {date}.'),
  crack: N('{hold} at {spot} was reported cracked on {date}.'), missing: N('{hold} at {spot} was reported missing on {date}.'),
  other: N('{hold} at {spot} has a problem reported on {date}.'),
};
const careOpen = r => r && !(r.fixed && r.fixed >= r.at);
const careOf = holdId => careOpen(S.care[holdId]) ? S.care[holdId] : null;
const careHoles = () => ZK.placed.filter(h => careOf(h.hold.id));
function careLine(hole) {
  const r = careOf(hole.hold.id); if (!r) return '';
  return t(CARE_LINE[r.st] || CARE_LINE.other, { hold: hole.hold.id, spot: hole.label, date: fmtDate(new Date(r.at).toISOString().slice(0, 10)) }) + (r.note ? ' ' + r.note : '');
}
// warning for a problem whose holds have open reports (problem view, wall view)
function careWarn(p, mirrored) {
  if (!Object.keys(S.care).length) return '';
  const holes = ZK.parse(mirrored ? ZK.mirrorFrames(p.frames) : p.frames).map(o => o.hole).filter(h => careOf(h.hold.id));
  if (!holes.length) return '';
  return `<p class="carewarn">${ICON.flag}<span>${holes.map(h => esc(careLine(h))).join(' ')}</span></p>`;
}
// the part of the hold card about reports
function careCardHTML(hole) {
  const r = careOf(hole.hold.id);
  if (r) return `<div class="carebox"><p>${ICON.flag}<span><b>${t(CARE_ST[r.st] || CARE_ST.other)}</b> · ${esc(careLine(hole))}${r.by ? ' ' + t('Reported by {name}.', { name: bdi(r.by) }) : ''}</span></p>
    <button class="btn" data-act="careFixed" data-h="${hole.hold.id}">${ICON.check}${t('Fixed')}</button></div>`;
  return `<button class="btn ghost block careask" data-act="careReport" data-hole="${hole.id}">${ICON.flag}${t('Report a problem with this hold')}</button>`;
}
function sheetCare(hole) {
  const st = { hole: hole.id, st: 'spin' };
  openSheet(`<h2>${t('Report {hold}', { hold: hole.hold.id })}</h2><p class="small muted">${t('{name} at {spot}. Everyone on this phone sees the report, and problems that use the hold show a warning until it’s fixed.', { name: esc(holdName(hole.hold)), spot: hole.label })}</p>
  <div class="field"><span>${t('What’s wrong')}</span><div class="chips">${Object.entries(CARE_ST).map(([k, label]) => `<button class="chip" data-act="careSt" data-v="${k}" aria-pressed="${k === st.st}">${t(label)}</button>`).join('')}</div></div>
  <label class="field"><span>${t('Note')}</span><textarea id="careNote" maxlength="300" placeholder="${t('For example: turns when you pull left. Needs a new anti-spin screw.')}"></textarea></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="careSave">${ICON.flag}${t('Report it')}</button></div>`, st);
}
// Board tab: the list of open reports
function careSection() {
  const holes = careHoles().sort((a, b) => S.care[b.hold.id].at - S.care[a.hold.id].at);
  const lightsBtn = holes.length && typeof lightsOn === 'function' && lightsOn() ? `<button class="btn" data-act="careLight">${ICON.bulb}${t('Light them on the board')}</button>` : '';
  return `<h3 class="h2">${t('Hold care')}</h3>
  ${holes.length ? `<ul class="carelist">${holes.map(h => { const r = S.care[h.hold.id]; return `<li><button class="t" data-act="careShow" data-hole="${h.id}"><b>${h.hold.id} · ${h.label}</b><span class="muted small">${joinList([t(CARE_ST[r.st] || CARE_ST.other), fmtDate(new Date(r.at).toISOString().slice(0, 10)), r.note ? esc(r.note) : ''])}</span></button><button class="btn" data-act="careFixed" data-h="${h.hold.id}">${t('Fixed')}</button></li>`; }).join('')}</ul>
    <div class="row wrap" style="margin-top:8px">${lightsBtn}</div>` : `<p class="small muted">${t('No holds reported. If one spins, wobbles or cracks, tap it on the board and report it.')}</p>`}`;
}

const CARE_ACTIONS = {
  careReport(el) { const h = ZK.holeById.get(+el.dataset.hole); if (h) sheetCare(h); },
  careSt(el) { SH.st = el.dataset.v; $$('[data-act="careSt"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === SH.st)); },
  careSave() {
    const hole = ZK.holeById.get(SH.hole); if (!hole) return;
    S.care[hole.hold.id] = { st: SH.st, note: ($('#careNote').value || '').trim().slice(0, 300), at: Date.now(), by: cn(me()) };
    saveExtras(); closeSheet(); render(); toast(t('{hold} reported. Problems that use it now show a warning.', { hold: hole.hold.id }));
  },
  careFixed(el) {
    const r = S.care[el.dataset.h]; if (!r) return;
    r.fixed = Date.now(); saveExtras(); if (sheetOpen()) closeSheet(); render(); toast(t('{hold} marked fixed', { hold: el.dataset.h }));
  },
  careShow(el) { V.bt.sel = +el.dataset.hole; render(); $('#panel').scrollTop = 0; },
  careLight() { // the reported holds in red, until the screen changes what the board shows
    const list = careHoles().map(h => ({ led: h.led, rgb: [255, 0, 0] })); if (!list.length || !lightsOn()) return;
    Lights.key = 'care'; lightsSend(ledShowBytes(list)); toast(tp('{n} hold lit in red|{n} holds lit in red', list.length));
  },
};
