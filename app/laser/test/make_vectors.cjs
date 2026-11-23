// Bytes from the app's own encoder (src/lights.js) for the laser host test: each line is
//   name hex-bytes | expected
// The host test (host_test.cpp) feeds the bytes through the controller's parser and laser.h and compares.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '../../src/lights.js'), 'utf8');
const E = new Function(src.split('// ---- the Bluetooth link')[0] + '\nreturn { ledShowBytes, ledCmd, laserShowBytes, laserCalBytes, laserTuneBytes, laserCode };')();
const hex = b => Array.from(b).map(x => x.toString(16)).join(' ');
const lines = [];
const add = (name, bytes, expect) => lines.push(name + ' ' + hex(bytes) + ' | ' + expect);
// a problem with every role, and a dimmed one
const prob = [{ led: 5, role: 12 }, { led: 80, role: 12 }, { led: 120, role: 13 }, { led: 300, role: 14 }, { led: 2, role: 15 }, { led: 462, role: 0 }];
const items = (list, dim) => list.map(o => o.led + ':' + E.laserCode(o.role, dim)).sort((a, b) => parseInt(a) - parseInt(b)).join(',');
add('problem', E.laserShowBytes(prob.map(o => ({ led: o.led, code: E.laserCode(o.role) }))), items(prob));
add('dimmed', E.laserShowBytes(prob.map(o => ({ led: o.led, code: E.laserCode(o.role, true) }))), items(prob, true));
const many = Array.from({ length: 200 }, (_, i) => ({ led: (i * 37 + 11) % 463, role: 13 }));
add('three_parts', E.laserShowBytes(many.map(o => ({ led: o.led, code: E.laserCode(o.role) }))), items(many));
add('clear', E.laserShowBytes([]), '');
// an older app sending 'S' still gets rings (code 5), dim below 100 on every channel
add('led_show', E.ledShowBytes([{ led: 7, rgb: [0, 255, 106] }, { led: 9, rgb: [60, 60, 20] }]), '7:5,9:133');
// junk, then a good frame
const good = Array.from(E.laserShowBytes([{ led: 44, code: 3 }]));
add('junk_then_good', [0x55, 1, 9, 0x02, ...good], '44:3');
// commands: angle, calibration, tuning
add('angle', E.ledCmd(0x41, 30), 'angle=30');
add('cal', [...E.laserCalBytes.start(30), ...E.laserCalBytes.nudge(4, 40, -12), ...E.laserCalBytes.select(8)], 'cal=30 sel=8');
add('tune', E.laserTuneBytes(4, 12), 'settle=12');
fs.writeFileSync(path.join(__dirname, 'vectors.txt'), lines.join('\n') + '\n');
console.log(lines.length, 'laser test vectors');
