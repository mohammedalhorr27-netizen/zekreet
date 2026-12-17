// ===== Zekreet board core: geometry, grading, generator (pure, no DOM) =====
// ZK_DATA is injected at build time: { set, fam, holds:[...], place:[...] }
const ZK = (function (DATA) {
  // The owner's board is 2.44 m wide and 3.66 m tall, with no kickboard. The grid keeps Set 04's column letters
  // and hole numbers, but only columns B-L (11, from c0) and rows 1-18 fit: column B sits 220 mm from the left edge (x0 is
  // where column A would be), row 1 145 mm from the bottom (y0), and the top row (18) 115 mm below the top edge.
  // Positions are the board's real millimetres.
  const BOARD = { w: 2440, h: 3660, cols: 11, rows: 18, pitch: 200, ply: 18, angleMin: 0, angleMax: 40, c0: 1, x0: 20, y0: 145 };
  const COLS = 'ABCDEFGHIJKLM';
  const ROLE = { start: 12, hand: 13, finish: 14, foot: 15 };
  const ROLE_NAME = { 12: 'start', 13: 'hand', 14: 'finish', 15: 'foot' };
  const FAM = DATA.fam, SET = DATA.set;
  // grip classes of Set 01 ASA (v9 adds the foot chips), and the grip model each one uses
  const CLASS = { jug: N('Jug'), minijug: N('Mini-jug'), edge: N('Edge'), crimp: N('Crimp'), sloper: N('Sloper'), pinch: N('Pinch'), pocket: N('Pocket'), foot: N('Foot chip') };
  const TYPE = { jug: 'edge', minijug: 'edge', edge: 'edge', crimp: 'edge', sloper: 'sloper', pinch: 'pinch', pocket: 'pocket', foot: 'edge' };
  const FOOT_BAND = 600; // rows 1-3 (row 3 is 545 mm up): the low-profile holds there are the board's footholds

  // ---- holes: main grid (11 x 18 @200, columns B-L) + sub grid (10 x 17, centred in each square) ----
  // i and j count half squares from column A and row 1 (Set 04's numbering), so a hole keeps its id on the smaller board
  const I0 = 2 * BOARD.c0, I1 = I0 + 2 * (BOARD.cols - 1), J1 = 2 * (BOARD.rows - 1), PER_COL = 2 * BOARD.rows - 1;
  const holes = [], holeById = new Map(), LED_DROP = 85, LED_COUNT = BOARD.cols * BOARD.rows + (BOARD.cols - 1) * (BOARD.rows - 1);   // v10: every LED 85 mm below its T-nut; 368 on this board
  for (let j = 0; j <= J1; j++) for (let i = I0; i <= I1; i++) {
    const main = i % 2 === 0 && j % 2 === 0, sub = i % 2 === 1 && j % 2 === 1;
    if (!main && !sub) continue;
    const id = j * 25 + i + 1;
    const label = main ? COLS[i / 2] + (j / 2 + 1) : COLS[(i - 1) / 2] + '.5-' + ((j - 1) / 2 + 1) + '.5';
    const h = { id, i, j, x: BOARD.x0 + 100 * i, y: BOARD.y0 + 100 * j, main, label, mirror: j * 25 + (24 - i) + 1, hold: null };
    // board lights: one LED below every hole, numbered in wiring order (up column B, down the offset column B-C, up C...)
    h.led = main ? (i / 2 - BOARD.c0) * PER_COL + j / 2 : ((i - 1) / 2 - BOARD.c0) * PER_COL + BOARD.rows + (BOARD.rows - 2 - (j - 1) / 2);
    h.ledX = h.x; h.ledY = h.y - LED_DROP;
    holes.push(h); holeById.set(id, h);
  }
  const holeIdAt = (c, r) => 2 * (r - 1) * 25 + 2 * c + 1;
  const ROW_Y = r => BOARD.y0 + BOARD.pitch * (r - 1), FINISH_Y = ROW_Y(BOARD.rows - 1), NEAR_TOP_Y = ROW_Y(BOARD.rows - 3);

  // ---- holds ----
  const holds = DATA.holds.map(a => {
    const [id, fam, g, num, cls, grip, incut, fingers, note, dims, fix, vol, spec, mass, ol, lip, gc, name, shape, copies, kind, theme] = a;
    const pts = ol.split(';').map(s => s.split(',').map(Number));
    // v10: `shape` is the print file's code (J1, E19 ...); `copies` of it are on the board, all alike
    // Set 04 (app 2.6): every hold is its own print file (shape = its id, 1 copy); `kind` is its type (jug, rail,
    // undercling, micro ...), fix adds the torque and the 6 mm anti-spin pins: [bolt, screws, screw length, anti-spin,
    // washer, Nm, pins, pin length]
    return { id, fam, g, num, cls, grip, incut, fingers, note, dims, vol, spec, mass, pts, gc, name, shape, copies, kind, theme,
      bolt: fix[0], screwOn: fix[1], screwLen: fix[2], screw: fix[3], washer: fix[0] ? fix[4] || 20 : 0, torque: fix[5] || 0, pins: fix[6] || 0, pinLen: fix[7] || 0,
      lip: lip.split('').map(Number), type: TYPE[cls], foot: cls === 'foot' };   // v9: foot chips are feet only
  });
  const holdById = new Map(holds.map(h => [h.id, h]));
  // Set 04: screw-on foot chips and smear pads sit off the T-nut grid. Each gets a hole of its own (ids from 2000), with
  // the light of the nearest grid hole (it has no LED or laser spot of its own) and its mirror found by position.
  const offGrid = (c, r) => !(Number.isInteger(c * 2) && Number.isInteger(r * 2) && Number.isInteger(c) === Number.isInteger(r));
  let extraId = 2000;
  // a screw-on foot's name: its height after the column it sits on, or the two it sits between ("FG0.6"), to the nearest
  // half column. Feet on one row are 140 mm apart, so no two share a name (build04.py uses the same rule)
  const freeLabel = (c, r) => { const k = Math.max(0, Math.min(24, Math.round(c * 2))); return (k % 2 ? COLS[(k - 1) / 2] + COLS[(k + 1) / 2] : COLS[k / 2]) + +r.toFixed(2); };
  for (const [id, c, r, rot, drop] of DATA.place) {
    let hole = offGrid(c, r) ? null : holeById.get(holeIdAt(c, r));
    if (!hole) {
      const x = BOARD.x0 + 200 * c, y = BOARD.y0 + 200 * (r - 1), near = holes.reduce((b, o) => o.id < 2000 && Math.hypot(o.x - x, o.y - y) < Math.hypot(b.x - x, b.y - y) ? o : b, holes[0]);
      hole = { id: extraId++, i: null, j: null, x, y, main: false, free: true, label: freeLabel(c, r), mirror: null, hold: null, led: near.led, ledX: near.ledX, ledY: near.ledY };
      holes.push(hole); holeById.set(hole.id, hole);
    }
    const h = holdById.get(id);
    hole.hold = h; h.hole = hole; h.rot = rot; h.c = c; h.r = r; h.low = hole.y <= FOOT_BAND;
    if (drop) hole.ledY = hole.y - drop;   // sets before v10 moved the LED under a hold; v10 leaves it at LED_DROP
  }
  for (const h of holes) if (h.free) { const m = holes.find(o => o.free && o.hold && Math.abs(o.x - (BOARD.w - h.x)) < 2 && Math.abs(o.y - h.y) < 2); h.mirror = m ? m.id : h.id; }
  const holeByLed = []; for (const h of holes) if (!h.free) holeByLed[h.led] = h;
  const placed = holes.filter(h => h.hold);

  // ---- grade model ----
  // Each hold carries its grade curve from the hold file: the V-grade to use it as a hand hold at 0°, 20° and 40°,
  // to one decimal (Set 01 v10 works it out from the shape's dimensions: lip depth, radius and incut, pinch flare,
  // sloper rim angle; see holdgen10/shapes10.py). In between, it is interpolated. `g` is the 0° grade rounded: the label.
  // Foot chips (v9) have no hand grade: they are feet only.
  const handLoad = deg => 0.25 + 0.45 * Math.sin(deg * Math.PI / 180);
  function handGrade(h, deg) {
    if (h.foot || !h.gc) return 99;
    const d = Math.max(0, Math.min(40, deg));
    if (h.gc.length === 3) { const [a, b, c] = h.gc; return d <= 20 ? a + (b - a) * d / 20 : b + (c - b) * (d - 20) / 20; }
    // Set 04: grades at 0, 10, 20, 30 and 40°; null where the hold can't be used as a hand hold (steep slopers)
    const k = Math.min(3, Math.floor(d / 10)), t = (d - 10 * k) / 10, a = h.gc[k], b = h.gc[k + 1];
    if (a == null || (t > 0 && b == null)) return 99;
    return t > 0 ? a + (b - a) * t : a;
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

  // ---- estimator (app 2.3: climbs the problem with two hands) ----
  // The estimator finds the easiest way up, the way a climber would: each move one hand goes to a new hold while the
  // other hangs on; holds may be skipped and hands may match. A move's difficulty is
  //   0.35 × the grade of the hold you hang on + 0.65 × the grade of the hold you go to (both at this angle),
  //   + the reach (span from the hanging hand to the new hold, beyond a third of your height),
  //   + crossing over (one hand reaching past the other),
  //   + pulling a hold the wrong way: every hold has a direction it pulls best (downpull, sidepull, undercling), and the
  //     body has to sit on that side of it. The climber puts the body where it works best (a grid of positions within
  //     arm's reach of both holds), so a sidepull or an undercling costs nothing when the body can get there,
  //   + the feet there: the best foothold within leg range of that body position ("marked holds only": marked feet,
  //     foot chips and the hand holds; "any hold": every hold on the board), or no foot at all (campus).
  // The problem's grade is its hardest move, plus up to half a grade when several moves are nearly as hard. The path
  // chosen is the one with the lowest sum of exp(3 × move difficulty): mostly the easiest crux, then the fewest hard moves.
  // A hold's rating is the grade of a climber who can just use it; a problem of such holds with short moves and good feet
  // is that grade. The sustained-crux bonus adds up to half a grade, so a hold's grade is centred by -0.35.
  const BODY = { sh: 0.27, arm: 0.44, legMin: 0.2, legMax: 0.62, legX: 0.4 }; // shoulders above the centre of mass, arm, leg range (× height)
  // cost of pulling a hold with the body at angle th (degrees) from its best direction: [at 90°, at 135°, at 180°]
  const DIRPEN = { jug: [0.5, 1.4, 3], minijug: [0.6, 1.6, 3.2], edge: [0.9, 2, 4], crimp: [1.1, 2.4, 4.5], sloper: [1.6, 3.5, 6], pinch: [0.3, 0.8, 2], pocket: [0.6, 1.6, 3.5] };
  function dirPen(hold, ux, uy, deg) {     // (ux, uy): unit vector from the hold to the body
    const r = hold.rot * Math.PI / 180, c = -Math.sin(r) * ux - Math.cos(r) * uy;   // the pull runs into the lip
    const th = Math.acos(Math.max(-1, Math.min(1, c))) * 180 / Math.PI, P = DIRPEN[hold.cls] || DIRPEN.edge;
    const p = th <= 35 ? 0 : th <= 90 ? P[0] * (th - 35) / 55 : th <= 135 ? P[0] + (P[1] - P[0]) * (th - 90) / 45 : P[1] + (P[2] - P[1]) * (th - 135) / 45;
    return p * (1 + 0.012 * deg);
  }
  const GX = [-0.3, -0.15, 0, 0.15, 0.3], GY = [-0.62, -0.46, -0.3, -0.14, 0.02, 0.14];
  const bodyCache = new Map();
  // body positions for hanging on a and going to b: [x, y, cost of the two pulls (b counts half: you catch it) + strain]
  function bodies(a, b, deg, Hc) {
    const key = a.id * 1e6 + b.id * 100 + deg + Hc * 1e9;
    let v = bodyCache.get(key); if (v) return v;
    v = [];
    const mx = (a.x + b.x) / 2, ly = Math.min(a.y, b.y), arm = BODY.arm * Hc;
    for (const fx of GX) for (const fy of GY) {
      const x = mx + fx * Hc, y = ly + fy * Hc, sy = y + BODY.sh * Hc;
      const ea = Math.hypot(a.x - x, a.y - sy) - arm, eb = Math.hypot(b.x - x, b.y - sy) - arm;
      const strain = 4 * (Math.max(0, ea) + Math.max(0, eb)) / (0.1 * Hc);   // out of reach: only as a last resort
      const da = Math.hypot(x - a.x, y - a.y) || 1, db = Math.hypot(x - b.x, y - b.y) || 1;
      v.push([x, y, dirPen(a.hold, (x - a.x) / da, (y - a.y) / da, deg) + (a === b ? 0 : 0.5 * dirPen(b.hold, (x - b.x) / db, (y - b.y) / db, deg)), strain]);
    }
    if (bodyCache.size > 60000) bodyCache.clear();
    bodyCache.set(key, v);
    return v;
  }
  function footAt(x, y, feet, a, b, deg, Hc) {   // best foot grade for a body at (x, y), or null
    let best = null;
    const lo = y - BODY.legMax * Hc, hi = y - BODY.legMin * Hc, wx = BODY.legX * Hc;
    let i = 0, j = feet.length;                       // feet are sorted by height: start at the first one in range
    while (i < j) { const k = (i + j) >> 1; if (feet[k].y < lo) i = k + 1; else j = k; }
    for (; i < feet.length; i++) {
      const f = feet[i];
      if (f.y > hi) break;
      if (f.h === a || f.h === b || Math.abs(f.x - x) > wx) continue;
      if (best === null || f.fg < best) best = f.fg;
    }
    return best;
  }
  // one move: hang on a, go to b with hand (0 left, 1 right). Returns { d: difficulty, ... }
  function moveCost(a, b, hand, feet, deg, Hc, feetRule) {
    const d = Math.hypot(b.x - a.x, b.y - a.y), steep = 0.7 + 0.015 * deg;
    const reach = Math.max(0, (d - 0.33 * Hc) / (0.1 * Hc)) * 0.9 * steep;
    const over = a === b ? 0 : hand === 0 ? b.x - a.x : a.x - b.x;     // the moving hand ends past the hanging one
    const cross = Math.max(0, over - 100) / 300 * 0.8 * steep;
    const campusPen = 0.8 + 0.025 * deg;
    let best = Infinity, bx = 0, by = 0, foot = null, dir = 0;
    for (const [x, y, pull, strain] of bodies(a, b, deg, Hc)) {
      if (pull + strain >= best) continue;
      const fg = footAt(x, y, feet, a, b, deg, Hc);
      const fp = fg === null ? campusPen : Math.max(0, fg) * 0.22;
      const c = pull + strain + fp;
      if (c < best) { best = c; bx = x; by = y; foot = fg; dir = pull; }
    }
    const grip = 0.35 * (handGrade(a.hold, deg) - 0.35) + 0.65 * (handGrade(b.hold, deg) - 0.35);
    const fp = foot === null ? campusPen : Math.max(0, foot) * 0.22;
    return { d: grip + reach + cross + dir + fp, len: d, cross: over > 150, dir, campus: foot === null, fp, bx, by };
  }
  function prepFeet(P, deg, feetRule) {
    const list = feetRule === 'open' ? placed : P.map(o => o.hole);
    return list.map(h => ({ x: h.x, y: h.y, id: h.id, h, fg: footGrade(h.hold, deg) })).sort((a, b) => a.y - b.y);
  }
  function estimate(frames, deg, heightMm = 1750, feetRule = 'follow') {
    const P = parse(frames);
    const hands = P.filter(o => o.role !== ROLE.foot && !o.hole.hold.foot);
    const starts = hands.filter(o => o.role === ROLE.start).map(o => o.hole).sort((a, b) => a.x - b.x);
    const fins = hands.filter(o => o.role === ROLE.finish).map(o => o.hole);
    const notes = [];
    if (!starts.length) notes.push('Add a start hold');
    if (!fins.length) notes.push('Add a finish hold');
    if (hands.length < 2) return { grade: null, raw: null, moves: 0, notes: notes.length ? notes : ['Add more holds'] };
    if (!starts.length || !fins.length) return { grade: null, raw: null, moves: 0, notes };
    const Hc = heightMm;
    const feet = prepFeet(P, deg, feetRule);
    // holds in climbing order: the starts, then the rest by height (finish holds last at equal height)
    const mid = [...hands.filter(o => o.role === ROLE.hand).map(o => o.hole), ...starts.slice(2)];
    const seq = [...starts.slice(0, 2), ...[...mid, ...fins].sort((a, b) => a.y - b.y || (fins.includes(a) ? 1 : 0) - (fins.includes(b) ? 1 : 0))];
    const n = seq.length, isFin = seq.map(h => fins.includes(h));
    // start: hanging on the start hold(s), the body below in the best place for them
    let s0 = Infinity, startFoot = null;
    const sa = seq[0], sb = starts.length > 1 ? seq[1] : seq[0];
    for (const [x, y, pull, strain] of bodies(sa, sb, deg, Hc)) {
      const db = Math.hypot(x - sb.x, y - sb.y) || 1;
      const p = sa === sb ? pull : pull + 0.5 * dirPen(sb.hold, (x - sb.x) / db, (y - sb.y) / db, deg);   // both starts in full
      s0 = Math.min(s0, 0.7 * p + strain);
      const fg = strain < 0.01 ? footAt(x, y, feet, sa, sb, deg, Hc) : null;   // the best foot you can stand on at the start
      if (fg !== null && (startFoot === null || fg < startFoot)) startFoot = fg;
    }
    const startD = Math.max(-1, ...starts.slice(0, 2).map(h => handGrade(h.hold, deg) - 0.35)) - 0.3 + s0;
    // DP over hand positions (left index, right index); a move goes to a hold higher in the order than both hands
    const B = 3, memo = new Map();
    const mc = (a, b, hand) => { const k = (a * 64 + b) * 2 + hand; let m = memo.get(k); if (!m) { m = moveCost(seq[a], seq[b], hand, feet, deg, Hc, feetRule); memo.set(k, m); } return m; };
    const st0 = starts.length > 1 ? [0, 1] : [0, 0];
    const best = new Map(); const key = (l, r) => l * 64 + r;
    const s0state = { cost: Math.exp(B * startD), prev: null, mv: null, l: st0[0], r: st0[1] };
    best.set(key(st0[0], st0[1]), s0state);
    let done = null;
    const order = [];
    for (let m = 0; m < n; m++) order.push(m);
    const relax = (from, l, r, mv) => {
      const k = key(l, r), c = from.cost + Math.exp(B * mv.d), o = best.get(k);
      if (!o || c < o.cost) best.set(k, { cost: c, prev: from, mv, l, r });
    };
    if (starts.length > 1) {   // two starts: the climber may match on either one first
      relax(s0state, 0, 0, { ...mc(0, 0, 1), hand: 1, from: 1, to: 0, stay: 0, match: true });
      relax(s0state, 1, 1, { ...mc(1, 1, 0), hand: 0, from: 0, to: 1, stay: 1, match: true });
    }
    for (const m of order) {
      // states whose higher hand is at m: first the matches (both hands on m), then moves up
      const here = [...best.values()].filter(s => Math.max(s.l, s.r) === m && !isFin[m]);
      for (const s of here) if (s.l !== s.r) {
        if (s.l === m) relax(s, m, m, { ...mc(s.l, s.l, 1), hand: 1, from: s.r, to: m, stay: m, match: true });
        else relax(s, m, m, { ...mc(s.r, s.r, 0), hand: 0, from: s.l, to: m, stay: m, match: true });
      }
      const all = [...best.values()].filter(s => Math.max(s.l, s.r) === m && !isFin[m]);
      for (const s of all) for (let k = m + 1; k < n; k++) {
        relax(s, k, s.r, { ...mc(s.r, k, 0), hand: 0, from: s.l, to: k, stay: s.r });   // left hand moves
        relax(s, s.l, k, { ...mc(s.l, k, 1), hand: 1, from: s.r, to: k, stay: s.l });   // right hand moves
      }
    }
    for (const s of best.values()) if ((isFin[s.l] || isFin[s.r]) && (!done || s.cost < done.cost)) done = s;
    if (!done) return { grade: null, raw: null, moves: 0, notes: ['Add hand holds'] };
    const path = []; for (let s = done; s && s.mv; s = s.prev) path.unshift(s.mv);
    const md = [startD, ...path.map(m => m.d)];
    const crux = Math.max(...md);
    const near = md.filter(x => x >= crux - 0.75).length;
    let raw = crux + Math.min(0.5, 0.12 * (near - 1));
    const climbed = path.filter(m => !m.match).length;
    if (climbed <= 2) raw -= 0.3;
    const dyn = path.filter(m => m.len > 0.55 * Hc).length, big = path.filter(m => m.len > 0.43 * Hc && m.len <= 0.55 * Hc).length;
    const campus = path.filter(m => m.campus && !m.match).length;
    if (dyn) notes.push(dyn === 1 ? 'One dynamic move for your height' : dyn + ' dynamic moves for your height');
    else if (big) notes.push(big === 1 ? 'One long reach' : big + ' long reaches');
    if (campus && feetRule !== 'open') notes.push(campus === 1 ? 'One move has no marked foot below it' : campus + ' moves have no marked foot below them');
    const used = new Set(starts.slice(0, 2).map(h => h.id)); for (const m of path) used.add(seq[m.to].id);
    const beta = path.map(m => ({ hand: m.hand ? 'R' : 'L', to: seq[m.to].id, stay: seq[m.stay].id, d: m.d, len: m.len, cross: m.cross, dir: m.dir, campus: m.campus, foot: m.fp, match: !!m.match }));
    return { grade: Math.round(clampGrade(raw)), raw, crux, moves: climbed, notes, beta, start: startD, startFoot, used };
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
  // ---- what makes a problem good to climb (app 2.3) ----
  // Penalties in grades (0 = nothing to fix) for things that make a problem dull or awkward, read off the easiest way up
  // (estimate().beta), and the reasons. Used by the auto-setter and the built-in library (tools/holds/problems.cjs).
  const GRIP = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'pinch', pocket: 'pocket', jug: 'jug', minijug: 'jug' };
  function fun(e, frames, G, deg, Hc = 1750, feetRule = 'follow', style = 'mixed') {
    if (!e || !e.beta || !e.beta.length) return { pen: 9, why: ['no way up'] };
    const P = parse(frames), why = [];
    let pen = 0;
    const add = (v, w) => { if (v > 0.001) { pen += v; why.push(w); } };
    const mv = e.beta.filter(m => !m.match), easy = G <= 2;
    const hands = P.filter(o => o.role !== ROLE.foot && !o.hole.hold.foot);
    add(0.6 * hands.filter(o => !e.used.has(o.hole.id)).length, 'skipped holds');            // every marked hand hold gets used
    add(mv.filter(m => m.dir > 0.6).length * (easy ? 0.35 : 0.15), 'awkward pulls');           // fighting a hold's direction
    const cr = mv.filter(m => m.cross).length; add(0.3 * (easy ? cr : Math.max(0, cr - 1)), 'crosses');   // one cross is a fun move from V3
    if (feetRule !== 'open') {
      add(mv.filter(m => m.campus).length * (G <= 4 ? 0.4 : 0.1), 'no feet');
      add(e.startFoot === null ? 0.5 : 0, 'no start foot');
    }
    const dyn = mv.filter(m => m.len > 0.55 * Hc).length;
    add(G <= 2 ? 0.5 * dyn : G <= 4 ? 0.15 * Math.max(0, dyn - 1) : 0, 'dynos');             // no jumping on easy problems
    const short = mv.filter(m => m.len < 0.22 * Hc).length / mv.length;
    add(short > 0.34 ? 1.2 * (short - 0.34) : 0, 'shuffly');                                    // mostly tiny moves are dull
    add(mv.length < 4 ? 0.25 * (4 - mv.length) : mv.length > 8 ? 0.2 * (mv.length - 8) : 0, 'length');
    add(0.15 * Math.max(0, e.beta.length - mv.length - 1), 'matching');
    let bumps = 0; for (let k = 1; k < mv.length; k++) if (mv[k].hand === mv[k - 1].hand) bumps++;
    add(0.15 * Math.max(0, bumps - 1), 'same hand');
    const xs = hands.map(o => o.hole.x); add(Math.max(...xs) - Math.min(...xs) < 400 ? 0.35 : 0, 'straight ladder');
    const up = mv.filter(m => { const a = holeById.get(m.stay), b = holeById.get(m.to); return Math.abs(b.x - a.x) < 150; }).length / mv.length;
    add(up > 0.5 ? up - 0.5 : 0, 'straight up');                                                 // most moves straight up a column
    const ds = [e.start, ...mv.map(m => m.d)].sort((x, y) => y - x);                            // a lone move far harder than the rest
    if (ds.length > 2) add(0.5 * Math.max(0, ds[0] - ds[1] - (easy ? 0.9 : 1.4)), 'one-move wonder');
    for (const o of P) if (o.role === ROLE.finish) add(0.25 * Math.max(0, handGrade(o.hole.hold, deg) - Math.max(0.5, G - 0.5)), 'poor finish');
    if (style === 'mixed' && hands.length >= 4 && G >= 2 && new Set(hands.map(o => GRIP[o.hole.hold.cls])).size < 2) add(0.2, 'one grip only');
    const nf = P.filter(o => o.role === ROLE.foot).length; add(0.1 * Math.max(0, nf - 6), 'too many feet');
    // from V2 something to think about: a sidepull or undercling used the right way, a cross or a long move
    const off = m => { const h = holeById.get(m.stay).hold, r = Math.abs(((h.rot % 360) + 540) % 360 - 180); return r > 45 && m.dir < 0.3; };
    if (G >= 2) add(mv.some(m => off(m) || m.cross || m.len > 0.43 * Hc) ? 0 : 0.2, 'plain');
    return { pen, why };
  }

  // opt.prefer(frames): an extra penalty the caller adds to each candidate, such as overlap with problems it already has
  function generate(opt) {
    const { grade: G, angle: deg, height: Hc = 1750, style = 'mixed', seed = (Math.random() * 1e9) | 0, tries = 240 } = opt;
    const R = rng(seed);
    const pick = arr => { let tot = 0; for (const a of arr) tot += a.w; if (tot <= 0) return null; let x = R() * tot; for (const a of arr) { x -= a.w; if (x <= 0) return a.o; } return arr[arr.length - 1].o; };
    const SW = opt.weights || STYLE[style] || {}; // weights: pull per grip class (training uses stronger ones than the styles)
    const handHoles = placed.filter(h => !h.hold.foot && !h.hold.low);
    // a hold on the top two rows (17-18 here) finishes the problem; from row 15 up the generator looks for one to match
    const reach = (style === 'moves' ? 0.6 : 0.5) * Hc;
    // a hold's grade as the setter sees it: its rating at this angle plus what its direction usually costs on the way up
    const eff = new Map(handHoles.map(h => [h, handGrade(h.hold, deg) + 0.6 * Math.min(dirPen(h.hold, 0, -1, deg), dirPen(h.hold, 0.7071, -0.7071, deg), dirPen(h.hold, -0.7071, -0.7071, deg))]));
    const feetRule = G <= 1 ? 'open' : 'follow';
    const judge = list => {
      let frames = encode(list), est = estimate(frames, deg, Hc, feetRule);
      if (est.grade === null) return null;
      // take off hand holds the easiest way up skips: they'd only confuse
      const keep = list.filter(o => o.role !== ROLE.hand || est.used.has(o.hole.id));
      if (keep.length < list.length) { list = keep; frames = encode(list); est = estimate(frames, deg, Hc, feetRule); if (est.grade === null) return null; }
      const f = fun(est, frames, G, deg, Hc, feetRule, style);
      return { list, frames, est, f, score: Math.abs(est.raw - G) + 0.5 * f.pen + (opt.prefer ? opt.prefer(frames) : 0) };
    };
    let best = null;
    for (let t = 0; t < tries; t++) {
      const used = new Set(), list = [];
      const w = (h, target) => { const g = eff.get(h); if (g > G + 0.6) return 0; const d = g - target; return Math.exp(-d * d / 1.6) * (SW[h.hold.cls] || 1); };
      const startTop = Math.min(0.95 * Hc - 150, ROW_Y(8) + 155);   // starts on rows 4-8, lower for a short climber
      const s1 = pick(handHoles.filter(h => h.y >= ROW_Y(4) - 45 && h.y <= startTop).map(h => ({ o: h, w: w(h, G - 1 - R()) })));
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
        if (cur.y >= FINISH_Y) { list.push({ hole: cur, role: ROLE.finish }); ok = true; break; }
        list.push({ hole: cur, role: ROLE.hand });
        if (cur.y >= NEAR_TOP_Y) {   // the finish: a good hold to match at the top
          const f = pick(handHoles.filter(h => !used.has(h) && h.y >= FINISH_Y && Math.hypot(h.x - cur.x, h.y - cur.y) <= reach && eff.get(h) <= G + 0.3)
            .map(h => ({ o: h, w: 1 / (1 + Math.max(0, eff.get(h))) })));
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
      const j = judge(list);
      if (!j) continue;
      if (!best || j.score < best.score) best = j;
      if (best.score < 0.2 && t > 20) break;
    }
    if (!best) return null;
    // take off marked feet that make no difference (fewer lights, a cleaner problem)
    let { list, est, f } = best;
    for (const o of list.filter(o => o.role === ROLE.foot)) {
      const l2 = list.filter(x => x !== o), fr = encode(l2), e2 = estimate(fr, deg, Hc, feetRule);
      if (e2.grade === est.grade && Math.abs(e2.raw - est.raw) < 0.05) { const f2 = fun(e2, fr, G, deg, Hc, feetRule, style); if (f2.pen <= f.pen + 0.01) { list = l2; est = e2; f = f2; } }
    }
    return { frames: encode(list), grade: est.grade, raw: est.raw, feet: feetRule, fun: f.pen, why: f.why, name: PLACES[Math.floor(R() * PLACES.length)] };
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
    handGrade, footGrade, handLoad, estimate, fun, generate, parse, encode, mirrorFrames, vLabel, fontLabel, clock, pullName, PLACES, rng };
})(ZK_DATA);
if (typeof module !== 'undefined') module.exports = ZK;
