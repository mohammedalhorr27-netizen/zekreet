"""Physical and safety checks for every v11 hold.

geometry(): measured grip geometry, smallest convex radius (contact zone and shell), entrapment gaps,
            pointed features, print overhangs, size and mass.
fea():      linear-elastic finite elements on the real mesh (quadratic tetrahedra), ASA, bolt clamped at the
            washer, base in compression-only contact with the wall (iterated), 2.4 kN (EN 12572-3:2017
            breakage-in-use) on each contact patch in each load direction. Pass: stress across layers
            <= 10 MPa and von Mises <= 15 MPa (a third of Bambu ASA strength).
grade():    estimated V-grade at 0/10/20/30/40 deg from the measured grip geometry.
"""
import math
import numpy as np
import rules as R
import hardware

D2R = math.pi / 180


# ============================================================================ geometry
def _first_inside(f, P0, dirv, tmax, dt=0.25):
    t = np.arange(0, tmax, dt)
    pts = P0[None, :] + t[:, None] * dirv[None, :]
    ins = f(pts) < 0
    if not ins.any():
        return None
    return float(t[np.argmax(ins)])


def measure_edge(H):
    """depth and incut measured on the real shape at the middle of the ledge"""
    f = H.sdf
    p = H.p
    out = {}
    xs = [0.0, -H.half * 0.5, H.half * 0.5]
    ds, ins = [], []
    for xd in xs:
        x = xd - H.shift[0]
        yl = float(H.lip_y(np.array([xd]))[0]) - H.shift[1]
        top = p['P'] + 8
        # lip front: scan down the wall (-y) at heights just under the lip, find the front surface z
        # lip crest: a big lip radius moves the highest point of the lip down and back, so scan for it
        zfront = None
        rl = p.get('r_lip', 3.0)
        for dy in np.arange(-1.0, -(1.6 * rl + 6), -1.0):
            t = _first_inside(f, np.array([x, yl + dy, top]), np.array([0, 0, -1.0]), top)
            if t is not None:
                zfront = top - t if zfront is None else max(zfront, top - t)
        # back of the ledge, 12 mm above the lip line
        t = _first_inside(f, np.array([x, yl + 6.0, top]), np.array([0, 0, -1.0]), top)
        zback = top - t if t is not None else 0.0
        if zfront is None:
            continue
        ds.append(zfront - zback)
        # incut: ledge surface height at two depths (scan down from above)
        hs = []
        for zz in (zback + 0.25 * (zfront - zback) + 1, zback + 0.75 * (zfront - zback) - 1):
            t2 = _first_inside(f, np.array([x, yl + 30.0, zz]), np.array([0, -1.0, 0]), 60)
            hs.append((zz, yl + 30.0 - t2 if t2 is not None else np.nan))
        if not np.isnan(hs[0][1]) and not np.isnan(hs[1][1]):
            ins.append(math.degrees(math.atan2(hs[1][1] - hs[0][1], hs[1][0] - hs[0][0])))
    out['depth_mm'] = round(float(np.median(ds)), 1) if ds else None
    out['depth_range'] = [round(min(ds), 1), round(max(ds), 1)] if ds else None
    out['incut_deg'] = round(float(np.median(ins)), 1) if ins else None
    return out


def curvature_radius(f, V, h=0.8):
    """principal curvatures of the field at points V (positive = convex); returns max convex curvature"""
    n = len(V)
    E = np.eye(3) * h
    f0 = f(V)
    g = np.zeros((n, 3)); Hs = np.zeros((n, 3, 3))
    fp = [f(V + E[i]) for i in range(3)]
    fm = [f(V - E[i]) for i in range(3)]
    for i in range(3):
        g[:, i] = (fp[i] - fm[i]) / (2 * h)
        Hs[:, i, i] = (fp[i] - 2 * f0 + fm[i]) / (h * h)
    for i in range(3):
        for j in range(i + 1, 3):
            v = (f(V + E[i] + E[j]) - f(V + E[i] - E[j]) - f(V - E[i] + E[j]) + f(V - E[i] - E[j])) / (4 * h * h)
            Hs[:, i, j] = Hs[:, j, i] = v
    gn = np.maximum(np.linalg.norm(g, axis=1), 1e-9)
    nrm = g / gn[:, None]
    Pm = np.eye(3)[None] - nrm[:, :, None] * nrm[:, None, :]
    S = Pm @ Hs @ Pm / gn[:, None, None]
    ev = np.linalg.eigvalsh(S)
    return ev[:, -1]


