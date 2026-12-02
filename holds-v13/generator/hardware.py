"""Bolt, pin and screw placement, plus the hand-calculation checks (insert force, rotation, screw pull-out).

Bolt-on holds (Set 04): one M10 button-head bolt into a T-nut, on a DIN 9021 washer pressed into an open 31 mm
counterbore after printing (no print pause). The bolt goes where
  * the head sits fully below the surface (floor + washer + head + 1 mm), with solid plastic round the counterbore,
  * the counterbore is clear of every contact zone,
  * the whole footprint stays inside the envelope circle round the bolt (dense 55 mm, mainline 85 mm),
  * the EN insert force at 1.5 kN stays under 5 kN (3:1 lever rule), as low as possible.
Pins (5 mm countersunk wood screws, 15 mm into the ply): one per hold, two on jugs, rails and slopers, more only if
needed, until the pins ALONE carry the full EN rotation torque (1.5 kN at the most eccentric contact point).
Screw-on holds (micro crimps, foot chips, smear pads): two countersunk screws, no T-nut; each screw's pull-out
force at 2.4 kN stays under the EC5 design withdrawal of a 5 mm screw in birch ply.
"""
import math
import numpy as np
from scipy.spatial import ConvexHull
import rules as R
FLAT_TOL = 14.0   # mm of surface height change allowed across a screw recess


def size_class(h):
    return h.p['cls']


def heightmap(f, x0, x1, y0, y1, ztop, step=1.0, dz=0.5):
    xs = np.arange(x0, x1 + 1e-9, step)
    ys = np.arange(y0, y1 + 1e-9, step)
    zs = np.arange(0.25, ztop, dz)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    H = np.zeros(X.shape)
    for k, z in enumerate(zs):
        P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)
        inside = (f(P) < 0).reshape(X.shape)
        H = np.where(inside, z + dz / 2, H)
    return xs, ys, H


def hm_lookup(xs, ys, H, x, y):
    step = xs[1] - xs[0]
    fx = (x - xs[0]) / step; fy = (y - ys[0]) / step
    ix = np.clip(np.floor(fx).astype(int), 0, len(xs) - 2); iy = np.clip(np.floor(fy).astype(int), 0, len(ys) - 2)
    tx = np.clip(fx - ix, 0, 1); ty = np.clip(fy - iy, 0, 1)
    v = H[ix, iy] * (1 - tx) * (1 - ty) + H[ix + 1, iy] * tx * (1 - ty) + H[ix, iy + 1] * (1 - tx) * ty + H[ix + 1, iy + 1] * tx * ty
    # bilinear can over-read at a cliff: take the min of the 4 corners instead (conservative)
    return np.minimum.reduce([H[ix, iy], H[ix + 1, iy], H[ix, iy + 1], H[ix + 1, iy + 1]])


def base_hull(f, x0, x1, y0, y1, step=1.5):
    xs = np.arange(x0, x1, step); ys = np.arange(y0, y1, step)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, 0.3)], 1)
    ins = f(P) < 0
    pts = P[ins, :2]
    hull = ConvexHull(pts)
    return pts[hull.vertices], pts


def insert_force(F, c, u, hull_pts, b=(0.0, 0.0)):
    """bolt tension (N) needed to hold force F (N) along unit u applied at c; rigid hold on a rigid wall,
    tipping about each convex-hull edge of the base."""
    Fv = F * np.asarray(u, float)
    best = max(0.0, Fv[2])
    n = len(hull_pts)
    b = np.asarray(b, float)
    for i in range(n):
        p0 = hull_pts[i]; p1 = hull_pts[(i + 1) % n]
        e2 = p1 - p0
        L = np.linalg.norm(e2)
        if L < 1e-6:
            continue
        e = np.array([e2[0] / L, e2[1] / L, 0.0])
        nout = np.array([e[1], -e[0]])
        a = float(nout @ (p0 - b))
        if a <= 1.0:
            continue
        r = np.asarray(c, float) - np.array([p0[0], p0[1], 0.0])
        M = float(np.cross(r, Fv) @ e)
        if M > 0:
            best = max(best, M / a)
    return best


def patch_points(pt):
    c, h = pt['c'], pt['half']
    out = []
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            for sz in (-1, 0, 1):
                out.append(c + h * np.array([sx, sy, sz]))
    return np.array(out)


