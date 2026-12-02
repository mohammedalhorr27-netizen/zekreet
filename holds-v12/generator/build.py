"""Build Zekreet Board Set 03 (v12) holds: shape -> bolt/screws -> mesh -> cut -> checks -> STL/3MF.

usage: python build.py [--ids Z3-001,Z3-045] [--shard i/n] [--out ../] [--res 0.45] [--nofea] [--force]
"""
import argparse, json, os, sys, time, copy, math, re
import numpy as np
import manifold3d as m3

import rules as R
from shapes import Hold
from spec import make_specs
import hardware
from mesher import surface, check, write_stl, mesh_arrays, clean

HERE = os.path.dirname(os.path.abspath(__file__))


def add_theme_extras(H):
    """desert-rose facet cuts and calligraphy dots, kept out of the contact zone"""
    th = H.theme
    if th not in ('desertrose', 'calligraphy') or (H.family == 'pinch' and th == 'calligraphy'):
        return
    lo, hi = H.bounds()
    g = 3.0
    xs = np.arange(lo[0], hi[0], g); ys = np.arange(lo[1], hi[1], g); zs = np.arange(0.5, hi[2], g)
    P = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    f = H.sdf(P)
    pts = P[f < 0]
    if len(pts) == 0:
        return
    gz = H.grip(pts)
    gp = pts[gz < 4]
    rng = np.random.default_rng(H.s['seed'] + 11)
    if th == 'desertrose' and H.family == 'pinch':
        # crystal tips: facets that cut the blade ends and top corners, never the side grip faces
        L = H.p['L']
        gp = pts[(gz < 4) & (np.abs(pts[:, 1]) < L / 2 - 24)]
        for _ in range(200):
            if len(H.facets) >= 4:
                break
            sgn = rng.choice([-1.0, 1.0])
            ny = rng.uniform(0.55, 0.85) * sgn
            nx = rng.uniform(-0.35, 0.35)
            nz = math.sqrt(max(0.05, 1 - ny * ny - nx * nx))
            n = np.array([nx, ny, nz]) / np.linalg.norm([nx, ny, nz])
            h = float((pts @ n).max())
            off = h - rng.uniform(6, 12)
            if len(gp) and (gp @ n > off - 2).any():
                continue
            H.facets.append(np.array([n[0], n[1], n[2], off, 4.0]))
        return
    if th == 'desertrose':
        want = H.s['q'].get('nfacets', 4)
        for _ in range(200):
            if len(H.facets) >= want:
                break
            az = rng.uniform(0, 2 * np.pi)
            nz = rng.uniform(0.25, 0.7)
            n = np.array([math.cos(az) * math.sqrt(1 - nz * nz), math.sin(az) * math.sqrt(1 - nz * nz), nz])
            h = float((pts @ n).max())
            cut = rng.uniform(6, 12)
            off = h - cut
            if len(gp) and (gp @ n > off - 3).any():
                continue
            # do not take more than 12 % of the volume
            if (pts @ n > off).mean() > 0.10:
                continue
            H.facets.append(np.array([n[0], n[1], n[2], off, 4.0]))
    elif th == 'calligraphy' and H.s['q'].get('dot'):
        for _ in range(60):
            x = rng.uniform(-1, 1) * H.half * 0.8
            cand_u = [H.p.get('h_up', 0) + rng.uniform(8, 16), -H.p.get('h_low', 30) * rng.uniform(0.45, 0.7)]
            u = cand_u[int(rng.integers(0, 2))]
            y = u + float(H.lip_y(np.array([x]))[0])
            zz = np.arange(hi[2], 0, -0.5)
            col = np.stack([np.full(len(zz), x), np.full(len(zz), y), zz], 1)
            fin = H.sdf(col) < 0
            if not fin.any() or zz[np.argmax(fin)] < 12:
                continue
            zs_ = zz[np.argmax(fin)]
            r = rng.uniform(5.0, 6.5)
            c = np.array([x, y, zs_ - 1.5])
            if H.grip(c[None])[0] < r + 8:
                continue
            if zs_ - 1.5 + r > R.HEIGHT_MAX[H.t] - 1.0:
                continue
            Renv = R.ENV_R.get(H.p.get('env'), 99.0)
            if math.hypot(x, u - H.p.get('u_b', 0.0)) + r > Renv - 4.0:
                continue
            H.extra.append((tuple(c), r, 3.0))
            break