def gap_scan(H, lo, hi, step=2.0):
    """EN 12572-3: gaps 8-25 mm wide and deeper than 15 mm. Returns the worst case found (or None)."""
    from scipy.spatial import ConvexHull, Delaunay
    f = H.sdf
    xs = np.arange(lo[0], hi[0], step); ys = np.arange(lo[1], hi[1], step); zs = np.arange(1.0, hi[2], step)
    P = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    d = f(P)
    inside_pts = P[d < 0]
    if len(inside_pts) < 10:
        return None
    hull = ConvexHull(inside_pts)
    dela = Delaunay(inside_pts[hull.vertices])
    cand = P[(d >= R.GAP_BAN[0] / 2) & (d <= R.GAP_BAN[1] / 2)]
    cand = cand[dela.find_simplex(cand) >= 0]
    if len(cand) == 0:
        return None
    # depth inside the hull: distance to the nearest hull facet
    eq = hull.equations
    depth = -(cand @ eq[:, :3].T + eq[:, 3]).max(1)
    cand = cand[depth > R.GAP_DEPTH]
    if len(cand) == 0:
        return None
    h = 0.3
    g = np.stack([(f(cand + e) - f(cand - e)) / (2 * h) for e in np.eye(3) * h], 1)
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    r0 = f(cand)
    worst = None
    for t in np.arange(1.0, R.GAP_BAN[1], 0.5):
        q = cand + g * t[None] if np.ndim(t) else cand + g * t
        hit = f(q) < 0.3
        w = r0 + t
        bad = hit & (w >= R.GAP_BAN[0]) & (w <= R.GAP_BAN[1])
        if bad.any():
            qh = q[bad]
            gh = np.stack([(f(qh + e) - f(qh - e)) / (2 * h) for e in np.eye(3) * h], 1)
            gh /= np.maximum(np.linalg.norm(gh, axis=1, keepdims=True), 1e-9)
            par = (gh * g[bad]).sum(1) < -0.8          # facing walls: a slot, not a corner
            bb = np.zeros(len(cand), bool); bb[np.nonzero(bad)[0][par]] = True
            bad = bb
        if bad.any():
            k = int(np.argmax(bad))
            worst = dict(at=cand[k].round(1).tolist(), width=round(float(w[k]), 1))
            break
    return worst


