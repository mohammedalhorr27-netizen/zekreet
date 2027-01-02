// problems1000.json -> problems1000.md, a list to read or climb from
const fs = require('fs'), path = require('path');
const { ZK } = require('../load.cjs');
const P = JSON.parse(fs.readFileSync(path.join(__dirname, 'problems1000.json'), 'utf8'));
const R = { 12: 'start', 13: 'hand', 14: 'finish', 15: 'foot' };
const KIND = { jug: 'jug', finish: 'finish jug', minijug: 'mini jug', edge: 'edge', rail: 'rail', undercling: 'undercling', crimp: 'crimp', micro: 'micro crimp', fingeredge: 'finger edge', pinch: 'pinch', sloper: 'sloper', chip: 'foot chip', smear: 'smear pad' };
const STY = { mixed: 'mixed', crimps: 'crimps', moves: 'big moves', pinches: 'pinches and slopers', slopers: 'slopers' };
const lab = o => `${o.hole.label} (${o.hole.hold.id} ${KIND[o.hole.hold.kind]})`;
let md = '# Set 09: 1000 problems\n\nGrades are estimates, and Set 09 is an untested prototype: don’t mount or climb on it until it has passed strength tests.\n';
for (const a of [0, 10, 20, 30, 40]) {
  const ps = P.filter(p => p.angle === a);
  md += `\n## ${a}° (${ps.length} problems)\n\n`;
  for (const g of [0, 1, 2, 3, 4, 5, 6, 7, 8]) {
    const gs = ps.filter(p => p.grade === g); if (!gs.length) continue;
    md += `### V${g} at ${a}° (${gs.length})\n\n| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |\n|---|---|---|---|---|---|---|---|\n`;
    for (const p of gs) {
      const O = ZK.parse(p.frames), by = r => O.filter(o => o.role === r).sort((x, y) => x.hole.y - y.hole.y).map(lab).join(', ') || '–';
      const feet = p.feet === 'open' ? (by(15) === '–' ? 'any' : 'any (suggested: ' + by(15) + ')') : by(15);
      md += `| ${p.id}${p.bench ? ' ★' : ''} | ${p.name} | ${STY[p.style]} | ${by(12)} | ${by(13)} | ${by(14)} | ${feet} | ${p.r160.toFixed(1)} / ${p.raw.toFixed(1)} / ${p.r190.toFixed(1)} |\n`;
    }
    md += '\n';
  }
}
fs.writeFileSync(path.join(__dirname, 'problems1000.md'), md);