def make_hold(spec):
    """build the hold, growing the bolt body until the bolt fits; returns (H, rep, spec_used)"""
    sp = copy.deepcopy(spec)
    for attempt in range(14):
        H = Hold(sp)
        add_theme_extras(H)
        rep = hardware.place(H)
        if rep is not None:
            rep['attempts'] = attempt
            return H, rep, sp
        p = sp['p']
        if H.family == 'pinch':
            p['wb'] += 3.0; p['w'] += 3.0
        else:
            p['ub_extra'] = p.get('ub_extra', 0.0) + (1.5 if p.get('env') == 'dense' else 3.0)
            if attempt % 3 == 2 and H.family in ('edge', 'sloper'):
                p['P'] = min(p['P'] + 1.0, R.HEIGHT_MAX[sp['type']] - 1.0)
                p['kf'] = max(0.0, p.get('kf', 0) * 0.6)
            if attempt % 4 == 3 and 'w' in p and sp['type'] not in ('fingeredge',):
                p['w'] -= 3.0
    return None, None, sp


def cutters(H, top):
    cuts = []
    for q in H.hw:
        zs = q['zs']
        if q['t'] == 'bolt' and q.get('captive'):
            # 32 mm washer pocket (the print pauses at its top to drop the washer in), 20 mm bore for the button head
            rb, rc, rh, zp = R.BORE_R, R.CB_R, R.HB_R, zs + R.POCKET_H
            prof = [(0, -2), (rb + 0.6 + 2, -2), (rb + 0.6, 0), (rb, 0.6), (rb, zs), (rc - 0.6, zs), (rc, zs + 0.6), (rc, zp),
                    (rh, zp)]
            if q.get('wide_top'):
                zht = zs + R.WASHER_T + R.HEAD_H + 0.5
                prof += [(rh, zht), (R.HB_WIDE_R, zht + (R.HB_WIDE_R - rh)), (R.HB_WIDE_R, top), (0, top)]
            else:
                prof += [(rh, top), (0, top)]
        elif q['t'] == 'bolt':
            rb, rc = R.BORE_R, R.CB_R
            prof = [(0, -2), (rb + 0.6 + 2, -2), (rb + 0.6, 0), (rb, 0.6), (rb, zs), (rc - 1.0, zs), (rc, zs + 1.0), (rc, top), (0, top)]
        else:
            rs, rh = R.SCREW_R, R.SCREW_HEAD_R
            prof = [(0, -2), (rs + 0.5 + 2, -2), (rs + 0.5, 0), (rs, 0.5), (rs, zs - (rh - rs)), (rh, zs), (rh + 0.2, zs),
                    (rh + 0.2, top), (0, top)]
        cs = m3.CrossSection([[(r, z) for r, z in prof]])
        cuts.append(m3.Manifold.revolve(cs, 96).translate((q['x'], q['y'], 0)))
    return cuts


def mesh_hold(H, res=0.30, budget_scale=1.0):
    """fine marching cubes (no vertex projection: it folds triangles on tight curves), then MeshLab's
    quality-preserving quadric decimation, then the exact bolt and screw cuts"""
    lo, hi = H.bounds()
    area = (hi[0] - lo[0]) * (hi[1] - lo[1])
    budget = int(np.clip(area * 4.5, 70_000, 140_000) * budget_scale)
    M = None
    for off in (0.0, 0.07, 0.13, 0.19):          # a rare marching-cubes ambiguity: shift the grid and retry
        lo2 = lo.copy(); lo2 -= off
        M, raw = surface_quality(H.sdf, lo2, hi, h=res, target_tris=budget, protect=lambda V: protect_mask(H, V))
        if M.status() == m3.Error.NoError and not M.is_empty():
            break
    if M.status() != m3.Error.NoError or M.is_empty():
        raise RuntimeError(f'surface mesh failed: {M.status()}')
    frac = None
    M = M.trim_by_plane((0, 0, 1), 0.0)
    for c in cutters(H, hi[2] + 10):
        M = M - c
    parts = M.decompose()
    M = max(parts, key=lambda p: p.volume())
    M = clean(M.as_original())
    info = check(M)
    info.update(raw_tris=raw, genus_m3=M.genus(), expected_genus=len(H.hw), parts=len(parts))
    return M, info


