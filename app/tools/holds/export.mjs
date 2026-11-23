
// ---- appended by tools/holds/unpack.py: save what the app needs ----
import fs from 'fs';
const N = 48, out = HOLDS.map(h => {
  const P = h.P, pos = h.geo.getAttribute('position'), rad = new Array(N).fill(0);
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i) * 1000, z = pos.getZ(i) * 1000, r = Math.hypot(x, z); let a = Math.atan2(z, x); if (a < 0) a += Math.PI * 2; const k = Math.round(a / (Math.PI * 2) * N) % N; if (r > rad[k]) rad[k] = r; }
  for (let k = 0; k < N; k++) if (!rad[k]) rad[k] = (rad[(k + N - 1) % N] + rad[(k + 1) % N]) / 2;
  return { id: h.id, g: h.g, fam: h.fam, num: h.num, cname: h.cname, mt: P.mt, fn: P.fn, Z: P.Z, dims: P.dims, vol: Math.round(P.vol), torque: P.torque, bolt: P.bolt,
    screwOn: P.screwOn, screwLen: P.screwLen, grip: P.grip, incut: P.incut, fingers: P.fingers, note: P.note, spin: h.spin, spinExtra: P.spinExtra, spec: h.spec,
    mass: Math.round(h.sim.mass), worst: h.sim.worst, rad: rad.map(v => Math.round(v)), W48: Array.from({ length: N }, (_, k) => P.W(k / N * Math.PI * 2)),
    feats: h.cat.feats, shape: h.cat.shape, screws: P.screws.length, screwLens: P.screws.map(s => s.len) };
});
fs.writeFileSync(new URL('./holds.json', import.meta.url), JSON.stringify(out));
console.log('gen/holds.json:', out.length, 'holds');