def screw_force(t):
    """allowed sideways force (N) on one 6 mm pin through t mm of ASA"""
    return min(R.SCREW_BEARING * 6.0 * t, R.SCREW_F_MAX) if t >= R.SCREW_T_MIN else 0.0


def place(H, verbose=False):
    """choose the bolt and screws for Hold H; sets H.shift and H.hw; returns a report dict or None"""
    if H.p.get('screwon'):
        return place_screwon(H, verbose)
    cls = size_class(H)
    H.cls = cls
    floor = R.FLOOR[cls] + H.p.get('floor_extra', 0.0)
    zhead = floor + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS
    bore = R.CB_R
    H.shift[:] = 0
    lo, hi = H.bounds()
    f = H.sdf
    xs, ys, Hm = heightmap(f, lo[0], hi[0], lo[1], hi[1], hi[2], step=1.5, dz=0.6)
    hull, basepts = base_hull(f, lo[0], hi[0], lo[1], hi[1])
    pats = H.patches()
    step = 2.0
    cx = np.arange(lo[0] + 10, hi[0] - 10, step)
    cy = np.arange(lo[1] + 10, hi[1] - 10, step)
    if H.p.get('sym'):
        cx = np.array([0.0])                  # a centre hold keeps its bolt on its mirror line
    CX, CY = np.meshgrid(cx, cy, indexing='ij')
    C = np.stack([CX.ravel(), CY.ravel()], 1)
    C = C[hm_lookup(xs, ys, Hm, C[:, 0], C[:, 1]) >= zhead]
    if len(C) == 0:
        return None
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    # 0) envelope: every part of the plan view within the class radius of the bolt
    Renv = R.ENV_R[H.p.get('env', 'mainline')]
    occ = np.argwhere(Hm > 0.3)
    OX = xs[occ[:, 0]]; OY = ys[occ[:, 1]]
    ring_pts = np.stack([OX, OY], 1)
    far = np.array([np.sqrt(((ring_pts - c) ** 2).sum(1).max()) for c in C])
    C = C[far <= Renv - 0.5]
    if len(C) == 0:
        return None
    # 1) surface high enough: over the head bore for the head, over the pocket ring for the pocket roof
    ok = np.ones(len(C), bool)
    for r in (bore * 0.5, bore):
        hh = hm_lookup(xs, ys, Hm, (C[:, 0, None] + r * ca).ravel(), (C[:, 1, None] + r * sa).ravel()).reshape(len(C), -1)
        ok &= hh.min(1) >= zhead
    C = C[ok]
    if len(C) == 0:
        return None
    # 2) solid ring round the pocket / counterbore and the head bore
    rings = [(R.CB_R + R.CB_WALL, np.arange(1.0, zhead + 0.01, 2.5))]
    inside = np.ones(len(C), bool)
    for rr, zl in rings:
        pts = np.stack([np.repeat(C[:, 0, None, None] + rr * ca[None, :, None], len(zl), 2),
                        np.repeat(C[:, 1, None, None] + rr * sa[None, :, None], len(zl), 2),
                        np.broadcast_to(zl[None, None, :], (len(C), len(ang), len(zl)))], -1).reshape(-1, 3)
        inside &= (f(pts) < -0.2).reshape(len(C), -1).all(1)
    C = C[inside]
    if len(C) == 0:
        return None
    # 3) the head bore (+4 mm) clear of contact zones from the washer up
    zg = np.arange(floor, hi[2], 3.0)
    gp = []
    for r in (0.0, bore * 0.6, bore + 4):
        for k in range(0, 24, 3 if r > 0 else 24):
            gp.append((r * ca[k], r * sa[k]))
    gp = np.array(gp)
    pts = np.stack([np.repeat(C[:, 0, None, None] + gp[None, :, 0, None], len(zg), 2),
                    np.repeat(C[:, 1, None, None] + gp[None, :, 1, None], len(zg), 2),
                    np.broadcast_to(zg[None, None, :], (len(C), len(gp), len(zg)))], -1).reshape(-1, 3)
    clear = (H.grip(pts) > 0.5).reshape(len(C), -1).all(1)
    C = C[clear]
    if len(C) == 0:
        return None
    # 4) insert force for every candidate: worst patch, worst direction
    Tins = np.zeros(len(C))
    loads = [(pp, d) for pt in pats if not pt.get('strip') for pp in patch_points(pt) for d in pt['dirs']]
    for i, c in enumerate(C):
        hb = hull - c
        tmax = 0.0
        for pp, d in loads:
            q = pp.copy(); q[0] -= c[0]; q[1] -= c[1]
            tmax = max(tmax, insert_force(R.F_INSERT, q, d, hb))
        Tins[i] = tmax
    good = Tins <= R.INSERT_MAX
    wide = np.zeros(len(C), bool)
    if not good.any():
        return None
    allp = np.concatenate([patch_points(pt) for pt in pats if not pt.get('strip')])
    ecc = np.array([np.max(np.hypot(allp[:, 0] - c[0], allp[:, 1] - c[1])) for c in C])
    far = np.array([np.sqrt(((ring_pts - c) ** 2).sum(1).max()) for c in C])
    score = Tins / R.INSERT_MAX + ecc / 120.0 + 0.3 * np.maximum(0, far - (Renv - 6)) / 6.0
    score[~good] = 1e9
    k = int(np.argmin(score))
    bx, by = C[k]
    H.shift[:] = (bx, by)
    rep = dict(cls=cls, fixing='bolt + pins', captive=False, floor=floor, zhead=zhead, pause_z=None,
               insert_N=round(float(Tins[k])), ecc_mm=round(float(ecc[k]), 1), env_r_mm=round(float(far[k]), 1),
               candidates=int(len(C)))
    # bolt length: the tip runs 2-8 mm past the back of the ply, so the whole T-nut thread is engaged
    L = None
    for Lb in R.BOLT_LENGTHS:
        e = Lb - R.WASHER_T - floor
        if R.PLY + R.BOLT_PAST_PLY[0] <= e <= R.PLY + R.BOLT_PAST_PLY[1]:
            L = Lb
            break
    rep['bolt_len'] = L
    rep['past_ply'] = None if L is None else L - R.WASHER_T - floor - R.PLY
    H.hw = [dict(t='bolt', x=0.0, y=0.0, zs=floor, captive=False)]
    rep['bore'] = '31 mm counterbore, washer pressed in'
    # ---------------- rotation: the pins alone carry the EN torque
    xs2 = xs - bx; ys2 = ys - by
    hull2 = hull - [bx, by]
    preload = R.TORQUE[cls] / (R.K_NUT * 0.010)

    def _cr(a, b):
        return a[0] * b[1] - a[1] * b[0]
    inr = min(abs(_cr(hull2[(i + 1) % len(hull2)] - hull2[i], -hull2[i])) / max(1e-9, float(np.linalg.norm(hull2[(i + 1) % len(hull2)] - hull2[i])))
              for i in range(len(hull2)))
    r_eff = (2 / 3) * min(35.0, inr)
    t_fric = R.MU_PLY * preload * r_eff / 1000.0       # N m (reported only)
    t_need = R.ROT_FACTOR * R.F_ROT * ecc[k] / 1000.0
    rep.update(preload_N=round(preload), torque_Nm=R.TORQUE[cls], fric_Nm=round(t_fric, 1),
               rot_en_Nm=round(R.F_ROT * ecc[k] / 1000.0, 1), rot_need_Nm=round(t_need, 1))
    cand = np.stack(np.meshgrid(np.arange(lo[0] + 6, hi[0] - 6, 2.0) - bx, np.arange(lo[1] + 6, hi[1] - 6, 2.0) - by, indexing='ij'), -1).reshape(-1, 2)
    dist = np.hypot(cand[:, 0], cand[:, 1])
    cand = cand[dist >= R.SCREW_MIN_DIST]
    tcand = np.zeros(len(cand))
    if len(cand):
        hh = np.min([hm_lookup(xs2, ys2, Hm, cand[:, 0] + r * ca[j], cand[:, 1] + r * sa[j]) for r in (0, 6.5) for j in range(0, 24, 4)], 0)
        hcir = np.array([hm_lookup(xs2, ys2, Hm, cand[:, 0] + 8.2 * ca[j], cand[:, 1] + 8.2 * sa[j]) for j in range(0, 24, 3)])
        flat = (hcir.max(0) - hcir.min(0)) <= FLAT_TOL
        for Ls in sorted(R.PIN_LENGTHS, reverse=True):
            t = Ls - R.SCREW_EMBED
            todo = (tcand == 0) & flat & (hh >= t + 2.0)
            if not todo.any():
                continue
            idx = np.nonzero(todo)[0]
            sub = cand[idx]
            okk = np.ones(len(idx), bool)
            # solid round the shank and the countersunk seat
            zl2 = np.arange(1.0, t + 0.01, 2.0)
            pts = np.stack([np.repeat(sub[:, 0, None, None] + 9.0 * ca[None, ::3, None], len(zl2), 2),
                            np.repeat(sub[:, 1, None, None] + 9.0 * sa[None, ::3, None], len(zl2), 2),
                            np.broadcast_to(zl2[None, None, :], (len(sub), 8, len(zl2)))], -1).reshape(-1, 3)
            okk &= (f(pts) < -0.2).reshape(len(sub), -1).all(1)
            # the recess keeps a 2 mm wall until it reaches the surface
            top_ok = hcir[:, idx].min(0) - 0.5
            zl3 = np.linspace(0, 1, 5)
            zz = t + (np.maximum(top_ok, t)[:, None] - t) * zl3[None, :]
            pts = np.stack([np.repeat(sub[:, 0, None, None] + 8.2 * ca[None, ::3, None], len(zl3), 2),
                            np.repeat(sub[:, 1, None, None] + 8.2 * sa[None, ::3, None], len(zl3), 2),
                            np.broadcast_to(zz[:, None, :], (len(sub), 8, len(zl3)))], -1).reshape(-1, 3)
            okk &= (H.sdf(pts) < -0.2).reshape(len(sub), -1).all(1)
            # clear of contact zones from the seat up
            zg2 = np.arange(t, hi[2], 3.0)
            gp2 = np.array([(0, 0)] + [(8.5 * ca[j], 8.5 * sa[j]) for j in range(0, 24, 4)])
            pts = np.stack([np.repeat(sub[:, 0, None, None] + gp2[None, :, 0, None], len(zg2), 2),
                            np.repeat(sub[:, 1, None, None] + gp2[None, :, 1, None], len(zg2), 2),
                            np.broadcast_to(zg2[None, None, :], (len(sub), len(gp2), len(zg2)))], -1).reshape(-1, 3)
            okk &= (H.grip(pts) > 0.5).reshape(len(sub), -1).all(1)
            tcand[idx[okk]] = t
        keep = tcand > 0
        cand, tcand = cand[keep], tcand[keep]
    cap = np.array([screw_force(t) for t in tcand]) * np.hypot(cand[:, 0], cand[:, 1]) / 1000.0 if len(cand) else np.zeros(0)
    t_cap = 0.0
    chosen = []
    pmin = R.PIN_MIN.get(H.t, 1)
    pmax = R.PIN_MAX.get(H.t, R.PIN_MAX_DEFAULT)
    while len(chosen) < pmax and len(cand) and (t_cap < t_need or len(chosen) < pmin):
        sc_ = cap.copy()
        near_any = np.zeros(len(cand), bool)
        for (sx, sy, _) in chosen:
            sep = np.hypot(cand[:, 0] - sx, cand[:, 1] - sy)
            near_any |= sep < 26
            sc_ = sc_ + 0.002 * sep          # spread them round the bolt
        sc_ = np.where(near_any, -1, sc_)
        j = int(np.argmax(sc_))
        if sc_[j] < 0:
            break
        chosen.append((float(cand[j, 0]), float(cand[j, 1]), float(tcand[j])))
        t_cap += float(cap[j])
    for (sx, sy, t) in chosen:
        H.hw.append(dict(t='screw', x=sx, y=sy, zs=t, L=int(round(t + R.SCREW_EMBED)), r=R.PIN_R, rh=R.PIN_HEAD_R))
    rep.update(screws=len(chosen), screw_lengths=[int(round(t + R.SCREW_EMBED)) for _, _, t in chosen],
               rot_cap_Nm=round(t_cap, 1), rot_ok=bool(t_cap >= t_need and len(chosen) >= pmin))
    H.hull = hull2
    H.hm = (xs2, ys2, Hm)
    return rep