def protect_mask(H, V):
    """vertices never decimated: contact zones (and 3 mm round them) wherever the surface bends tighter than 6 mm
    (the elliptical lips, finger-edge walls, pinch rims) - report section 4"""
    from checks import curvature_radius
    g = H.grip(V)
    near = np.nonzero(g < 3.0)[0]
    out = np.zeros(len(V), bool)
    if len(near):
        k = np.concatenate([curvature_radius(H.sdf, V[near[i:i + 30000]]) for i in range(0, len(near), 30000)])
        out[near] = k > 1.0 / 6.0
    return out


def surface_quality(f, lo, hi, h=0.30, target_tris=150_000, protect=None):
    import pymeshlab
    from mesher import sample, to_manifold
    from skimage.measure import marching_cubes
    F, lo2, n, frac = sample(f, lo, hi, h)
    V, T, _, _ = marching_cubes(F, 0.0, spacing=(h, h, h), allow_degenerate=False)
    V = V + lo2
    raw = len(T)
    ms = pymeshlab.MeshSet()
    if protect is not None:
        pm = protect(V)
        q = pm.astype(np.float64)
        ms.add_mesh(pymeshlab.Mesh(V.astype(np.float64), T.astype(np.int32), v_scalar_array=q))
        nprot = int(pm[T].any(1).sum())
    else:
        ms.add_mesh(pymeshlab.Mesh(V.astype(np.float64), T.astype(np.int32)))
        nprot = 0
    if nprot:
        # a light pass over everything first: marching cubes leaves sliver triangles that would fold when welded
        ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(len(T) * 0.45), qualitythr=0.8, preservenormal=True,
                                                    preservetopology=True, optimalplacement=True, planarquadric=True,
                                                    autoclean=True)
        nprot = int(round(nprot * 0.45))
    if ms.current_mesh().face_number() > target_tris + nprot:
        sel = False
        if nprot:
            ms.compute_selection_by_condition_per_vertex(condselect='q < 0.5')
            ms.compute_selection_transfer_vertex_to_face(inclusive=False)
            sel = True
        ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target_tris + nprot), qualitythr=0.6, preservenormal=True,
                                                    preservetopology=True, optimalplacement=True, planarquadric=True,
                                                    autoclean=True, selected=sel)
    mm = ms.current_mesh()
    return to_manifold(mm.vertex_matrix(), mm.face_matrix().astype(np.int64)), raw


def verify_file(path):
    import trimesh
    m = trimesh.load(path, force='mesh')
    return dict(file_watertight=bool(m.is_watertight), file_winding=bool(m.is_winding_consistent),
                file_bodies=int(m.body_count), file_degenerate=int((m.area_faces < 1e-9).sum()),
                file_euler=int(m.euler_number), file_mb=round(os.path.getsize(path) / 1e6, 2))


def write_3mf(M, path, name):
    import zipfile
    V, T = mesh_arrays(M)
    vs = '\n'.join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in V)
    ts = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
             f'<metadata name="Title">{name}</metadata>\n<resources>\n<object id="1" type="model" name="{name}">\n<mesh>\n'
             f'<vertices>\n{vs}\n</vertices>\n<triangles>\n{ts}\n</triangles>\n</mesh>\n</object>\n</resources>\n'
             '<build>\n<item objectid="1"/>\n</build>\n</model>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct)
        z.writestr('_rels/.rels', rels)
        z.writestr('3D/3dmodel.model', model)


def file_stem(spec):
    return f"{spec['id']}_{re.sub('[^A-Za-z0-9]+', '', spec['name'])}"


OVERRIDES = {}   # per-hold rule overrides, if a hold ever needs one
FEA_LOCK = '/tmp/zekreet_fea.lock'


def trim():
    """hand freed heap back to the system, so a waiting shard doesn't sit on memory the other shard's solve needs"""
    import gc, ctypes
    gc.collect()
    try:
        ctypes.CDLL('libc.so.6').malloc_trim(0)
    except Exception:
        pass


def mem_available_mb():
    try:
        for line in open('/proc/meminfo'):
            if line.startswith('MemAvailable'):
                return int(line.split()[1]) / 1024
    except Exception:
        pass
    return 0.0


