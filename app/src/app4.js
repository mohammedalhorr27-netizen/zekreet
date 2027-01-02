// ================= set =================
const editFrames = () => ZK.encode([...V.edit.roles].map(([id, role]) => ({ hole: ZK.holeById.get(id), role }))
  .sort((a, b) => a.role - b.role || a.hole.y - b.hole.y));
function loadEditor(frames, meta, id) {
  V.edit.roles = new Map(ZK.parse(frames).map(o => [o.hole.id, o.role]));
  V.edit.undo = []; V.edit.meta = meta || null; V.edit.id = id || null;
}
function cycleRole(hole) {
  const R = V.edit.roles, id = hole.id, cur = R.get(id) || 0;
  const seq = hole.hold.foot ? [0, 15] : [0, 12, 13, 14, 15];
  const n = role => [...R.values()].filter(v => v === role).length;
  V.edit.undo.push(editFrames()); if (V.edit.undo.length > 60) V.edit.undo.shift();
  let k = seq.indexOf(cur);
  for (let step = 1; step <= seq.length; step++) {
    const nx = seq[(k + step) % seq.length];
    if ((nx === 12 || nx === 14) && n(nx) >= 2) continue;
    if (nx) R.set(id, nx); else R.delete(id);
    break;
  }
}
function viewSet() {
  const frames = editFrames(), m = V.edit.meta || {};
  const angle = m.angle != null ? m.angle : S.set.angle, feet = m.feet || 'follow';
  const est = ZK.estimate(frames, angle, S.set.height * 10, feet);
  const c = roleCounts(ZK.parse(frames));
  const editing = V.edit.id ? getProblem(V.edit.id) : null;
  return `<div class="panel-in">
  <div class="estline"><span class="g gnum">${est.grade == null ? '–' : 'V' + est.grade}</span>
    <p><b>${t('Estimated at {a}° for your height.', { a: angle })}</b>${est.notes.length ? '<br>' + esc(notesText(est.notes)) : ''}</p></div>
  <p class="small muted" style="margin-top:6px">${countText(c)}${editing ? DOT() + t('Editing {name}.', { name: bdi(pname(editing)) }) : m.auto ? DOT() + t('Auto-set draft.') : ''}</p>
  <div class="tools">
    <button class="btn" data-act="undo" ${V.edit.undo.length ? '' : 'disabled'}>${ICON.undo}${t('Undo')}</button>
    <button class="btn" data-act="clearEdit" ${V.edit.roles.size || editing ? '' : 'disabled'}>${ICON.clear}${t('Clear')}</button>
    <button class="btn" data-act="mirrorEdit" ${V.edit.roles.size ? '' : 'disabled'}>${ICON.mirror}${t('Mirror')}</button>
    <button class="btn" data-act="autoNew">${ICON.wand}${t('Auto-set')}</button>
    <button class="btn primary" data-act="saveEdit" ${V.edit.roles.size ? '' : 'disabled'}>${ICON.save}${t('Save')}</button>
  </div>
  ${legendHTML()}
  <p class="warn">${t('Tap a hold to cycle it through start, hand, finish, foot and off. A problem has one or two starts and one or two finishes. The holds in rows 1–3 make the best feet.')}</p>
</div>`;
}

// ================= board tab =================
const holdName = h => h.kind ? h.name : tnum(h.name);          // "Edge 19": the shape's name in the current language (Set 04's names are proper names: "West Bay Jug")
const famSw = f => `background:linear-gradient(${f.hex} 58%, ${f.base} 58%)`; // family swatch: face colour over base colour
const fixText = h => ZK.SET.unrated && h.bolt ? t('M10 × {len} mm bolt. Washer and torque are not approved yet.', { len: h.bolt })
  : h.screwOn ? t('Screw-on: {n} × 5 × {len} mm countersunk wood screws, no bolt', { n: h.screwOn, len: h.screwLen })
  : h.torque ? t('M10 × {len} button head with a pressed-in DIN 9021 washer, {nm} Nm', { len: h.bolt, nm: h.torque })
  : h.washer === 30 ? t('M10 × {len} socket cap with DIN 9021 washer (30 mm), 4 Nm max', { len: h.bolt })
  : t('M10 × {len} socket cap with DIN 125 washer, 4 Nm max', { len: h.bolt });
