// ================= first run, what's new, help (app 2.0) =================

// ---- a report to send when something isn't working: versions, phone, counts and the error log; no names or logbook ----
function diagReport() {
  const entries = [...S.logs.values()].reduce((a, l) => a + l.entries.length, 0), m = bkMeta();
  const lines = [
    `Zekreet board ${APP_VERSION} (${NATIVE ? window.ZK_NATIVE.platform : 'web'}), ${ZK.SET.id}`,
    navigator.userAgent,
    `Screen ${innerWidth}x${innerHeight} @${devicePixelRatio}, language ${LANG}, board ${S.set.angle}°, palette ${S.set.palette}/${S.set.mode}`,
    `Climbers ${S.climbers.length}, problems ${S.mine.size}, logbook ${entries}, sessions ${S.sessions.length}, plans ${Object.keys(S.plans).length}, lists ${S.lists.length}`,
    `Lights ${typeof Lights !== 'undefined' ? Lights.st + (Lights.info ? ' fw ' + Lights.info.fw + ' ' + Lights.info.count + ' LEDs' : '') : '-'}, auto ${S.set.ledAuto}`,
    groupReport(),
    `Backup: auto ${S.set.autoBackup !== false}, last ${m.at ? new Date(m.at).toISOString() : 'never'} ${m.where || ''}, error ${m.err ? new Date(m.err).toISOString() : 'none'}, shared ${m.shared ? new Date(m.shared).toISOString() : 'never'}`,
    `Errors (${ERRLOG.list.length}):`,
    ...ERRLOG.list.slice().reverse().map(e => `${e.at} [${e.where}] ${e.msg}${e.stack ? ' :: ' + e.stack : ''}`),
  ];
  return lines.join('\n');
}

// ---- the first-run tour: a few sheets, then the app (S.set.onboarded) ----
// A new install gets it once; someone updating from 1.x already has data, so they get "What's new" instead.
const NEWS_VERSION = '2.5';
function startFlow() {
  if (S.set.onboarded) { if (S.set.seenNews !== NEWS_VERSION && hasData()) setTimeout(() => { if (!sheetOpen()) sheetNews(); }, 700); return; }
  if (hasData()) { S.set.onboarded = true; saveSettings(); setTimeout(() => { if (!sheetOpen()) sheetNews(); }, 700); return; }
  if (window.claude) return; // the claude.ai page: shared with others, no tour
  setTimeout(() => { if (!sheetOpen()) sheetTour(1); }, 400);
}
const TOUR_STEPS = 5;
function tourFoot(step, next) {
  return `<div class="tourdots" aria-hidden="true">${Array.from({ length: TOUR_STEPS }, (_, i) => `<i class="${i + 1 === step ? 'on' : ''}"></i>`).join('')}</div>
  <div class="foot">${step > 1 ? `<button class="btn" data-act="tourGo" data-v="${step - 1}">${ICON.left}${t('Back')}</button>` : `<button class="btn" data-act="tourDone">${t('Skip')}</button>`}<button class="btn primary" data-act="${step === TOUR_STEPS ? 'tourDone' : 'tourGo'}" data-v="${step + 1}">${next || t('Next')}${step === TOUR_STEPS ? '' : ICON.right}</button></div>`;
}
function sheetTour(step) {
  const s = S.set, c = me();
  let body = '';
  if (step === 1) {
    const langOpts = `<option value="auto"${s.lang === 'auto' ? ' selected' : ''}>${t('Automatic (same as the device)')}</option>` + LANGS.map(l => `<option value="${l.c}"${s.lang === l.c ? ' selected' : ''}>${l.name}</option>`).join('');
    body = `<div class="tourlogo"><svg class="logo" aria-hidden="true"><use href="#zk-logo"/></svg><div class="wm"><b>Zekreet</b><i>Board</i></div><div class="ar" lang="ar" dir="rtl">زكريت بورد</div></div>
    <h2>${t('Welcome to your board')}</h2><p class="small">${t('Problems on your own holds, training that adapts to you, and the board lights. A minute of setup and you’re climbing.')}</p>
    <label class="field"><span>Language · اللغة</span><select id="tourLang" aria-label="Language · اللغة">${langOpts}</select></label>
    <p class="small" style="margin-top:12px">${t('Used Zekreet before?')} <button class="linkbtn" data-act="bkRestore">${t('Restore a backup')}</button></p>`;
  } else if (step === 2) {
    body = `<p class="eyebrow">${t('Step {i} of {n}', { i: 2, n: TOUR_STEPS })}</p><h2>${t('About you')}</h2><p class="small muted">${t('Your height sets the reach in grade estimates and the auto-setter. Your name goes on problems you set.')}</p>
    <label class="field"><span>${t('Name')}</span><input type="text" id="tourName" value="${esc(isMeDefault(c) ? '' : c.name)}" placeholder="${t('Your name')}" maxlength="40"></label>
    <label class="field"><span>${t('Height in cm')}</span><input type="number" id="tourHeight" value="${s.height}" min="100" max="215" step="1" inputmode="numeric"></label>
    <p class="small muted">${t('More people climbing on this phone? Add them later with the round button at the top.')}</p>`;
  } else if (step === 3) {
    body = `<p class="eyebrow">${t('Step {i} of {n}', { i: 3, n: TOUR_STEPS })}</p><h2>${t('Your board and your level')}</h2>
    <div class="field"><span>${t('Board angle')}</span><div class="anglegrid">${ANGLES.map(a => `<button data-act="tourAngle" data-v="${a}" aria-pressed="${a === s.angle}">${a}°</button>`).join('')}</div></div>
    <label class="field"><span>${t('The hardest grade you climb now')}</span><select id="tourLevel"><option value="auto"${c.level == null ? ' selected' : ''}>${t('Not sure: start at V2 and learn from my climbs')}</option>${GRADES.slice(0, 13).map(g => `<option value="${g}"${c.level === g ? ' selected' : ''}>V${g} (${ZK.fontLabel(g)})</option>`).join('')}</select></label>
    <p class="small muted">${t('Sessions, drills and hangs all start from your level. It moves up on its own as you send harder problems.')}</p>`;
  } else if (step === 4) {
    const lightsOk = typeof LB !== 'undefined' && LB.available();
    body = `<p class="eyebrow">${t('Step {i} of {n}', { i: 4, n: TOUR_STEPS })}</p><h2>${t('Lights and reminders')}</h2>
    ${lightsOk ? `<h3 class="h2">${t('Board lights')}</h3><p class="small">${lightsOn() ? t('Connected. The board shows what’s on screen.') : t('If the LED controller is wired up and has power, connect it now. The board then lights every problem you open. You can do this later with the bulb at the top.')}</p>${lightsOn() ? '' : `<button class="btn" style="margin-top:8px" data-act="lights">${ICON.bulb}${t('Connect the lights')}</button>`}` : ''}
    ${canRemind() ? `<h3 class="h2">${t('Reminders')}</h3><label class="toggle"><span><b>${t('Remind me on training days')}</b><p>${t('A notification on your training days. Change the days and time in Settings.')}</p></span><span class="switch"><input type="checkbox" id="remindOn" ${s.remind ? 'checked' : ''}><i></i></span></label>` : ''}
    ${!lightsOk && !canRemind() ? `<p class="small">${t('The phone app can light the board over Bluetooth and remind you on training days. In this browser, those stay off.')}</p>` : ''}`;
  } else {
    const row = (ic, name, line) => `<li><span class="tic">${ICON[ic]}</span><span><b>${t(name)}</b><span class="small muted">${t(line)}</span></span></li>`;
    body = `<p class="eyebrow">${t('Step {i} of {n}', { i: 5, n: TOUR_STEPS })}</p><h2>${t('Find your way around')}</h2>
    <ul class="tourtabs">${row('climb', N('Climb'), N('Every problem on your board. Open one to see it, log it, or climb it in wall view from the mat.'))}
    ${row('train', N('Train'), N('Today’s session at the top. Plans, technique drills, finger strength and ladders below.'))}
    ${row('set', N('Set'), N('Tap holds to make your own problem, or let the auto-setter make one.'))}
    ${row('progress', N('Progress'), N('Your grades, sessions and finger load over time.'))}
    ${row('board', N('Board'), N('Every hold: where it goes, how it’s fixed, and tools to install them and check the lights.'))}</ul>`;
  }
  openSheet(body + tourFoot(step, step === TOUR_STEPS ? t('Start climbing') : ''), { tour: step });
}
function tourSave() { // what the open step changed
  const n = $('#tourName'), h = $('#tourHeight'), lv = $('#tourLevel');
  if (n) { S.set.name = n.value.trim().slice(0, 40); me().name = S.set.name || 'Me'; }
  if (h) { S.set.height = Math.max(100, Math.min(215, Math.round(+h.value) || 175)); me().height = S.set.height; }
  if (lv) { if (lv.value === 'auto') delete me().level; else me().level = +lv.value; }
  if (n || h || lv) { saveSettings(); saveExtras(); }
}

