"""Build Zekreet Board Set 04 (v13) holds: shape -> bolt/pins or screws -> mesh -> cut -> engrave -> checks -> STL/3MF.

usage: python build.py [--ids Z3-001,Z3-045] [--shard i/n] [--out ../] [--res 0.45] [--nofea] [--force]
"""
import argparse, json, os, sys, time, copy, math, re
import numpy as np
import manifold3d as m3

import rules as R
from shapes import Hold
from spec import make_specs
import hardware
import comfort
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
            H.comfort_rule = comfort.attach(H, sp)   # round the outside edges (rules.COMFORT); fixings stay put
            rep['attempts'] = attempt
            return H, rep, sp
        p = sp['p']
        if p.get('screwon'):
            p['ub_extra'] = p.get('ub_extra', 0.0) + 1.5
            if attempt % 3 == 2 and 'w' in p and sp['type'] in ('chip', 'smear'):
                p['w'] = p['w'] + 3.0
            continue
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
        if q['t'] == 'bolt':
            # open 31 mm counterbore; the DIN 9021 washer is pressed into the 30.3 mm seat past three crush ribs
            rb, rs, rc = R.BORE_R, R.SEAT_R, R.CB_R
            zr = zs + R.RIB_H + 0.5
            prof = [(0, -2), (rb + 0.6 + 2, -2), (rb + 0.6, 0), (rb, 0.6), (rb, zs), (rs - 0.5, zs), (rs, zs + 0.5), (rs, zr),
                    (rc, zr + (rc - rs)), (rc, top), (0, top)]
            cs = m3.CrossSection([[(r, z) for r, z in prof]])
            cut = m3.Manifold.revolve(cs, 120)
            for k in range(3):
                th = math.radians(90 + 120 * k)
                rib = m3.Manifold.cube((rs + 0.35 - R.RIB_R, 1.6, R.RIB_H + 0.1)).translate((R.RIB_R, -0.8, zs - 0.1))
                cut = cut - rib.rotate((0, 0, math.degrees(th)))
            cuts.append(cut.translate((q['x'], q['y'], 0)))
            continue
        rs, rh = q.get('r', R.SCREW_R), q.get('rh', R.SCREW_HEAD_R)
        prof = [(0, -2), (rs + 0.5 + 2, -2), (rs + 0.5, 0), (rs, 0.5), (rs, zs - (rh - rs)), (rh, zs), (rh + 0.2, zs),
                (rh + 0.2, top), (0, top)]
        cs = m3.CrossSection([[(r, z) for r, z in prof]])
        cuts.append(m3.Manifold.revolve(cs, 96).translate((q['x'], q['y'], 0)))
    return cuts


# ---- hold ID and an "up" arrow engraved 0.8 mm into the base (report 3.11; EN marks holds of 100 g or more)
SEG = {'a': ((0, 7), (4, 7)), 'b': ((4, 7), (4, 3.5)), 'c': ((4, 3.5), (4, 0)), 'd': ((0, 0), (4, 0)),
       'e': ((0, 0), (0, 3.5)), 'f': ((0, 3.5), (0, 7)), 'g': ((0, 3.5), (4, 3.5))}
DIGITS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
          '8': 'abcdefg', '9': 'abcdfg'}


def _stroke(p0, p1, w):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    t = d / L; n = np.array([-t[1], t[0]]) * w / 2
    a, b = p0 - t * w / 2, p1 + t * w / 2
    return [tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)]


def text_section(txt, w=1.3):
    polys = []
    x = 0.0
    for ch in txt:
        for sgm in DIGITS[ch]:
            p0, p1 = SEG[sgm]
            polys.append(_stroke((p0[0] + x, p0[1]), (p1[0] + x, p1[1]), w))
        x += 6.2
    ax = x + 1.0                                     # arrow pointing up the wall (+y)
    for p0, p1 in (((ax, 0), (ax, 7)), ((ax - 2.2, 4.6), (ax, 7)), ((ax + 2.2, 4.6), (ax, 7))):
        polys.append(_stroke(p0, p1, w))
    cs = None
    for pl in polys:
        c = m3.CrossSection([pl])
        cs = c if cs is None else cs + c
    return cs, ax + 2.2 + 0.7, 7.0 + 0.7


