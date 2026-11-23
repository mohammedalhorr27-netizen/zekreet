// End to end: the app's own firmware sender (src/ota.js, the part above "the update screen") talks to the
// controller's own state machine (src/ota.h, run by `test_ota --serve`). Checks a clean update, lost pieces, a damaged
// piece (the MD5 catches it), a connection with 20-byte packets, cancel + ABORT, a link that goes silent, and trying
// again at once after a failed try.
//   node ota_e2e.cjs /path/to/test_ota            (run_test.sh builds test_ota first)
const fs = require('fs'), path = require('path'), crypto = require('crypto'), { spawn } = require('child_process');
const src = fs.readFileSync(path.join(__dirname, '../../src/ota.js'), 'utf8').split('// ---- the update screen')[0];
const O = new Function(src + '\nreturn { otaSend, OTA_MSG };')();
const bin = process.argv[2] || '/tmp/zk_test_ota';
const hex = b => Buffer.from(b).toString('hex');

// the controller in a child process: one command line in, its notifications and "." back
function controller(maxChunk) {
  const p = spawn(bin, ['--serve', String(maxChunk)]);
  const waiting = []; let buf = '', notes = [], onFinal = null;
  p.stdout.on('data', d => {
    buf += d; let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const l = buf.slice(0, i); buf = buf.slice(i + 1);
      if (l === '.') { waiting.shift()(notes); notes = []; }
      else if (l.startsWith('N ')) notes.push(new Uint8Array(Buffer.from(l.slice(2), 'hex')));
      else if (l.startsWith('state=') && onFinal) onFinal(Object.fromEntries(l.split(' ').map(x => x.split('='))));
    }
  });
  const cmd = line => new Promise(r => { waiting.push(r); p.stdin.write(line + '\n'); });
  return { cmd, final: () => new Promise(r => { onFinal = r; p.stdin.write('Q\n'); }) };
}
// a firmware-like image: random bytes, first byte 0xE9 (the controller's flash refuses anything else)
const image = n => { const b = new Uint8Array(crypto.randomBytes(n)); b[0] = 0xE9; return b; };

async function scenario(name, { size = 300000, maxChunk = 240, appChunk = 240, drop, damage, cancelAt, silentAfter, times } = {}, expect) {
  const c = controller(maxChunk), img = image(size);
  let run = null, pieces = 0;
  const silent = () => silentAfter != null && pieces >= silentAfter;   // the controller's answers stop arriving
  const dropped = new Set(), deliver = notes => { if (!silent()) for (const n of notes) setImmediate(() => run.note(n)); };
  const link = {
    maxChunk: appChunk,
    ctl: async b => deliver(await c.cmd('C ' + hex(b))),
    data: async b => {
      const seq = b[0] | b[1] << 8; pieces++;
      if (cancelAt && pieces === cancelAt) run.cancel();
      if (drop && drop(seq, pieces) && !dropped.has(seq)) { dropped.add(seq); return; }   // lost on the way, once
      if (damage && damage(seq) && !dropped.has('d' + seq)) { dropped.add('d' + seq); b = b.slice(); b[b.length - 1] ^= 0x40; }
      deliver(await c.cmd('D ' + hex(b)));
    },
  };
  run = O.otaSend(link, img, { times });
  let code = 'ok';
  try { await run.promise; } catch (e) { code = e.code || e.message; }
  if (code !== 'ok') { if (silent()) await c.cmd('T 16000'); else await c.cmd('C ' + hex([O.OTA_MSG.ABORT])); }
  const f = await c.final();
  const md5 = crypto.createHash('md5').update(img).digest('hex');
  const why = expect({ code, f, md5, run, dropped });
  console.log((why ? 'FAIL ' : 'ok   ') + name + (why ? ': ' + why : '') + `  (${pieces} writes, ${run.st.goBacks} go-backs, pieces of ${run.st.chunk})`);
  return !why;
}

