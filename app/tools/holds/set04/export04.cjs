// problems04.json -> problems04.md (a list to climb from) and page04.json (for the board viewer page)
const fs = require('fs'), path = require('path');
const { ZK } = require('./load04.cjs');
const P = JSON.parse(fs.readFileSync(path.join(__dirname, process.env.IN || 'problems04.json'), 'utf8'));
const R = { 12: 'start', 13: 'hand', 14: 'finish', 15: 'foot' };
const KIND = { jug: 'jug', finish: 'finish jug', minijug: 'mini jug', edge: 'edge', rail: 'rail', undercling: 'undercling', crimp: 'crimp', micro: 'micro crimp', fingeredge: 'finger edge', pinch: 'pinch', sloper: 'sloper', chip: 'foot chip', smear: 'smear pad' };
const STY = { mixed: 'mixed', crimps: 'crimps', moves: 'big moves', pinches: 'pinches and slopers' };
const lab = o => `${o.hole.label} (${o.hole.hold.id.replace('Z4-', '#')} ${KIND[o.hole.hold.kind]})`;
let md = '';
const page = [];
for (const a of [0, 10, 20, 30, 40]) {
  const ps = P.filter(p => p.angle === a);
  md += `\n## ${a}° (${ps.length} problems)\n\n`;
  for (const g of [0, 1, 2, 3, 4, 5]) {
    const gs = ps.filter(p => p.grade === g); if (!gs.length) continue;
    md += `### V${g} at ${a}° (${gs.length})\n\n| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |\n|---|---|---|---|---|---|---|---|\n`;
    for (const p of gs) {
      const O = ZK.parse(p.frames), by = r => O.filter(o => o.role === r).sort((x, y) => x.hole.y - y.hole.y).map(lab).join(', ') || '–';
      const feet = p.feet === 'open' ? (by(15) === '–' ? 'any' : 'any (suggested: ' + by(15) + ')') : by(15);
      md += `| ${p.id}${p.bench ? ' ★' : ''} | ${p.name} | ${STY[p.style]} | ${by(12)} | ${by(13)} | ${by(14)} | ${feet} | ${p.r160.toFixed(1)} / ${p.raw.toFixed(1)} / ${p.r190.toFixed(1)} |\n`;
      page.push({ id: p.id, name: p.name, a, g, bench: !!p.bench, style: STY[p.style], feet: p.feet, raw: p.raw, r160: p.r160, r190: p.r190, mirror: p.mirror,
        holds: O.map(o => [o.hole.hold.id, o.role]) });
    }
    md += '\n';
  }
}
fs.writeFileSync(path.join(__dirname, (process.env.IN || 'problems04.json').replace('.json', '.md')), md);
const holds = ZK.placed.map(h => ({ id: h.hold.id, name: h.hold.name, kind: h.hold.kind, tier: h.hold.fam, pos: h.label, x: h.x, y: h.y, rot: h.hold.rot,
  g: h.hold.gc ? h.hold.gc.map(v => v == null ? null : +v.toFixed(1)) : null }));
fs.writeFileSync(path.join(__dirname, process.env.IN ? 'page1000.json' : 'page04.json'), JSON.stringify({ holds, problems: page }));
console.log('ok', page.length);
