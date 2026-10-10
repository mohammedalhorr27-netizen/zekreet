// ================= finger strength and the warm-up routine (app 2.0) =================
// Hangs on two matching holds of the board: a hold and its mirror image across column G, so both hands get the same
// grip. Pairs are downpulls of one grip type (edges, pockets, slopers, jugs) at a height a climber can reach from the
// ground (60–125% of their height up the board) and 400–1200 mm apart. With only a few pairs per grip type, the steps
// between them are too big to progress by hold alone, so each style climbs a ladder (hangLadder): on each pair, feet on
// the board first (some weight off the fingers), then feet off, then more sets, then the next harder pair. After a
// session the climber says too easy, right or too hard, which moves them up, keeps them or moves them down a step.
// The strength test is one hang to failure on a fixed pair (kept per climber), so results stay comparable.
// Hang sessions are saved in S.sessions as { type: 'hang', style: 'repeat' | 'max' | 'test', hang: {...}, feel } and
// count toward the finger-load guard (plan.js). Per-climber ladder positions live in S.hangs (storage key 'hangs').
// The warm-up is a timed list of mobility steps (WARMUP) played full screen, then it offers the climbing warm-up.
const HANG_TYPES = {
  repeat: { name: N('Repeaters'), on: 7, off: 3, reps: 6, rest: 180, line: N('Seven seconds on, three off, six times in a row make one set. Three minutes rest between sets. Builds finger strength that lasts through a long problem.') },
  max: { name: N('Max hangs'), on: 10, off: 0, reps: 1, rest: 180, line: N('One hard 10-second hang per set, five sets, three minutes rest. Builds peak finger strength for the crux move.') },
  test: { name: N('Strength test'), line: N('Hang as long as you can on your test holds, once. Repeat it every four weeks to see your fingers get stronger.') },
};
const HANG_GRIPS = { crimp: N('Edges'), pocket: N('Pockets'), pinch: N('Slopers'), jug: N('Jugs') };
const HANG_CUES = [N('Warm up first: the warm-up routine, then a few easy problems.'), N('Grip with your fingers only, thumbs off, in a half crimp: fingers bent at the middle joint, not fully crimped.'),
  N('Step up onto the holds, don’t jump. Arms straight but not locked, shoulders pulled down away from your ears.'),
  N('Stop at once if a finger or elbow hurts. Burning forearms are fine, sharp pain is not.')];
const hangOf = () => S.hangs[me().id] || (S.hangs[me().id] = {});
const hangHole = id => ZK.holeById.get(id);

