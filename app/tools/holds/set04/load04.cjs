// Loads the app's core.js (grade model, estimator, auto-setter) with Set 04 (v13) in place of the app's hold set.
// Patches, as text, only what Set 04 needs: holds from data04.json, screw-on chips/smears at free positions (extra holes),
// and grade curves at 0/10/20/30/40 (a missing grade = the hold can't be used as a hand hold at that angle).
const fs = require('fs'), path = require('path');
const SRC = path.join(__dirname, '..', '..', '..', 'src');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, 'data04.json'), 'utf8'));
let core = fs.readFileSync(path.join(SRC, 'core.js'), 'utf8');
const rep = (a, b) => { if (!core.includes(a)) throw new Error('patch not found: ' + a.slice(0, 60)); core = core.replace(a, b); };
// holds: build objects directly
rep(/const holds = DATA\.holds\.map\(a => \{[\s\S]*?\n  \}\);\n/.exec(core)[0],
`const holds = DATA.holds.map(a => ({ id: a.id, fam: a.fam, g: a.gc ? Math.round(a.gc[0]) : null, cls: a.cls, type: TYPE[a.cls], grip: a.grip, incut: a.inc,
    gc: a.gc, name: a.name, kind: a.type, note: a.note, theme: a.theme, twin: a.twin, foot: a.cls === 'foot', pts: [], lip: [] }));
`);
rep(/for \(const \[id, c, r, rot, drop\] of DATA\.place\) \{[\s\S]*?\n  \}\n/.exec(core)[0],
`let extra = 2000;
  for (const p of DATA.place) {
    let hole = holeById.get(holeIdAt(p.c, p.r));
    if (!hole || Math.abs(hole.x - (BOARD.x0 + 200 * p.c)) > 1 || Math.abs(hole.y - (BOARD.y0 + 200 * (p.r - 1))) > 1) {   // a screw-on hold off the T-nut grid
      hole = { id: extra++, x: BOARD.x0 + 200 * p.c, y: BOARD.y0 + 200 * (p.r - 1), main: false, label: p.pos, hold: null };
      holes.push(hole); holeById.set(hole.id, hole);
    }
    const h = holdById.get(p.id);
    hole.hold = h; hole.label = p.pos; h.hole = hole; h.rot = p.rot; h.c = p.c; h.r = p.r; h.low = hole.y <= FOOT_BAND;
  }
  for (const h of holes) if (h.id >= 2000) { const m = holes.find(o => o.hold && Math.abs(o.x - (BOARD.w - h.x)) < 2 && Math.abs(o.y - h.y) < 2); h.mirror = m ? m.id : h.id; }
`);
rep(/function handGrade\(h, deg\) \{[\s\S]*?\n  \}\n/.exec(core)[0],
`function handGrade(h, deg) {
    if (h.foot || !h.gc) return 99;
    const d = Math.max(0, Math.min(40, deg)), k = Math.min(3, Math.floor(d / 10)), t = (d - 10 * k) / 10;
    const a = h.gc[k], b = h.gc[k + 1];
    if (a == null) return 99;
    if (t === 0) return a;
    if (b == null) return 99;
    return a + (b - a) * t;
  }
`);
const src = fs.readFileSync(path.join(SRC, 'i18n.js'), 'utf8') + '\n' + core + '\nmodule.exports = { ZK, DATA: ZK_DATA };';
const m = { exports: {} };
new Function('module', 'navigator', 'document', 'ZK_DATA', src.replace(/^const ZK_DATA[^\n]*\n/m, ''))(m, { languages: ['en'] }, {}, D);
module.exports = m.exports;