const lc = s => LANG === 'en' ? s.toLowerCase() : s;         // lower-case mid-sentence words in English only (German nouns keep their capital)
function holdCard(hole) {
  const h = hole.hold, F = ZK.FAM[h.fam], mh = ZK.holeById.get(hole.mirror), kind = lc(t(ZK.CLASS[h.cls]));
  const uses = allProblems().filter(p => ZK.parse(p.frames).some(o => o.hole.id === hole.id)).length;
  const mine = holdStats(me().id).get(hole.id) || { sent: 0, open: 0 };
  const at = [0, 10, 20, 30, 40].map(a => `<div class="${a === S.set.angle ? 'on' : ''}"><b>${fmtG(h.foot ? ZK.footGrade(h, a) : ZK.handGrade(h, a))}</b>${a}°</div>`).join('');
  return `<div class="card holdcard">
  <div class="row"><span class="swatchbig" style="${famSw(F)}"></span><div><h3>${esc(holdName(h))}</h3><div class="sub">${h.foot ? t('{hold}, {kind}, a foothold only', { hold: h.id, kind }) : t('{hold}, {kind}, set grade V{g} at 0°', { hold: h.id, kind, g: h.g })}</div></div><span class="spacer"></span><button class="btn ghost" data-act="closeHold" aria-label="${t('Close')}">${ICON.close}</button></div>
  ${holdPic(h.shape || h.id) ? `<div class="holdpics"><figure>${holdPicHTML(h, 'face', h.rot)}<figcaption>${t('On the board')}</figcaption></figure><figure>${holdPicHTML(h, 'three')}<figcaption>${t('From above the grip')}</figcaption></figure></div>` : ''}
  ${careCardHTML(hole)}
  <p class="small" style="margin-bottom:6px">${h.foot ? t('Foot difficulty by board angle') : t('Hand difficulty by board angle')}${h.low && !h.foot ? t('. ') + t('It sits in the foot band, so it’s mostly a foothold.') : ''}</p>
  <div class="angles">${at}</div>
  <dl class="kv" style="margin-top:12px">
    <dt>${t('Position')}</dt><dd>${t('{spot}, {x} mm from the left edge, {y} mm up from the bottom edge', { spot: hole.label, x: hole.x, y: hole.y })}</dd>
    <dt>${t('Turn')}</dt><dd>${t('Grip edge at {clock} ({pull})', { clock: tnum(ZK.clock(h.rot)), pull: lc(t(ZK.pullName(h.rot, h.cls))) })}</dd>
    <dt>${t('Mirror')}</dt><dd>${t('{hold} at {spot}', { hold: mh.hold.id, spot: mh.label })}</dd>
    <dt>${t('Board light')}</dt><dd>${hole.free ? t('Lit with the nearest hole, {spot}', { spot: ZK.holeByLed[hole.led].label }) : t('LED {n}, {d} mm below the T-nut', { n: hole.led + 1, d: hole.y - hole.ledY })}</dd>
    <dt>${esc(cn(me()))}</dt><dd>${mine.sent || mine.open ? (mine.open ? t('In {a} of your sent problems and {b} you haven’t sent yet', { a: mine.sent, b: mine.open }) : t('In {a} of your sent problems', { a: mine.sent })) : t('Not in anything you’ve logged yet')}</dd>
    ${h.copies === 1 ? `<dt>${t('Number')}</dt><dd>${t('Number {n} is engraved on its back, with an up arrow.', { n: h.num })}</dd>` : h.shape ? `<dt>${t('Shape')}</dt><dd>${t('{code}, one of {n} alike on the board. The code is on its back.', { code: h.shape, n: h.copies })}</dd>` : ''}
    <dt>${t('Grip')}</dt><dd>${esc(tnum(h.note))}</dd>
    <dt>${t('Size')}</dt><dd>${t('{a} × {b} mm, {c} mm off the wall', { a: h.dims[0], b: h.dims[1], c: h.dims[2] })}</dd>
    <dt>${h.screwOn ? t('Fixing') : t('Bolt')}</dt><dd>${fixText(h)}</dd>
    ${h.screwOn ? '' : `<dt>${t('Anti-spin')}</dt><dd>${h.pins ? t('Pins: {n} × 6 × {len} mm countersunk wood screws', { n: h.pins, len: h.pinLen }) : h.screw ? t('5 × {n} mm countersunk wood screw', { n: h.screw }) : t('None, bolt only')}</dd>`}
    <dt>${t('Print')}</dt><dd>${ZK.SET.unrated ? t('ASA, about {mass} g by estimate. Print settings are not approved yet.', { mass: h.mass }) : t('ASA, {spec}% infill, 6 walls, base down, about {mass} g', { spec: h.spec, mass: h.mass })}</dd>
  </dl>
  <p class="blurb"><b>${esc(t(F.name))}.</b> ${esc(t(F.blurb))}</p>
  <button class="btn block" style="margin-top:12px" data-act="holdProblems" data-h="${hole.id}" ${uses ? '' : 'disabled'}>${uses ? tp('See {n} problem using it|See {n} problems using it', uses) : t('No problems use it yet')}</button>
</div>`;
}
// Set 09 (app 2.7): a hold set that hasn't been load-tested says so wherever the holds are introduced
const UNRATED_LINE = N('Set 09 is a design prototype. Don’t mount or climb on these holds until they have passed strength tests. All grades are estimates.');
const unratedNote = () => ZK.SET.unrated ? `<div class="carewarn" role="note">${ICON.flag}<span><b>${t('Not tested for climbing yet')}</b><br>${t(UNRATED_LINE)}</span></div>` : '';
function viewBoardTab() {
  const b = V.bt;
  const famChips = Object.entries(ZK.FAM).map(([k, f]) => `<button class="chip" aria-pressed="${b.fams.has(k)}" data-act="btFam" data-k="${k}"><span class="sw" style="${famSw(f)}"></span>${t(f.name)}</button>`).join('');
  const gChips = [0, 1, 2, 3, 4].map(g => `<button class="chip" aria-pressed="${b.grades.has(g)}" data-act="btGrade" data-g="${g}">V${g}</button>`).join('');
  const shown = ZK.placed.filter(h => b.fams.has(h.hold.fam) && b.grades.has(h.hold.g)).length;
  const st = b.color === 'mine' ? holdStats(me().id) : null, mx = st ? Math.max(0, ...[...st.values()].map(s => s[b.mine])) : 0;
  const scale = b.color === 'mine' ? `<div class="seg" style="margin-bottom:8px"><button aria-pressed="${b.mine === 'sent'}" data-act="btMine" data-v="sent">${t('In your sends')}</button><button aria-pressed="${b.mine === 'open'}" data-act="btMine" data-v="open">${t('Not sent yet')}</button></div>
      ${mx ? `<div class="heatScale"><span class="mono small">1</span><i></i><span class="mono small">${mx}</span></div><p class="small muted" style="margin-top:4px">${b.mine === 'sent' ? t('Darker holds are in more of the problems you’ve sent. Faded holds aren’t in any yet.') : t('Darker holds are in more of the problems you’ve tried and not sent yet: the holds that stop you.')}</p>`
        : `<p class="small muted">${b.mine === 'sent' ? t('Send a few problems and the holds you use show up here.') : t('No unsent problems in your logbook. Nice.')}</p>`}`
    : b.color === 'grade' ? `<div class="gradeScale">${GRADE_COL.map((c, g) => `<i style="background:${c}"></i>V${g}`).join(' ')}</div>`
    : b.color === 'angle' ? `<div class="gradeScale"><i style="background:#3E9B5B"></i>${t('easy')} <i style="background:#2F7FC9"></i>V1 <i style="background:#E0B12F"></i>V2–3 <i style="background:#E0772F"></i>V4 <i style="background:#C23A4B"></i>V5–6 <i style="background:#6D2A7A"></i>V7+</div>` : '';
  const clsRows = Object.entries(ZK.CLASS).filter(([k]) => ZK.holds.some(h => h.cls === k)).map(([k, name]) => { const hs = ZK.holds.filter(h => h.cls === k), gs = [...new Set(hs.map(h => h.g))], low = hs.filter(h => h.low).length;
    return `<tr><td>${t(name)}</td><td>${k === 'foot' ? '—' : 'V' + Math.min(...gs) + (gs.length > 1 ? '–V' + Math.max(...gs) : '')}</td><td>${hs.length}</td><td>${low || ''}</td></tr>`; }).join('');
  return `<div class="panel-in">
  ${b.sel ? holdCard(ZK.holeById.get(b.sel)) + '<div style="height:14px"></div>' : ''}
  <p class="eyebrow">${t('{set} · {n} holds', { set: ZK.SET.name, n: ZK.holds.length })}</p><h1 class="h1">${t('Zekreet board')}</h1>
  <p class="muted small" style="margin-top:4px">${t('Tap any hold to see where it goes and how to fix it.')} ${t('{n} of {total} holds shown.', { n: shown, total: ZK.holds.length })}</p>
  ${unratedNote()}
  ${careSection()}
  <h3 class="h2">${t('Colour holds by')}</h3>
  <div class="seg full"><button aria-pressed="${b.color === 'family'}" data-act="btColor" data-v="family">${t('Family')}</button><button aria-pressed="${b.color === 'grade'}" data-act="btColor" data-v="grade">${t('Set grade')}</button><button aria-pressed="${b.color === 'angle'}" data-act="btColor" data-v="angle">${t('At {a}°', { a: S.set.angle })}</button><button aria-pressed="${b.color === 'mine'}" data-act="btColor" data-v="mine">${t('Yours')}</button></div>
  <div style="margin-top:8px">${scale}</div>
  <h3 class="h2">${t('Show families')}</h3><div class="chips">${famChips}</div>
  <h3 class="h2">${t('Show set grades')}</h3><div class="chips">${gChips}</div>
  <h3 class="h2">${t('Hold pictures')}</h3>
  <p class="small muted">${t('Drawn from the print files in the family colours, and filtered like the board. Tap one to open its card.')}</p>
  ${b.gal ? `<div class="gallery">${ZK.placed.filter(h => b.fams.has(h.hold.fam) && b.grades.has(h.hold.g)).sort((x, y) => x.hold.id < y.hold.id ? -1 : 1)
    .map(hole => `<button class="gpic${hole.id === b.sel ? ' on' : ''}" data-act="btPick" data-h="${hole.id}" aria-label="${hole.hold.id}, ${esc(holdName(hole.hold))}">${holdPicHTML(hole.hold, 'face')}<span><b>${hole.hold.id}</b>V${hole.hold.g}</span></button>`).join('')}</div>` : ''}
  <button class="btn" style="margin-top:10px" data-act="btGal">${b.gal ? t('Hide the pictures') : t('Show the pictures')}</button>
  <label class="toggle"><span><b>${t('Hole labels')}</b><p>${t('Grid names like G10 under each hold. Zoom in to read them.')}</p></span><span class="switch"><input type="checkbox" data-set="labels" ${S.set.labels ? 'checked' : ''}><i></i></span></label>
  <h3 class="h2">${t('Board specification')}</h3>
  <div class="card spec"><dl class="kv">
    <dt>${t('Face')}</dt><dd>${t('2.44 m wide, 3.66 m long up the slope, 18 mm birch ply')}</dd>
    <dt>${t('Angle')}</dt><dd>${t('0–40° adjustable. Hold grades are rated at 0°.')}</dd>
    <dt>${t('Main grid')}</dt><dd>${t('11 columns (B–L) × 18 rows at 200 mm, 198 M10 T-nuts. Column B sits 220 mm from the side edges and row 1 sits 145 mm from the bottom.')}</dd>
    <dt>${t('Offset grid')}</dt><dd>${t('10 × 17 T-nuts in the centre of each square, 170 more, all free. Screw-on holds sit at their own measured spots.')}</dd>
    <dt>${ZK.SET.name}</dt><dd>${t('{n} holds: {a} bolt-on hand holds in rows 3–18, {b} screw-on micro crimps, and {c} foot chips and smear pads. Each hold’s number is engraved on its back.', { n: ZK.holds.length, a: ZK.holds.filter(h => !h.foot && h.bolt).length, b: ZK.holds.filter(h => !h.foot && !h.bolt).length, c: ZK.holds.filter(h => h.foot).length })}</dd>
    <dt>${t('Mirror line')}</dt><dd>${t('Column G. Every hold has a partner of the same type and grade on the other side, turned the opposite way. The holds on column G are symmetric.')}</dd>
    <dt>${t('Layout')}</dt><dd>${t('Hand holds of every type are spread over the whole board. Six big finish jugs are on row 18 and two on row 15. Most feet are near the bottom, with some higher up for later in a climb.')}</dd>
  </dl>
  <table style="margin-top:12px"><tr><th>${t('Type')}</th><th>${t('Grades')}</th><th>${t('Holds')}</th><th>${t('Foot band')}</th></tr>${clsRows}</table></div>
  ${toolsSection()}
  <h3 class="h2">${t('Install files')}</h3>
  <p class="small muted">${t('A row per hold with its grid spot, millimetre position, turn, bolt and screw. The drill map lists all 368 T-nut positions.')} ${t('The LED drill map gives all 368 LED holes in wiring order, with the points where power goes in.')}</p>
  <div class="row wrap" style="margin-top:10px"><button class="btn" data-act="dlInstall">${ICON.down}${t('Install sheet (CSV)')}</button><button class="btn" data-act="dlDrill">${ICON.down}${t('Drill map (CSV)')}</button><button class="btn" data-act="dlLeds">${ICON.down}${t('LED drill map (CSV)')}</button></div>
</div>`;
}
function installCSV() {
  const rows = [['hole', 'x_mm_from_left', 'y_mm_from_bottom', 'hold_id', 'hold_name', 'family', 'type', 'set_grade', 'grade_by_angle', 'grip_edge_clock', 'turn_deg_clockwise', 'pull', 'fixing', 'anti_spin_screw', 'mirror_hold', 'mirror_hole']];
  for (const hole of ZK.placed.slice().sort((a, b) => a.y - b.y || a.x - b.x)) {
    const h = hole.hold, m = ZK.holeById.get(hole.mirror);
    const fix = ZK.SET.unrated ? (h.bolt ? `M10x${h.bolt}; washer and torque NOT APPROVED` : `screw-on, ${h.screwOn}x 5x${h.screwLen}; NOT APPROVED`) : h.screwOn ? `screw-on, ${h.screwOn}x 5x${h.screwLen} countersunk wood screws; keep them clear of the T-nut holes` : h.torque ? `M10x${h.bolt} button head + pressed-in DIN 9021 washer, ${h.torque} Nm` : `M10x${h.bolt} + ${h.washer === 30 ? 'DIN 9021 (30 mm)' : 'DIN 125'} washer, 4 Nm max`;
    rows.push([hole.label, hole.x, hole.y, h.id, h.name, ZK.FAM[h.fam].name, ZK.CLASS[h.cls], 'V' + h.g, (h.gc || []).map(g => g == null ? '-' : 'V' + Math.max(0, g)).join('/'), ZK.clock(h.rot), h.rot, ZK.pullName(h.rot, h.cls), fix, h.screwOn ? 'none' : h.pins ? h.pins + 'x 6x' + h.pinLen + ' countersunk pins' : h.screw ? '5x' + h.screw + ' countersunk' : 'none', m.hold.id, m.label]);
  }
  return rows.map(r => r.map(v => /[",]/.test(String(v)) ? '"' + String(v).replace(/"/g, '""') + '"' : v).join(',')).join('\n') + '\n';
}
// one row per LED in wiring order: strings of 50 (8 on the 2.44 m board, the last one 18), power fed at the start of each (see tools/holds/leds.py)
function ledCSV() {
  const rows = [['led_number', 'string', 'hole', 'grid', 'led_x_mm_from_left', 'led_y_mm_from_bottom', 'mm_below_tnut', 'hold_id', 'power_feed_here']];
  ZK.holeByLed.forEach((h, i) => rows.push([i + 1, Math.floor(i / 50) + 1, h.label, h.main ? 'main' : 'offset', h.ledX, h.ledY, h.y - h.ledY, h.hold ? h.hold.id : '', i % 50 === 0 ? 'yes' : '']));
  return rows.map(r => r.join(',')).join('\n') + '\n';
}
function drillCSV() {
  const rows = [['hole', 'grid', 'x_mm_from_left', 'y_mm_from_bottom', 'set01_hold']];
  for (const h of ZK.holes.slice().sort((a, b) => a.y - b.y || a.x - b.x)) rows.push([h.label, h.main ? 'main' : 'offset', h.x, h.y, h.hold ? h.hold.id : '']);
  return rows.map(r => r.join(',')).join('\n') + '\n';
}

// ================= more =================
// the brand palette from the Zekreet Board deck: each colour with cream and black
const PAL_PREVIEW = {
  maroon: ['#8A1538', '#F4ECDE', '#1A0D10'], army: ['#4B5320', '#F4ECDE', '#1A0D10'], olive: ['#6B5A36', '#F4ECDE', '#1A0D10'],
  grey: ['#8C8A85', '#F4ECDE', '#1A0D10'], black: ['#1A0D10', '#E8D5B0', '#F4ECDE'], white: ['#FFFFFF', '#1A0D10', '#8A1538'],
};
const PAL_NAME = { maroon: N('Maroon'), army: N('Army green'), olive: N('Olive brown'), grey: N('Stone gray'), black: N('Black'), white: N('White') };
const APP_VERSION = '2.7';
function viewMore() {
  const s = S.set, fixedMode = s.palette === 'black' || s.palette === 'white';
  const pal = Object.keys(PAL_NAME).map(k => `<button aria-pressed="${s.palette === k}" data-act="palette" data-k="${k}"><span class="sws">${PAL_PREVIEW[k].map(c => `<i style="background:${c}"></i>`).join('')}</span>${t(PAL_NAME[k])}</button>`).join('');
  const syncText = S.cloud === 'cloud' ? t('Your problems and logbook are saved to your Claude account and appear on any device where you open this app. Anyone you share the app with inside your organization sees the problems, but never your logbook.')
    : S.cloud === 'readonly' ? t('You can climb and log problems, but this account can’t change the shared problem list. New problems stay on this device.')
    : S.cloud === 'connecting' ? t('Connecting to your account…')
    : NATIVE ? t('Everything is saved on this phone. Download a backup now and then: it opens the share sheet, so you can keep the file in Files, Drive or a chat with yourself.')
    : t('Everything is saved in this browser only. Download a backup now and then so nothing is lost.');
  const modeName = { auto: N('Match device'), light: N('Light'), dark: N('Dark') };
  const langOpts = `<option value="auto"${s.lang === 'auto' ? ' selected' : ''}>${t('Automatic (same as the device)')}</option>` + LANGS.map(l => `<option value="${l.c}"${s.lang === l.c ? ' selected' : ''}>${l.name}</option>`).join('');
  return `<div class="panel-in">
  <p class="eyebrow">${esc(cn(me()))} · ${deg(S.set.angle)}</p><h1 class="h1">${t('Settings')}</h1>
  <h3 class="h2">Language · اللغة</h3>
  <label class="field" style="margin-top:0"><span class="sr">Language</span><select data-set="lang" aria-label="Language · اللغة">${langOpts}</select></label>
  <h3 class="h2">${t('Colours')}</h3>
  <div class="pal">${pal}</div>
  <div class="seg full" style="margin-top:10px">${['auto', 'light', 'dark'].map(m => `<button aria-pressed="${s.mode === m}" data-act="mode" data-v="${m}" ${fixedMode ? 'disabled' : ''}>${t(modeName[m])}</button>`).join('')}</div>
  ${fixedMode ? `<p class="small muted" style="margin-top:6px">${t('{name} has a single look, so light and dark don’t apply.', { name: t(PAL_NAME[s.palette]) })}</p>` : ''}
  <label class="toggle"><span><b>${t('Colour-blind safe markers')}</b><p>${t('Swaps the start, hand, finish and foot colours for a palette most colour-blind people can tell apart. Starts and finishes also carry S and F badges.')}</p></span><span class="switch"><input type="checkbox" data-set="cb" ${s.cb ? 'checked' : ''}><i></i></span></label>
  <label class="toggle"><span><b>${t('Fade other holds')}</b><p>${t('When you open a problem, holds that aren’t in it are faded out.')}</p></span><span class="switch"><input type="checkbox" data-set="dim" ${s.dim ? 'checked' : ''}><i></i></span></label>
  ${LB.available() ? `<h3 class="h2">${t('Board lights')}</h3>
  <p class="small muted">${lightsOn() ? t('Connected to {name}.', { name: bdi(S.set.ledDev && S.set.ledDev.name || 'Zekreet LEDs') }) : t('The LED controller behind the board connects over Bluetooth. The lights then follow whatever problem is on screen.')}</p>
  <button class="btn" style="margin-top:10px" data-act="lightsSheet">${ICON.bulb}${t('Board lights')}</button>` : ''}
  <h3 class="h2">${t('Climbers')}</h3>
  <p class="small muted">${t('Each climber has their own logbook, projects, sessions and height. Problems and lists are shared. Switch climber with the round button at the top.')}</p>
  <ul class="climbers">${S.climbers.map(c => `<li><span class="avatar${c.id === me().id ? ' on' : ''}">${esc(initials(cn(c)))}</span><span class="t"><b>${esc(cn(c))}</b><span class="muted small">${joinList([t('{h} cm', { h: c.height }), c.id === me().id ? t('climbing now') : ''])}</span></span>${c.id === me().id ? '' : `<button class="btn" data-act="useClimber" data-id="${c.id}">${t('Switch')}</button>`}</li>`).join('')}</ul>
  <button class="btn" style="margin-top:10px" data-act="addClimber">${ICON.plus}${t('Add a climber')}</button>
  <h3 class="h2">${esc(cn(me()))}</h3>
  <label class="field"><span>${t('Name, also used as the setter name on problems you save')}</span><input type="text" data-set="name" value="${esc(isMeDefault(me()) ? '' : me().name)}" placeholder="${t('Your name')}" maxlength="40"></label>
  <label class="field"><span>${t('Height in cm, for reach in grade estimates and the auto-setter')}</span><input type="number" data-set="height" value="${s.height}" min="100" max="215" step="1" inputmode="numeric"></label>
  ${S.climbers.length > 1 && me().id !== S.climbers[0].id ? `<button class="btn danger" data-act="removeClimber">${ICON.clear}${t('Remove {name}', { name: esc(cn(me())) })}</button>` : ''}
  <h3 class="h2">${t('Sessions')}</h3>
  <label class="toggle"><span><b>${t('Timer sound')}</b><p>${t('A short beep when a rest ends, on top of the vibration. Handy with the phone on the mat.')}</p></span><span class="switch"><input type="checkbox" data-set="sound" ${s.sound ? 'checked' : ''}><i></i></span></label>
  ${remindSettings()}
  <h3 class="h2">${t('Saving')}</h3>
  <p class="small">${syncText}</p>
  ${backupSettings()}
  <div class="row wrap" style="margin-top:10px"><button class="btn" data-act="dlBackup">${ICON.down}${t('Download backup')}</button><button class="btn" data-act="bkRestore">${ICON.undo}${t('Restore a backup')}</button><button class="btn" data-act="import">${ICON.copy}${t('Import')}</button></div>
  ${groupSettings()}
  <h3 class="h2">${t('Share with a friend')}</h3>
  <p class="small muted">${t('Send the problems you set and your lists to a friend with their own board app, as one file. Your logbook stays on this phone. They open it with Import, which adds what they don’t have yet.')}</p>
  <button class="btn" style="margin-top:10px" data-act="shareMine">${ICON.share}${t('Share my problems')}</button>
  <div class="about"><svg class="logo" aria-hidden="true"><use href="#zk-logo"/></svg><div><div class="wm"><b>Zekreet</b><i>Board</i></div><div class="ar" lang="ar" dir="rtl">زكريت بورد</div><p class="eyebrow" style="margin-top:6px">${t('{set} · app {v} · made in Qatar', { set: ZK.SET.name, v: APP_VERSION })}</p></div></div>
  <h3 class="h2">${t('Help')}</h3>
  <p class="small muted">${ERRLOG.list.length ? tp('The app noted {n} problem. If something isn’t working, copy this report and send it with a short note.|The app noted {n} problems. If something isn’t working, copy this report and send it with a short note.', ERRLOG.list.length) : t('If something isn’t working, copy this report and send it with a short note. It lists the app version and phone, never your logbook.')}</p>
  <div class="row wrap" style="margin-top:10px"><button class="btn" data-act="copyReport">${ICON.copy}${t('Copy a report')}</button><button class="btn" data-act="showTour">${ICON.play}${t('Show the tour again')}</button><button class="btn" data-act="showNews">${ICON.star}${t('What’s new')}</button></div>
  <h3 class="h2">${t('About the grades')}</h3>
  <p class="small muted">${t('Every hold has a grade curve from its design file: the grade at 0°, 20° and 40°, rated at 0°. Between those angles the app takes the in-between grade. Problem estimates add move length for your height and whether there’s a foot below each move. Treat them as a starting point and log the grade it felt.')}</p>
</div>`;
}
