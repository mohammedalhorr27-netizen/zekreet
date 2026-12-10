const { ZK } = require('./load04.cjs');
console.log('placed', ZK.placed.length);
for (const d of [0,10,20,30,40]) { const g = ZK.placed.filter(h=>!h.hold.foot && !h.hold.low).map(h => ZK.handGrade(h.hold, d)).filter(x=>x<50); console.log(d+'°', 'usable hand holds', g.length, 'min', Math.min(...g).toFixed(1), 'max', Math.max(...g).toFixed(1)); }
for (const deg of [0,10,20,30,40]) {
  const row = [];
  for (let G = 0; G <= 6; G++) {
    let ok = 0, n = 8, err = 0;
    for (let s = 1; s <= n; s++) { const r = ZK.generate({ grade: G, angle: deg, height: 1750, seed: s * 7919 + G * 31 + deg, tries: 120 }); if (r && r.grade === G) ok++; if (r) err += Math.abs(r.raw - G); }
    row.push(`V${G} ${ok}/${n} (${(err/n).toFixed(2)})`);
  }
  console.log(deg + '°: ' + row.join('  '));
}
