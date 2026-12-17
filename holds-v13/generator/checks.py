"""Physical and safety checks for every Set 04 (v13) hold.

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
        # the flat middle of the ledge: above the back corner's round and below the lip's round (design heights)
        z1 = (p['P'] - p['d']) + p.get('r_fil', 2.0) + 0.7
        z2 = p['P'] - p.get('lip_a', p.get('r_lip', 3.0)) - 0.7
        if z2 - z1 < 1.5:
            zm = 0.5 * (z1 + z2); z1, z2 = zm - 0.75, zm + 0.75
        for zz in (z1, z2):
            t2 = _first_inside(f, np.array([x, yl + 30.0, zz]), np.array([0, -1.0, 0]), 60)
            hs.append((zz, yl + 30.0 - t2 if t2 is not None else np.nan))
        if not np.isnan(hs[0][1]) and not np.isnan(hs[1][1]):
            ins.append(math.degrees(math.atan2(hs[1][1] - hs[0][1], hs[1][0] - hs[0][0])))
    la = p.get('lip_a', 0.0)
    # effective depth (report 3.4): from the lip's tangent point to the back of the ledge
    out['depth_outer_mm'] = round(float(np.median(ds)), 1) if ds else None
    out['depth_mm'] = round(float(np.median(ds)) - la, 1) if ds else None
    out['depth_range'] = [round(min(ds) - la, 1), round(max(ds) - la, 1)] if ds else None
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
    def _hr(q):
        return R.CB_R if q['t'] == 'bolt' else q.get('rh', R.SCREW_HEAD_R) + 0.2
    def _inner(P_, q, pad):                     # inside a bolt or screw recess
        rr = np.hypot(P_[:, 0] - q['x'], P_[:, 1] - q['y'])
        return rr < _hr(q) + pad
    for q in H.hw:
        keep &= ~_inner(Vs, q, 3.1)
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
    # a sliver triangle under 0.01 mm2 (0.1 x 0.1 mm) cannot be felt: its fold is not a crease
    km &= tm.area_faces[tm.face_adjacency].min(1) >= 0.01
    for q in H.hw:
        km &= ~_inner(mid, q, 3.5)
    gm = H.grip(mid[km])
    out['crease_contact_deg'] = round(float(ang[km][gm < 0].max()), 1) if (gm < 0).any() else 0.0
    out['crease_shell_p999_deg'] = round(float(np.percentile(ang[km][gm >= 0], 99.9)), 1)
    # print overhangs (> 45 deg beyond vertical) away from the bed
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nrm = np.cross(b - a, c - a)
    area = np.linalg.norm(nrm, axis=1) / 2
    nz = nrm[:, 2] / np.maximum(2 * area, 1e-12)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    # steeper than 60 deg from vertical needs support; the label engraved 0.8 mm into the base bridges (z < 1.2)
    over = (nz < -0.87) & (zc > 1.2)
    out['overhang_mm2'] = round(float(area[over].sum()), 1)
    # envelope round the bolt (screw-on holds: round the middle of their two screws) and height
    out['env_r_mm'] = round(float(np.hypot(V[:, 0], V[:, 1]).max()), 1)
    out['height_mm'] = round(float(V[:, 2].max()), 1)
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


FEA_HRES = (2.2, 2.5, 1.9, 2.8)
FEA_SOLVER = 'lu'
FEA_SURF = 'dec'
FEA_SWITCHES = 'pq2.0/10YQ'
FEA_DEC_TRIS = 7000
FEA_DEC_DENS = 0.33                       # solver triangles per mm2 of surface (curvature-weighted), capped above
WASHER_Z_ONLY = False
DEBUG_FIELD = None


class _AMG:
    """conjugate gradients with smoothed-aggregation AMG (rigid-body modes as near-null space): far less memory
    than a direct LU, so finer meshes fit"""
    def __init__(self, A, Xf, comp):
        import pyamg
        n = A.shape[0]
        B = np.zeros((n, 6))
        for i in range(3):
            B[comp == i, i] = 1.0
        x, y, z = Xf
        B[comp == 0, 3] = -y[comp == 0]; B[comp == 1, 3] = x[comp == 1]
        B[comp == 1, 4] = -z[comp == 1]; B[comp == 2, 4] = y[comp == 2]
        B[comp == 2, 5] = -x[comp == 2]; B[comp == 0, 5] = z[comp == 0]
        self.A = A.tocsr()
        self.M = pyamg.smoothed_aggregation_solver(self.A, B=B, symmetry='symmetric', max_coarse=800).aspreconditioner(cycle='V')

    def solve(self, b):
        import scipy.sparse.linalg as spla_
        x, info = spla_.cg(self.A, b, rtol=1e-9, maxiter=4000, M=self.M)
        return x


def _factor(Kff, Xf, comp):
    import scipy.sparse.linalg as spla_
    if FEA_SOLVER == 'amg':
        return _AMG(Kff, Xf, comp)
    # the stiffness matrix is symmetric positive definite: no pivoting and symmetric mode halve the factor time
    return spla_.splu(Kff.tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0, options=dict(SymmetricMode=True))


def _tet_child(V, T, sw, conn):
    import tetgen
    try:
        tg = tetgen.TetGen(V.astype(np.float64), T.astype(np.int32))
        n_, e_ = tg.tetrahedralize(switches=sw)[:2]
        conn.send((np.asarray(n_), np.asarray(e_)))
    except Exception as ex:
        conn.send(ex)
    conn.close()


def _tetrahedralize(V, T, timeout=180.0):
    """tetgen in a child process: on a rare bad surface its quality refinement never ends; give up after 3 minutes"""
    import multiprocessing as mp
    ctx = mp.get_context('fork')
    a, b = ctx.Pipe(duplex=False)
    p = ctx.Process(target=_tet_child, args=(V, T, FEA_SWITCHES, b))
    p.start()
    b.close()
    if not a.poll(timeout):
        p.kill(); p.join()
        raise RuntimeError('tetgen timed out')
    res = a.recv()
    p.join()
    if isinstance(res, Exception):
        raise res
    return res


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
    tries = [('dec', FEA_DEC_TRIS)] + [('mc', h_) for h_ in FEA_HRES] if FEA_SURF == 'dec' else [('mc', h_) for h_ in FEA_HRES]
    for kind, hres in tries:
        try:
            if kind == 'dec':
                # the solver surface is the export mesh itself, simplified by curvature: fillets and lips keep small
                # triangles (their stress is resolved), flat faces get big ones (cheap); same exact cuts
                import pymeshlab
                V0, T0 = mesh_arrays(M)
                ms = pymeshlab.MeshSet()
                ms.add_mesh(pymeshlab.Mesh(V0.astype(np.float64), T0.astype(np.int32)))
                ntri = int(np.clip(M.surface_area() * FEA_DEC_DENS, 4500, hres))
                ms.meshing_decimation_quadric_edge_collapse(targetfacenum=ntri, qualitythr=0.5, preservenormal=True,
                                                            preservetopology=True, optimalplacement=True,
                                                            planarquadric=True, preserveboundary=True, autoclean=True)
                mm = ms.current_mesh()
                from mesher import to_manifold
                Mc = to_manifold(mm.vertex_matrix(), mm.face_matrix().astype(np.int64))
                if Mc.status() != Mc.status().__class__.NoError or Mc.is_empty():
                    raise RuntimeError('decimated surface not manifold')
            else:
                Mc, _, _ = surface(H.sdf, lo, hi, h=hres, target_tris=target_tris)
                Mc = Mc.trim_by_plane((0, 0, 1), 0.0)
                for c in B.cutters(H, hi[2] + 10):
                    Mc = Mc - c
            Mc = max(Mc.decompose(), key=lambda q: q.volume())
            V2, T2 = mesh_arrays(Mc)
            nodes, elems = _tetrahedralize(V2, T2)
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
    fixings = [q for q in H.hw if q['t'] == 'bolt' or q.get('fixing')]
    screwon = bool(H.p.get('screwon'))

    def seat_mask(Xp, tol=0.35):
        """points on the clamped seats: the washer annulus (bolt-on) or the countersunk cones (screw-on)"""
        m = np.zeros(Xp.shape[1], bool)
        for q in fixings:
            rr_ = np.hypot(Xp[0] - q['x'], Xp[1] - q['y'])
            if q['t'] == 'bolt':
                m |= (np.abs(Xp[2] - q['zs']) < tol) & (rr_ > R.BORE_R + 0.2) & (rr_ < R.WASHER_R - 0.7)
            else:
                z0 = q['zs'] - (R.SCREW_HEAD_R - R.SCREW_R)
                m |= (Xp[2] >= z0 - 0.2) & (Xp[2] <= q['zs'] + 0.2) & (np.abs(rr_ - (R.SCREW_R + (Xp[2] - z0))) < tol + 0.1)
        return m

    def near_seat(Xp, pad):
        m = np.zeros(Xp.shape[1], bool)
        for q in fixings:
            rr_ = np.hypot(Xp[0] - q['x'], Xp[1] - q['y'])
            if q['t'] == 'bolt':
                m |= (np.abs(Xp[2] - q['zs']) < pad) & (rr_ < R.CB_R + pad - 0.5)
            else:
                m |= (rr_ < R.SCREW_HEAD_R + pad) & (Xp[2] < q['zs'] + pad)
        return m
    preload_all = (2 * R.SCREW_PRELOAD) if screwon else R.TORQUE[H.cls] / (R.K_NUT * 0.010)
    washer = np.nonzero(seat_mask(X))[0]
    cz_all = np.zeros(ndof, int)
    for i in range(3):
        cz_all[basis.nodal_dofs[i]] = i
        cz_all[basis.edge_dofs[i]] = i
    if WASHER_Z_ONLY:
        # the washer stops the seat lifting; sideways the hold is held by the base on the wall (and the bolt shank)
        cz = np.zeros(ndof, int)
        for i in range(3):
            cz[basis.nodal_dofs[i]] = i
            cz[basis.edge_dofs[i]] = i
        washer_full = washer
        washer = washer[cz[washer] == 2]
    else:
        washer_full = washer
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
    # re-entrant corners of the bolt pocket, bores and screw seats: modelling singularities (sharp in the model,
    # filleted 0.6-1 mm in the file); the largest-element check reads stress outside 2 mm of them
    from scipy.spatial import cKDTree
    ctree = cKDTree(cent.T)
    pt4 = mesh.p[:, mesh.t]
    vol = np.abs(np.einsum('ij,ij->j', np.cross((pt4[:, 1] - pt4[:, 0]).T, (pt4[:, 2] - pt4[:, 0]).T).T, pt4[:, 3] - pt4[:, 0])) / 6.0
    hwz = np.zeros(cent.shape[1], bool)
    for q in H.hw:
        rq = np.hypot(cent[0] - q['x'], cent[1] - q['y'])
        zq = cent[2]
        if q['t'] == 'bolt':
            hwz |= (rq < R.BORE_R + 2) & (zq < q['zs'] + 2)
            hwz |= (rq < R.CB_R + 2) & (np.abs(zq - q['zs']) < 2.0)
            hwz |= (rq < R.CB_R + 2) & (zq > q['zs'])
        else:
            hwz |= rq < q.get('rh', R.SCREW_HEAD_R) + 2
    sus = None

    def _sustained(uu, preload, A):
        ui = basis.interpolate(uu)
        G = ui.grad
        eps = 0.5 * (G + np.transpose(G, (1, 0, 2, 3)))
        tr_ = eps[0, 0] + eps[1, 1] + eps[2, 2]
        sig = 2 * mu * eps
        for i in range(3):
            sig[i, i] = sig[i, i] + lam * tr_
        S = np.transpose(sig, (2, 3, 0, 1))           # (nel, nqp, 3, 3)
        s1 = np.linalg.eigvalsh(S)[..., -1].mean(1)
        # the rims of the seat contact (washer or countersink) are modelling singularities: read 2 mm away
        okp = ~near_seat(cent, 2.0) & (cent[2] > 1.5)
        kk = int(np.argmax(np.where(okp, s1, -1e9)))
        return dict(preload_N=round(preload), seat_mm2=round(A), tension_p999=round(float(np.percentile(s1[okp], 99.9)), 2),
                    tension_max=round(float(s1[kk]), 2), at=cent[:, kk].round(1).tolist(), seat_MPa=round(preload / A, 1))

    # pass 1: every load case and the support it needs; pass 2: one factorisation per support at a time
    # (only one LU in memory at once: a jug's LU is over 1 GB)
    todo = []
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
            bi, Treq = governing_pivot(F, c, u_, hull)
            preload = preload_all
            # bolt preload keeps the whole base clamped while the bolt force the load needs stays below 70 % of it
            # (30 % allowance for creep); beyond that the joint opens and the hold pivots on one edge
            full = Treq <= 0.7 * preload
            key = 'full' if full else (-1 if bi is None else bi)
            todo.append((key, pi, pt, u_, sel, full, bi, Treq))
    from scipy.spatial import cKDTree
    for key in list(dict.fromkeys(t[0] for t in todo)):
        cases_k = [t for t in todo if t[0] == key]
        full, bi = cases_k[0][5], cases_k[0][6]
        D = [washer if (full or bi is not None) else washer_full]
        if full:
            D.append(base)
        elif bi is not None:
            p0 = hull[bi]; p1 = hull[(bi + 1) % len(hull)]
            e2 = (p1 - p0) / np.linalg.norm(p1 - p0)
            nout = np.array([e2[1], -e2[0]])
            dist = (p0 - X[:2, base].T) @ nout       # >= 0 inside
            D.append(base[dist < 10.0])
            # the bolt (or screw) still squeezes the floor under its washer (or head) against the wall while the hold
            # tips: that patch of the base stays supported (Set 04; Set 03 left it free, which read high at the base)
            for q in fixings:
                rq_ = np.hypot(X[0, base] - q['x'], X[1, base] - q['y'])
                D.append(base[rq_ < ((R.WASHER_R - 0.5) if q['t'] == 'bolt' else (R.SCREW_HEAD_R + 1.0))])
        Dset = np.unique(np.concatenate(D))
        free = np.setdiff1d(np.arange(ndof), Dset)
        lu = _factor(K[free][:, free], X[:, free], comp[free])
        for (_, pi, pt, u_, sel, full, bi, Treq) in cases_k:
            A = float(fa[sel].sum())
            tr = F * u_ / A
            fb = FacetBasis(mesh, e, facets=bf[sel], intorder=2)

            @LinearForm
            def load(v, w):
                return tr[0] * v[0] + tr[1] * v[1] + tr[2] * v[2]
            b = asm(load, fb)
            uu = np.zeros(ndof)
            uu[free] = lu.solve(b[free])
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
            del G, eps, sig, ui
            # ignore elements touching the washer clamp line (support singularity)
            wnodes = np.unique(mesh.t[:, np.isin(mesh.t, np.nonzero(seat_mask(mesh.p, 0.45))[0]).any(0)])
            sup = np.unique(np.concatenate([wnodes, np.nonzero(np.isin(basis.nodal_dofs[2], Dset))[0]]))
            near = np.isin(mesh.t, sup).any(0)
            if full:
                near |= cent[2] < 2.5          # clamped base layer: preload compression not modelled
            elif bi is not None:
                # the edge of the supported band is a modelling singularity (rigid wall meets free base)
                band_nodes = np.nonzero(np.isin(basis.nodal_dofs[2], Dset) & (mesh.p[2] < 0.05))[0]
                if len(band_nodes):
                    dmin, _ = cKDTree(mesh.p[:, band_nodes].T).query(cent.T)
                    near |= (dmin < 4.0) & (cent[2] < 4.0)
                # the base layer on a rigid wall: its peaks are set by the support model (a real wall lets the base
                # slide and only pushes), as the clamped case already skips its first 2.5 mm (Set 04)
                near |= cent[2] < 1.2
            ok = ~near
            okv = ok.copy()
            # the elements right under a patch just carry the patch pressure (2.4 kN on 100-800 mm2 = 3-24 MPa, far
            # above what skin can press), so von Mises is read 3 mm or more below loaded surfaces; across-layer
            # stress (the way printed holds break) is read everywhere
            dl, _ = cKDTree(fc[:, sel].T).query(cent.T)
            okv &= dl > 3.0
            okz = ok.copy()
            if pt.get('strip'):
                # one finger's strip carries 2.4 kN at ~10 MPa: inside 3 mm of it the stress is that contact pressure
                # (5-10x what skin can press); the lip's bending is read below it
                okz &= dl > 3.0
            k1 = int(np.argmax(np.where(okz, szz, -1e9)))
            k2 = int(np.argmax(np.where(okv, vm, -1e9)))
            # largest across-layer stress outside the modelling singularities, read from nodal-averaged stress (the
            # usual way to report a peak: element stresses averaged onto the corner nodes, then back to the element),
            # so one badly shaped tetrahedron is not mistaken for a hot spot
            nv = mesh.p.shape[1]
            wsum = np.bincount(mesh.t.ravel(), weights=np.repeat(vol[None, :], 4, 0).ravel(), minlength=nv)
            ssum = np.bincount(mesh.t.ravel(), weights=np.repeat((vol * szz)[None, :], 4, 0).ravel(), minlength=nv)
            szz_avg = (ssum / np.maximum(wsum, 1e-12))[mesh.t].mean(0)
            k3 = int(np.argmax(np.where(okz & ~hwz, szz_avg, -1e9)))
            disp = np.linalg.norm(uu.reshape(-1)[basis.nodal_dofs].T, axis=1).max() if hasattr(basis, 'nodal_dofs') else float(np.abs(uu).max())
            if DEBUG_FIELD is not None:
                DEBUG_FIELD.append(dict(patch=pi, strip=bool(pt.get('strip', False)), cent=cent.copy(), szz=szz.copy(), vm=vm.copy(), okz=okz.copy()))
            results.append(dict(patch=pi, dir=u_.round(2).tolist(), area_mm2=round(A),
                                szz_MPa=round(float(szz[k1]), 2), szz_at=cent[:, k1].round(1).tolist(),
                                vm_MPa=round(float(vm[k2]), 2), vm_at=cent[:, k2].round(1).tolist(),
                                szz_p999=round(float(np.percentile(szz[okz], 99.9)), 2),
                                szz_reg_max=round(float(szz_avg[k3]), 2), szz_reg_at=cent[:, k3].round(1).tolist(),
                                vm_p999=round(float(np.percentile(vm[okv], 99.9)), 2), strip=bool(pt.get('strip', False)),
                                bolt_kN=round(Treq / 1000, 2), support=('clamped base' if full else ('bolt only' if bi is None else f'pivot edge {bi}')),
                                max_disp_mm=round(float(disp), 3)))
        if key == 'full' and sus is None:
            try:
                # the washer is pushed down onto the floor until it carries the preload: same supports, same LU
                preload = preload_all
                wz = washer_full[cz_all[washer_full] == 2]
                ud = np.zeros(ndof)
                ud[wz] = -1.0
                rhs = -(K[free][:, Dset] @ ud[Dset])
                uu = ud.copy()
                uu[free] = lu.solve(rhs)
                Fw = float((K[wz] @ uu).sum())
                uu *= -preload / Fw
                if screwon:
                    A_s = float(len(fixings) * np.pi * (R.SCREW_HEAD_R ** 2 - R.SCREW_R ** 2) * 1.414)
                else:
                    A_s = float(np.pi * (R.WASHER_R ** 2 - R.BORE_R ** 2))
                sus = _sustained(uu, preload, A_s)
                sus['model'] = 'washer pushed down, base on the wall'
            except Exception as ex:
                sus = None
        del lu
        import gc, ctypes; gc.collect()
        try:
            ctypes.CDLL('libc.so.6').malloc_trim(0)
        except Exception:
            pass
    results.sort(key=lambda r_: (r_['patch'], str(r_['dir'])))
    # ---- sustained: bolt preload alone, base held by the wall (creep at 60 C, report section 2)
    if sus is None:
        try:
            preload = preload_all
            seat = seat_mask(fc, 0.45) & (fn[:, 2] > 0.5)
            if seat.sum() >= 3:
                A = float(fa[seat].sum())
                fb = FacetBasis(mesh, e, facets=bf[seat], intorder=2)

                @LinearForm
                def pre(v, w):
                    return -preload / A * v[2]
                b = asm(pre, fb)
                D = np.unique(base)
                free = np.setdiff1d(np.arange(ndof), D)
                lu = _factor(K[free][:, free], X[:, free], comp[free])
                uu = np.zeros(ndof)
                uu[free] = lu.solve(b[free])
                del lu
                sus = _sustained(uu, preload, A)
        except Exception as ex:
            sus = dict(error=str(ex))
    worst_z = max((r.get('szz_p999', 0) for r in results), default=0)
    worst_vm = max((r.get('vm_p999', 0) for r in results), default=0)
    worst_reg = max((r.get('szz_reg_max', 0) for r in results), default=0)
    return dict(tets=int(mesh.t.shape[1]), dofs=int(ndof), cases=results, szz_max=worst_z, vm_max=worst_vm, szz_reg_max=worst_reg,
                szz_peak=max((r.get('szz_MPa', 0) for r in results), default=0), vm_peak=max((r.get('vm_MPa', 0) for r in results), default=0),
                sustained=sus,
                ultimate_kN_est=round(F / 1000 * min(R.STRENGTH_Z / max(worst_z, 1e-6), R.STRENGTH_XY / max(worst_vm, 1e-6)), 1))


# ============================================================================ grade estimate
def grade(H, geo):
    """V-grade estimate at 0..40 deg from the measured grip (grading.py; to be calibrated with logged ascents)"""
    import grading as G
    p = H.p
    t = H.t
    out = {}
    if t in ('chip', 'smear'):
        return dict(role='foot')
    if H.family == 'edge':
        d = geo.get('depth_mm') or p['d']
        a = geo.get('incut_deg') if geo.get('incut_deg') is not None else p['a']
        g0 = G.edge_g0(d, a, p['w'], t, p.get('fingers', 0))
        k = G.edge_slope(d, a)
        for th in G.ANGLES:
            out[th] = round(min(10.0, g0 + k * th), 1)
    elif H.family == 'sloper':
        b = p['b']
        g0 = G.sloper_g0(b, p['w'])
        for th in G.ANGLES:
            out[th] = round(min(10.0, g0 + 0.10 * th), 1) if b + th < 55 else None   # beyond ~55 deg friction runs out
    elif H.family == 'pinch':
        g0 = G.pinch_g0(p['w'], p.get('inc_faces', (p['aL'] > 3) + (p['aR'] > 3)), p.get('cap', 0), p.get('taper', 0.0))
        for th in G.ANGLES:
            out[th] = round(g0 + th * 0.07, 1)
    res = {str(k): v for k, v in out.items()}
    res['tier'] = G.tier(out.get(0))
    res['tier_target'] = p.get('tier')
    return res


# ============================================================================ verdict
def verdict(r):
    fails = []
    m = r['mesh']
    t = r['type']
    if not (m.get('watertight') and m.get('file_watertight') and m.get('file_bodies') == 1 and m.get('file_winding')):
        fails.append('mesh not a single closed solid')
    if m.get('genus_m3') != m.get('expected_genus'):
        fails.append(f"holes {m.get('genus_m3')} != fixings {m.get('expected_genus')}")
    hw = r['hardware']
    screwon = hw.get('cls') == 'SO'
    if screwon:
        if hw.get('pull_N', 1e9) > R.SCREW_PULL_MAX:
            fails.append(f"screw pull-out {hw.get('pull_N')} N > {R.SCREW_PULL_MAX:.0f} at 2.4 kN")
    else:
        if hw['insert_N'] > R.INSERT_MAX:
            fails.append('insert force > 5 kN at 1.5 kN')
        if not hw.get('rot_ok'):
            fails.append(f"rotation: pins carry {hw.get('rot_cap_Nm')} of {hw.get('rot_need_Nm')} Nm")
        if hw.get('bolt_len') is None:
            fails.append('no stock bolt length fits')
    g = r['geometry']
    rmin = R.R_CONTACT_FOOT if t in ('chip', 'smear') else R.R_CONTACT
    if g.get('r_min_contact_mm') is not None and g['r_min_contact_mm'] < rmin * R.R_MEASURE:
        fails.append(f"contact radius {g['r_min_contact_mm']} < {rmin}")
    if g.get('r_min_shell_mm') is not None and g['r_min_shell_mm'] < R.R_MIN_ANY:
        fails.append(f"edge radius {g['r_min_shell_mm']} < 0.5")
    elif R.COMFORT_ON and g.get('r_min_shell_mm') is not None and g['r_min_shell_mm'] < R.R_WRAP_CHECK * R.R_MEASURE:
        # edge-comfort pass on: no outside edge a palm or thumb wraps over may stay this tight
        fails.append(f"outside edge radius {g['r_min_shell_mm']} < {R.R_WRAP_CHECK} (edge comfort)")
    if g.get('crease_contact_deg', 0) > R.CREASE_GRIP_DEG:
        fails.append(f"crease {g['crease_contact_deg']} deg where fingers go")
    if g.get('gap'):
        fails.append(f"entrapment gap {g['gap']}")
    if g.get('pointed'):
        fails.append('pointed feature')
    if g.get('overhang_mm2', 0) > 100:
        fails.append(f"print overhang {g['overhang_mm2']} mm2")
    env = r['spec']['p'].get('env', 'mainline')
    if g.get('env_r_mm', 0) > R.ENV_R[env] + 0.5:
        fails.append(f"envelope {g['env_r_mm']} mm > {R.ENV_R[env]} ({env})")
    if g.get('height_mm', 0) > R.HEIGHT_MAX[t] + 0.5:
        fails.append(f"height {g['height_mm']} mm > {R.HEIGHT_MAX[t]}")
    if t in R.EDGE_TYPES and t != 'fingeredge' and g.get('depth_mm') is not None:
        lo, hi = R.TYPES[t]['d']
        if not (lo - 1.5 <= g['depth_mm'] <= hi + 2.5):
            fails.append(f"depth {g['depth_mm']} outside {lo}-{hi}")
    fe = r.get('fea')
    if fe:
        k = fe.get('mesh_k', 1.0)
        if fe['szz_max'] * k > R.ALLOW_Z:
            fails.append(f"stress across layers {fe['szz_max']} x {k:.2f} MPa > {R.ALLOW_Z}")
        if fe.get('szz_reg_max', 0) * k > R.ALLOW_Z_MAX:
            fails.append(f"stress across layers (largest element) {fe['szz_reg_max']} x {k:.2f} MPa > {R.ALLOW_Z_MAX}")
        if fe['vm_max'] > R.ALLOW_VM:
            fails.append(f"von Mises {fe['vm_max']} MPa > {R.ALLOW_VM}")
        ult = fe.get('ultimate_kN_corr', fe.get('ultimate_kN_est', 0) / k)
        if ult < R.BREAK_MIN_KN:
            fails.append(f"stress: breaking load {ult} kN < {R.BREAK_MIN_KN}")
        sus = fe.get('sustained') or {}
        if 'error' in sus or not sus:
            fails.append('sustained preload case missing')
        elif sus['tension_p999'] > R.ALLOW_SUSTAINED:
            fails.append(f"sustained tension {sus['tension_p999']} MPa > {R.ALLOW_SUSTAINED}")
        if any('error' in c for c in fe['cases']):
            fails.append('FEA load patch missing')
    return (len(fails) == 0), fails
