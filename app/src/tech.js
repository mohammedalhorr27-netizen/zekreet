// ================= technique drills (app 1.9) =================
// Footwork and body-position drills. Each is a session of easy problems climbed with one rule: type 'tech' with the
// drill as its style (Silent feet keeps its own session type, 'feet'). The problems sit a few grades below your level
// (off) so the attention goes on the movement, and the start sheet and wall view show the rule and how to do it.
// When a drill ends you rate how clean it felt: two clean ones in a row move that drill up a grade (at most to your
// level), a sloppy one moves it down a grade (at most two below where it started). Worked out from the saved sessions.
// x: what the problems need (as in pickSession): feet 'follow' = marked feet only, small = small marked footholds,
// style 'moves' = longer moves when the auto-setter makes new ones. noFeet: the board and the lights leave the
// footholds off. vote: the rule doesn't change the difficulty, so wall view still asks how the grade felt.
const DRILLS = {
  toe: { group: 'feet', name: N('Big-toe edging'), off: -2, n: 6, rest: 90, vote: true, x: { feet: 'follow', small: true },
    line: N('Small footholds, each placed with the inside edge of your big toe. Builds precise feet you can trust.'),
    rule: N('Marked feet only. Inside edge of the big toe on each one, placed once.'),
    cues: [N('Watch each foothold until your toe is on it. Your eyes leave the foot last.'),
      N('Put the inside edge of your big toe, right at the tip of the shoe, on the best part of the hold.'),
      N('Lift the heel a little and turn the knee out, so the edge bites.'),
      N('Once a foot is on, don’t shuffle or readjust it. If it slips, step off and place it again.')] },
  smear: { group: 'feet', name: N('Smearing'), off: -3, n: 5, rest: 90, noFeet: true, flat: 25, x: {},
    line: N('No footholds: your feet press flat against the board. Teaches you to trust friction and keep your weight on your feet.'),
    rule: N('Smears only: feet on the bare board, never on a hold.'),
    cues: [N('Put your feet on the bare board, never on a hold. The footholds aren’t shown for this drill.'),
      N('Press the ball of your foot, under the big toe, flat on the wall so as much rubber as possible touches.'),
      N('Drop your heel and push into the wall. Keep your hips away from the wall so your weight goes through your feet.'),
      N('Commit: keep pushing through the smear while you move a hand. Hesitating makes feet skate.')] },
  edge: { group: 'feet', name: N('Outside edge'), off: -2, n: 5, rest: 90, x: { feet: 'follow', style: 'moves' },
    line: N('Turn side-on and stand on the outside edge of your shoe. Gets your hip to the wall so you reach further.'),
    rule: N('Use the outside edge of a shoe on every long reach.'),
    cues: [N('Reaching with your right hand? Turn your right hip to the wall and stand on the outside edge of your right foot. Mirror it on the left.'),
      N('The outside edge is the little-toe side of the shoe, just behind the tip.'),
      N('Keep the reaching shoulder close to the wall and push up through the turned leg.'),
      N('Try each move both ways, inside edge and outside edge, and keep whichever gives the easier reach.')] },
  silent: { group: 'feet', type: 'feet', name: N('Silent feet'), off: -1, n: 5, rest: 90, vote: true, x: { feet: 'follow' },
    line: N('Only the marked feet, each placed once without a sound. The classic drill for precise footwork.'),
    rule: N('Only the marked feet count. Place each foot once, without a sound.'),
    cues: [N('Look at the foothold, place your foot on it once and leave it there.'),
      N('No sound: a foot that thumps or scrapes was placed without care.'),
      N('Place the foot first, then move your weight onto it. Never both at once.')] },
  down: { group: 'feet', name: N('Downclimbing'), off: -3, n: 5, rest: 90, x: { feet: 'follow' },
    line: N('Climb up, then back down the same holds. On the way down you can’t hide sloppy feet.'),
    rule: N('Up and back down. Tap Sent once you’re back on the start holds.'),
    cues: [N('Top the problem, then reverse it to the start holds instead of jumping off.'),
      N('Going down, find the next foothold and look at it, then lower onto it. Feet lead, hands follow.'),
      N('Keep your arms straight and lower yourself with your legs.'),
      N('If you have to jump off, tap Fell. Tap Sent only when you’re back on the start holds.')] },
  flag: { group: 'body', name: N('Flagging'), off: -3, n: 5, rest: 90, x: { feet: 'follow' },
    line: N('One foot on a hold, the other leg out as a counterweight. Stops you swinging off when there’s only one good foothold.'),
    rule: N('One foot on a hold for each move. The other leg flags.'),
    cues: [N('Stand on one foothold for each move. The other leg doesn’t use a hold: press it straight against the wall to balance you.'),
      N('Hand and foot on the same side? Your body wants to swing open like a door. Flag the free leg out to the other side, or cross it behind the standing leg.'),
      N('Switch the flagging leg when the moves change sides.'),
      N('Keep the flagging leg straight and touching the wall. A leg that dangles doesn’t balance you.')] },
  hook: { group: 'body', name: N('Heel and toe hooks'), off: -2, n: 5, rest: 120, steep: 25, x: { style: 'moves' },
    line: N('Pull with your feet. A heel or toe on a hold beside or above you takes weight off your arms on steep moves.'),
    rule: N('Use at least one heel or toe hook on each problem.'),
    cues: [N('Heel hook: put your heel on a hold at hip height or higher, then pull it toward you like a hand, bending the knee.'),
      N('Toe hook: hook the top of your toes behind or under a hold and pull them toward your shin, so your body doesn’t swing out.'),
      N('Hook first, then move your hips over the hook before you let go with a hand.'),
      N('Ease in. Hard heel hooks load the hamstring and the knee.')] },
  hover: { group: 'body', name: N('Hover hands'), off: -3, n: 5, rest: 90, x: { feet: 'follow' },
    line: N('Hold your hand still just above each hold for a second before you grab it. You can only hover when your feet and hips are in balance.'),
    rule: N('Hover for a second above every hand hold before you take it.'),
    cues: [N('Reach for the next hold, stop just short of it, count one, then take it.'),
      N('Can’t hover? Your weight is in the wrong place. Move your feet or hips first, then try again.'),
      N('Keep the arm you hang from straight and breathe out as you reach.')] },
};
const DRILL_GROUPS = [['feet', N('Footwork')], ['body', N('Body position')]];
const FEEL = [[1, N('Sloppy')], [2, N('OK')], [3, N('Clean')]];
const FEEL_LAST = { 1: N('Last one felt sloppy'), 2: N('Last one felt OK'), 3: N('Last one felt clean') };
const drillKey = (type, style) => type === 'tech' && DRILLS[style] ? style : type === 'feet' ? 'silent' : null;
const drillOf = (type, style) => DRILLS[drillKey(type, style)] || null;
const drillSessions = (k, cid = me().id) => S.sessions.filter(s => s.cid === cid && drillKey(s.type, s.style) === k);
function drillStep(k, cid = me().id) { // grades the drill has moved from its start, from the ratings in order
  const d = DRILLS[k]; let step = 0, clean = 0;
  for (const s of drillSessions(k, cid)) {
    if (!s.feel) continue;
    if (s.feel === 3) { if (++clean >= 2) { step++; clean = 0; } } else { clean = 0; if (s.feel === 1) step--; }
    step = Math.max(-2, Math.min(-d.off, step));
  }
  return step;
}
const drillGrade = (k, L = myLevel()) => Math.max(0, Math.min(17, L + DRILLS[k].off + drillStep(k)));
// footholds: the smaller a problem's marked feet (higher foot grade), the better it suits big-toe edging; 3 = unsuitable
function smallFeetPenalty(frames, angle) {
  const f = ZK.parse(frames).filter(o => o.role === ZK.ROLE.foot);
  if (f.length < 2) return 3;
  return Math.max(0, 2.5 - f.reduce((a, o) => a + ZK.footGrade(o.hole.hold, angle), 0) / f.length) * 0.4;
}
// what a drill asks of each problem slot in pickSession
const drillSlot = (d, angle) => d.x.small ? Object.assign({ n: 10, prefer: fr => smallFeetPenalty(fr, angle) }, d.x) : d.x;
// the holds wall view shows and lights: a drill without footholds (smearing) leaves the feet off
function wallFrames(p) {
  const fr = V.wall && V.wall.mirror ? ZK.mirrorFrames(p.frames) : p.frames, a = S.active;
  const d = V.wall && V.wall.source === 'session' && a ? drillOf(a.type, a.style) : null;
  return d && d.noFeet ? ZK.encode(ZK.parse(fr).filter(o => o.role !== ZK.ROLE.foot)) : fr;
}

