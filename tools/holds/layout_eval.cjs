// Scores the current layout (src/data.js): how often the auto-setter makes a problem that hits its grade (estimate within
// 0.3 of the grade's centre) with nothing dull or awkward (fun penalty <= 0.45), per angle and grade. Used to pick the seed
// for place10.py. Run: node layout_eval.cjs [problems per grade, default 10]
const { ZK } = require('./load.cjs');
const N = +process.argv[2] || 10;
const G = { 0: [0, 5], 10: [0, 6], 20: [0, 7], 30: [1, 8], 40: [1, 8] };
let good = 0, all = 0; const lines = [], use = new Set();
for (const a of [0, 10, 20, 30, 40]) {
  const row = [];
  for (let g = G[a][0]; g <= G[a][1]; g++) {
    let ok = 0;
    for (let s = 0; s < N; s++) {
      const r = ZK.generate({ grade: g, angle: a, height: 1750, style: ['mixed', 'moves', 'crimps', 'pinches', 'mixed'][s % 5], seed: 4000 + s * 131 + g * 17 + a, tries: 200 });
      if (!r) continue;
      for (const o of ZK.parse(r.frames)) use.add(o.hole.id);
      if (r.grade === g && Math.abs(r.raw - g) <= 0.3 && r.fun <= 0.45) ok++;
    }
    good += ok; all += N; row.push(`V${g}:${ok}`);
  }
  lines.push(`${String(a).padStart(2)}°  ${row.join(' ')}`);
}
const hands = ZK.placed.filter(h => !h.hold.low && !h.hold.foot);
console.log(`score ${(100 * good / all).toFixed(0)}% (${good}/${all}); hand holds used ${hands.filter(h => use.has(h.id)).length}/${hands.length}`);
console.log(lines.join('\n'));