// matching pairs of one grip type at this angle for this climber, easiest first
function hangPairs(k, angle = S.set.angle, cm = me().height) {
  const out = [];
  for (const h of ZK.placed) {
    const m = ZK.holeById.get(h.mirror);
    if (!m || !m.hold || h.x >= m.x || h.hold.low || STYLE_CAT[h.hold.cls] !== k || !/Downpull/.test(ZK.pullName(h.hold.rot, h.hold.cls))) continue;
    if (h.y < cm * 6 || h.y > cm * 12.5 || m.x - h.x < 400 || m.x - h.x > 1200) continue;
    out.push({ a: h.id, b: m.id, g: Math.max(ZK.handGrade(h.hold, angle), ZK.handGrade(m.hold, angle)), y: h.y });
  }
  return out.sort((p, q) => p.g - q.g || p.y - q.y);
}
const hangGrips = (angle = S.set.angle) => Object.keys(HANG_GRIPS).filter(k => hangPairs(k, angle).length);
// the steps of a style for one grip type: each pair feet on, then feet off with more and more sets
function hangLadder(style, k, angle = S.set.angle) {
  const steps = [];
  for (const p of hangPairs(k, angle)) {
    const base = { a: p.a, b: p.b, g: p.g };
    if (style === 'max') for (const [feet, on] of [['on', 10], ['off', 7], ['off', 10]]) steps.push(Object.assign({ feet, on, sets: 5 }, base));
    else for (const [feet, sets] of [['on', 3], ['on', 5], ['off', 3], ['off', 4], ['off', 5], ['off', 6]]) steps.push(Object.assign({ feet, on: 7, sets }, base));
  }
  return steps;
}
// where a climber starts: edges, on the pair just below their level; feet off from V4 up
function hangStart(style, angle = S.set.angle) {
  const L = myLevel(), k = hangGrips(angle).includes('crimp') ? 'crimp' : hangGrips(angle)[0];
  if (!k) return null;
  const lad = hangLadder(style, k, angle), first = Math.max(0, lad.findIndex(s => s.g >= L - 2.5));
  const i = lad.length ? Math.min(lad.length - 1, (first < 0 ? 0 : first) + (L >= 4 ? (style === 'max' ? 1 : 2) : 0)) : 0;
  return { k, lvl: i };
}
function hangStep(style, angle = S.set.angle) { // the climber's current step, or null when no pairs fit this angle
  const st = hangOf(); if (!st[style] || !hangPairs(st[style].k, angle).length) st[style] = hangStart(style, angle);
  if (!st[style]) return null;
  const lad = hangLadder(style, st[style].k, angle); st[style].lvl = Math.max(0, Math.min(lad.length - 1, st[style].lvl));
  return Object.assign({ k: st[style].k, lvl: st[style].lvl, of: lad.length }, lad[st[style].lvl]);
}
function hangTestPair(angle = S.set.angle) { // fixed per climber; picked once from the edges just below their level
  const st = hangOf();
  if (st.test && hangHole(st.test.a) && hangHole(st.test.b)) return st.test;
  const ps = hangPairs('crimp', angle).length ? hangPairs('crimp', angle) : hangPairs('jug', angle); if (!ps.length) return null;
  const L = myLevel(), p = ps.find(x => x.g >= L - 2.5) || ps[ps.length - 1];
  st.test = { a: p.a, b: p.b }; return st.test;
}
const pairText = s => t('{a} and {b} ({sa} and {sb})', { a: hangHole(s.a).hold.id, b: hangHole(s.b).hold.id, sa: hangHole(s.a).label, sb: hangHole(s.b).label });
function stepText(style, s) {
  const grip = t(HANG_GRIPS[s.k] || HANG_GRIPS.crimp); // it starts the sentence, so no lower case
  if (style === 'max') return s.feet === 'on' ? t('{grip}, about V{g}: 5 hangs of {s} s, feet on the board', { grip, g: Math.round(s.g), s: s.on }) : t('{grip}, about V{g}: 5 hangs of {s} s, feet off', { grip, g: Math.round(s.g), s: s.on });
  return s.feet === 'on' ? tp('{grip}, about V{g}: {n} set, feet on the board|{grip}, about V{g}: {n} sets, feet on the board', s.sets, { grip, g: Math.round(s.g) })
    : tp('{grip}, about V{g}: {n} set, feet off|{grip}, about V{g}: {n} sets, feet off', s.sets, { grip, g: Math.round(s.g) });
}
const hangSessions = (style, cid = me().id) => S.sessions.filter(s => s.cid === cid && s.type === 'hang' && (!style || s.style === style));

