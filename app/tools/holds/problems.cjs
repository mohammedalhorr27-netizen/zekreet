// App 2.4: the built-in problem library for Set 01 v10. 100 problems at each of the board's main angles (0°, 10°, 20°,
// 30°, 40°), 500 in all (ids z10-001…z10-500), written to src/starters.js. v10 is a new layout, so the libraries of
// app 2.2 (v8 holds, starters-v8.json, z8-…) and app 2.3 (v9 holds, starters-v9.json, z9-…) can't be climbed on it: they
// go into starters.js as ZK_RETIRED, which the app uses only to show sends already logged on them (it never lists them).
//
// Grades come from core.js estimate(), which climbs each problem with two hands the easiest way (skipping holds,
// matching, crossing), takes each hold's pull direction into account (a sidepull or an undercling only works with the
// body on the right side of it) and uses the marked hand holds as footholds too. Fun comes from core.js fun(): every
// marked hold used, no fighting a hold's direction or campusing on easy problems, no dynos below V3, a real move rhythm
// (not shuffles or a straight ladder), a clear crux without a lone move far harder than the rest, a good hold to finish.
//
// How a problem is chosen: for every slot (angle, grade, style) the auto-setter (core.js generate) makes up to 24
// candidates with fixed seeds (more, with looser limits, when a slot is hard to fill). A candidate must hit the grade,
// with its estimate within 0.3 of the grade's centre, and keep its fun penalty low. Among those the best is the one with
//   - the estimate closest to the grade's centre, and the lowest fun penalty,
//   - the same grade (or one harder at most) for a 1.60 m climber,
//   - for a style problem (crimps, pinches, pockets, moves), the most moves on that grip type,
//   - the least overlap with problems already chosen at that angle, their mirror images included (a problem that is
//     just another one mirrored adds nothing: the app mirrors any problem with one tap),
//   - holds that have been used least so far (so all the hand holds get climbed), and
//   - a start on the side of the board that has had fewer starts at that angle.
// The best-fitting problem of each grade at each angle is marked as that grade's benchmark.
// Run: node problems.cjs   (about ten minutes). Check: node check.cjs, node review.cjs
const fs = require('fs'), path = require('path');
const { ZK } = require('./load.cjs');

const ANGLES = [0, 10, 20, 30, 40];
// grades per angle: the range the holds allow at that angle (check.cjs), weighted to V0–V4, the board's audience
const QUOTA = {
  0: { 0: 20, 1: 22, 2: 21, 3: 17, 4: 12, 5: 8 },
  10: { 0: 14, 1: 21, 2: 20, 3: 17, 4: 14, 5: 9, 6: 5 },
  20: { 0: 10, 1: 18, 2: 19, 3: 18, 4: 15, 5: 10, 6: 6, 7: 4 },
  30: { 1: 14, 2: 20, 3: 19, 4: 17, 5: 13, 6: 9, 7: 6, 8: 2 },
  40: { 1: 4, 2: 22, 3: 20, 4: 18, 5: 15, 6: 11, 7: 7, 8: 3 },
};
// style rotation within a grade: about 45 % mixed, 20 % big moves, 15 % crimps, 12 % pinches/slopers, 8 % pockets
const STYLES = ['mixed', 'moves', 'crimps', 'mixed', 'pinches', 'mixed', 'moves', 'crimps', 'mixed', 'pockets', 'mixed', 'pinches', 'moves', 'mixed', 'crimps'];
const CAT = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'pinch', pocket: 'pocket', jug: 'jug', minijug: 'jug' };
const SC = { crimps: 'crimp', pinches: 'pinch', pockets: 'pocket', moves: 'jug' };

// Problem names: Qatari places (core.js PLACES, which app 2.2 extends). A name is used once plain, then "Name 2", "Name 3"…
const PLACES = ZK.PLACES;
const base = [];   // no problems carried over (see the top)
const retired = ['starters-v8.json', 'starters-v9.json'].flatMap(f => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8')));

const handSet = frames => new Set(ZK.parse(frames).filter(o => o.role !== 15).map(o => o.hole.id));
const mirrorSet = s => new Set([...s].map(id => ZK.holeById.get(id).mirror));
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };
const side = frames => { const st = ZK.parse(frames).filter(o => o.role === 12); const x = st.reduce((s, o) => s + o.hole.x, 0) / st.length; return x < 1100 ? 'L' : x > 1700 ? 'R' : 'C'; };

