// Set 09 (R1) built-in problems for the 2.44 x 3.66 m board: 200 at each of 0/10/20/30/40°, with the app's own auto-setter and grade
// model (core.js + data.js). Same choosing rules and fairness gates as ../set04/problems04.cjs:
//   - the estimate sits within ±0.35 of the grade's centre for a 1.75 m climber,
//   - a 1.60 m climber finds it at most 1 grade harder, a 1.90 m climber at most 0.6 easier,
//   - the mirror image grades within 0.5, and allowing every hold as a foot makes it at most 0.5 easier.
// New for Set 09: levels up to V8 where the holds reach it, a sloper style, and no two holds that share one board light.
//   ANGLES=20 OUT=run/a20.json node problems09.cjs          then once more with FILL=1 for the slots it missed
const fs = require('fs'), path = require('path');
const { ZK } = require('../load.cjs');
const ANGLES = (process.env.ANGLES || '0,10,20,30,40').split(',').map(Number), GRADES = [0, 1, 2, 3, 4, 5, 6, 7, 8];
// A level below the easiest honest one at an angle isn't set (V0 stops at 10°, V1 at 30°): better none than a mislabelled one.
const QUOTA = JSON.parse(fs.readFileSync(path.join(__dirname, process.env.QUOTA || 'quota.json'), 'utf8'));
if (process.env.ONLY) for (const a of ANGLES) for (const g of Object.keys(QUOTA[a])) if (!process.env.ONLY.split(',').includes(g)) delete QUOTA[a][g];   // ONLY=0,1: just these grades
const STYLES = ['mixed', 'crimps', 'moves', 'pinches', 'slopers'];
const WEIGHTS = { slopers: { sloper: 5, pinch: 1.2 } };   // the setter has no sloper style of its own
const CAT = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'sloper', jug: 'jug', minijug: 'jug' };
const SC = { crimps: 'crimp', pinches: 'pinch', moves: 'jug', slopers: 'sloper' };
const oneLightEach = fr => { const l = ZK.parse(fr).map(o => o.hole.led); return new Set(l).size === l.length; };
const handSet = fr => new Set(ZK.parse(fr).filter(o => o.role !== 15).map(o => o.hole.id));
const mirrorSet = s => new Set([...s].map(id => ZK.holeById.get(id).mirror));
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };
const side = fr => { const st = ZK.parse(fr).filter(o => o.role === 12); const x = st.reduce((s, o) => s + o.hole.x, 0) / st.length; return x < ZK.BOARD.w / 2 - 300 ? 'L' : x > ZK.BOARD.w / 2 + 300 ? 'R' : 'C'; };
const use = new Map(), out = [], sets = {}, msets = {}, sides = {};
for (const a of ANGLES) { sets[a] = []; msets[a] = []; sides[a] = { L: 0, C: 0, R: 0 }; }
const moveSet = (fr, a, feet) => { const e = ZK.estimate(fr, a, 1750, feet), m = new Set(); for (const x of e.beta) if (!x.match) m.add(Math.min(x.stay, x.to) + '-' + Math.max(x.stay, x.to)); return m; };
const mirrorMoves = m => new Set([...m].map(k => k.split('-').map(id => ZK.holeById.get(+id).mirror).sort((x, y) => x - y).join('-')));
const addUse = fr => { for (const o of ZK.parse(fr)) use.set(o.hole.id, (use.get(o.hole.id) || 0) + 1); };
const novelty = a => fr => { const hs = handSet(fr), ms = mirrorSet(hs); let over = 0; for (const o of sets[a]) over = Math.max(over, jac(hs, o), jac(ms, o));
  return Math.max(0, over - 0.3) + 0.04 * [...hs].reduce((t, id) => t + (use.get(id) || 0), 0) / hs.size; };
