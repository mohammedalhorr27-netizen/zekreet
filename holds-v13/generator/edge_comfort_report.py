"""Before/after check of the edge-comfort pass (comfort.py, rules.COMFORT) on chosen holds, without writing STLs.

usage: python edge_comfort_report.py Z4-002 Z4-029 ... [--out DIR] [--meshes]

Each hold is rebuilt from its report (../report/<id>.json: the final spec) exactly as build.make_hold does, once with
the pass off and once with it on, and measured the same way both times:
  - tightest radius in the grip zone and outside it (0.2 percentile, field curvature, as checks.geometry)
  - ledge depth and incut on the real shape (checks.measure_edge) and the grade they give (checks.grade)
  - footprint at the wall, height, volume, where the bolt and screws sit
  - how much came off at most, and how much (soft-distance bias) was added at most
Writes DIR/<id>.json (and DIR/<id>_before.npz / _after.npz surface meshes with --meshes).
Needs numpy, scipy, scikit-image only. The mesh libraries that build.py imports are not used here: if they are not
installed, empty stand-ins are put in their place so build.py's add_theme_extras can be imported.
"""
import argparse, copy, json, os, sys, time, types
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _m in ('manifold3d', 'fast_simplification'):
    try:
        __import__(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)    # build.py / mesher.py import them at the top; not called here
from skimage.measure import marching_cubes

import rules as R
import hardware, checks, comfort
from shapes import Hold
from build import add_theme_extras


def build(spec, on):
    """build.make_hold with the pass switched on or off"""
    keep = R.COMFORT_ON
    R.COMFORT_ON = on
    try:
        sp = copy.deepcopy(spec)
        for attempt in range(14):
            H = Hold(sp)
            add_theme_extras(H)
            rep = hardware.place(H)
            if rep is not None:
                comfort.attach(H, sp)
                return H
            p = sp['p']
            if p.get('screwon'):
                p['ub_extra'] = p.get('ub_extra', 0.0) + 1.5
                if attempt % 3 == 2 and 'w' in p and sp['type'] in ('chip', 'smear'):
                    p['w'] = p['w'] + 3.0
            else:
                p['bolt_grow'] = p.get('bolt_grow', 0.0) + 1.5
        raise RuntimeError('the bolt did not fit')
    finally:
        R.COMFORT_ON = keep


def _grid(H, lo, hi, h):
    xs, ys, zs = [np.arange(lo[i], hi[i], h) for i in range(3)]
    P = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    F = np.empty(len(P), np.float32)
    for s in range(0, len(P), 1_000_000):
        F[s:s + 1_000_000] = H.sdf(P[s:s + 1_000_000])
    return F.reshape(len(xs), len(ys), len(zs))


def measure(H, lo, hi, h=0.5):
    F = _grid(H, lo, hi, h)
    V, T, _, _ = marching_cubes(F, 0.0, spacing=(h, h, h))
    V = V + lo
    out = dict(height_mm=round(float(V[:, 2].max()), 2), volume_cm3=round(float((F < 0).sum() * h ** 3 / 1000), 1),
               footprint_cm2=round(float((F[:, :, 0] < 0).sum() * h * h / 100), 2))
    Vs = V[np.arange(0, len(V), max(1, len(V) // 40000))]
    keep = Vs[:, 2] > 1.5                                  # as checks.geometry: not the trimmed base, not the recesses
    for q in H.hw:
        hr = R.CB_R if q['t'] == 'bolt' else q.get('rh', R.SCREW_HEAD_R) + 0.2
        keep &= np.hypot(Vs[:, 0] - q['x'], Vs[:, 1] - q['y']) >= hr + 3.1
    Vs = Vs[keep]
    rad = 1 / np.maximum(checks.curvature_radius(H.sdf, Vs), 1e-6)
    g = H.grip(Vs) < 0
    pct = lambda x: round(float(np.percentile(x, 0.2)), 2) if len(x) else None
    out.update(r_contact_mm=pct(rad[g]), r_outside_mm=pct(rad[~g]))
    if H.family == 'edge':
        out.update(checks.measure_edge(H))
    out['grade'] = checks.grade(H, {k: out.get(k) for k in ('depth_mm', 'incut_deg')})
    return out, V, T


def run(hid, outdir, meshes=False):
    d = json.load(open(os.path.join(HERE, '..', 'report', f'{hid}.json')))
    t0 = time.time()
    res = dict(id=hid, name=d['name'], type=d['type'], theme=d['theme'], rule=comfort.rule_for(d['spec']))
    Hb, Ha = build(d['spec'], False), build(d['spec'], True)
    res['fixings_unchanged'] = [(q['t'], q['x'], q['y'], q['zs']) for q in Hb.hw] == \
                               [(q['t'], q['x'], q['y'], q['zs']) for q in Ha.hw]
    lo, hi = Hb.bounds()
    lo = np.array(lo, float) - 2; hi = np.array(hi, float) + 2; lo[2] = 0.25
    Vs = {}
    for tag, H in (('before', Hb), ('after', Ha)):
        res[tag], V, T = measure(H, lo, hi)
        Vs[tag] = V
        if meshes:
            np.savez_compressed(os.path.join(outdir, f'{hid}_{tag}.npz'), V=V.astype(np.float32), T=T.astype(np.int32))
    res['removed_max_mm'] = round(float(np.percentile(Ha.sdf(Vs['before']), 99.9)), 2)
    res['added_max_mm'] = round(float(np.percentile(Hb.sdf(Vs['after']), 99.9)), 2)
    gb, ga = res['before']['grade'].get('tier'), res['after']['grade'].get('tier')
    res['grade_tier_changed'] = gb != ga
    res['secs'] = round(time.time() - t0, 1)
    with open(os.path.join(outdir, f'{hid}.json'), 'w') as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='+')
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'report', 'edge_comfort'))
    ap.add_argument('--meshes', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for hid in a.ids:
        r = run(hid, a.out, a.meshes)
        b, f = r['before'], r['after']
        print(f"{hid} {r['type']:<10} outside {b['r_outside_mm']} -> {f['r_outside_mm']} mm, grip {b['r_contact_mm']} -> "
              f"{f['r_contact_mm']} mm, depth {b.get('depth_mm')} -> {f.get('depth_mm')} mm, tier {b['grade'].get('tier')} -> "
              f"{f['grade'].get('tier')}, footprint {b['footprint_cm2']} -> {f['footprint_cm2']} cm2, fixings same: "
              f"{r['fixings_unchanged']} ({r['secs']} s)", flush=True)
