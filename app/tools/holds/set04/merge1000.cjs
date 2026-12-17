// Merge the per-angle runs (run1000/a<angle>.json, made by problems04.cjs with QUOTA=quota1000.json) into one
// library of 1000, give ids z14-0001… (the 2.44 x 3.66 m board; app 2.6's z13- library was set on the 2.80 x 3.95 m
// layout) and place names, mark one benchmark per grade per angle, and write problems1000.json and
// ../../../src/starters.js (the library it replaces moves to ZK_RETIRED).
// Then re-estimate every problem with the app's own core.js + data.js (../load.cjs): grade and hole ids must agree.
const fs = require('fs'), path = require('path');
const { ZK } = require('../load.cjs');
const PFX = 'z14-', lib = [];
for (const a of [0, 10, 20, 30, 40]) lib.push(...JSON.parse(fs.readFileSync(path.join(__dirname, 'run1000', 'a' + a + '.json'), 'utf8')));
lib.sort((x, y) => x.angle - y.angle || x.grade - y.grade || x.raw - y.raw);
const PL = ZK.PLACES, cnt = new Map(); let ni = 0;
lib.forEach((p, i) => {
  p.id = PFX + String(i + 1).padStart(4, '0'); delete p.bench;
  const nm = PL[ni++ % PL.length]; const c = (cnt.get(nm) || 0) + 1; cnt.set(nm, c); p.name = c === 1 ? nm : nm + ' ' + c;
});
const centre = p => p.grade === 0 ? Math.max(0, p.raw) : Math.abs(p.raw - p.grade);
for (const a of [0, 10, 20, 30, 40]) for (let g = 0; g <= 5; g++) {
  const c = lib.filter(p => p.angle === a && p.grade === g).sort((x, y) => (x.fun || 0) + centre(x) - (y.fun || 0) - centre(y))[0];
  if (c) c.bench = 1;
}
// check with the app's core
let bad = 0;
for (const p of lib) {
  const e = ZK.estimate(p.frames, p.angle, 1750, p.feet);
  const holes = ZK.parse(p.frames);
  if (holes.length !== (p.frames.match(/p\d+r/g) || []).length || holes.some(o => !o.hole.hold)) { bad++; console.log('hole mismatch', p.id); }
  else if (e.grade !== p.grade || Math.abs(e.raw - p.raw) > 0.02) { bad++; console.log('grade mismatch', p.id, p.grade, p.raw, '→ app', e.grade, e.raw.toFixed(2)); }
}
const tab = {}; for (const p of lib) { tab[p.angle] = tab[p.angle] || {}; tab[p.angle]['V' + p.grade] = (tab[p.angle]['V' + p.grade] || 0) + 1; }
console.log(lib.length, 'problems; app core disagrees on', bad); console.table(tab);
fs.writeFileSync(path.join(__dirname, 'problems1000.json'), JSON.stringify(lib));
if (bad || process.env.DRY) process.exit(bad ? 1 : 0);
// starters.js
const SRC = path.join(__dirname, '..', '..', '..', 'src', 'starters.js');
const g = {}; new Function('g', fs.readFileSync(SRC, 'utf8').replace(/^const (\w+)/gm, 'g.$1'))(g);
const old = g.ZK_STARTERS[0].id.startsWith(PFX) ? [] : g.ZK_STARTERS, oldIds = new Set(old.map(p => p.id));
if (old.length) fs.writeFileSync(path.join(__dirname, '..', 'starters-' + old[0].id.split('-')[0] + '.json'), JSON.stringify(old));
const retired = (g.ZK_RETIRED || []).filter(p => !oldIds.has(p.id)).concat(old.map(p => ({ id: p.id, name: p.name, grade: p.grade, angle: p.angle, frames: p.frames, feet: p.feet, style: p.style })));
const keep = p => { const o = { id: p.id, name: p.name, grade: p.grade, angle: p.angle, frames: p.frames, feet: p.feet, style: p.style }; if (p.bench) o.bench = 1; return o; };
fs.writeFileSync(SRC, '// 1000 built-in problems on Set 04 (v13b) on the 2.44 x 3.66 m board: 200 at each of 0°, 10°, 20°, 30° and 40°, V0–V5 (tools/holds/set04/problems04.cjs, merge1000.cjs)\n'
  + 'const ZK_STARTERS = ' + JSON.stringify(lib.map(keep)) + ';\n'
  + '// earlier libraries (z8-, z9-, z13-: apps 2.2–2.6): never listed, kept so sends logged on them still find their problem\n'
  + 'const ZK_RETIRED = ' + JSON.stringify(retired) + ';\n');
console.log('wrote starters.js:', lib.length, 'starters,', retired.length, 'retired');