// ---- Train tab: the finger strength section ----
function strengthSection() {
  const L = myLevel(), busy = !!(S.active || V.hang), angle = S.set.angle;
  const card = (style, i) => {
    const T = HANG_TYPES[style], ss = hangSessions(style), last = ss[ss.length - 1];
    let sub;
    if (style === 'test') { const tp0 = hangTestPair(angle); sub = tp0 ? (last ? t('Last: {s} s on {date}', { s: last.hang.held, date: fmtDate(new Date(last.startedAt).toISOString().slice(0, 10)) }) : t('Not done yet')) : t('No test holds at this angle'); }
    else { const s = hangStep(style, angle); sub = s ? stepText(style, s) : t('No matching holds at this angle'); }
    return `<button class="tcard" data-act="hangOpen" data-v="${style}" ${busy ? 'disabled' : ''}><span class="num" aria-hidden="true">${i + 1}</span><span class="tn">${t(T.name)}<small>${style === 'test' ? '' : ss.length ? tp('Done {n} time|Done {n} times', ss.length) : ''}</small></span><span class="tl">${esc(sub)}</span></button>`;
  };
  return `<p class="small muted">${t('Hangs on two matching holds of your board. They build finger strength faster than climbing alone. Do them after a warm-up, at most twice a week, never on the day after a hard session.')}</p>
  ${L < 4 ? `<p class="small warn">${t('Hangs suit climbers who’ve climbed for a year or more and reach about V4. Until then, climbing itself trains your fingers well, and hangs add strain they aren’t ready for. If you try them, stay on the feet-on steps.')}</p>` : ''}
  <div class="tcards">${['repeat', 'max', 'test'].map(card).join('')}</div>`;
}

// ---- the start sheet ----
function sheetHang(style, prev) {
  const T = HANG_TYPES[style], angle = S.set.angle;
  let s, grips = hangGrips(angle);
  if (style === 'test') { const p = hangTestPair(angle); if (!p) { toast(t('No matching holds fit at {a}°.', { a: angle })); return; } s = { a: p.a, b: p.b, g: Math.max(ZK.handGrade(hangHole(p.a).hold, angle), ZK.handGrade(hangHole(p.b).hold, angle)) }; }
  else { s = hangStep(style, angle); if (!s) { toast(t('No matching holds fit at {a}°.', { a: angle })); return; } }
  const st = Object.assign({ hang: style, rest: prev && prev.rest || T.rest || 180 }, s);
  const ss = hangSessions(style), last = ss[ss.length - 1];
  openSheet(`<h2>${t('{type} at {a}°', { type: t(T.name), a: angle })}</h2><p class="small muted">${t(T.line)}</p>
  <div class="drule"><span class="eyebrow">${t('Today')}</span><b>${style === 'test' ? t('Hang to failure, feet off: {pair}', { pair: esc(pairText(s)) }) : esc(stepText(style, s))}</b>${style === 'test' ? '' : `<span class="small">${esc(pairText(s))}</span>`}</div>
  ${style !== 'test' && grips.length > 1 ? `<div class="field"><span>${t('Grip')}</span><div class="chips">${grips.map(k => `<button class="chip" data-act="hangGrip" data-v="${k}" aria-pressed="${k === s.k}">${t(HANG_GRIPS[k])}</button>`).join('')}</div></div>` : ''}
  ${style !== 'test' ? `<div class="row wrap" style="margin-top:8px"><button class="btn" data-act="hangStepBy" data-d="-1" ${s.lvl > 0 ? '' : 'disabled'}>${t('Easier')}</button><button class="btn" data-act="hangStepBy" data-d="1" ${s.lvl < s.of - 1 ? '' : 'disabled'}>${t('Harder')}</button><span class="small muted">${t('Step {i} of {n}', { i: s.lvl + 1, n: s.of })}</span></div>
  <div class="field"><span>${t('Rest between sets')}</span><div class="stepper"><button data-act="hangRest" data-d="-30" aria-label="${t('Shorter rest')}">−</button><output id="hgRest" dir="ltr">${clockText(st.rest * 1000)}</output><button data-act="hangRest" data-d="30" aria-label="${t('Longer rest')}">+</button></div></div>`
    : `<p class="small">${last ? t('Last time: {s} s on {date}.', { s: last.hang.held, date: fmtDate(new Date(last.startedAt).toISOString().slice(0, 10)) }) : t('Your first test. Keep these holds for every test so the results compare.')}</p><button class="btn ghost" data-act="hangNewTest">${t('Choose other test holds')}</button>`}
  <h3 class="h2">${t('How to do it')}</h3><ol class="cues">${HANG_CUES.map(c => `<li>${t(c)}</li>`).join('')}</ol>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="hangStart">${ICON.play}${t('Start')}</button></div>`, st);
}

