// Writes test vectors with the app's own encoder (src/lights.js): what to light, and the bytes the app sends for it.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../src/lights.js'), 'utf8');
const enc = new Function(src.split('// ---- the Bluetooth link')[0] + '\nreturn { ledShowBytes, ledCmd };')();
const cases = [];
const add = (name, list, bytes) => cases.push({ name, list, bytes: Array.from(bytes) });
const lit = n => Array.from({ length: n }, (_, i) => ({ led: (i * 37 + 5) % 463, rgb: [(i * 7) % 256, 255 - i, (i * 13) % 256] }));
add('problem8', lit(8), enc.ledShowBytes(lit(8)));
add('big120', lit(120), enc.ledShowBytes(lit(120)));                        // three parts
add('last_led', [{ led: 462, rgb: [0, 255, 106] }], enc.ledShowBytes([{ led: 462, rgb: [0, 255, 106] }]));
add('clear', [], enc.ledShowBytes([]));
// a corrupted frame must be dropped, and the next good one still shown
const good = Array.from(enc.ledShowBytes(lit(3))), bad = good.slice(); bad[6] ^= 0xff;
add('bad_then_good', lit(3), [...bad, ...good]);
// noise and a cut-off frame before a good one
add('noise_then_good', lit(5), [0x55, 0x03, 0x02, 0x01, 0x09, ...Array.from(enc.ledShowBytes(lit(5)))]);
// 200 random cases: up to 40 bytes of junk (start bytes included), then one good message
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
for (let k = 0; k < 200; k++) {
  const junk = Array.from({ length: Math.floor(rnd() * 40) }, () => rnd() < 0.2 ? 1 : Math.floor(rnd() * 256));
  const list = lit(1 + Math.floor(rnd() * 30)).map(o => ({ led: (o.led + k) % 463, rgb: o.rgb }));
  add('fuzz' + k, list, [...junk, ...Array.from(enc.ledShowBytes(list))]);
}
fs.writeFileSync(path.join(__dirname, 'vectors.txt'), cases.map(c => c.name + ' ' + c.bytes.map(b => b.toString(16)).join(' ')).join('\n') + '\n');
fs.writeFileSync(path.join(__dirname, 'expected.txt'), cases.map(c => {
  const m = new Map(); for (const o of c.list) m.set(o.led, o.rgb);
  return c.name + ' ' + [...m.keys()].sort((a, b) => a - b).map(k => k + ':' + m.get(k).join('.')).join(',');
}).join('\n') + '\n');
console.log(cases.length, 'test vectors');