const use = new Map();           // hand-hold use across the whole library
// inside the setter: steer away from problems this angle already has (and their mirrors) and toward little-used holds
const novelty = a => frames => {
  const hs = handSet(frames), ms = mirrorSet(hs);
  let over = 0; for (const o of sets[a]) over = Math.max(over, jac(hs, o), jac(ms, o));
  const meanUse = [...hs].reduce((t, id) => t + (use.get(id) || 0), 0) / hs.size;
  return 1.0 * Math.max(0, over - 0.3) + 0.04 * meanUse;
};
const out = [], sets = {}, msets = {};   // chosen problems, their hand-hold sets and their moves per angle
for (const a of ANGLES) { sets[a] = []; msets[a] = []; }
// the moves of the easiest way up, as hold pairs: two problems that share holds but not moves climb differently
const moveSet = (frames, a, feet) => {
  const e = ZK.estimate(frames, a, 1750, feet), m = new Set();
  for (const x of e.beta) if (!x.match) m.add(Math.min(x.stay, x.to) + '-' + Math.max(x.stay, x.to));
  return m;
};
const mirrorMoves = m => new Set([...m].map(k => k.split('-').map(id => ZK.holeById.get(+id).mirror).sort((x, y) => x - y).join('-')));
const sides = Object.fromEntries(ANGLES.map(a => [a, { L: 0, C: 0, R: 0 }]));
const addUse = frames => { for (const o of ZK.parse(frames)) if (o.role !== 15 || o.hole.hold.foot) use.set(o.hole.id, (use.get(o.hole.id) || 0) + 1); };
for (const p of base) { out.push({ ...p }); sets[p.angle].push(handSet(p.frames)); sides[p.angle][side(p.frames)]++; addUse(p.frames); }

let slot = 0, misses = [];
for (const a of ANGLES) {
  let carry = 0;                               // a slot no good problem fills goes to the next grade up
  const gList = Object.entries(QUOTA[a]);
  for (const [gi, [gs, n0]] of gList.entries()) {
    const g = +gs, n = n0 + carry; carry = 0;
    const have = base.filter(p => p.angle === a && p.grade === g).length;
    for (let k = have; k < n; k++) {
      const st = STYLES[(k + g) % STYLES.length];
      let best = null;
      // hard slots (easy grades on a steep board have few holds): look wider with looser limits, never a near-copy
      // limits: hold overlap, move overlap, style, distance from the grade's centre, fun penalty
      for (const [nSeeds, maxOver, maxMove, sty, maxErr, maxFun] of [[24, 0.55, 0.4, st, 0.3, 0.45], [60, 0.6, 0.45, st, 0.4, 0.8],
        [140, 0.75, 0.4, 'mixed', 0.45, 1.2], [140, 0.75, 0.45, 'moves', 0.49, 1.6],
        // the easiest grade at an angle has few holds to choose from: allow more shared moves (never more than 60 %)
        ...(gi === 0 ? [[200, 0.8, 0.6, 'mixed', 0.45, 1.2]] : [])]) {
       if (best) break;
       for (let s = 0; s < nSeeds; s++) {
        const r = ZK.generate({ grade: g, angle: a, height: 1750, style: sty, seed: 50000 + slot * 1009 + s * 31 + (sty !== st ? 7 : 0), tries: 200, prefer: novelty(a) });
        if (!r || r.grade !== g) continue;
        const err = Math.abs(r.raw - g);
        if (err > maxErr || r.fun > maxFun) continue;
        const P = ZK.parse(r.frames), hands = P.filter(o => o.role !== 15);
        const hs = new Set(hands.map(o => o.hole.id)), ms = mirrorSet(hs);
        let over = 0;
        for (const o of sets[a]) over = Math.max(over, jac(hs, o), jac(ms, o));
        if (over > maxOver) continue;                                // too close to one we already have
        const mvs = moveSet(r.frames, a, r.feet), mm = mirrorMoves(mvs);
        let mover = 0; for (const o of msets[a]) mover = Math.max(mover, jac(mvs, o), jac(mm, o));
        if (mover > maxMove) continue;
        const short = ZK.estimate(r.frames, a, 1600, r.feet).grade - g;   // a shorter climber
        const share = SC[sty] ? hands.filter(o => CAT[o.hole.hold.cls] === SC[sty]).length / hands.length : 0.5;
        const meanUse = [...hs].reduce((t, id) => t + (use.get(id) || 0), 0) / hs.size;
        const sd = side(r.frames), sideN = sides[a][sd] / (1 + sides[a].L + sides[a].C + sides[a].R);
        const newChips = P.filter(o => o.hole.hold.foot && !use.get(o.hole.id)).length;   // foot chips not used yet
        const score = 2.0 * err + 0.8 * r.fun + (short >= 2 ? 0.6 : short >= 1 ? 0.12 : 0)
          + (SC[sty] ? 1.2 * Math.max(0, 0.6 - share) : 0)
          + 1.2 * over + 1.0 * mover + 0.08 * meanUse + 0.8 * sideN - 0.15 * newChips;
        if (!best || score < best.score) best = { r, score, st: sty, sd, hs, mvs, fit: err + 0.5 * r.fun };
       }
      }
      if (!best) { if (gi < gList.length - 1) carry++; else misses.push(`${a}° V${g} ${st}`); slot++; continue; }
      const id = 'z10-' + String(out.length + 1).padStart(3, '0');
      out.push({ id, name: '', grade: g, angle: a, frames: best.r.frames, feet: best.r.feet, style: best.st, _fit: best.fit });
      sets[a].push(best.hs); msets[a].push(best.mvs); sides[a][best.sd]++; addUse(best.r.frames);
      slot++;
    }
    process.stdout.write(`${a}° V${g}: ${out.filter(p => p.angle === a && p.grade === g).length}/${n}${carry ? ` (${carry} to V${g + 1})` : ''}\n`);
  }
}