// the fairness gates (see the top); returns null if it passes, or the reason
function fair(r, a, g) {
  const e160 = ZK.estimate(r.frames, a, 1600, r.feet), e190 = ZK.estimate(r.frames, a, 1900, r.feet);
  const mir = ZK.estimate(ZK.mirrorFrames(r.frames), a, 1750, r.feet), open = ZK.estimate(r.frames, a, 1750, 'open');
  if (!e160.grade && e160.grade !== 0 || e160.raw - r.raw > 1.0) return 'short climber';
  if (r.raw - e190.raw > 0.6) return 'tall climber';
  if (Math.abs(mir.raw - r.raw) > 0.5) return 'mirror';
  if (r.raw - open.raw > 0.5) return 'soft with any feet';
  return { r160: e160.raw, r190: e190.raw, mir: mir.raw, open: open.raw };
}
const misses = [];
let slot = 0;
// FILL=1: keep problems09.json and set only the slots it is missing, with looser limits on shared holds; a slot still
// empty then goes to the next grade up at that angle (never to an easier one: no soft grades)
if (process.env.FILL) for (const p of JSON.parse(fs.readFileSync(path.join(__dirname, process.env.OUT || 'problems09.json'), 'utf8'))) {
  delete p.id; delete p.name; delete p.bench; out.push(p);
  sets[p.angle].push(handSet(p.frames)); msets[p.angle].push(moveSet(p.frames, p.angle, p.feet)); sides[p.angle][side(p.frames)]++; addUse(p.frames);
}
const carry = {};
for (const a of ANGLES) for (const g of GRADES) {
  const PER = (QUOTA[a][g] || 0) + (carry[a + '/' + g] || 0), floor = g === Math.min(...Object.keys(QUOTA[a]).map(Number));
  for (let k = out.filter(p => p.angle === a && p.grade === g).length; k < PER; k++, slot++) {
    const st = STYLES[(k + g) % STYLES.length];
    let best = null;
    for (const [nSeeds, maxOver, maxMove, sty, maxErr, maxFun] of [[30, 0.5, 0.4, st, 0.3, 0.45], [80, 0.55, 0.45, st, 0.35, 0.8], [160, 0.65, 0.45, 'mixed', 0.35, 1.2], [200, 0.75, 0.6, 'mixed', floor ? 0.45 : 0.35, 1.6], ...(floor ? [[400, 0.8, 0.65, 'mixed', 0.49, 1.6]] : []), ...(process.env.FILL ? [[400, 0.88, 0.7, 'mixed', floor ? 0.49 : 0.35, 1.6]] : [])]) {
      if (best) break;
      for (let s = 0; s < nSeeds; s++) {
        const r = ZK.generate({ grade: g, angle: a, height: 1750, style: sty === 'slopers' ? 'pinches' : sty, weights: WEIGHTS[sty], seed: 90000 + (process.env.SEED ? +process.env.SEED : 0) + ANGLES[0] * 100003 + slot * 1009 + s * 31, tries: 200, prefer: novelty(a) });
        if (!r || r.grade !== g || !oneLightEach(r.frames)) continue;
        const err = g === 0 ? Math.max(0, r.raw) : Math.abs(r.raw - g);   // V0 is the floor: anything easier is still V0
        if (err > maxErr || r.fun > maxFun) continue;
        const P = ZK.parse(r.frames), hands = P.filter(o => o.role !== 15);
        const hs = new Set(hands.map(o => o.hole.id)), ms = mirrorSet(hs);
        let over = 0; for (const o of sets[a]) over = Math.max(over, jac(hs, o), jac(ms, o));
        if (over > maxOver) continue;
        const mvs = moveSet(r.frames, a, r.feet), mm = mirrorMoves(mvs);
        let mover = 0; for (const o of msets[a]) mover = Math.max(mover, jac(mvs, o), jac(mm, o));
        if (mover > maxMove) continue;
        const f = fair(r, a, g); if (typeof f === 'string') continue;
        const share = SC[sty] ? hands.filter(o => CAT[o.hole.hold.cls] === SC[sty]).length / hands.length : 0.5;
        const meanUse = [...hs].reduce((t, id) => t + (use.get(id) || 0), 0) / hs.size;
        const sd = side(r.frames), sideN = sides[a][sd] / (1 + sides[a].L + sides[a].C + sides[a].R);
        const score = 2 * err + 0.8 * r.fun + (SC[sty] ? 1.2 * Math.max(0, 0.6 - share) : 0) + 1.2 * over + mover + 0.08 * meanUse + 0.8 * sideN
          + 0.5 * Math.max(0, f.r160 - r.raw - 0.5) + 0.5 * Math.abs(f.mir - r.raw);
        if (!best || score < best.score) best = { r, score, st: sty, sd, hs, mvs, f, fit: err + 0.5 * r.fun };
      }
    }
    if (!best) { misses.push(`${a}° V${g}`); if (process.env.FILL && g < 8) carry[a + '/' + (g + 1)] = (carry[a + '/' + (g + 1)] || 0) + 1; continue; }
    out.push({ angle: a, grade: g, style: best.st, frames: best.r.frames, feet: best.r.feet, raw: +best.r.raw.toFixed(2), fun: +best.r.fun.toFixed(2), why: best.r.why,
      r160: +best.f.r160.toFixed(2), r190: +best.f.r190.toFixed(2), mirror: +best.f.mir.toFixed(2), open: +best.f.open.toFixed(2), _fit: best.fit });
    sets[a].push(best.hs); msets[a].push(best.mvs); sides[a][best.sd]++; addUse(best.r.frames);
  }
  if (PER) process.stdout.write(`${a}° V${g}: ${out.filter(p => p.angle === a && p.grade === g).length}/${PER}\n`);
}
out.sort((x, y) => x.angle - y.angle || x.grade - y.grade);
// names and ids, benchmarks (closest to the centre at each grade and angle)
const PL = ZK.PLACES, cnt = new Map(); let ni = 0;
out.forEach((p, i) => { p.id = 'z15-' + String(i + 1).padStart(3, '0'); const nm = PL[ni++ % PL.length]; const c = (cnt.get(nm) || 0) + 1; cnt.set(nm, c); p.name = c === 1 ? nm : nm + ' ' + c; });
for (const a of ANGLES) for (const g of GRADES) { const c = out.filter(p => p.angle === a && p.grade === g).sort((x, y) => x._fit - y._fit)[0]; if (c) c.bench = 1; }
for (const p of out) delete p._fit;
fs.writeFileSync(path.join(__dirname, process.env.OUT || 'problems09.json'), JSON.stringify(out, null, 0));
console.log(out.length, 'problems; missed:', misses.join(', ') || 'none');
const unused = ZK.placed.filter(h => !h.hold.foot && !h.hold.low && !use.get(h.id));
console.log('hand holds never used:', unused.length);
for (const a of ANGLES) console.log(a + '° starts L/C/R', sides[a].L, sides[a].C, sides[a].R);
