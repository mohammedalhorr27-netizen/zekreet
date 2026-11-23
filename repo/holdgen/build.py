"""Build Zekreetboard Set 01 holds as print-ready solids.

usage: python build.py [--res 0.4] [--ids H001,H075] [--grade V0] [--out ../print] [--renders]
"""
import argparse, json, os, sys, time, zipfile, io
import numpy as np
import manifold3d as m3

from holds import Hold, THEMES
from mesher import surface, check, write_stl, mesh_arrays, clean
import render

GR = ['V0', 'V1', 'V2', 'V3', 'V4']
HERE = os.path.dirname(os.path.abspath(__file__))


def stl_name(h):
    import re
    return f"{h['id']}_{re.sub('[^A-Za-z0-9]+', '', h['name'])}_{GR[h['g']]}"


def build(spec, res=0.4, budget=None, scale=1.0):
    t0 = time.time()
    H = Hold(spec)
    H.build_details()
    H.place_hardware()
    lo, hi = H.bounds()
    # triangle budget scales with footprint so detail density is constant
    p, q = H.poly, np.roll(H.poly, -1, 0)
    area = abs((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum()) / 2
    if budget is None:
        budget = int(np.clip(area * 6.0, 60_000, 220_000) * scale)
    M, raw, frac = surface(H.sdf, lo, hi, h=res, target_tris=budget)
    # exact flat back: keep z >= 0
    M = M.trim_by_plane((0, 0, 1), 0.0)
    for c in H.cutters():
        M = M - c
    # keep the main solid only (drops sub-millimetre bubbles), then collapse
    # sliver edges left by the booleans (< 0.01 mm, far below print resolution)
    parts = M.decompose()
    M = max(parts, key=lambda p: p.volume())
    M = clean(M.simplify(0.01).as_original())
    info = check(M)
    info.update(raw_tris=raw, band=round(float(frac), 3), secs=round(time.time() - t0, 1),
                genus_m3=M.genus(), status=str(M.status()))
    # expected genus = number of through-holes
    info['expected_genus'] = len(H.hw)
    return H, M, info


def verify_file(path):
    """Re-load the STL the way a slicer does (merge vertices by position) and
    re-check: watertight, consistent winding, one body, no zero-area faces."""
    import trimesh
    m = trimesh.load(path, force='mesh')
    body = m.body_count
    area0 = int((m.area_faces < 1e-9).sum())
    return dict(file_watertight=bool(m.is_watertight), file_winding=bool(m.is_winding_consistent),
                file_bodies=int(body), file_degenerate=area0, file_euler=int(m.euler_number),
                file_mb=round(os.path.getsize(path) / 1e6, 2))


def to_3mf(Ms, names, path):
    """Minimal 3MF (mm) — carries units, ~5x smaller than binary STL."""
    objs, items = [], []
    for k, (M, nm) in enumerate(zip(Ms, names), start=1):
        V, T = mesh_arrays(M)
        vs = '\n'.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
        ts = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
        objs.append(f'<object id="{k}" name="{nm}" type="model"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{ts}\n</triangles></mesh></object>')
        items.append(f'<item objectid="{k}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<resources>\n'
             + '\n'.join(objs) + '\n</resources>\n<build>' + ''.join(items) + '</build>\n</model>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', ct)
        z.writestr('_rels/.rels', rels)
        z.writestr('3D/3dmodel.model', model)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--res', type=float, default=0.4)
    ap.add_argument('--ids', default='')
    ap.add_argument('--grade', default='')
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'print'))
    ap.add_argument('--renders', action='store_true')
    ap.add_argument('--no3mf', action='store_true')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--scale', type=float, default=1.0, dest='_scale')
    a = ap.parse_args()
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    if a.ids:
        want = set(a.ids.split(','))
        specs = [h for h in specs if h['id'] in want]
    if a.grade:
        specs = [h for h in specs if GR[h['g']] == a.grade]
    si, sn = map(int, a.shard.split('/'))
    specs = specs[si::sn]
    os.makedirs(os.path.join(a.out, 'stl'), exist_ok=True)
    os.makedirs(os.path.join(a.out, '3mf'), exist_ok=True)
    os.makedirs(os.path.join(a.out, 'renders'), exist_ok=True)
    os.makedirs(os.path.join(a.out, 'report'), exist_ok=True)
    rep_file = lambda hid: os.path.join(a.out, 'report', hid + '.json')
    report = {h['id']: json.load(open(rep_file(h['id']))) for h in specs if os.path.exists(rep_file(h['id']))}
    for h in specs:
        prev = report.get(h['id'])
        if prev and prev.get('ok') and not a.force and os.path.exists(os.path.join(a.out, 'stl', stl_name(h) + '.stl')):
            continue  # resumable: already built and verified
        try:
            H, M, info = build(h, a.res, scale=getattr(a, '_scale', 1.0))
        except Exception as e:  # report and continue
            import traceback; traceback.print_exc(); print(h['id'], 'FAILED', e, flush=True)
            report[h['id']] = dict(error=str(e))
            continue
        nm = stl_name(h)
        sp = os.path.join(a.out, 'stl', nm + '.stl')
        write_stl(M, sp, f"Zekreetboard {h['id']} {h['name']} mm")
        info.update(verify_file(sp))
        for weld in (0.02, 0.05):   # rare float32 slivers: weld harder (still far below print resolution)
            if info['file_degenerate'] == 0 and info['file_watertight']:
                break
            M2 = clean(M, weld=weld)
            write_stl(M2, sp, f"Zekreetboard {h['id']} {h['name']} mm")
            v2 = verify_file(sp)
            if v2['file_watertight'] and v2['file_degenerate'] <= info['file_degenerate']:
                M = M2
                info.update(check(M)); info.update(v2)
        if not a.no3mf:
            to_3mf([M], [nm], os.path.join(a.out, '3mf', nm + '.3mf'))
        info['hardware'] = H.hw
        info['kind'] = H.kind
        info['theme'] = H.theme
        info['incut_built'] = H.inc_deg
        info['lip_r'] = H.r
        info['converted'] = H.converted
        info['stl'] = nm + '.stl'
        report[h['id']] = info
        ok = (info['watertight'] and info['genus_m3'] == info['expected_genus'] and abs(info['bbox_min'][2]) < 1e-6
              and info['file_watertight'] and info['file_winding'] and info['file_bodies'] == 1
              and info['file_degenerate'] == 0 and info['file_euler'] == 2 - 2 * info['expected_genus'])
        info['ok'] = bool(ok)
        print(f"{h['id']} {h['name']:<24} {H.kind:<7} {H.theme:<6} tris={info['tris']:>6} "
              f"vol={info['volume']/1000:6.1f}cm3 genus={info['genus_m3']}/{info['expected_genus']} "
              f"{'OK' if ok else 'CHECK!'} {info['secs']}s", flush=True)
        if a.renders:
            V, T = mesh_arrays(M)
            fx = '; '.join((f"M10x{q['bolt']} bolt, floor {q['zs']:.0f} mm" if q['t'] == 'bolt' else 'wood screw') for q in H.hw)
            dims = np.array(info['bbox_max']) - np.array(info['bbox_min'])
            render.sheet(V, T, f"{h['id']} {h['name']} · {GR[h['g']]} · {h['cls']}",
                         os.path.join(a.out, 'renders', h['id'] + '.png'),
                         f"{dims[0]:.0f}×{dims[1]:.0f}×{dims[2]:.0f} mm · {H.kind} · {H.theme} · depth {h['d']} mm · incut {H.inc_deg}° · lip r{H.r:g}"
                         + (" · converted to screw-on" if H.converted else "") + f" · {fx}")
        json.dump(report[h['id']], open(rep_file(h['id']), 'w'), indent=1)


if __name__ == '__main__':
    main()