// ---- what's new, once after an update ----
function sheetNews() {
  const row = (ic, title, line) => `<li><span class="tic">${ICON[ic]}</span><span><b>${t(title)}</b><span class="small muted">${t(line)}</span></span></li>`;
  S.set.seenNews = NEWS_VERSION; saveSettings();
  openSheet(`<p class="eyebrow">${t('Zekreet board {v}', { v: APP_VERSION })}</p><h2>${t('What’s new')}</h2>
  <ul class="tourtabs">${row('bulb', N('The laser'), N('The board lights can now be the Zekreet Laser: two rings for a start, one for a hand, a square for the finish and a triangle for a foot. Line it up once for each angle in Board lights.'))}
  ${row('holds', N('Set 01 v10 holds'), N('A kit of 25 shapes in place of 226 one-off holds: less than half the plastic, one bolt size and one screw size. Every copy of a shape is the same, and the code on its back names it.'))}
  ${row('wand', N('Grades from dimensions'), N('Each shape’s grade is worked out from its measured grip: lip depth, incut and radius, pinch flare, sloper angle. A hold’s colour is its grade with the board upright.'))}
  ${row('climb', N('500 new problems'), N('Set on the new layout, 100 at each of 0°, 10°, 20°, 30° and 40°. Problems from the older layout are hidden and kept in your backups.'))}
  ${groupsOn() ? row('cloud', N('Sync between phones'), N('Start a board group on one phone and join it on the others. Problems, logbooks, lists and sessions then match on all of them.')) : ''}</ul>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Close')}</button><button class="btn primary" data-act="newsClimb">${ICON.climb}${t('Show me')}</button></div>`);
}

const START_ACTIONS = {
  copyReport() { copyText(diagReport()); },
  tourGo(el) { tourSave(); sheetTour(+el.dataset.v); },
  tourDone() { tourSave(); S.set.onboarded = true; S.set.restoreSeen = true; saveSettings(); closeSheet(); render(true); },
  tourAngle(el) { S.set.angle = +el.dataset.v; saveSettings(); $$('[data-act="tourAngle"]').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === el.dataset.v)); },
  showTour() { sheetTour(1); },
  showNews() { sheetNews(); },
  newsClimb() { closeSheet(); V.tab = 'climb'; V.route = 'list'; render(true); },
};