// ---- the hang timer (full screen, the board shows and lights the two holds) ----
let hangTimer = 0;
function hangTone(kind) { // go: one high beep; stop: two low; tick: a short click for the countdown
  if (!S.set.sound || !audioCtx) return;
  try {
    const t0 = audioCtx.currentTime, seq = kind === 'go' ? [[0, 1320, 0.22]] : kind === 'stop' ? [[0, 660, 0.14], [0.2, 660, 0.14]] : [[0, 880, 0.06]];
    for (const [dt, f, d] of seq) {
      const o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.frequency.value = f; o.connect(g); g.connect(audioCtx.destination);
      g.gain.setValueAtTime(0.0001, t0 + dt); g.gain.exponentialRampToValueAtTime(0.35, t0 + dt + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dt + d);
      o.start(t0 + dt); o.stop(t0 + dt + d + 0.02);
    }
  } catch (e) { /* no sound */ }
}
function hangBegin() {
  const st = SH, T = HANG_TYPES[st.hang]; if (!st.hang) return;
  unlockAudio(); closeSheet();
  V.hang = { style: st.hang, a: st.a, b: st.b, g: st.g, k: st.k, lvl: st.lvl, feet: st.hang === 'test' ? 'off' : st.feet, on: st.on || T.on, off: T.off || 0, reps: T.reps || 1,
    sets: st.sets || 1, rest: st.rest, set: 1, rep: 1, phase: 'ready', until: Date.now() + 5000, done: 0, started: Date.now(), held: 0, paused: null, beeped: -1, len: 5000 };
  render(true); requestAnimationFrame(() => Board.fit());
  clearInterval(hangTimer); hangTimer = setInterval(hangTick, 100);
}
function hangPhase(phase, secs) { const h = V.hang; h.phase = phase; h.until = Date.now() + secs * 1000; h.beeped = -1; render(); }
function hangTick() {
  const h = V.hang; if (!h) { clearInterval(hangTimer); return; }
  if (h.paused != null) return;
  const now = Date.now(), left = h.until - now;
  if (h.phase === 'test') { h.held = (now - h.t0) / 1000; const c = $('#hgClock'); if (c) c.textContent = Math.floor(h.held); return; }
  const secs = Math.ceil(left / 1000);
  if ((h.phase === 'ready' || h.phase === 'rest') && secs <= 3 && secs > 0 && h.beeped !== secs) { h.beeped = secs; hangTone('tick'); }
  if (left > 0) {
    const c = $('#hgClock'), b = $('#hgBar');
    if (c) c.textContent = h.phase === 'rest' ? clockText(left) : secs;
    if (b) b.style.width = Math.max(0, Math.min(100, 100 - left / h.len * 100)) + '%';
    return;
  }
  // a phase ended
  if (h.phase === 'ready') {
    hangTone('go'); if (NATIVE) window.ZK_NATIVE.tap();
    if (h.style === 'test') { h.phase = 'test'; h.t0 = now; render(); return; }
    return hangPhase('hang', h.on);
  }
  if (h.phase === 'hang') {
    hangTone('stop'); if (NATIVE) window.ZK_NATIVE.tap();
    if (h.rep < h.reps) { h.rep++; return hangPhase('pause', h.off); }
    h.done = h.set;
    if (h.set >= h.sets) return hangFinish();
    h.set++; h.rep = 1; return hangPhase('rest', h.rest);
  }
  if (h.phase === 'pause') { hangTone('go'); return hangPhase('hang', h.on); }
  if (h.phase === 'rest') { if (NATIVE) window.ZK_NATIVE.buzz(); return hangPhase('ready', 5); }
}
function hangFinish(stopped) {
  const h = V.hang; if (!h) return;
  clearInterval(hangTimer);
  const held = h.style === 'test' ? Math.round(h.held) : 0;
  const prev = h.style === 'test' ? hangSessions('test').filter(s => s.hang.a === h.a && s.hang.b === h.b).pop() : null;
  V.hang = null;
  let s = null;
  if (h.style === 'test' ? held > 0 : h.done > 0 || h.rep > 1) {
    s = { id: uid(), cid: me().id, type: 'hang', style: h.style, angle: S.set.angle, startedAt: h.started, endedAt: Date.now(),
      hang: { a: h.a, b: h.b, g: Math.round(h.g * 10) / 10, k: h.k || 'crimp', feet: h.feet, on: h.on, off: h.off, reps: h.reps, sets: h.sets, done: h.done, held } };
    S.sessions.push(s); saveExtras();
  }
  render(true); lightsClear();
  if (!s) { toast(t('Hangs stopped. Nothing saved.')); return; }
  if (h.style === 'test') {
    const msg = prev ? (held > prev.hang.held ? t('{s} s, {d} s longer than last time. Stronger fingers.', { s: held, d: held - prev.hang.held }) : held === prev.hang.held ? t('{s} s, the same as last time.', { s: held }) : t('{s} s, {d} s less than last time. Tired fingers test lower: try again after a rest day.', { s: held, d: prev.hang.held - held })) : t('{s} s. Test again in about four weeks.', { s: held });
    openSheet(`<h2>${t('Strength test done')}</h2><div class="stats" style="margin-top:12px"><div><b>${held}</b><span>${t('Seconds')}</span></div></div><p class="small" style="margin-top:12px">${msg}</p><div class="foot"><button class="btn primary" data-act="closeSheet">${t('Done')}</button></div>`);
    return;
  }
  openSheet(`<h2>${t('{type} done', { type: t(HANG_TYPES[h.style].name) })}</h2>
  <div class="stats" style="margin-top:12px"><div><b>${h.done}</b><span>${tp('Set|Sets', h.done)}</span></div><div><b>${h.on}</b><span>${t('Seconds a hang')}</span></div><div><b>${Math.max(1, Math.round((s.endedAt - s.startedAt) / 60000))}</b><span>${tp('Minute|Minutes', Math.max(1, Math.round((s.endedAt - s.startedAt) / 60000)))}</span></div></div>
  ${stopped ? `<p class="small muted" style="margin-top:10px">${t('Stopped early. What you finished is saved.')}</p>` : ''}
  <h3 class="h2">${t('How did it feel?')}</h3><div class="seg full">${[[1, N('Too easy')], [0, N('Right')], [-1, N('Too hard')]].map(([v, l]) => `<button data-act="hangFeel" data-v="${v}">${t(l)}</button>`).join('')}</div>
  <p class="small muted" style="margin-top:6px">${t('Too easy moves you up a step next time, too hard moves you down. Right keeps it.')}</p>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Skip')}</button></div>`, { sid: s.id });
}
function viewHang() {
  const h = V.hang, T = HANG_TYPES[h.style], A0 = hangHole(h.a), B0 = hangHole(h.b);
  const phaseName = { ready: N('Get ready'), hang: N('Hang'), pause: N('Off'), rest: N('Rest'), test: N('Hang on') }[h.phase];
  const left = h.paused != null ? h.paused : h.until - Date.now(); h.len = Math.max(1, left);
  const sub = h.style === 'test' ? t('As long as you can') : h.reps > 1 ? t('Hang {r} of {n} · set {s} of {m}', { r: h.rep, n: h.reps, s: h.set, m: h.sets }) : t('Set {s} of {m}', { s: h.set, m: h.sets });
  const big = h.phase === 'test' ? Math.floor(h.held) : h.phase === 'rest' ? clockText(left) : Math.ceil(left / 1000);
  return `<div class="wall hangv">
  <div class="wtop"><button class="btn ghost icon" data-act="hangStop" aria-label="${t('End')}">${ICON.close}</button>
    <div class="wtitle"><span class="g gnum">V${Math.round(h.g)}</span><span class="wn"><b>${t(T.name)}</b><small>${esc(joinList([A0.hold.id + ' + ' + B0.hold.id, A0.label + ' + ' + B0.label, h.feet === 'on' ? t('feet on the board') : t('feet off')]))}</small></span></div></div>
  <div class="hgclock ${h.phase}"><span class="eyebrow">${t(phaseName)}</span><b id="hgClock" dir="ltr">${big}</b><span class="small">${sub}</span><span class="hgbar"><i id="hgBar"></i></span></div>
  <div class="wbtns">${h.phase === 'test' ? `<button class="btn primary wsent" data-act="hangLetGo">${ICON.check}<span>${t('Let go')}</span></button>` : `<button class="btn wfell" data-act="hangPause"><span>${h.paused != null ? t('Resume') : t('Pause')}</span></button>${h.phase === 'rest' || h.phase === 'ready' ? `<button class="btn primary wsent" data-act="hangSkip"><span>${t('Start now')}</span></button>` : `<button class="btn wsent" data-act="hangStop"><span>${t('End')}</span></button>`}`}</div>
</div>`;
}