// ---- the rule and the cues, for the start sheet and wall view ----
function drillHow(d, angle = S.set.angle) {
  const note = d.flat && angle > d.flat ? t('Smearing is easiest to learn at {b}° or less. At {a}° it will feel much harder.', { a: angle, b: d.flat })
    : d.steep && angle < d.steep ? t('Hooks matter most on steep boards, {b}° and up. At {a}°, look for holds beside your hips.', { a: angle, b: d.steep }) : '';
  return `<div class="drule"><span class="eyebrow">${t('The rule')}</span><b>${t(d.rule)}</b></div>
  <h3 class="h2">${t('How to do it')}</h3><ol class="cues">${d.cues.map(c => `<li>${t(c)}</li>`).join('')}</ol>${note ? `<p class="small warn">${note}</p>` : ''}`;
}
function sheetDrillHow() {
  const a = S.active, d = a && drillOf(a.type, a.style); if (!d) return;
  openSheet(`<h2>${t(d.name)}</h2><p class="small muted">${t(d.line)}</p>${drillHow(d, a.angle)}<div class="foot"><button class="btn primary" data-act="closeSheet">${t('Close')}</button></div>`);
}
function wallRule() { // the drill's rule above the Fell and Sent buttons
  const a = S.active, d = V.wall && V.wall.source === 'session' && a ? drillOf(a.type, a.style) : null;
  return d ? `<div class="wrule"><p><span class="eyebrow">${t('The rule')}</span>${t(d.rule)}</p><button class="btn ghost" data-act="techHow">${t('How to')}</button></div>` : '';
}
// the end-of-session sheet: how clean was it?
function drillRateHTML(s) {
  if (!drillOf(s.type, s.style)) return '';
  return `<h3 class="h2">${t('How clean was your technique?')}</h3><div class="seg full">${FEEL.map(([v, label]) => `<button data-act="techFeel" data-v="${v}">${t(label)}</button>`).join('')}</div>
  <p class="small muted" style="margin-top:6px">${t('Two clean drills in a row move this drill up a grade. A sloppy one moves it down.')}</p>`;
}