def engrave(M, H, txt, mirror_text):
    """returns (M, where) - where is None if the base has no room for the label"""
    cs, tw, th = text_section(txt)
    f = H.sdf
    lo, hi = H.bounds()
    clear = [(q['x'], q['y'], 9.5 if q['t'] == 'bolt' else q.get('rh', R.SCREW_HEAD_R) + 1.5) for q in H.hw]
    best = None
    xs = np.arange(lo[0] + 3, hi[0] - 3, 2.0); ys = np.arange(lo[1] + 3, hi[1] - 3, 2.0)
    gx, gy = np.meshgrid(np.linspace(-0.6, tw + 0.6, 7), np.linspace(-0.6, th + 0.6, 4), indexing='ij')
    box = np.stack([gx.ravel(), gy.ravel()], 1)
    for x0 in xs:
        for y0 in ys:
            pts = box + [x0, y0]
            if any((np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) < cr).any() for cx, cy, cr in clear):
                continue
            P = np.column_stack([pts, np.full(len(pts), 1.6)])        # (the field is capped at the bed)
            if not (f(P) < -1.5).all():
                continue
            cxm, cym = x0 + tw / 2, y0 + th / 2
            score = abs(cxm) + abs(cym + 20)
            if best is None or score < best[0]:
                best = (score, x0, y0)
    if best is None:
        return M, None
    _, x0, y0 = best
    sol = m3.Manifold.extrude(cs, 1.8).translate((0, 0, -1.0))
    if mirror_text:                                  # read from the back of the hold, the text must be mirrored
        sol = sol.mirror((1, 0, 0)).translate((tw, 0, 0))
    sol = sol.translate((x0, y0, 0))
    return M - sol, [round(float(x0), 1), round(float(y0), 1)]


def grow_bounds(f, lo, hi, step=6.0):
    """the sampling box must hold the whole solid: a body that reaches a side of the box (a tapered pinch's blade
    did) leaves the surface open there. Grow any side the solid touches (not the base: it is cut flat at z = 0)."""
    lo = np.array(lo, float); hi = np.array(hi, float)
    for _ in range(8):
        grown = False
        for ax in range(3):
            o = [a for a in range(3) if a != ax]
            g = [np.arange(lo[a], hi[a] + 1e-9, 1.0) for a in o]
            A, B = np.meshgrid(*g, indexing='ij')
            for side in (0, 1):
                if ax == 2 and side == 0:
                    continue
                P = np.zeros((A.size, 3)); P[:, o[0]] = A.ravel(); P[:, o[1]] = B.ravel()
                P[:, ax] = hi[ax] if side else lo[ax]
                if float(np.min(f(P))) < 0.6:
                    if side: hi[ax] += step
                    else: lo[ax] -= step
                    grown = True
        if not grown:
            break
    return lo, hi


