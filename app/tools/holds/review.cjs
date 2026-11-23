// App 2.3: review the built-in library (src/starters.js) the way a setter would before opening it.
// For every problem: does the grade model agree with its grade (and how close to the grade's centre), does it hold for a
// shorter and a taller climber and mirrored, and what does core.js fun() find dull or awkward. Then a summary.
// Run: node review.cjs [path/to/starters.js]   (a few seconds)
const fs = require('fs'), path = require('path');
const { ZK } = require('./load.cjs');
const file = process.argv[2] || path.join(__dirname, '..', '..', 'src', 'starters.js');
const g = {}; new Function('g', fs.readFileSync(file, 'utf8').replace(/^const (\w+)/gm, 'g.$1'))(g);
const lib = g.ZK_STARTERS, H = 1750;
const q = (a, f) => { a = a.slice().sort((x, y) => x - y); return a[Math.floor(f * (a.length - 1))]; };
const rows = lib.map(p => {
  const e = ZK.estimate(p.frames, p.angle, H, p.feet);
  const f = ZK.fun(e, p.frames, p.grade, p.angle, H, p.feet, p.style || 'mixed');
  const s = ZK.estimate(p.frames, p.angle, 1600, p.feet), t = ZK.estimate(p.frames, p.angle, 1900, p.feet);
  const m = ZK.estimate(ZK.mirrorFrames(p.frames), p.angle, H, p.feet);
  const mv = e.beta.filter(x => !x.match);
  return { p, e, f, short: s.grade - p.grade, tall: t.grade - p.grade, mirror: m.grade - e.grade, mv };
});
const n = rows.length, pct = k => (100 * k / n).toFixed(0) + '%';
const exact = rows.filter(r => r.e.grade === r.p.grade).length;
const solid = rows.filter(r => r.e.grade === r.p.grade && Math.abs(r.e.raw - r.p.grade) <= 0.3).length;
const clean = rows.filter(r => r.f.pen < 0.3).length;
console.log(`${n} problems in ${path.basename(file)}`);
console.log(`GRADES  model agrees: ${exact} (${pct(exact)})   within 0.3 of the grade's centre: ${solid} (${pct(solid)})`);
console.log(`        off by one: ${rows.filter(r => Math.abs(r.e.grade - r.p.grade) === 1).length}, by two or more: ${rows.filter(r => Math.abs(r.e.grade - r.p.grade) >= 2).length}`);
console.log(`        1.60 m climber: same ${rows.filter(r => r.short <= 0).length}, +1 ${rows.filter(r => r.short === 1).length}, +2 or more ${rows.filter(r => r.short >= 2).length}`
  + `   1.90 m: same ${rows.filter(r => r.tall >= 0).length}, -1 ${rows.filter(r => r.tall === -1).length}, -2 or more ${rows.filter(r => r.tall <= -2).length}`);
console.log(`        mirrored: same ${rows.filter(r => r.mirror === 0).length}, differs by one ${rows.filter(r => Math.abs(r.mirror) === 1).length}, more ${rows.filter(r => Math.abs(r.mirror) > 1).length}`);
console.log(`FUN     nothing to fix (penalty < 0.3): ${clean} (${pct(clean)})   median penalty ${q(rows.map(r => r.f.pen), 0.5).toFixed(2)}, worst 10% above ${q(rows.map(r => r.f.pen), 0.9).toFixed(2)}`);
const why = {}; for (const r of rows) for (const w of r.f.why) why[w] = (why[w] || 0) + 1;
console.log('        issues:', Object.entries(why).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', ') || 'none');
const all = rows.flatMap(r => r.mv);
console.log(`MOVES   per problem median ${q(rows.map(r => r.mv.length), 0.5)} (range ${q(rows.map(r => r.mv.length), 0)}–${q(rows.map(r => r.mv.length), 1)}),`
  + ` move length median ${Math.round(q(all.map(m => m.len), 0.5))} mm, crosses ${all.filter(m => m.cross).length}, dynos ${all.filter(m => m.len > 0.55 * H).length},`
  + ` sidepulls/underclings used the right way ${all.filter(m => { const h = ZK.holeById.get(m.stay).hold, a = Math.abs(((h.rot % 360) + 540) % 360 - 180); return a > 45 && m.dir < 0.3; }).length}`);
const used = new Set(); for (const r of rows) for (const o of ZK.parse(r.p.frames)) used.add(o.hole.id);
const hands = ZK.placed.filter(h => !h.hold.low && !h.hold.foot), chips = ZK.placed.filter(h => h.hold.foot);
console.log(`HOLDS   hand holds used ${hands.filter(h => used.has(h.id)).length}/${hands.length}, foot chips used ${chips.filter(h => used.has(h.id)).length}/${chips.length}`);
for (const a of [0, 10, 20, 30, 40]) {
  const at = rows.filter(r => r.p.angle === a), gs = {};
  for (const r of at) gs[r.p.grade] = (gs[r.p.grade] || 0) + 1;
  console.log(`  ${String(a).padStart(2)}°  ${Object.entries(gs).map(([k, v]) => `V${k}:${v}`).join(' ')}  agrees ${at.filter(r => r.e.grade === r.p.grade).length}/${at.length}, clean ${at.filter(r => r.f.pen < 0.3).length}, benchmarks ${at.filter(r => r.p.bench).length}`);
}
const worst = rows.slice().sort((a, b) => (Math.abs(b.e.raw - b.p.grade) + b.f.pen) - (Math.abs(a.e.raw - a.p.grade) + a.f.pen)).slice(0, 8);
console.log('WORST');
for (const r of worst) console.log(`  ${r.p.id} ${r.p.name} ${r.p.angle}° V${r.p.grade}: model ${r.e.raw.toFixed(2)}, fun ${r.f.pen.toFixed(2)} ${r.f.why.join(', ')}`);