def screw_tension(Fv, c, hull_pts, S):
    """largest pull-out force (N) on any of the screws S (k x 2, hold frame) for force vector Fv at point c:
    rigid hold tipping about each base hull edge, screw forces in proportion to their distance from the edge"""
    best = max(0.0, Fv[2]) / len(S)
    n = len(hull_pts)
    for i in range(n):
        p0 = hull_pts[i]; p1 = hull_pts[(i + 1) % n]
        e2 = p1 - p0
        L = np.linalg.norm(e2)
        if L < 1e-6:
            continue
        e = np.array([e2[0] / L, e2[1] / L, 0.0])
        nout = np.array([e[1], -e[0]])
        a = (p0[None, :] - S) @ nout              # distance of each screw inside the edge
        a = np.maximum(a, 0.0)
        if a.max() <= 1.0:
            continue
        M = float(np.cross(np.asarray(c, float) - np.array([p0[0], p0[1], 0.0]), Fv) @ e)
        if M > 0:
            best = max(best, M * a.max() / float((a * a).sum()))
    return best


def place_screwon(H, verbose=False):
    """two countersunk screws for a screw-on hold; origin = midpoint of the screws"""
    H.cls = 'SO'
    H.shift[:] = 0
    lo, hi = H.bounds()
    f = H.sdf
    xs, ys, Hm = heightmap(f, lo[0], hi[0], lo[1], hi[1], hi[2], step=1.0, dz=0.4)
    hull, basepts = base_hull(f, lo[0], hi[0], lo[1], hi[1], step=1.0)
    pats = H.patches()
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    cx = np.arange(lo[0] + 6, hi[0] - 6, 1.5); cy = np.arange(lo[1] + 6, hi[1] - 6, 1.5)
    C = np.stack(np.meshgrid(cx, cy, indexing='ij'), -1).reshape(-1, 2)
    hmin = np.min([hm_lookup(xs, ys, Hm, C[:, 0] + r * ca[j], C[:, 1] + r * sa[j]) for r in (0, 3.0, 5.6) for j in range(0, 24, 3)], 0)
    hcir = np.array([hm_lookup(xs, ys, Hm, C[:, 0] + 7.0 * ca[j], C[:, 1] + 7.0 * sa[j]) for j in range(0, 24, 3)])
    # seat height: the countersunk head sits on >= 5 mm of ASA and >= 1.5 mm under the surface, the recess above it is
    # <= 10 mm deep, and the stock screw (20/25/30/35 mm) then has 15-16 mm in the 18 mm ply
    t = np.full(len(C), np.nan)
    for (Ls, ts) in ((20, 5.0), (25, 9.0), (30, 14.0), (35, 19.0)):
        fit = np.isnan(t) & (hmin >= ts + 1.5) & (hmin - ts <= 10.0)
        t[fit] = ts
    ok = ~np.isnan(t) & ((hcir.max(0) - hcir.min(0)) <= 10.0)
    C, t = C[ok], t[ok]
    keep = np.zeros(len(C), bool)
    for i in range(len(C)):
        c = C[i]
        zl = np.arange(0.8, t[i] + 0.01, 1.5)
        P = np.array([[c[0] + 6.0 * ca[j], c[1] + 6.0 * sa[j], z] for j in range(0, 24, 3) for z in zl])
        if not (f(P) < -0.2).all():
            continue
        # the recess above the head keeps a 2 mm wall all round until it reaches the surface (no tunnel to the side)
        zr = np.linspace(t[i], max(t[i], float(hmin[i]) - 0.6), 5)
        P2 = np.array([[c[0] + 7.6 * ca[j], c[1] + 7.6 * sa[j], z] for j in range(0, 24, 2) for z in zr])
        surf = hm_lookup(xs, ys, Hm, P2[:, 0], P2[:, 1])
        if not ((f(P2) < -0.2) | (P2[:, 2] > surf - 0.8)).all():
            continue
        zg = np.arange(t[i], hi[2], 2.0)
        G = np.array([[c[0] + rr * ca[j], c[1] + rr * sa[j], z] for rr in (0.0, 7.5) for j in range(0, 24, 6 if rr else 24) for z in zg])
        # a smear pad is all face: its screws sit in the face, heads flush in shallow recesses, as on commercial feet
        if H.t != 'smear' and len(G) and not (H.grip(G) > 0.5).all():
            continue
        keep[i] = True
    C, t = C[keep], t[keep]
    if len(C) < 2:
        return None
    if len(C) > 140:
        sel = np.linspace(0, len(C) - 1, 140).astype(int)
        C, t = C[sel], t[sel]
    loads = [(pp, d) for pt in pats for pp in patch_points(pt) for d in pt['dirs']]
    LP = np.array([pp for pp, _ in loads], float)
    LF = R.F_EN * np.array([np.asarray(d, float) for _, d in loads])
    # moments of every load about every base hull edge (vectorised; see screw_tension)
    P0 = np.asarray(hull, float); P1 = np.roll(P0, -1, 0)
    E2 = P1 - P0; Ln = np.linalg.norm(E2, axis=1); okE = Ln > 1e-6
    P0, E2, Ln = P0[okE], E2[okE], Ln[okE]
    Eu = np.column_stack([E2 / Ln[:, None], np.zeros(len(Ln))])
    NO = np.column_stack([Eu[:, 1], -Eu[:, 0]])
    rr = LP[:, None, :] - np.column_stack([P0, np.zeros(len(P0))])[None]
    Mom = np.einsum('mnk,nk->mn', np.cross(rr, LF[:, None, :]), Eu)          # (loads, edges)
    Mpos = np.maximum(Mom, 0.0)
    Fz = np.maximum(LF[:, 2], 0.0).max()
    Aall = (P0[None, :, :] - C[:, None, :]) @ np.array([0.0, 0.0]) if False else None
    Dist = np.einsum('cnk,nk->cn', P0[None, :, :] - C[:, None, :], NO)       # (candidates, edges) inside distance
    Dist = np.maximum(Dist, 0.0)
    best = None
    for i in range(len(C)):
        sepv = np.hypot(C[i + 1:, 0] - C[i, 0], C[i + 1:, 1] - C[i, 1])
        for jj in np.nonzero(sepv >= 20.0)[0]:
            j = i + 1 + jj
            a1, a2 = Dist[i], Dist[j]
            amax = np.maximum(a1, a2); den = a1 * a1 + a2 * a2
            fac = np.where(amax > 1.0, amax / np.maximum(den, 1e-9), 0.0)
            Tm = max(float((Mpos * fac[None, :]).max()), Fz / 2)
            sc = Tm - 2.0 * float(sepv[jj])
            if best is None or sc < best[0]:
                best = (sc, Tm, i, j, float(sepv[jj]))
    if best is None:
        return None
    _, Tm, i, j, sep = best
    mid = 0.5 * (C[i] + C[j])
    H.shift[:] = mid
    H.hw = []
    lens = []
    for k in (i, j):
        L = None
        for Ls in R.SCREW_LENGTHS:
            if R.SCREWON_EMBED[0] <= Ls - t[k] <= R.SCREWON_EMBED[1]:
                L = Ls
                break
        if L is None:
            L = int(round(t[k] + 16.0 if t[k] > 5.5 else 20))
        H.hw.append(dict(t='screw', x=float(C[k, 0] - mid[0]), y=float(C[k, 1] - mid[1]), zs=float(t[k]), L=int(L), fixing=True,
                         r=R.SCREW_R, rh=R.SCREW_HEAD_R))
        lens.append(int(L))
    occ = np.argwhere(Hm > 0.3)
    ring_pts = np.stack([xs[occ[:, 0]] - mid[0], ys[occ[:, 1]] - mid[1]], 1)
    far = float(np.sqrt((ring_pts ** 2).sum(1).max()))
    allp = np.concatenate([patch_points(pt) for pt in pats])
    ecc = float(np.max(np.hypot(allp[:, 0] - mid[0], allp[:, 1] - mid[1])))
    pull15 = Tm * R.F_INSERT / R.F_EN
    rep = dict(cls='SO', fixing='screw-on (2 screws)', captive=False, floor=None, zhead=None, pause_z=None,
               insert_N=round(pull15 * 2), pull_N=round(Tm), screw_sep_mm=round(sep, 1), ecc_mm=round(ecc, 1),
               env_r_mm=round(far, 1), candidates=int(len(C)), bolt_len=None, past_ply=None, bore=None,
               preload_N=round(2 * R.SCREW_PRELOAD), torque_Nm=None, fric_Nm=None, rot_en_Nm=round(R.F_ROT * ecc / 1000.0, 1),
               rot_need_Nm=None, screws=2, screw_lengths=lens, rot_cap_Nm=None, rot_ok=True,
               embed_mm=[round(L - h['zs'], 1) for L, h in zip(lens, H.hw)])
    H.hull = hull - mid
    H.hm = (xs - mid[0], ys - mid[1], Hm)
    return rep


def f_bolt(H):
    return H.sdf