// names: keep the 2.1 names, then give each new problem the least-used place name
const count = new Map();
for (const p of out) if (p.name) count.set(p.name, (count.get(p.name) || 0) + 1);
let ni = 0;
for (const p of out) {
  if (p.name) continue;
  let best = null;
  for (let k = 0; k < PLACES.length; k++) {
    const nm = PLACES[(ni + k) % PLACES.length], c = count.get(nm) || 0;
    if (best === null || c < best.c) best = { nm, c };
  }
  ni++;
  count.set(best.nm, best.c + 1);
  p.name = best.c === 0 ? best.nm : best.nm + ' ' + (best.c + 1);
}
// one benchmark per grade per angle: the new problem whose estimate sits closest to its grade
for (const a of ANGLES) for (const g of Object.keys(QUOTA[a])) {
  const c = out.filter(p => p.angle === a && p.grade === +g && p._fit != null).sort((x, y) => x._fit - y._fit)[0];
  if (c) c.bench = 1;
}
for (const p of out) delete p._fit;

const ids = new Set(out.map(p => p.id)), names = new Set(out.map(p => p.name));
if (ids.size !== out.length || names.size !== out.length) throw new Error('ids or names repeat');
fs.writeFileSync(path.join(__dirname, '..', '..', 'src', 'starters.js'),
  `// ${out.length} built-in problems, auto-set on Set 01 ASA v9: 100 at each of 0°, 10°, 20°, 30° and 40° (tools/holds/problems.cjs)\nconst ZK_STARTERS = ` + JSON.stringify(out) + ';\n'
  + `// the v8 and v9 libraries (apps 2.2 and 2.3), kept only so sends logged on them still show in the logbook\nconst ZK_RETIRED = ` + JSON.stringify(retired) + ';\n');
const unused = ZK.placed.filter(h => !h.hold.low && !h.hold.foot && !use.get(h.id));
console.log(`\n${out.length} problems; benchmarks ${out.filter(p => p.bench).length}; slots missed: ${misses.length ? misses.join(', ') : 'none'}`);
console.log('hand holds never used:', unused.length, unused.map(h => h.hold.id).join(' '));
console.log('foot chips never used:', ZK.placed.filter(h => h.hold.foot && !use.get(h.id)).map(h => h.hold.id).join(' ') || 'none');
for (const a of ANGLES) console.log(a + '° starts L/C/R', sides[a].L, sides[a].C, sides[a].R);