def build_one(spec, out, res=0.30, do_fea=True, repairs=3):
    """build, check, and if a check fails make the specific part stronger/rounder and rebuild (up to `repairs` times)"""
    import checks
    t0 = time.time()
    sp = copy.deepcopy(spec)
    hardware.FLAT_TOL = OVERRIDES.get(spec['id'], {}).get('flat_tol', 14.0)
    bscale = 1.0
    history = []
    timing = []
    for rep_i in range(repairs + 1):
        tt = {}
        t1 = time.time()
        H, rep, used = make_hold(sp)
        tt['hold'] = round(time.time() - t1); t1 = time.time()
        if H is None:
            return dict(id=spec['id'], ok=False, fails=['no bolt position found'], secs=round(time.time() - t0, 1))
        M, info = mesh_hold(H, res, bscale)
        tt['mesh'] = round(time.time() - t1); t1 = time.time()
        stem = file_stem(spec)
        tmp = f'{out}/stl/{stem}.stl'
        os.makedirs(f'{out}/stl', exist_ok=True); os.makedirs(f'{out}/3mf', exist_ok=True); os.makedirs(f'{out}/report', exist_ok=True)
        write_stl(M, tmp, name=f"Zekreet Board Set 03 {spec['id']} {spec['name']}")
        info.update(verify_file(tmp))
        geo = checks.geometry(H, M)
        tt['geometry'] = round(time.time() - t1); t1 = time.time()
        r = dict(id=spec['id'], name=spec['name'], type=spec['type'], theme=spec['theme'], stem=stem,
                 spec=used, hardware=rep, hw=H.hw, mesh=info, geometry=geo, fea=None)
        pre_ok, pre_fails = checks.verdict(r)
        # FEA is the slow part: run it once the shape itself passes (or on the last try, so the report is complete)
        res_fea = None
        if do_fea and (pre_ok or rep_i == repairs):
            import fcntl
            trim()
            with open(FEA_LOCK, 'w') as lk:          # one solve at a time: two solves (3-5 GB each) overrun the 8 GB box
                fcntl.flock(lk, fcntl.LOCK_EX)
                try:
                    res_fea = checks.fea(H, M)
                finally:
                    trim()
                    fcntl.flock(lk, fcntl.LOCK_UN)
        r['fea'] = res_fea
        tt['fea'] = round(time.time() - t1)
        timing.append(tt)
        r['grade'] = checks.grade(H, geo)
        r['ok'], r['fails'] = checks.verdict(r)
        if do_fea and res_fea is None:
            r['ok'] = False
        history.append(r['fails'])
        if r['ok'] or rep_i == repairs:
            break
        p = sp['p'] = copy.deepcopy(used['p'])
        fails = ' '.join(r['fails'])
        typ = spec['type']
        if 'contact radius' in fails:
            if 'lip_a' in p:
                p['lip_a'] = p['lip_a'] + 0.25
                p['lip_b'] = min(p['lip_b'], p['lip_a'] ** 2 / 1.7); p['r_lip'] = p['lip_b']
            if 'r_t' in p: p['r_t'] += 0.8
            if typ == 'fingeredge': p['r_cheek'] = p.get('r_cheek', 3.0) + 1.0
            p['r_side'] = p.get('r_side', 6) + 1.0
        if 'edge radius' in fails:
            p['r_side'] = p.get('r_side', 6) + 1.5
            p['pillow_w'] = p.get('pillow_w', 0) + 3
            p['r_bot'] = p.get('r_bot', 6) + 2
            sp['seed'] = sp['seed'] + 1000          # also a fresh outline and relief
        if 'stress' in fails or 'von Mises' in fails or 'sustained' in fails:
            if H.family == 'pinch':
                p['wb'] += 4.0; p['r_fil'] = p.get('r_fil', 5.0) + 1.5
            elif H.family == 'sloper':
                p['draft'] = p['draft'] + 3.0; p['R'] = min(p['R'] + 2.0, p['P'] - 5)
            else:
                # the lip breaks at the back corner of the ledge: give it a rounder corner. Strength comes first, so
                # the corner may grow until half the ledge (not 60 %) stays flat; then more body to the height cap
                # and past the ledge ends
                p['r_fil'] = max(p['r_fil'], min(p['r_fil'] + 1.2, (1 - R.FLAT_MIN_STRENGTH) * p['d'] - p['lip_a']))
                p['P'] = min(p['P'] + 1.0, R.HEIGHT_MAX[typ] - 1.0)
                p['end_margin'] = p.get('end_margin', 0.0) + 3.0
                if typ == 'foot':
                    # feet carry no grade target: less incut and a slightly shallower, wider ledge thicken the root
                    p['a'] = max(R.TYPES['foot']['a'][0], p['a'] - 4.0)
                    p['d'] = max(R.TYPES['foot']['d'][0], p['d'] - 0.8)
                    p['w'] = min(R.TYPES['foot']['w'][1], p['w'] + 3.0)
        if 'envelope' in fails:
            if H.family == 'pinch':
                p['L'] -= 6.0
            elif typ == 'fingeredge':
                p['cheek'] = max(5.0, p['cheek'] - 1.0); p['draft'] = max(4.0, p['draft'] - 2.0)
            else:
                p['w'] -= 4.0; p['draft'] = max(5.0, p['draft'] - 2.0)
        if 'height' in fails:
            if 'P' in p and H.family != 'sloper':
                p['P'] -= 1.5
            elif 'P' in p:
                # slopers and smear pads: the theme relief stands up to ~1 mm proud of the top; lower the top a little
                p['P'] -= 0.8
            sp['q'] = dict(sp['q'], dot=False)
        if 'crease' in fails:
            # a crease where the lip runs into the rounded side: a smaller side round keeps the blend clean
            p['r_side'] = max(4.5, p.get('r_side', 8.0) * 0.75)
            bscale *= 1.3
        if 'mesh' in fails or 'holes' in fails or 'rotation' in fails or 'stock bolt' in fails:
            sp['seed'] = sp['seed'] + 1000
        if 'rotation' in fails and H.family == 'edge':
            p['P'] = min(p['P'] + 1.0, R.HEIGHT_MAX[typ] - 1.0)
            # room for more screws: more body past the ledge ends
            p['end_margin'] = p.get('end_margin', 0.0) + 4.0
            if p['env'] == 'dense':
                p['w'] = p['w'] + 3.0         # a slightly wider ledge: about 0.06 of a grade easier
        if 'gap' in fails or 'pointed' in fails:
            p['pillow_w'] = p.get('pillow_w', 0) + 4
    write_3mf(M, f'{out}/3mf/{stem}.3mf', f"{spec['id']} {spec['name']}")
    r['repairs'] = history[:-1]
    r['timing'] = timing
    r['secs'] = round(time.time() - t0, 1)
    json.dump(r, open(f'{out}/report/{spec["id"]}.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--out', default=os.path.join(HERE, '..'))
    ap.add_argument('--res', type=float, default=0.30)
    ap.add_argument('--nofea', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--skip-big', action='store_true', help='leave the L holds (their solve needs the whole machine) for later')
    ap.add_argument('--only-big', action='store_true', help='build only the L holds')
    ap.add_argument('--retry', action='store_true', help='also rebuild holds whose report failed, and holds skipped after kills')
    a = ap.parse_args()
    specs = make_specs()
    if a.ids:
        want = set(a.ids.split(','))
        specs = [s for s in specs if s['id'] in want]
    i, n = map(int, a.shard.split('/'))
    import collections
    pos = collections.Counter()
    order = []
    for s_ in specs:                       # round-robin over the types: every type is built (and checked) early
        order.append((pos[s_['type']], s_['id'], s_)); pos[s_['type']] += 1
    specs = [s_ for _, _, s_ in sorted(order, key=lambda o: (o[0], o[1]))]
    big = lambda s_: s_['p'].get('cls') == 'L'
    if a.skip_big:
        specs = [s_ for s_ in specs if not big(s_)]
    if a.only_big:
        specs = [s_ for s_ in specs if big(s_)]
    specs = specs[i::n]
    os.makedirs(f"{a.out}/report/.inflight", exist_ok=True)
    for s in specs:
        rp = f"{a.out}/report/{s['id']}.json"
        if not a.force and os.path.exists(rp):
            try:
                ok_ = json.load(open(rp)).get('ok')
            except Exception:
                ok_ = None
            if ok_ or (ok_ is False and not a.retry):
                continue                   # a failed hold waits for the --retry pass, so a restart doesn't redo it
        # a hold whose run was killed twice is left for the single-process passes
        mk = f"{a.out}/report/.inflight/{s['id']}"
        tries = int(open(mk).read() or 0) if os.path.exists(mk) else 0
        if tries >= 2 and n > 1 and not (a.retry or a.only_big):
            continue
        open(mk, 'w').write(str(tries + 1))
        try:
            r = build_one(s, a.out, a.res, not a.nofea)
            print(s['id'], s['name'], 'OK' if r.get('ok') else 'FAIL', r.get('fails'), r.get('secs'), flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            print(s['id'], 'ERROR', e, flush=True)
        try:
            os.remove(mk)
        except OSError:
            pass