// ---- the warm-up routine ----
const WARMUP = [
  [N('Arm circles'), N('Big slow circles with straight arms, forwards then backwards.'), 30],
  [N('Wrist circles'), N('Circle both wrists one way, then the other, then shake your hands loose.'), 30],
  [N('Fist and spread'), N('Squeeze a tight fist, then spread your fingers as wide as they go. Keep going, slow and steady.'), 30],
  [N('Forearm stretch, palm out'), N('One arm straight in front, palm facing away. Gently pull the fingers back with the other hand. Switch halfway.'), 40],
  [N('Forearm stretch, palm in'), N('One arm straight, palm facing you, fingers pointing down. Gently press the back of the hand toward you. Switch halfway.'), 40],
  [N('Shoulder rolls'), N('Roll your shoulders up, back and down, then reach both arms overhead and lean side to side.'), 30],
  [N('Easy hangs, feet on'), N('Hold the two biggest jugs with your feet on the board. Ten seconds on, five off, until the timer ends.'), 45],
  [N('Shoulder pulls'), N('Hang straight-armed from two jugs, feet on if you like, and pull your shoulders down away from your ears, eight slow times.'), 30],
];
let routineTimer = 0;
function routineBegin() { unlockAudio(); closeSheet(); V.routine = { i: 0, until: Date.now() + WARMUP[0][2] * 1000, paused: null }; V.tab = 'train'; render(true); clearInterval(routineTimer); routineTimer = setInterval(routineTick, 200); }
function routineGo(i) { const r = V.routine; if (!r) return; if (i >= WARMUP.length) return routineEnd(true); r.i = Math.max(0, i); r.until = Date.now() + WARMUP[r.i][2] * 1000; r.paused = null; hangTone('go'); render(); }
function routineTick() {
  const r = V.routine; if (!r) { clearInterval(routineTimer); return; }
  if (r.paused != null) return;
  const left = r.until - Date.now();
  if (left <= 0) { if (NATIVE) window.ZK_NATIVE.tap(); return routineGo(r.i + 1); }
  const c = $('#rtClock'), b = $('#rtBar'); if (c) c.textContent = Math.ceil(left / 1000); if (b) b.style.width = (100 - left / (WARMUP[r.i][2] * 10)) + '%';
}
function routineEnd(done) {
  clearInterval(routineTimer); V.routine = null; render(true);
  if (done) { hangTone('stop'); openSheet(`<h2>${t('Warmed up')}</h2><p class="small">${t('Now a few easy problems, from V0 up to three grades below your level.')}</p><div class="foot"><button class="btn" data-act="closeSheet">${t('Not now')}</button><button class="btn primary" data-act="startType" data-v="warmup">${ICON.play}${stName(SESSION_TYPES.warmup)}</button></div>`); }
}
function viewRoutine() {
  const r = V.routine, [name, how, secs] = WARMUP[r.i];
  const left = r.paused != null ? r.paused : r.until - Date.now();
  return `<div class="panel-in routine">
  <p class="eyebrow">${t('Warm-up routine · step {i} of {n}', { i: r.i + 1, n: WARMUP.length })}</p><h1 class="h1">${t(name)}</h1>
  <p style="margin-top:8px">${t(how)}</p>
  <div class="hgclock rt"><b id="rtClock" dir="ltr">${Math.ceil(left / 1000)}</b><span class="small">${t('seconds')}</span><span class="hgbar"><i id="rtBar" style="width:${100 - left / (secs * 10)}%"></i></span></div>
  <div class="row wrap" style="justify-content:center"><button class="btn" data-act="rtStep" data-d="-1" ${r.i ? '' : 'disabled'}>${ICON.left}${t('Back')}</button><button class="btn" data-act="rtPause">${r.paused != null ? t('Resume') : t('Pause')}</button><button class="btn primary" data-act="rtStep" data-d="1">${t('Next')}${ICON.right}</button></div>
  <ol class="rtlist">${WARMUP.map((s, i) => `<li class="${i < r.i ? 'done' : i === r.i ? 'on' : ''}">${t(s[0])}<span dir="ltr">${s[2]} s</span></li>`).join('')}</ol>
  <button class="btn ghost block" data-act="rtEnd">${t('End the warm-up')}</button>
</div>`;
}

