"""Zekreet screening model. Adapted from holds-v13 checks.py. Unvalidated for printed parts."""
import math, numpy as np
import rules as R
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
FEA_SOLVER = 'cholmod'
FEA_SURF = 'dec'
FEA_SWITCHES = 'pq2.0/10YQ'
FEA_DEC_TRIS = 4800
FEA_DEC_DENS = 0.33                       # solver triangles per mm2 of surface (curvature-weighted), capped above
WASHER_Z_ONLY = False
DEBUG_FIELD = None


class _factor:
    """Symmetric positive definite solution via SuiteSparse CHOLMOD."""
    def __init__(self,Kff,Xf,comp):
        from cvxopt import spmatrix,cholmod
        from scipy.sparse import tril
        A=tril(Kff,format="coo")
        K=spmatrix(A.data,A.row.astype("int64"),A.col.astype("int64"),size=A.shape)
        self.L=cholmod.symbolic(K)
        cholmod.numeric(K,self.L)
    def solve(self,rhs):
        from cvxopt import matrix,cholmod
        b=matrix(rhs)
        cholmod.solve(self.L,b)
        return np.ravel(b)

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


def fea(H, M, F=R.F_EN, target_tris=3000, verbose=False, zoned=False):
    nodes = None
    import fast_simplification, tetgen
    from skfem import MeshTet, Basis, FacetBasis, ElementVector, ElementTetP2, asm, condense, solve, LinearForm
    from skfem.models.elasticity import linear_elasticity, lame_parameters
    from mesh_io import mesh_arrays
    import scipy.sparse.linalg as spla
    # a coarse, clean surface of the same solid (re-meshed from the field, same exact cuts) for the solver
    Mc = None
    tries = [('dec', h) for h in (FEA_DEC_TRIS,5100,4150,5800,3880,6200)]
    for kind, hres in tries:
        try:
            if kind == 'dec':
                # the solver surface is the export mesh itself, simplified by curvature: fillets and lips keep small
                # triangles (their stress is resolved), flat faces get big ones (cheap); same exact cuts
                import pymeshlab
                V0, T0 = mesh_arrays(M)
                ms = pymeshlab.MeshSet()
                ms.add_mesh(pymeshlab.Mesh(V0.astype(np.float64), T0.astype(np.int32)))
                ntri = int(np.clip(M.surface_area() * FEA_DEC_DENS, 3500, hres)) if hres == FEA_DEC_TRIS else hres
                ms.meshing_decimation_quadric_edge_collapse(targetfacenum=ntri, qualitythr=0.5, preservenormal=True,
                                                            preservetopology=True, optimalplacement=True,
                                                            planarquadric=True, preserveboundary=True, autoclean=True)
                mm = ms.current_mesh()
                from mesh_io import to_manifold
                Mc = to_manifold(mm.vertex_matrix(), mm.face_matrix().astype(np.int64))
                if Mc.status() != Mc.status().__class__.NoError or Mc.is_empty():
                    raise RuntimeError('decimated surface not manifold')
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
        return dict(error='tetrahedralisation failed', cases=[], szz_max=99, vm_max=99)
    mesh = MeshTet(np.asarray(nodes, float).T, np.asarray(elems, np.int64).T)
    e = ElementVector(ElementTetP2())
    basis = Basis(mesh, e, intorder=2)
    lam, mu = lame_parameters(R.E_MOD, R.NU)
    ratio=1.
    if zoned:
        from material import stiffness
        from skfem import BilinearForm
        from skfem.models.elasticity import linear_stress
        from skfem.helpers import ddot,sym_grad
        ratio=stiffness(H,basis.global_coordinates())
        C=linear_stress(lam,mu)
        @BilinearForm
        def heterogeneous(u,v,w):
            return w.scale*ddot(C(sym_grad(u)),sym_grad(v))
        K=asm(heterogeneous,basis,scale=ratio)
    else:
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
        sig*=ratio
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
            sig*=ratio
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
                core_volume_fraction=round(float(np.sum(basis.dx*(ratio<1))/np.sum(basis.dx)),5),
                sustained=sus)


