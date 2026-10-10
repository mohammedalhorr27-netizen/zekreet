const { ZK } = require('./load.cjs');
const CAT = { crimp: 'crimp', edge: 'crimp', pinch: 'pinch', sloper: 'pinch', pocket: 'pocket', jug: 'jug', minijug: 'jug' };
const SC = { crimps: 'crimp', pinches: 'pinch', pockets: 'pocket', moves: 'jug' };
// app 2.1: six problems at each of the board's main angles, 0, 10, 20, 30 and 40 degrees, a grade ladder per angle
// that follows how the holds grade up as the board steepens
const plan = [
  [0, 0, 'mixed'], [0, 1, 'moves'], [0, 2, 'mixed'], [0, 2, 'pockets'], [0, 3, 'crimps'], [0, 4, 'mixed'],
  [10, 0, 'moves'], [10, 1, 'mixed'], [10, 2, 'crimps'], [10, 3, 'pinches'], [10, 3, 'mixed'], [10, 4, 'crimps'],
  [20, 0, 'mixed'], [20, 1, 'moves'], [20, 2, 'mixed'], [20, 3, 'pockets'], [20, 4, 'crimps'], [20, 5, 'mixed'],
  [30, 1, 'moves'], [30, 2, 'mixed'], [30, 3, 'crimps'], [30, 4, 'pinches'], [30, 5, 'mixed'], [30, 6, 'mixed'],
  [40, 2, 'moves'], [40, 3, 'mixed'], [40, 4, 'crimps'], [40, 5, 'pinches'], [40, 6, 'mixed'], [40, 7, 'mixed'],
];
const used = new Set(), out = [];
plan.forEach(([a, g, st], i) => {
  let best = null;
  for (let s = 0; s < 60 && !(best && s >= (SC[st] ? 60 : 12)); s++) {   // style problems search every seed for the best style share
    const r = ZK.generate({ grade: g, angle: a, height: 1750, style: st, seed: 1000 + i * 97 + s * 13, tries: 240 });
    if (!r || r.grade !== g) continue;
    const hands = ZK.parse(r.frames).filter(o => o.role !== 15);
    const share = SC[st] ? hands.filter(o => CAT[o.hole.hold.cls] === SC[st]).length / hands.length : 0.5;
    const score = share - Math.abs(r.raw - g) * 0.5 - (used.has(r.name) ? 1 : 0);
    if (!best || score > best.score) best = { r, score, share };
  }
  if (!best) throw new Error(`no problem at V${g} ${a}° ${st}`);
  let name = best.r.name; if (used.has(name)) name = ZK.PLACES.find(p => !used.has(p)); used.add(name);
  out.push({ id: 'z8-' + String(i + 1).padStart(2, '0'), name, grade: g, angle: a, frames: best.r.frames, feet: best.r.feet, style: st });
  console.log(out[out.length - 1].id, name, 'V' + g, a + '°', st, 'share', best.share.toFixed(2), 'raw', best.r.raw.toFixed(2));
});
require('fs').writeFileSync(require('path').join(__dirname, '..', '..', 'src', 'starters.js'), '// ' + out.length + ' built-in problems, auto-set on Set 01 ASA v8 at 0°, 10°, 20°, 30° and 40°\nconst ZK_STARTERS = ' + JSON.stringify(out) + ';\n');