// ---- Progress: finger strength chart (strength tests on the current test holds) ----
function chartStrength() {
  const tp0 = hangOf().test, all = hangSessions('test'), tests = tp0 ? all.filter(s => s.hang.a === tp0.a && s.hang.b === tp0.b) : [];
  const hs = hangSessions().filter(s => s.style !== 'test');
  if (!tests.length && !hs.length) return null;
  const W = 360, H = 176, Lm = 30, R = 12, T0 = 14, B = 26, pw = W - Lm - R, ph = H - T0 - B;
  if (!tests.length) return chartCard(t('Finger strength'), t('Do a strength test to start the line. It shows how long you hang on your test holds, test after test.'), `<p class="small muted">${tp('{n} hang session so far.|{n} hang sessions so far.', hs.length)}</p>`, '');
  const ax = countAxis(Math.max(10, ...tests.map(s => s.hang.held))), n = tests.length;
  const X = i => n === 1 ? Lm + pw / 2 : Lm + i * pw / (n - 1), Y = v => T0 + ph - v / ax.max * ph;
  let grid = ''; for (let v = 0; v <= ax.max; v += ax.step) grid += `<line x1="${Lm}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="cg"/><text x="${Lm - 6}" y="${Y(v) + 3.5}" class="ct" text-anchor="end">${v}</text>`;
  const line = tests.map((s, i) => (i ? 'L' : 'M') + X(i) + ' ' + Y(s.hang.held)).join('');
  const dots = tests.map((s, i) => `<g class="hit" ${tipAttr(t('{date}: {s} s', { date: shortDay(new Date(s.startedAt).toISOString().slice(0, 10)), s: s.hang.held }))}><circle cx="${X(i)}" cy="${Y(s.hang.held)}" r="12" fill="transparent"/><circle cx="${X(i)}" cy="${Y(s.hang.held)}" r="4" class="cdot"/></g>`).join('');
  const xl = tests.map((s, i) => i === 0 || i === n - 1 ? `<text x="${X(i)}" y="${H - 8}" class="ct" text-anchor="${n === 1 ? 'middle' : i ? 'end' : 'start'}">${shortDay(new Date(s.startedAt).toISOString().slice(0, 10))}</text>` : '').join('');
  const table = `<table class="ctable"><tr><th>${t('Date')}</th><th>${t('Seconds')}</th></tr>${tests.slice().reverse().map(s => `<tr><td>${shortDay(new Date(s.startedAt).toISOString().slice(0, 10))}</td><td>${s.hang.held}</td></tr>`).join('')}</table>`;
  return chartCard(t('Finger strength'), t('Seconds you held your test holds, {pair}, test after test.', { pair: esc(pairText(tp0)) }),
    `<svg viewBox="0 0 ${W} ${H}" class="chart-svg" role="group" aria-label="${t('Finger strength')}">${grid}<path d="${line}" class="cline"/>${dots}<line x1="${Lm}" x2="${W - R}" y1="${T0 + ph}" y2="${T0 + ph}" class="ca"/>${xl}</svg>`, table);
}
// a hang session in the sessions lists
function hangRow(s) {
  const h = s.hang, what = s.style === 'test' ? t('held {s} s', { s: h.held }) : tp('{n} set|{n} sets', h.done);
  return `<li><span class="sd">${fmtDate(new Date(s.startedAt).toISOString().slice(0, 10))}</span><span class="t"><b>${t(HANG_TYPES[s.style].name)}</b><span class="muted small">${joinList([s.angle + '°', what, (hangHole(h.a) ? hangHole(h.a).hold.id + ' + ' + hangHole(h.b).hold.id : ''), h.feet === 'on' ? t('feet on the board') : t('feet off')])}</span></span><span class="g gnum">V${Math.round(h.g)}</span></li>`;
}

