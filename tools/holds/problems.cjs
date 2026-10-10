// App 2.2: the built-in problem library. 100 problems at each of the board's main angles (0°, 10°, 20°, 30°, 40°),
// 500 in all, written to src/starters.js. The 30 starters of app 2.1 (starters-2.1.json, ids z8-01…z8-30) are kept
// as they were, so sends logged on them stay linked; the other 470 get ids z8-031…z8-500.
//
// How a problem is chosen: for every slot (angle, grade, style) the auto-setter (core.js generate) makes up to 40
// candidates with fixed seeds. A candidate must hit the grade exactly. Among those the best is the one with
//   - the estimate closest to the grade (raw grade, not rounded),
//   - 5 to 9 hand moves,
//   - for a style problem (crimps, pinches, pockets, moves), the most moves on that grip type,
//   - the least overlap with problems already chosen at that angle, their mirror images included (a problem that is
//     just another one mirrored adds nothing: the app mirrors any problem with one tap),
//   - holds that have been used least so far (so all 180 holds get climbed), and
//   - a start on the side of the board that has had fewer starts at that angle.
// The best-fitting problem of each grade at each angle is marked as that grade's benchmark.
// Run: node problems.cjs   (about two minutes). Check: node check.cjs
const fs = require('fs'), path = require('path');
const { ZK } = require('./load.cjs');

const ANGLES = [0, 10, 20, 30, 40];
// grades per angle: the range the holds allow at that angle (check.cjs), weighted to V0–V4, the board's audience
const QUOTA = {
  0: { 0: 22, 1: 22, 2: 20, 3: 16, 4: 12, 5: 8 },
  10: { 0: 18, 1: 20, 2: 19, 3: 16, 4: 13, 5: 9, 6: 5 },
  20: { 0: 14, 1: 17, 2: 18, 3: 17, 4: 14, 5: 10, 6: 6, 7: 4 },
  30: { 1: 18, 2: 19, 3: 18, 4: 16, 5: 13, 6: 9, 7: 5, 8: 2 },
  40: { 1: 14, 2: 18, 3: 18, 4: 17, 5: 14, 6: 10, 7: 6, 8: 3 },
};
// style rotation within a grade: about 45 % mixed, 20 % big moves, 15 % crimps, 12 % pinches/slopers, 8 % pockets
const STYLES = ['mixed', 'moves', 'crimps', 'mixed', 'pinches', 'mixed', 'moves', 'crimps', 'mixed', 'pockets', 'mixed', 'pinches', 'moves', 'mixed', 'crimps'];
const CAT = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'pinch', pocket: 'pocket', jug: 'jug', minijug: 'jug' };
const SC = { crimps: 'crimp', pinches: 'pinch', pockets: 'pocket', moves: 'jug' };

// Problem names: Qatari places (core.js PLACES, which app 2.2 extends). A name is used once plain, then "Name 2", "Name 3"…
const PLACES = ZK.PLACES;
const base = JSON.parse(fs.readFileSync(path.join(__dirname, 'starters-2.1.json'), 'utf8'));

const handSet = frames => new Set(ZK.parse(frames).filter(o => o.role !== 15).map(o => o.hole.id));
const mirrorSet = s => new Set([...s].map(id => ZK.holeById.get(id).mirror));
const jac = (a, b) => { let i = 0; for (const x of a) if (b.has(x)) i++; return i / (a.size + b.size - i || 1); };
const side = frames => { const st = ZK.parse(frames).filter(o => o.role === 12); const x = st.reduce((s, o) => s + o.hole.x, 0) / st.length; return x < 1100 ? 'L' : x > 1700 ? 'R' : 'C'; };

