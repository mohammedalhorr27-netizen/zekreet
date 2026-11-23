const { ZK } = require('./load.cjs');
const DEGS = [0, 10, 20, 30, 40];   // app 2.1: the board's main angles
const out = {}, use = new Map(), useAt = Object.fromEntries(DEGS.map(d => [d, new Map()]));
for (const deg of DEGS) {
  const row = [];
  for (let G = 0; G <= 8; G++) {
    let ok = 0, err = 0, n = 30, side = { L: 0, C: 0, R: 0 };
    for (let s = 1; s <= n; s++) {
      const r = ZK.generate({ grade: G, angle: deg, height: 1750, seed: s * 7919 + G * 31 + deg, tries: 160 });
      if (!r) continue;
      if (r.grade === G) ok++; err += Math.abs(r.raw - G);
      const P = ZK.parse(r.frames);
      const st = P.filter(o => o.role === 12); const x = st.reduce((a, o) => a + o.hole.x, 0) / st.length;
      side[x < 1100 ? 'L' : x > 1700 ? 'R' : 'C']++;
      for (const o of P) { use.set(o.hole.id, (use.get(o.hole.id) || 0) + 1); useAt[deg].set(o.hole.id, (useAt[deg].get(o.hole.id) || 0) + 1); }
    }
    row.push(`V${G}: ${ok}/${n} exact, mean err ${(err / n).toFixed(2)}, L/C/R ${side.L}/${side.C}/${side.R}`);
  }
  out[deg] = row;
}
for (const d in out) { console.log('--- ' + d + '°'); out[d].forEach(x => console.log('  ' + x)); }
const unused = ZK.placed.filter(h => !use.get(h.id));
console.log('holds never used by the auto-setter:', unused.length, unused.map(h => h.label + ' ' + h.hold.id + ' ' + h.hold.cls).join(', '));
for (const d of DEGS) console.log(d + '°: holds used', [...useAt[d].keys()].length);
// easiest hand hold per angle and hardest
for (const d of DEGS) { const g = ZK.holds.map(h => ZK.handGrade(h, d)); console.log(d + '°', 'hold grades min', Math.min(...g), 'max', Math.max(...g)); }