// Try again straight after a failed try, on the same controller: the controller's reply to the first try's ABORT
// (ERROR 11) only reaches the phone after the second BEGIN went out, just before READY. The second try must not
// mistake it for its own error.
async function retryScenario() {
  const c = controller(240), img = image(60000);
  let run = null, stale = [], pieces = 0;
  const deliver = notes => { for (const n of notes) setImmediate(() => run.note(n)); };
  const link = {
    maxChunk: 240,
    ctl: async b => { const notes = await c.cmd('C ' + hex(b)); deliver(stale.concat(notes)); stale = []; },
    data: async b => { if (++pieces === 30) run.cancel(); deliver(await c.cmd('D ' + hex(b))); },
  };
  run = O.otaSend(link, img);
  let first = 'ok'; try { await run.promise; } catch (e) { first = e.code; }
  stale = await c.cmd('C ' + hex([O.OTA_MSG.ABORT]));   // its answer arrives late, with the next try's READY
  run = O.otaSend(link, img);
  let second = 'ok'; try { await run.promise; } catch (e) { second = e.code; }
  const f = await c.final(), md5 = crypto.createHash('md5').update(img).digest('hex');
  const why = first !== 'cancel' ? 'first try ended ' + first : stale.length ? 'stale answer never delivered' : second !== 'ok' ? 'second try failed: ' + second
    : f.committed !== '1' || f.md5 !== md5 ? 'image differs' : null;
  console.log((why ? 'FAIL ' : 'ok   ') + 'try again at once: the last try\'s ABORT answer is ignored' + (why ? ': ' + why : ''));
  return !why;
}

(async () => {
  const results = [
    await scenario('clean update, 300 KB', {}, ({ code, f, md5 }) => code !== 'ok' ? 'failed: ' + code : f.committed !== '1' || f.md5 !== md5 ? 'image differs' : f.state !== '2' ? 'not done' : null),
    await scenario('lost pieces are sent again', { drop: (seq, n) => n % 37 === 5 }, ({ code, f, md5, run }) =>
      code !== 'ok' ? 'failed: ' + code : f.md5 !== md5 || f.committed !== '1' ? 'image differs' : !run.st.goBacks ? 'no RESEND seen' : null),
    await scenario('a damaged piece fails the MD5, old firmware kept', { damage: seq => seq === 40 }, ({ code, f }) =>
      code !== 'md5' ? 'expected md5, got ' + code : f.committed !== '0' || f.state !== '0' ? 'image was accepted' : null),
    await scenario('20-byte packets (no MTU exchange)', { size: 20000, maxChunk: 18 }, ({ code, f, md5, run }) =>
      code !== 'ok' ? 'failed: ' + code : run.st.chunk !== 18 ? 'piece size ' + run.st.chunk : f.md5 !== md5 ? 'image differs' : null),
    await scenario('the phone offers smaller pieces than the MTU', { size: 50000, appChunk: 180 }, ({ code, f, md5, run }) =>
      code !== 'ok' ? 'failed: ' + code : run.st.chunk !== 180 ? 'piece size ' + run.st.chunk : f.md5 !== md5 ? 'image differs' : null),
    await scenario('cancel, then ABORT', { cancelAt: 50 }, ({ code, f }) =>
      code !== 'cancel' ? 'expected cancel, got ' + code : f.aborts !== '1' || f.state !== '0' || f.committed !== '0' ? 'controller not aborted' : null),
    await scenario('answers stop half way: app goes back, gives up; controller times out', { size: 40000, silentAfter: 60, times: { ack: 50, resends: 3 } }, ({ code, f, run }) =>
      code !== 'noreply' ? 'expected noreply, got ' + code : run.st.goBacks !== 4 ? 'go-backs ' + run.st.goBacks : f.state !== '0' || f.committed !== '0' || f.aborts !== '1' ? 'controller did not time out' : null),
    await scenario('no READY: app gives up', { size: 20000, silentAfter: 0, times: { reply: 100 } }, ({ code }) => code !== 'noreply' ? 'expected noreply, got ' + code : null),
    await retryScenario(),
  ];
  const bad = results.filter(x => !x).length;
  console.log(`${results.length} end-to-end cases, ${bad} failed`);
  process.exit(bad ? 1 : 0);
})();