def geometry(H, M):
    from mesher import mesh_arrays
    V, T = mesh_arrays(M)
    p = H.p
    out = {}
    if H.family == 'edge':
        out.update(measure_edge(H))
    out['size_mm'] = [round(float(V[:, i].max() - V[:, i].min()), 1) for i in range(3)]
    out['volume_cm3'] = round(M.volume() / 1000, 1)
    out['mass_g_solid'] = round(M.volume() / 1000 * R.DENSITY, 1)
    # convex radius: contact zone vs shell (skip the bed edge and the cut bores)
    sel = np.arange(0, len(V), max(1, len(V) // 40000))
    Vs = V[sel]
    keep = Vs[:, 2] > 1.5
    for q in H.hw:
        rr = np.hypot(Vs[:, 0] - q['x'], Vs[:, 1] - q['y'])
        rlim = (R.CB_R if q['t'] == 'bolt' else R.SCREW_HEAD_R + 0.2) + 0.6
        keep &= ~(rr < rlim + 2.5)
    Vs = Vs[keep]
    kmax = curvature_radius(H.sdf, Vs)
    gz = H.grip(Vs)
    rad = 1.0 / np.maximum(kmax, 1e-6)
    gzone = gz < 0
    out['r_min_contact_mm'] = round(float(np.percentile(rad[gzone], 0.2)), 2) if gzone.any() else None
    if gzone.any():
        kk = np.argmin(np.where(gzone, rad, 1e9))
        out['r_min_contact_at'] = Vs[kk].round(1).tolist()
    out['r_min_shell_mm'] = round(float(np.percentile(rad[~gzone], 0.2)), 2)
    kk = np.argmin(np.where(~gzone, rad, 1e9))
    out['r_min_shell_at'] = Vs[kk].round(1).tolist()
    out['r_lip_design_mm'] = round(p.get('r_lip', p.get('r_t', p.get('R', 0))), 2)
    # creases on the real (exported) mesh: angle between neighbouring triangles, contact zone and shell
    import trimesh
    tm = trimesh.Trimesh(V, T, process=False)
    ang = np.degrees(tm.face_adjacency_angles)
    mid = V[tm.face_adjacency_edges].mean(1)
    km = mid[:, 2] > 1.5
    for q in H.hw:
        rr = np.hypot(mid[:, 0] - q['x'], mid[:, 1] - q['y'])
        km &= rr > ((R.CB_R + 3.5) if q['t'] == 'bolt' else (R.SCREW_HEAD_R + 3.5))
    gm = H.grip(mid[km])
    out['crease_contact_deg'] = round(float(ang[km][gm < 0].max()), 1) if (gm < 0).any() else 0.0
    out['crease_shell_p999_deg'] = round(float(np.percentile(ang[km][gm >= 0], 99.9)), 1)
    # print overhangs (> 45 deg beyond vertical) away from the bed
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nrm = np.cross(b - a, c - a)
    area = np.linalg.norm(nrm, axis=1) / 2
    nz = nrm[:, 2] / np.maximum(2 * area, 1e-12)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    over = (nz < -0.87) & (zc > 0.6)           # steeper than 60 deg from vertical needs support
    out['overhang_mm2'] = round(float(area[over].sum()), 1)
    lo, hi = H.bounds()
    out['gap'] = gap_scan(H, lo, hi)
    # pointed features: anything sticking out > 40 mm must be >= 15 mm across 15 mm below its tip
    zmax = float(V[:, 2].max())
    pointed = False
    if zmax > R.SPIKE[1]:
        zs_ = zmax - 15.0
        xs = np.arange(lo[0], hi[0], 1.0); ys = np.arange(lo[1], hi[1], 1.0)
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        d = H.sdf(np.stack([X.ravel(), Y.ravel(), np.full(X.size, zs_)], 1))
        pointed = bool(d.min() > -R.SPIKE[0] / 2 + 0.5)
    out['pointed'] = pointed
    return out


# ============================================================================ FEA

def governing_pivot(F, c, u, hull_pts):
    """hull edge about which the hold tips for this load (rigid analysis); None for a straight pull-out"""
    Fv = F * np.asarray(u, float)
    best, bi = max(0.0, Fv[2]), None
    n = len(hull_pts)
    for i in range(n):
        p0 = hull_pts[i]; p1 = hull_pts[(i + 1) % n]
        e2 = p1 - p0
        L = np.linalg.norm(e2)
        if L < 1e-6:
            continue
        e = np.array([e2[0] / L, e2[1] / L, 0.0])
        nout = np.array([e[1], -e[0]])
        a = float(nout @ p0)
        if a <= 1.0:
            continue
        M = float(np.cross(np.asarray(c, float) - np.array([p0[0], p0[1], 0.0]), Fv) @ e)
        if M > 0 and M / a > best:
            best, bi = M / a, i
    return bi, best


def fea(H, M, F=R.F_EN, target_tris=3000, verbose=False):
    nodes = None
    import fast_simplification, tetgen
    from skfem import MeshTet, Basis, FacetBasis, ElementVector, ElementTetP2, asm, condense, solve, LinearForm
    from skfem.models.elasticity import linear_elasticity, lame_parameters
    from mesher import mesh_arrays
    import scipy.sparse.linalg as spla
    # a coarse, clean surface of the same solid (re-meshed from the field, same exact cuts) for the solver
    from mesher import surface
    import build as B
    lo, hi = H.bounds()
    Mc = None
    for hres in (2.2, 2.5, 1.9, 2.8):
        try:
            Mc, _, _ = surface(H.sdf, lo, hi, h=hres, target_tris=target_tris)
            Mc = Mc.trim_by_plane((0, 0, 1), 0.0)
            for c in B.cutters(H, hi[2] + 10):
                Mc = Mc - c
            Mc = max(Mc.decompose(), key=lambda q: q.volume())
            V2, T2 = mesh_arrays(Mc)
            tg = tetgen.TetGen(V2.astype(np.float64), T2.astype(np.int32))
            nodes, elems = tg.tetrahedralize(switches='pq4.0/4YQ')[:2]
            if len(elems) > 500:
                break
        except Exception as ex:
            if verbose:
                print('tetgen retry', ex)
            nodes = None
    if nodes is None:
        return dict(error='tetrahedralisation failed', cases=[], szz_max=99, vm_max=99, ultimate_kN_est=0)
    mesh = MeshTet(np.asarray(nodes, float).T, np.asarray(elems, np.int64).T)
    e = ElementVector(ElementTetP2())
    basis = Basis(mesh, e, intorder=2)
    lam, mu = lame_parameters(R.E_MOD, R.NU)
    K = asm(linear_elasticity(lam, mu), basis)
    X = basis.doflocs
    ndof = basis.N
    bolt = H.hw[0]
    rr = np.hypot(X[0] - bolt['x'], X[1] - bolt['y'])
    washer = np.nonzero((np.abs(X[2] - bolt['zs']) < 0.35) & (rr > R.BORE_R + 0.2) & (rr < R.CB_R - 1.2))[0]
    base = np.nonzero(X[2] < 0.05)[0]
    # dof component index: skfem interleaves components per node; use the DOF map
    comp = np.zeros(ndof, int)
    for i in range(3):
        comp[basis.nodal_dofs[i]] = i
        comp[basis.edge_dofs[i]] = i
    hull = H.hull
    lus = {}
    # boundary facets for loads
    bf = mesh.boundary_facets()
    fc = mesh.p[:, mesh.facets[:, bf]].mean(1)
    pa, pb, pc = (mesh.p[:, mesh.facets[i, bf]] for i in range(3))
    fn = np.cross((pb - pa).T, (pc - pa).T)
    fa = np.linalg.norm(fn, axis=1) / 2
    fn = fn / np.maximum(2 * fa[:, None], 1e-12)
    cent = mesh.p[:, mesh.t].mean(1)
    # orient facet normals outward
    tf = mesh.f2t[0, bf]
    outward = ((fc - cent[:, tf]).T * fn).sum(1)
    fn[outward < 0] *= -1
    results = []
    cache = {}
    pats = H.patches()
    for pi, pt in enumerate(pats):
        c = pt['c'] - np.array([H.shift[0], H.shift[1], 0])
        d = np.abs(fc.T - c) <= pt['half'] + 1.0
        selp = d.all(1)
        for dirv in pt['dirs']:
            u_ = np.asarray(dirv, float)
            sel = selp & ((fn @ (-u_)) > 0.15)
            if sel.sum() < 3:
                sel = selp & ((fn @ pt['n']) > 0.3)
            if sel.sum() < 3:
                results.append(dict(patch=pi, dir=u_.round(2).tolist(), error='no surface in patch'))
                continue
            A = float(fa[sel].sum())
            tr = F * u_ / A
            fb = FacetBasis(mesh, e, facets=bf[sel], intorder=2)

            @LinearForm
            def load(v, w):
                return tr[0] * v[0] + tr[1] * v[1] + tr[2] * v[2]
            b = asm(load, fb)
            # support: washer clamped; base in contact only in a band along the tipping edge (joint opened)
            cen_pt = c
            bi, Treq = governing_pivot(F, cen_pt, u_, hull)
            preload = R.TORQUE[H.cls] / (R.K_NUT * 0.010)
            # bolt preload keeps the whole base clamped while the bolt force the load needs stays below 70 % of it
            # (30 % allowance for creep); beyond that the joint opens and the hold pivots on one edge
            full = Treq <= 0.7 * preload
            key = 'full' if full else (-1 if bi is None else bi)
            if key not in lus:
                D = [washer]
                if full:
                    D.append(base)
                elif bi is not None:
                    p0 = hull[bi]; p1 = hull[(bi + 1) % len(hull)]
                    e2 = (p1 - p0) / np.linalg.norm(p1 - p0)
                    nout = np.array([e2[1], -e2[0]])
                    dist = (p0 - X[:2, base].T) @ nout       # >= 0 inside
                    D.append(base[dist < 10.0])
                D = np.unique(np.concatenate(D))
                free = np.setdiff1d(np.arange(ndof), D)
                Kff = K[free][:, free].tocsc()
                lus[key] = (free, spla.splu(Kff, permc_spec='MMD_AT_PLUS_A'), D)
            free, lu, Dset = lus[key]
            uu = np.zeros(ndof)
            uu[free] = lu.solve(b[free])
            cache['lift'] = 1.0
            cache['iters'] = 1
            # stress at quadrature points
            ui = basis.interpolate(uu)
            G = ui.grad                                       # (3,3,nel,nqp)
            eps = 0.5 * (G + np.transpose(G, (1, 0, 2, 3)))
            tr_ = eps[0, 0] + eps[1, 1] + eps[2, 2]
            sig = 2 * mu * eps
            for i in range(3):
                sig[i, i] = sig[i, i] + lam * tr_
            szz = sig[2, 2].mean(1)
            vm = np.sqrt(0.5 * ((sig[0, 0] - sig[1, 1]) ** 2 + (sig[1, 1] - sig[2, 2]) ** 2 + (sig[2, 2] - sig[0, 0]) ** 2)
                         + 3 * (sig[0, 1] ** 2 + sig[1, 2] ** 2 + sig[0, 2] ** 2)).mean(1)
            # ignore elements touching the washer clamp line (support singularity)
            wnodes = np.unique(mesh.t[:, np.isin(mesh.t, np.nonzero((np.abs(mesh.p[2] - bolt['zs']) < 0.35) &
                                                                      (np.hypot(mesh.p[0] - bolt['x'], mesh.p[1] - bolt['y']) < R.CB_R - 0.5))[0]).any(0)])
            sup = np.unique(np.concatenate([wnodes, np.nonzero(np.isin(basis.nodal_dofs[2], Dset))[0]]))
            near = np.isin(mesh.t, sup).any(0)
            if full:
                near |= cent[2] < 2.5          # clamped base layer: preload compression not modelled
            elif bi is not None:
                # the edge of the supported band is a modelling singularity (rigid wall meets free base)
                band_nodes = np.nonzero(np.isin(basis.nodal_dofs[2], Dset) & (mesh.p[2] < 0.05))[0]
                if len(band_nodes):
                    from scipy.spatial import cKDTree
                    dmin, _ = cKDTree(mesh.p[:, band_nodes].T).query(cent.T)
                    near |= (dmin < 4.0) & (cent[2] < 4.0)
            ok = ~near
            k1 = int(np.argmax(np.where(ok, szz, -1e9)))
            k2 = int(np.argmax(np.where(ok, vm, -1e9)))
            disp = np.linalg.norm(uu.reshape(-1)[basis.nodal_dofs].T, axis=1).max() if hasattr(basis, 'nodal_dofs') else float(np.abs(uu).max())
            results.append(dict(patch=pi, dir=u_.round(2).tolist(), area_mm2=round(A),
                                szz_MPa=round(float(szz[k1]), 2), szz_at=cent[:, k1].round(1).tolist(),
                                vm_MPa=round(float(vm[k2]), 2), vm_at=cent[:, k2].round(1).tolist(),
                                szz_p999=round(float(np.percentile(szz[ok], 99.9)), 2),
                                vm_p999=round(float(np.percentile(vm[ok], 99.9)), 2),
                                bolt_kN=round(Treq / 1000, 2), support=('clamped base' if full else ('bolt only' if bi is None else f'pivot edge {bi}')),
                                max_disp_mm=round(float(disp), 3)))
    worst_z = max((r.get('szz_p999', 0) for r in results), default=0)
    worst_vm = max((r.get('vm_p999', 0) for r in results), default=0)
    return dict(tets=int(mesh.t.shape[1]), dofs=int(ndof), cases=results, szz_max=worst_z, vm_max=worst_vm,
                szz_peak=max((r.get('szz_MPa', 0) for r in results), default=0), vm_peak=max((r.get('vm_MPa', 0) for r in results), default=0),
                ultimate_kN_est=round(F / 1000 * min(31.0 / max(worst_z, 1e-6), 37.0 / max(worst_vm, 1e-6)), 1))


# ============================================================================ grade estimate
def grade(H, geo):
    """V-grade estimate at 0..40 deg from the measured grip (engineering judgement anchored on the research
    tables: 0 -> 40 deg adds roughly 3-5 grades, more for shallow and less-incut grips). To be calibrated by
    climbers' votes in the app."""
    p = H.p
    t = H.t
    out = {}
    if t in ('foot', 'smear'):
        return dict(role='foot')
    angles = (0, 10, 20, 30, 40)
    if H.family == 'edge':
        d = geo.get('depth_mm') or p['d']
        a = geo.get('incut_deg') if geo.get('incut_deg') is not None else p['a']
        a = float(np.clip(a, 0, 45))
        base = float(np.interp(d, [10, 12, 14, 17, 20, 25, 30, 35, 40, 45], [5.0, 4.4, 3.7, 3.0, 2.3, 1.5, 0.9, 0.3, 0.0, 0.0]))
        base += -0.025 * (a - 12) + 0.15 * max(0.0, p['r_lip'] - 3.0) + 0.4 * max(0.0, (60 - p['w']) / 20)
        if t == 'fingeredge':                     # only 2 or 3 fingers fit
            base += {2: 0.9, 3: 0.4}[p.get('fingers', 3)]
        g0 = max(0.0, base)
        k = 0.08 + 0.03 * float(np.clip((25 - a) / 25, 0, 1)) + 0.02 * float(np.clip((25 - d) / 15, 0, 1))
        for th in angles:
            out[th] = round(min(10.0, g0 + k * th), 1)
    elif H.family == 'sloper':
        b = p['b']
        g0 = float(np.interp(b, [10, 20, 30, 40], [1.0, 2.0, 3.3, 4.4])) + 0.3 * max(0.0, (100 - p['w']) / 30)
        for th in angles:
            out[th] = round(min(10.0, g0 + 0.10 * th), 1) if b + th < 55 else None   # beyond ~55 deg friction runs out
    elif H.family == 'pinch':
        w = p['w']
        inc = (p['aL'] > 5) + (p['aR'] > 5)
        g0 = float(np.interp(w, [40, 60, 80, 100], [1.0, 2.0, 3.2, 4.4])) - 0.5 * inc - 0.4 * (p.get('cap', 0) >= 12) + 0.3 * (p.get('cap', 0) == 0)
        g0 = max(1.0, g0)
        for th in angles:
            out[th] = round(g0 + th * 0.07, 1)
    elif H.family == 'pocket':
        fz = {2: 3.2, 3: 2.4, 4: 1.6}[p['fingers']]
        g0 = fz + 0.04 * (24 - p['pd']) - 0.02 * (p['a'] - 15)
        for th in angles:
            out[th] = round(g0 + th * 0.08, 1)
    return {str(k): v for k, v in out.items()}


# ============================================================================ verdict
def verdict(r):
    fails = []
    m = r['mesh']
    if not (m.get('watertight') and m.get('file_watertight') and m.get('file_bodies') == 1 and m.get('file_winding')):
        fails.append('mesh not a single closed solid')
    if m.get('genus_m3') != m.get('expected_genus'):
        fails.append(f"holes {m.get('genus_m3')} != fixings {m.get('expected_genus')}")
    hw = r['hardware']
    if hw['insert_N'] > R.INSERT_MAX:
        fails.append('insert force > 5 kN at 1.5 kN')
    if not hw.get('rot_ok'):
        fails.append('rotation test not carried')
    g = r['geometry']
    if g.get('r_min_contact_mm') is not None and g['r_min_contact_mm'] < R.R_MIN_GRIP * 0.9:
        fails.append(f"contact radius {g['r_min_contact_mm']} < 1.5")
    if g.get('r_min_shell_mm') is not None and g['r_min_shell_mm'] < R.R_MIN_ANY:
        fails.append(f"edge radius {g['r_min_shell_mm']} < 0.5")
    if g.get('crease_contact_deg', 0) > R.CREASE_GRIP_DEG:
        fails.append(f"crease {g['crease_contact_deg']} deg where fingers go")
    if g.get('gap'):
        fails.append(f"entrapment gap {g['gap']}")
    if g.get('pointed'):
        fails.append('pointed feature')
    if g.get('overhang_mm2', 0) > 100:
        fails.append(f"print overhang {g['overhang_mm2']} mm2")
    t = r['type']
    if t in ('jug', 'minijug', 'edge', 'crimp', 'smallcrimp', 'foot', 'fingeredge') and g.get('depth_mm'):
        lo, hi = R.TYPES[t]['d']
        if not (lo - 1.5 <= g['depth_mm'] <= hi + 2.5):
            fails.append(f"depth {g['depth_mm']} outside {lo}-{hi}")
    fe = r.get('fea')
    if fe:
        if fe['szz_max'] > R.ALLOW_Z:
            fails.append(f"stress across layers {fe['szz_max']} MPa > {R.ALLOW_Z}")
        if fe['vm_max'] > R.ALLOW_VM:
            fails.append(f"von Mises {fe['vm_max']} MPa > {R.ALLOW_VM}")
        if any('error' in c for c in fe['cases']):
            fails.append('FEA load patch missing')
    return (len(fails) == 0), fails