def mesh_hold(H, res=0.30, budget_scale=1.0):
    """fine marching cubes (no vertex projection: it folds triangles on tight curves), then MeshLab's
    quality-preserving quadric decimation, then the exact bolt and screw cuts"""
    lo, hi = grow_bounds(H.sdf, *H.bounds())
    area = (hi[0] - lo[0]) * (hi[1] - lo[1])
    budget = int(np.clip(area * 4.5, 70_000, 140_000) * budget_scale)
    M = None
    # a rare marching-cubes ambiguity or a fold left by the decimation: shift the grid, then change the budget
    for off, bs, rr in ((0.0, 1.0, res), (0.07, 1.0, res), (0.13, 1.0, res), (0.19, 1.0, res), (0.05, 1.6, res),
                        (0.11, 1.0, res * 0.93), (0.17, 2.2, res * 0.93)):
        lo2 = lo.copy(); lo2 -= off
        M, raw = surface_quality(H.sdf, lo2, hi, h=rr, target_tris=int(budget * bs), protect=lambda V: protect_mask(H, V))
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
FEA_SECOND_MB = 3300    # a second solve only with room: Set 04 solves peak at about 2.2 GB (symmetric LU)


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
    if spec.get('hand') == 'R' and spec.get('twin'):
        # same grip core as the left twin: start from the shape its checks settled on (its skin stays its own)
        tw = f"{out}/report/{spec['twin']}.json"
        if os.path.exists(tw):
            try:
                rt = json.load(open(tw))
                # only a twin built with the current rules (comfort pass, round-belly lip on jug types) counts
                current = rt.get('comfort') and (spec['type'] not in R.ROLL or rt['spec']['p'].get('roll_m'))
                if rt.get('ok') and current:
                    sp['p'] = copy.deepcopy(rt['spec']['p'])
            except Exception:
                pass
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
        try:
            M, info = mesh_hold(H, res, bscale)
        except RuntimeError as e:
            # a surface that will not mesh cleanly (a fold where two features meet): a fresh outline and relief
            history.append([str(e)])
            if rep_i == repairs:
                raise
            sp['seed'] = sp['seed'] + 1000
            continue
        M, label_at = engrave(M, H, spec['id'][-3:], mirror_text=not spec.get('mirror'))
        info['label_at'] = label_at
        tt['mesh'] = round(time.time() - t1); t1 = time.time()
        stem = file_stem(spec)
        tmp = f'{out}/stl/{stem}.stl'
        os.makedirs(f'{out}/stl', exist_ok=True); os.makedirs(f'{out}/3mf', exist_ok=True); os.makedirs(f'{out}/report', exist_ok=True)
        # the right-hand twin of a pair is the mirror image of its own build (checks are mirror-blind)
        Mx = M.mirror((1, 0, 0)) if spec.get('mirror') else M
        write_stl(Mx, tmp, name=f"Zekreet Board Set 04 {spec['id']} {spec['name']}")
        info.update(verify_file(tmp))
        geo = checks.geometry(H, M)
        tt['geometry'] = round(time.time() - t1); t1 = time.time()
        hw_out = [dict(q, x=(-q['x'] if spec.get('mirror') else q['x'])) for q in H.hw]
        r = dict(id=spec['id'], name=spec['name'], type=spec['type'], theme=spec['theme'], stem=stem,
                 hand=spec.get('hand'), twin=spec.get('twin'), pair=spec.get('pair'), mirrored=bool(spec.get('mirror')),
                 spec=used, hardware=rep, hw=hw_out, mesh=info, geometry=geo, fea=None,
                 comfort=getattr(H, 'comfort_rule', None))
        pre_ok, pre_fails = checks.verdict(r)
        # FEA is the slow part: run it once the shape itself passes (or on the last try, so the report is complete)
        res_fea = None
        if do_fea and (pre_ok or rep_i == repairs):
            import fcntl
            trim()
            with open(FEA_LOCK, 'w') as lk:
                # Set 04 holds are smaller (2-3 GB per solve): a second solve may start while the first runs if the
                # machine has room; otherwise wait for the lock (one solve at a time)
                got = False
                while True:
                    try:
                        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); got = True; break
                    except OSError:
                        if mem_available_mb() > FEA_SECOND_MB:
                            break
                        time.sleep(5)
                try:
                    res_fea = checks.fea(H, M)
                finally:
                    trim()
                    if got:
                        fcntl.flock(lk, fcntl.LOCK_UN)
        if res_fea is not None and 'cases' in res_fea:
            # Set 03's mesh check: the solver reads small back corners low; scale up before the limits (rules.mesh_k)
            pp = used['p']
            rc = pp.get('r_fil', 6.0) if H.family in ('edge', 'pinch') else pp.get('R', 10.0)
            k = R.mesh_k(rc)
            res_fea['mesh_k'] = round(k, 3)
            res_fea['szz_max_corr'] = round(res_fea['szz_max'] * k, 2)
            res_fea['szz_reg_max_corr'] = round(res_fea.get('szz_reg_max', 0) * k, 2)
            # breaking load: the across-layer term takes the factor (it is what the mesh check measured)
            szz_c = max(res_fea['szz_max'] * k, 1e-6)
            res_fea['ultimate_kN_corr'] = round(R.F_EN / 1000 * min(R.STRENGTH_Z / szz_c, R.STRENGTH_XY / max(res_fea['vm_max'], 1e-6)), 1)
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
                p['lip_a'] = p['lip_a'] + 0.3
                p['lip_b'] = min(max(p['lip_b'], p['lip_a']), p['lip_a'] ** 2 / R.LIP_MIN[typ]); p['r_lip'] = p['lip_b']
                p['d'] = p['d_eff'] + p['lip_a']           # same effective depth
            if 'r_t' in p: p['r_t'] += 0.8
            if typ == 'fingeredge': p['r_cheek'] = p.get('r_cheek', 4.0) + 0.6
            p['r_side'] = p.get('r_side', 6) + 1.0
            if 'r_fil' in p and H.family == 'edge':
                p['r_fil'] = min(p['r_fil'] + 0.5, (1 - R.FLAT_MIN_STRENGTH) * p['d_eff'])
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
                p['r_fil'] = max(p['r_fil'], min(p['r_fil'] + 1.2, (1 - R.FLAT_MIN_STRENGTH) * p['d_eff']))
                p['P'] = min(p['P'] + 1.0, R.HEIGHT_MAX[typ] - 1.0)
                p['end_margin'] = p.get('end_margin', 0.0) + 3.0
                if p.get('g_target') is None and typ in ('jug', 'minijug', 'finish'):
                    # no grade target (easy holds): a slightly shallower ledge leaves more body behind it
                    p['d_eff'] = max(R.TYPES[typ]['d'][0], p['d_eff'] - 2.0); p['d'] = p['d_eff'] + p['lip_a']
                if typ == 'chip':
                    # feet carry no grade target: less incut and a slightly shallower, wider ledge thicken the root
                    p['a'] = max(R.TYPES['chip']['a'][0], p['a'] - 4.0)
                    p['d_eff'] = max(R.TYPES['chip']['d'][0], p['d_eff'] - 0.8); p['d'] = p['d_eff'] + p['lip_a']
                    p['w'] = min(R.TYPES['chip']['w'][1], p['w'] + 3.0)
        if 'sustained' in fails and not p.get('screwon'):
            # the floor dishes under the washer: a thicker floor (the head still sits 1 mm under the surface)
            p['floor_extra'] = p.get('floor_extra', 0.0) + 1.5
            if 'P' in p and H.family != 'pinch':
                p['P'] = min(p['P'] + 1.0, R.HEIGHT_MAX[typ] - 0.5)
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
                if 'd' in p:
                    p['d'] = min(p['d'], p['P'] - 3.0); p['d_eff'] = min(p['d_eff'], p['d'] - p['lip_a'])
            elif 'P' in p:
                # slopers and smear pads: the theme relief stands up to ~1 mm proud of the top; lower the top a little
                p['P'] -= 0.8
            sp['q'] = dict(sp['q'], dot=False)
        if 'crease' in fails:
            # a crease where the lip runs into the rounded side: a smaller side round keeps the blend clean
            p['r_side'] = max(4.5, p.get('r_side', 8.0) * 0.75)
            bscale *= 1.3
        if 'pull-out' in fails:
            # carry the body on further below the screws: the tipping edge moves away from them
            p['h_low_min'] = H.p.get('h_low', 20.0) + 8.0
            if 'w' in p and typ in ('chip', 'smear', 'micro'):
                p['w'] = min(p['w'] + 4.0, R.TYPES[typ]['w'][1] + 6.0)
        if 'mesh' in fails or 'holes' in fails or 'rotation' in fails or 'stock bolt' in fails:
            sp['seed'] = sp['seed'] + 1000
        if 'holes' in fails and p.get('screwon') and 'w' in p:
            # a narrow screw-on hold: the finger pocket's ends run under the outline's top edge and open a tunnel
            # (Z4-251 at w 30 mm); a slightly wider body closes it
            p['w'] = min(p['w'] + 4.0, R.TYPES[typ]['w'][1] + 6.0)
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
    ap.add_argument('--reverse', action='store_true', help='helper: work from the end of the list, skip holds in flight')
    ap.add_argument('--repairs', type=int, default=None, help='repair rounds per hold (default 3, 5 with --retry)')
    ap.add_argument('--skip-types', default='', help='comma-separated hold types to leave out')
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
    # right twins last: each starts from its left twin's final (repaired) shape, so it usually passes first time
    specs = [s_ for s_ in specs if s_.get('hand') != 'R'] + [s_ for s_ in specs if s_.get('hand') == 'R']
    big = lambda s_: s_['p'].get('cls') == 'L'
    if a.skip_big:
        specs = [s_ for s_ in specs if not big(s_)]
    if a.only_big:
        specs = [s_ for s_ in specs if big(s_)]
    specs = specs[i::n]
    if a.skip_types:
        specs = [s_ for s_ in specs if s_['type'] not in a.skip_types.split(',')]
    if a.reverse:
        specs = specs[::-1]
    os.makedirs(f"{a.out}/report/.inflight", exist_ok=True)
    for s in specs:
        rp = f"{a.out}/report/{s['id']}.json"
        if not a.force and os.path.exists(rp):
            try:
                rep_ = json.load(open(rp))
                ok_ = rep_.get('ok')
            except Exception:
                rep_, ok_ = {}, None
            if R.COMFORT_ON and ok_ and not rep_.get('comfort'):
                ok_ = None                 # built before the edge-comfort pass: rebuild it
            if s['type'] in R.ROLL and rep_ and not rep_.get('spec', {}).get('p', {}).get('roll_m'):
                ok_ = None                 # a jug-type hold built before the round-belly lip (rules.ROLL): rebuild it
            if ok_ or (ok_ is False and not a.retry):
                continue                   # a failed hold waits for the --retry pass, so a restart doesn't redo it
        # a hold whose run was killed twice is left for the single-process passes
        mk = f"{a.out}/report/.inflight/{s['id']}"
        if a.reverse and os.path.exists(mk):
            continue
        tries = int(open(mk).read() or 0) if os.path.exists(mk) else 0
        if tries >= 2 and n > 1 and not (a.retry or a.only_big):
            continue
        open(mk, 'w').write(str(tries + 1))
        try:
            r = build_one(s, a.out, a.res, not a.nofea, repairs=(a.repairs if a.repairs is not None else (5 if a.retry else 3)))
            print(s['id'], s['name'], 'OK' if r.get('ok') else 'FAIL', r.get('fails'), r.get('secs'), flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            print(s['id'], 'ERROR', e, flush=True)
        try:
            os.remove(mk)
        except OSError:
            pass