const use = new Map();           // hand-hold use across the whole library
const out = [], sets = {};       // chosen problems, and their hand-hold sets per angle
for (const a of ANGLES) sets[a] = [];
const sides = Object.fromEntries(ANGLES.map(a => [a, { L: 0, C: 0, R: 0 }]));
const addUse = frames => { for (const id of handSet(frames)) use.set(id, (use.get(id) || 0) + 1); };
for (const p of base) { out.push({ ...p }); sets[p.angle].push(handSet(p.frames)); sides[p.angle][side(p.frames)]++; addUse(p.frames); }

let slot = 0, misses = [];
for (const a of ANGLES) {
  for (const [gs, n] of Object.entries(QUOTA[a])) {
    const g = +gs;
    const have = base.filter(p => p.angle === a && p.grade === g).length;
    for (let k = have; k < n; k++) {
      const st = STYLES[(k + g) % STYLES.length];
      let best = null;
      // easy grades on a steep board have few holds to choose from: if nothing new turns up, look wider (more seeds,
      // any style) and accept a little more overlap, but never a near-copy
      for (const [nSeeds, maxOver, sty] of [[40, 0.55, st], [140, 0.62, 'mixed'], [140, 0.62, 'moves']]) {
       if (best) break;
       for (let s = 0; s < nSeeds; s++) {
        const r = ZK.generate({ grade: g, angle: a, height: 1750, style: sty, seed: 50000 + slot * 1009 + s * 31 + (sty !== st ? 7 : 0), tries: 200 });
        if (!r || r.grade !== g) continue;
        const P = ZK.parse(r.frames), hands = P.filter(o => o.role !== 15);
        const hs = new Set(hands.map(o => o.hole.id)), ms = mirrorSet(hs);
        let over = 0;
        for (const o of sets[a]) over = Math.max(over, jac(hs, o), jac(ms, o));
        if (over > maxOver) continue;                                // too close to one we already have
        const moves = hands.length - 1;
        const share = SC[sty] ? hands.filter(o => CAT[o.hole.hold.cls] === SC[sty]).length / hands.length : 0.5;
        const meanUse = [...hs].reduce((t, id) => t + (use.get(id) || 0), 0) / hs.size;
        const sd = side(r.frames), sideN = sides[a][sd] / (1 + sides[a].L + sides[a].C + sides[a].R);
        const score = 2.0 * Math.abs(r.raw - g)
          + (moves < 5 ? 0.25 * (5 - moves) : 0) + (moves > 9 ? 0.2 * (moves - 9) : 0)
          + (SC[sty] ? 1.2 * Math.max(0, 0.6 - share) : 0)
          + 1.2 * over + 0.08 * meanUse + 0.8 * sideN;
        if (!best || score < best.score) best = { r, score, st: sty, sd, hs, fit: Math.abs(r.raw - g) };
       }
      }
      if (!best) { misses.push(`${a}° V${g} ${st}`); slot++; continue; }
      const id = 'z8-' + String(out.length + 1).padStart(3, '0');
      out.push({ id, name: '', grade: g, angle: a, frames: best.r.frames, feet: best.r.feet, style: best.st, _fit: best.fit });
      sets[a].push(best.hs); sides[a][best.sd]++; addUse(best.r.frames);
      slot++;
    }
    process.stdout.write(`${a}° V${g}: ${out.filter(p => p.angle === a && p.grade === g).length}/${n}\n`);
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
  `// ${out.length} built-in problems, auto-set on Set 01 ASA v8: 100 at each of 0°, 10°, 20°, 30° and 40° (tools/holds/problems.cjs)\nconst ZK_STARTERS = ` + JSON.stringify(out) + ';\n');
const unused = ZK.placed.filter(h => !h.hold.low && !use.get(h.id));
console.log(`\n${out.length} problems; benchmarks ${out.filter(p => p.bench).length}; slots missed: ${misses.length ? misses.join(', ') : 'none'}`);
console.log('hand holds never used:', unused.length, unused.map(h => h.hold.id).join(' '));
for (const a of ANGLES) console.log(a + '° starts L/C/R', sides[a].L, sides[a].C, sides[a].R);