const STRENGTH_ACTIONS = {
  hangOpen(el) { if (!S.active && !V.hang) sheetHang(el.dataset.v); },
  hangGrip(el) { const st = hangOf(), style = SH.hang; st[style] = { k: el.dataset.v, lvl: 0 }; const L = myLevel(), lad = hangLadder(style, el.dataset.v); st[style].lvl = Math.max(0, lad.findIndex(s => s.g >= L - 2.5)); saveExtras(); sheetHang(style, SH); },
  hangStepBy(el) { const st = hangOf(), style = SH.hang; if (!st[style]) return; st[style].lvl += +el.dataset.d; saveExtras(); sheetHang(style, SH); },
  hangRest(el) { SH.rest = Math.max(60, Math.min(600, SH.rest + (+el.dataset.d))); $('#hgRest').textContent = clockText(SH.rest * 1000); },
  hangNewTest() { // the next pair up from the current test holds, round the list
    const ps = hangPairs('crimp').concat(hangPairs('jug')), cur = hangOf().test, i = cur ? ps.findIndex(p => p.a === cur.a && p.b === cur.b) : -1;
    if (!ps.length) return; const p = ps[(i + 1) % ps.length]; hangOf().test = { a: p.a, b: p.b }; saveExtras(); sheetHang('test');
  },
  hangStart() { hangBegin(); },
  hangPause() { const h = V.hang; if (!h) return; if (h.paused != null) { h.until = Date.now() + h.paused; h.paused = null; } else h.paused = Math.max(0, h.until - Date.now()); render(); },
  hangSkip() { const h = V.hang; if (!h) return; h.until = Date.now(); hangTick(); },
  hangLetGo() { const h = V.hang; if (h && h.phase === 'test') { h.held = (Date.now() - h.t0) / 1000; hangTone('stop'); hangFinish(); } },
  hangStop() { const h = V.hang; if (!h) return; if (h.style === 'test' && h.phase === 'test') return STRENGTH_ACTIONS.hangLetGo(); sheetConfirm(t('End the hangs?'), t('End'), () => hangFinish(true)); },
  hangFeel(el) {
    const s = S.sessions.find(x => x.id === SH.sid); if (!s) return;
    const d = +el.dataset.v, st = hangOf()[s.style]; s.feel = d;
    if (st) { const n = hangLadder(s.style, st.k, s.angle).length; st.lvl = Math.max(0, Math.min(n - 1, st.lvl + d)); }
    saveExtras(); closeSheet(); render();
    const next = hangStep(s.style); toast(next ? t('Next time: {step}', { step: stepText(s.style, next) }) : t('Saved'));
  },
  warmupStart() { routineBegin(); },
  rtStep(el) { const r = V.routine; if (r) routineGo(r.i + (+el.dataset.d)); },
  rtPause() { const r = V.routine; if (!r) return; if (r.paused != null) { r.until = Date.now() + r.paused; r.paused = null; } else r.paused = Math.max(0, r.until - Date.now()); render(); },
  rtEnd() { routineEnd(false); },
};