// ---- Train tab: the drill list ----
function techSection() {
  const busy = !!S.active, L = myLevel();
  const row = k => {
    const d = DRILLS[k], ss = drillSessions(k), last = ss.filter(s => s.feel).slice(-1)[0];
    const meta = joinList([ss.length ? tp('Done {n} time|Done {n} times', ss.length) : t('Not tried yet'), last ? t(FEEL_LAST[last.feel]) : '']);
    return `<li><button data-act="techStart" data-k="${k}" ${busy ? 'disabled' : ''}><span class="t"><b>${t(d.name)}</b><span class="muted small">${t(d.line)}</span><span class="dmeta">${meta}</span></span><span class="g gnum">V${drillGrade(k, L)}</span></button></li>`;
  };
  return `<p class="small muted">${t('Easy problems climbed with one rule, so all your attention goes on the movement. Rate each drill when you finish: two clean ones in a row move it up a grade.')}</p>
  ${DRILL_GROUPS.map(([g, name]) => `<p class="eyebrow dgroup">${t(name)}</p><ul class="ladders drills">${Object.keys(DRILLS).filter(k => DRILLS[k].group === g).map(row).join('')}</ul>`).join('')}`;
}
// footwork slots in a new 4-week plan: drills that suit the board angle, least practised first
function planDrills(angle = S.set.angle) {
  return Object.keys(DRILLS).filter(k => !(DRILLS[k].steep && angle < DRILLS[k].steep) && !(DRILLS[k].flat && angle > DRILLS[k].flat))
    .map((k, i) => ({ k, i, n: drillSessions(k).length })).sort((a, b) => a.n - b.n || a.i - b.i).map(o => o.k);
}

// ---- actions (added to A in app5.js) ----
const TECH_ACTIONS = {
  techStart(el) { const k = el.dataset.k, d = DRILLS[k]; if (!d || S.active) return; sheetStart(d.type || 'tech', 0, false, { style: d.type ? null : k, plan: null }); },
  techHow() { sheetDrillHow(); },
  techFeel(el) {
    const s = S.sessions.find(x => x.id === SH.sid), k = s && drillKey(s.type, s.style); if (!k) return;
    const before = drillGrade(k);
    s.feel = +el.dataset.v; saveExtras();
    const after = drillGrade(k), nm = { drill: t(DRILLS[k].name), g: after };
    closeSheet(); render();
    toast(after > before ? t('{drill} moves up to V{g} next time.', nm) : after < before ? t('{drill} moves down to V{g}, so you can climb it cleanly.', nm) : t('Saved. {drill} stays at V{g}.', nm));
  },
};
