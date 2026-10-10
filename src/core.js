// ===== Zekreet board core: geometry, grading, generator (pure, no DOM) =====
// ZK_DATA is injected at build time: { set, fam, holds:[...], place:[...] }
const ZK = (function (DATA) {
  const BOARD = { w: 2800, h: 3950, cols: 13, rows: 19, pitch: 200, ply: 18, angleMin: 0, angleMax: 40 };
  const COLS = 'ABCDEFGHIJKLM';
  const ROLE = { start: 12, hand: 13, finish: 14, foot: 15 };
  const ROLE_NAME = { 12: 'start', 13: 'hand', 14: 'finish', 15: 'foot' };
  const FAM = DATA.fam, SET = DATA.set;
  // grip classes of Set 01 ASA v6, and the grip model each one uses
  const CLASS = { jug: N('Jug'), minijug: N('Mini-jug'), edge: N('Edge'), crimp: N('Crimp'), sloper: N('Sloper'), pinch: N('Pinch'), pocket: N('Pocket') };
  const TYPE = { jug: 'edge', minijug: 'edge', edge: 'edge', crimp: 'edge', sloper: 'sloper', pinch: 'pinch', pocket: 'pocket' };
  const FOOT_BAND = 600; // rows 1-3: the low-profile holds there are the board's footholds

  // ---- holes: main grid (13 x 19 @200) + sub grid (12 x 18, centred in each square) ----
  const holes = [], holeById = new Map(), LED_DROP = 60, LED_COUNT = 463;
  for (let j = 0; j <= 36; j++) for (let i = 0; i <= 24; i++) {
    const main = i % 2 === 0 && j % 2 === 0, sub = i % 2 === 1 && j % 2 === 1;
    if (!main && !sub) continue;
    const id = j * 25 + i + 1;
    const label = main ? COLS[i / 2] + (j / 2 + 1) : COLS[(i - 1) / 2] + '.5-' + ((j - 1) / 2 + 1) + '.5';
    const h = { id, i, j, x: 200 + 100 * i, y: 200 + 100 * j, main, label, mirror: j * 25 + (24 - i) + 1, hold: null };
    // board lights: one LED below every hole, numbered in wiring order (up column A, down the offset column A-B, up B...)
    h.led = main ? (i / 2) * 37 + j / 2 : ((i - 1) / 2) * 37 + 19 + (17 - (j - 1) / 2);
    h.ledX = h.x; h.ledY = h.y - LED_DROP;
    holes.push(h); holeById.set(id, h);
  }
  const holeIdAt = (c, r) => 2 * (r - 1) * 25 + 2 * c + 1;

  // ---- holds ----
  const holds = DATA.holds.map(a => {
    const [id, fam, g, num, cls, grip, incut, fingers, note, dims, fix, vol, spec, mass, ol, lip, gc, name] = a;
    const pts = ol.split(';').map(s => s.split(',').map(Number));
    return { id, fam, g, num, cls, grip, incut, fingers, note, dims, vol, spec, mass, pts, gc, name,
      bolt: fix[0], screwOn: fix[1], screwLen: fix[2], screw: fix[3],
      lip: lip.split('').map(Number), type: TYPE[cls], foot: false };
  });
  const holdById = new Map(holds.map(h => [h.id, h]));
  for (const [id, c, r, rot, drop] of DATA.place) {
    const hole = holeById.get(holeIdAt(c, r)), h = holdById.get(id);
    hole.hold = h; h.hole = hole; h.rot = rot; h.c = c; h.r = r; h.low = hole.y <= FOOT_BAND;
    if (drop) hole.ledY = hole.y - drop;   // under a hold the LED sits 15 mm below the hold's lowest edge
  }
  const holeByLed = []; for (const h of holes) holeByLed[h.led] = h;
  const placed = holes.filter(h => h.hold);

  // ---- grade model ----
  // Each v6 hold carries its grade curve from the hold file: the V-grade to use it as a hand hold at 0°, 20° and 40°
  // (20° is the rating; 0° and 40° are the designer's estimates). In between, the grade is interpolated.
  const handLoad = deg => 0.25 + 0.45 * Math.sin(deg * Math.PI / 180);
  function handGrade(h, deg) {
    if (h.foot) return 99;
    const [a, b, c] = h.gc, d = Math.max(0, Math.min(40, deg));
    return d <= 20 ? a + (b - a) * d / 20 : b + (c - b) * (d - 20) / 20;
  }
  const FEET = [18, 15, 12, 10, 8, 7, 6, 5.5, 5];
  function footGrade(h, deg) {
    let e = h.grip;
    if (h.type === 'sloper') e *= 0.55; else if (h.type === 'pinch') e *= 0.7; else if (h.type === 'pocket') e *= 0.8;
    let g;
    if (e >= FEET[0]) g = -1 + Math.max(0, (FEET[0] + 6 - e) / 6);
    else { g = FEET.length - 1; for (let k = 0; k < FEET.length - 1; k++) if (e >= FEET[k + 1]) { g = k + (FEET[k] - e) / (FEET[k] - FEET[k + 1]); break; } }
    return g + (deg - 20) * 0.03;
  }
  const clampGrade = g => Math.max(0, Math.min(17, g));

  // ---- frames (Aurora-style "p{hole}r{role}") ----
  function parse(frames) {
    const out = []; const re = /p(\d+)r(\d+)/g; let m;
    while ((m = re.exec(frames || ''))) { const hole = holeById.get(+m[1]); if (hole && hole.hold && ROLE_NAME[+m[2]]) out.push({ hole, role: +m[2] }); }
    return out;
  }
  const encode = list => list.map(o => 'p' + o.hole.id + 'r' + o.role).join('');
  function mirrorFrames(frames) {
    return encode(parse(frames).map(o => ({ hole: holeById.get(o.hole.mirror), role: o.role })).filter(o => o.hole && o.hole.hold));
  }

  // ---- estimator ----
  function estimate(frames, deg, heightMm = 1750, feetRule = 'follow') {
    const P = parse(frames);
    const hands = P.filter(o => o.role !== ROLE.foot);
    const starts = P.filter(o => o.role === ROLE.start && !o.hole.hold.foot);
    const fins = P.filter(o => o.role === ROLE.finish);
    const notes = [];
    if (!starts.length) notes.push('Add a start hold');
    if (!fins.length) notes.push('Add a finish hold');
    if (hands.length < 2) return { grade: null, raw: null, moves: 0, notes: notes.length ? notes : ['Add more holds'] };
    const feet = feetRule === 'open'
      ? placed.map(h => ({ hole: h }))
      : P.filter(o => o.role === ROLE.foot || o.hole.hold.foot);
    const seq = [...starts];
    seq.push(...hands.filter(o => o.role === ROLE.hand && !o.hole.hold.foot).sort((a, b) => a.hole.y - b.hole.y));
    seq.push(...fins.filter(o => !o.hole.hold.foot).sort((a, b) => a.hole.y - b.hole.y));
    if (seq.length < 2) return { grade: null, raw: null, moves: 0, notes: notes.length ? notes : ['Add hand holds'] };
    const Hc = heightMm, d0 = 0.33 * Hc, steep = 0.7 + 0.015 * deg;
    // a hold's rating is the grade of a climber who can just use it; a problem made only of such holds, with short moves
    // and good feet, is that grade. The sustained-crux bonus below adds up to half a grade, so centre it here.
    const gc = o => handGrade(o.hole.hold, deg) - 0.35;
    const md = [starts.length ? Math.max(-1, ...starts.map(gc)) - 0.3 : -1];
    let big = 0, dyn = 0, campus = 0;
    for (let k = 1; k < seq.length; k++) {
      const a = seq[k - 1].hole, b = seq[k].hole;
      const d = Math.hypot(b.x - a.x, b.y - a.y);
      const pen = Math.max(0, (d - d0) / (0.1 * Hc)) * 0.9 * steep;
      if (d > 0.55 * Hc) dyn++; else if (d > 0.43 * Hc) big++;
      const yLow = Math.min(a.y, b.y), xm = (a.x + b.x) / 2;
      let best = null;
      for (const f of feet) {
        const fh = f.hole;
        if (fh === a || fh === b) continue;
        if (fh.y < yLow - 0.95 * Hc || fh.y > yLow - 0.3 * Hc || Math.abs(fh.x - xm) > 0.5 * Hc) continue;
        const fg = footGrade(fh.hold, deg);
        if (best === null || fg < best) best = fg;
      }
      if (best === null) campus++;
      const footPen = best === null ? 0.8 + 0.025 * deg : Math.max(0, best) * 0.22;
      md.push(0.35 * gc(seq[k - 1]) + 0.65 * gc(seq[k]) + pen + footPen);
    }
    const crux = Math.max(...md);
    const near = md.filter(x => x >= crux - 0.75).length;
    let raw = crux + Math.min(0.5, 0.12 * (near - 1));
    if (seq.length <= 3) raw -= 0.3;
    if (dyn) notes.push(dyn === 1 ? 'One dynamic move for your height' : dyn + ' dynamic moves for your height');
    else if (big) notes.push(big === 1 ? 'One long reach' : big + ' long reaches');
    if (campus && feetRule !== 'open') notes.push(campus === 1 ? 'One move has no marked foot below it' : campus + ' moves have no marked foot below them');
    return { grade: Math.round(clampGrade(raw)), raw, crux, moves: seq.length - 1, notes };
  }

  // ---- seeded rng ----
  function rng(seed) { let s = seed >>> 0; return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---- auto-setter ----
  const STYLE = { mixed: {}, crimps: { crimp: 3, edge: 2.6 }, pinches: { pinch: 3.5, sloper: 2.5 }, pockets: { pocket: 4.5 }, moves: { jug: 2.2, minijug: 1.6 } };
  const PLACES = ['Zekreet', 'Ras Abrouq', 'Fuwairit', 'Al Zubarah', 'Umm Bab', 'Dukhan', 'Khor Al Adaid', 'Simaisma', 'Al Jassasiya',
    'Al Thakhira', 'Ras Laffan', 'Al Ruwais', 'Bir Zekreet', 'Film City', 'Sealine', 'Al Khor', 'Al Wakra', 'Mesaieed', 'Umm Salal',
    'Al Shahaniya', 'Barzan', 'Purple Island', 'Al Reem', 'Inland Sea', 'Al Ghariya', 'Lusail', 'Al Arish', 'Umm Tais', 'Al Mafjar', 'Zubara Fort',
    // app 2.2: more places, so 500 built-in problems get names
    'Al Kharsaah', 'Umm Qarn', 'Rawdat Rashed', 'Al Karaana', 'Abu Samra', 'Sawda Natheel', 'Al Utouriya', 'Al Ghuwairiya', 'Madinat Al Shamal', 'Al Kharrara', 'Salwa', 'Al Wukair', 'Ras Abu Aboud', 'Al Thumama', 'Abu Hamour', 'Musheireb', 'Souq Waqif', 'Katara', 'Al Bidda', 'Al Sadd', 'Al Rayyan', 'Al Wajbah', 'Al Khuraib', 'Ras Rakan', 'Halul', 'Al Aaliya', 'Umm Al Houl', 'Al Daayen', 'Jebel Dukhan', 'Al Jemail', 'Al Mashaf', 'Al Hilal', 'Fereej Bin Mahmoud', 'Al Mansoura', 'Umm Lekhba', 'Al Gharafa', 'Al Markhiya', 'Duhail', 'Al Luqta', 'Al Furousiya', 'Al Wabra', 'Rawdat Al Faras', 'Umm Al Maa', 'Al Huwaila', 'Al Dafna', 'Al Waab', 'Muaither', 'Al Sailiya', 'Al Kheesa', 'Umm Ebairiya'];
  function generate(opt) {
    const { grade: G, angle: deg, height: Hc = 1750, style = 'mixed', seed = (Math.random() * 1e9) | 0, tries = 240 } = opt;
    const R = rng(seed);
    const pick = arr => { let tot = 0; for (const a of arr) tot += a.w; if (tot <= 0) return null; let x = R() * tot; for (const a of arr) { x -= a.w; if (x <= 0) return a.o; } return arr[arr.length - 1].o; };
    const SW = opt.weights || STYLE[style] || {}; // weights: pull per grip class (training uses stronger ones than the styles)
    const handHoles = placed.filter(h => !h.hold.foot && !h.hold.low);
    const reach = (style === 'moves' ? 0.6 : 0.5) * Hc;
    let best = null;
    for (let t = 0; t < tries; t++) {
      const used = new Set(), list = [];
      const w = (h, target) => { const g = handGrade(h.hold, deg); if (g > G + 0.6) return 0; const d = g - target; return Math.exp(-d * d / 1.6) * (SW[h.hold.cls] || 1); };
      const startTop = Math.min(0.95 * Hc - 150, 1750);
      const s1 = pick(handHoles.filter(h => h.y >= 800 && h.y <= startTop).map(h => ({ o: h, w: w(h, G - 1 - R()) })));
      if (!s1) continue;
      used.add(s1); list.push({ hole: s1, role: ROLE.start });
      let cur = s1;
      if (R() < 0.45) {
        const s2 = pick(handHoles.filter(h => !used.has(h) && Math.abs(h.y - s1.y) <= 300 && Math.abs(h.x - s1.x) >= 200 && Math.abs(h.x - s1.x) <= 600).map(h => ({ o: h, w: w(h, G - 1.2) })));
        if (s2) { used.add(s2); list.push({ hole: s2, role: ROLE.start }); if (s2.y > cur.y) cur = s2; }
      }
      const cruxAt = 1 + Math.floor(R() * 4);
      let dir = R() < 0.5 ? -1 : 1, k = 0, ok = false;
      while (k++ < 14) {
        const target = k === cruxAt ? G : G - 0.6 - R() * 1.4;
        const minDy = style === 'moves' ? 250 : 120;
        const nx = handHoles.filter(h => !used.has(h) && h.y > cur.y + minDy && Math.hypot(h.x - cur.x, h.y - cur.y) <= reach && Math.abs(h.x - cur.x) <= 0.42 * Hc)
          .map(h => { let ww = w(h, target); if (Math.sign(h.x - cur.x) === dir) ww *= 1.7; if (style === 'moves') ww *= 0.5 + Math.hypot(h.x - cur.x, h.y - cur.y) / reach; return { o: h, w: ww }; });
        const n = pick(nx); if (!n) break;
        used.add(n); dir = -Math.sign(n.x - cur.x) || dir; cur = n;
        if (cur.y >= 3600) { list.push({ hole: cur, role: ROLE.finish }); ok = true; break; }
        list.push({ hole: cur, role: ROLE.hand });
        if (cur.y >= 3200) {
          const f = pick(handHoles.filter(h => !used.has(h) && h.y >= 3600 && Math.hypot(h.x - cur.x, h.y - cur.y) <= reach && handGrade(h.hold, deg) <= G + 0.3)
            .map(h => ({ o: h, w: 1 / (1 + Math.max(0, handGrade(h.hold, deg))) })));
          if (f) { used.add(f); list.push({ hole: f, role: ROLE.finish }); ok = true; break; }
        }
      }
      if (!ok) continue;
      const st = list.filter(o => o.role === ROLE.start);
      const startX = st.reduce((a, o) => a + o.hole.x, 0) / st.length;
      const fw = h => { const fg = footGrade(h.hold, deg); if (fg > G + 0.5) return 0; const d = fg - (G - 1.5); return Math.exp(-d * d / 3); };
      const sf = placed.filter(h => (h.hold.foot || h.hold.low) && Math.abs(h.x - startX) <= 520);
      const nFeet = R() < 0.5 ? 1 : 2;
      for (let q = 0; q < nFeet; q++) { const f = pick(sf.filter(h => !used.has(h)).map(h => ({ o: h, w: fw(h) }))); if (f) { used.add(f); list.push({ hole: f, role: ROLE.foot }); } }
      const every = G <= 2 ? 1 : 2;
      list.filter(o => o.role === ROLE.hand).forEach((o, idx) => {
        if (idx % every === 1 || o.hole.y < 1900) return;
        const f = pick(placed.filter(h => !used.has(h) && h.y <= o.hole.y - 0.6 * Hc && h.y >= o.hole.y - 1.25 * Hc && Math.abs(h.x - o.hole.x) <= 0.4 * Hc)
          .map(h => ({ o: h, w: fw(h) * (h.hold.foot || h.hold.low ? 1.5 : 1) })));
        if (f) { used.add(f); list.push({ hole: f, role: ROLE.foot }); }
      });
      const frames = encode(list);
      const feetRule = G <= 1 ? 'open' : 'follow';
      const est = estimate(frames, deg, Hc, feetRule);
      if (est.grade === null) continue;
      const nh = list.filter(o => o.role !== ROLE.foot).length;
      const score = Math.abs(est.raw - G) + (nh < 4 ? 0.6 : 0) + (nh > 10 ? 0.4 : 0);
      if (!best || score < best.score) best = { frames, est, score, feetRule };
      if (score < 0.25 && t > 20) break;
    }
    if (!best) return null;
    return { frames: best.frames, grade: best.est.grade, raw: best.est.raw, feet: best.feetRule, name: PLACES[Math.floor(R() * PLACES.length)] };
  }

  // ---- labels ----
  const FONT = ['4', '5', '5+', '6A', '6B', '6C', '7A', '7A+', '7B', '7C', '7C+', '8A', '8A+', '8B', '8B+', '8C', '8C+', '9A'];
  const vLabel = g => g == null ? '–' : 'V' + g;
  const fontLabel = g => g == null ? '' : FONT[g];
  function clock(rot) { const h = Math.round(((rot % 360) + 360) % 360 / 30) % 12; return (h === 0 ? 12 : h) + " o'clock"; }
  function pullName(rot, cls) {
    if (cls === 'pinch') { const p = Math.abs(((rot + 540) % 360) - 180); return p <= 10 || p >= 170 ? 'Pinch, upright' : 'Pinch, tilted'; }
    const a = Math.abs(((rot + 540) % 360) - 180);
    if (a <= 15) return 'Downpull';
    if (a <= 70) return 'Angled downpull';
    if (a <= 105) return 'Sidepull';
    if (a <= 150) return 'Gaston or angled undercling';
    return 'Undercling';
  }

  return { BOARD, COLS, ROLE, ROLE_NAME, FAM, SET, CLASS, FOOT_BAND, LED_COUNT, holeByLed, holes, holeById, holds, holdById, placed, holeIdAt,
    handGrade, footGrade, handLoad, estimate, generate, parse, encode, mirrorFrames, vLabel, fontLabel, clock, pullName, PLACES, rng };
})(ZK_DATA);
if (typeof module !== 'undefined') module.exports = ZK;
