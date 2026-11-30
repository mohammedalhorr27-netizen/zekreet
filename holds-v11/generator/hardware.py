"""Bolt and anti-spin screw placement, plus the hand-calculation checks (insert force, rotation).

Every hold gets one M10 bolt into a T-nut. The bolt goes where
  * the bolt head sits fully below the surface (floor + washer + head + 1 mm),
  * there is >= 5 mm of solid plastic round the 32 mm counterbore all the way up,
  * the counterbore is clear of every contact zone,
  * the EN insert force at 1.5 kN stays under 5 kN (3:1 lever rule), as low as possible.
Anti-spin screws (5 x 25) are added until the EN rotation test (1.5 kN at the most eccentric
contact point) is carried by base friction plus screws.
"""
import math
import numpy as np
from scipy.spatial import ConvexHull
import rules as R
FLAT_TOL = 14.0   # mm of surface height change allowed across a screw recess


def size_class(h):
    """size class sets the floor under the washer; it follows the lever arm (projection), feet are XS"""
    p = h.p
    if h.t in ('foot', 'smear'):
        return 'XS'
    P = p['P']
    if P <= 36:
        return 'S'
    if P <= 50:
        return 'M'
    return 'L'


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


def place(H, verbose=False):
    """choose the bolt and screws for Hold H; sets H.shift and H.hw; returns a report dict or None"""
    cls = size_class(H)
    H.cls = cls
    floor = R.FLOOR[cls]
    zhead = floor + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS
    lo, hi = H.bounds()
    H.shift[:] = 0
    lo, hi = H.bounds()
    f = H.sdf
    xs, ys, Hm = heightmap(f, lo[0], hi[0], lo[1], hi[1], hi[2], step=1.5, dz=0.6)
    hull, basepts = base_hull(f, lo[0], hi[0], lo[1], hi[1])
    pats = H.patches()
    # candidate grid where the surface is high enough at the centre
    step = 2.5
    cx = np.arange(lo[0] + 10, hi[0] - 10, step)
    cy = np.arange(lo[1] + 10, hi[1] - 10, step)
    CX, CY = np.meshgrid(cx, cy, indexing='ij')
    C = np.stack([CX.ravel(), CY.ravel()], 1)
    C = C[hm_lookup(xs, ys, Hm, C[:, 0], C[:, 1]) >= zhead]
    if len(C) == 0:
        return None
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    # 1) head recess: surface high enough over the whole 32 mm circle
    ok = np.ones(len(C), bool)
    for r in (R.CB_R * 0.5, R.CB_R):
        hh = hm_lookup(xs, ys, Hm, (C[:, 0, None] + r * ca).ravel(), (C[:, 1, None] + r * sa).ravel()).reshape(len(C), -1)
        ok &= hh.min(1) >= zhead
    C = C[ok]
    if len(C) == 0:
        return None
    # 2) solid ring round the counterbore and the bore, up to the head
    rr = R.CB_R + R.CB_WALL
    zl = np.arange(1.0, zhead + 0.01, 2.5)
    pts = np.stack([np.repeat(C[:, 0, None, None] + rr * ca[None, :, None], len(zl), 2),
                    np.repeat(C[:, 1, None, None] + rr * sa[None, :, None], len(zl), 2),
                    np.broadcast_to(zl[None, None, :], (len(C), len(ang), len(zl)))], -1).reshape(-1, 3)
    inside = (f(pts) < -0.2).reshape(len(C), -1).all(1)
    C = C[inside]
    if len(C) == 0:
        return None
    # 3) counterbore (+6 mm) clear of contact zones from the washer up
    zg = np.arange(floor, hi[2], 3.0)
    gp = []
    for r in (0.0, R.CB_R * 0.6, R.CB_R + 4):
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
    loads = [(pp, d) for pt in pats for pp in patch_points(pt) for d in pt['dirs']]
    for i, c in enumerate(C):
        hb = hull - c
        tmax = 0.0
        for pp, d in loads:
            q = pp.copy(); q[0] -= c[0]; q[1] -= c[1]
            tmax = max(tmax, insert_force(R.F_INSERT, q, d, hb))
        Tins[i] = tmax
    good = Tins <= R.INSERT_MAX
    if not good.any():
        return None
    # eccentricity of contact points (rotation test) for each candidate
    allp = np.concatenate([patch_points(pt) for pt in pats])
    ecc = np.array([np.max(np.hypot(allp[:, 0] - c[0], allp[:, 1] - c[1])) for c in C])
    score = Tins / R.INSERT_MAX + ecc / 120.0
    score[~good] = 1e9
    k = int(np.argmin(score))
    bx, by = C[k]
    H.shift[:] = (bx, by)
    rep = dict(cls=cls, floor=floor, zhead=zhead, insert_N=round(float(Tins[k])), ecc_mm=round(float(ecc[k]), 1),
               candidates=int(len(C)))
    # bolt length: engagement 12-17 mm into the T-nut in 18 mm ply
    L = None
    for Lb in R.BOLT_LENGTHS:
        e = Lb - R.WASHER_T - floor
        if R.TNUT_ENGAGE[0] <= e <= min(R.TNUT_ENGAGE[1] + 3, R.PLY + 2):
            L = Lb
            break
    rep['bolt_len'] = L
    rep['engage'] = L - R.WASHER_T - floor
    H.hw = [dict(t='bolt', x=0.0, y=0.0, zs=floor)]
    # ---------------- rotation: friction + screws
    xs2 = xs - bx; ys2 = ys - by
    hull2 = hull - [bx, by]
    preload = R.TORQUE[cls] / (R.K_NUT * 0.010)
    # clamp radius: distance from bolt to the nearest hull edge, capped
    def _cr(a, b):
        return a[0] * b[1] - a[1] * b[0]
    inr = min(abs(_cr(hull2[(i + 1) % len(hull2)] - hull2[i], -hull2[i])) / max(1e-9, float(np.linalg.norm(hull2[(i + 1) % len(hull2)] - hull2[i])))
              for i in range(len(hull2)))
    r_eff = (2 / 3) * min(35.0, inr)
    t_fric = R.MU_PLY * preload * r_eff / 1000.0       # N m
    t_need = R.F_ROT * ecc[k] / 1000.0
    rep.update(preload_N=round(preload), torque_Nm=R.TORQUE[cls], fric_Nm=round(t_fric, 1), rot_need_Nm=round(t_need, 1))
    # screw candidates
    sc = []
    zseat = R.SCREW_SEAT
    cand = np.stack(np.meshgrid(np.arange(lo[0] + 6, hi[0] - 6, 2.0) - bx, np.arange(lo[1] + 6, hi[1] - 6, 2.0) - by, indexing='ij'), -1).reshape(-1, 2)
    dist = np.hypot(cand[:, 0], cand[:, 1])
    cand = cand[dist >= max(R.SCREW_MIN_DIST, R.CB_R + 8 + 3)]
    if len(cand):
        hh = np.min([hm_lookup(xs2, ys2, Hm, cand[:, 0] + r * ca[j], cand[:, 1] + r * sa[j]) for r in (0, 5.5) for j in range(0, 24, 4)], 0)
        cand = cand[hh >= zseat + 1.5]
    if len(cand):
        zl2 = np.arange(1.0, zseat + 0.01, 2.0)
        pts = np.stack([np.repeat(cand[:, 0, None, None] + 8.0 * ca[None, ::3, None], len(zl2), 2),
                        np.repeat(cand[:, 1, None, None] + 8.0 * sa[None, ::3, None], len(zl2), 2),
                        np.broadcast_to(zl2[None, None, :], (len(cand), 8, len(zl2)))], -1).reshape(-1, 3)
        cand = cand[(f_bolt(H)(pts) < -0.2).reshape(len(cand), -1).all(1)]
    if len(cand):
        # the recess must sit on a fairly flat spot and keep a 2 mm wall until it reaches the surface
        hcir = np.array([hm_lookup(xs2, ys2, Hm, cand[:, 0] + 7.2 * ca[j], cand[:, 1] + 7.2 * sa[j]) for j in range(0, 24, 3)])
        flat = (hcir.max(0) - hcir.min(0)) <= FLAT_TOL
        cand = cand[flat]
        hcir = hcir[:, flat]
    if len(cand):
        top_ok = hcir.min(0) - 0.5
        zl3 = np.linspace(0, 1, 5)
        zz = zseat + (top_ok[:, None] - zseat) * zl3[None, :]
        pts = np.stack([np.repeat(cand[:, 0, None, None] + 7.2 * ca[None, ::3, None], len(zl3), 2),
                        np.repeat(cand[:, 1, None, None] + 7.2 * sa[None, ::3, None], len(zl3), 2),
                        np.broadcast_to(zz[:, None, :], (len(cand), 8, len(zl3)))], -1).reshape(-1, 3)
        cand = cand[(H.sdf(pts) < -0.2).reshape(len(cand), -1).all(1)]
    if len(cand):
        zg2 = np.arange(zseat, hi[2], 3.0)
        gp2 = np.array([(0, 0)] + [(7.5 * ca[j], 7.5 * sa[j]) for j in range(0, 24, 4)])
        pts = np.stack([np.repeat(cand[:, 0, None, None] + gp2[None, :, 0, None], len(zg2), 2),
                        np.repeat(cand[:, 1, None, None] + gp2[None, :, 1, None], len(zg2), 2),
                        np.broadcast_to(zg2[None, None, :], (len(cand), len(gp2), len(zg2)))], -1).reshape(-1, 3)
        cand = cand[(H.grip(pts) > 0.5).reshape(len(cand), -1).all(1)]
    t_cap = t_fric
    chosen = []
    while t_cap < t_need and len(chosen) < 3 and len(cand):
        d = np.hypot(cand[:, 0], cand[:, 1])
        sc_ = d.copy()
        near_any = np.zeros(len(cand), bool)
        for (sx, sy) in chosen:
            sep = np.hypot(cand[:, 0] - sx, cand[:, 1] - sy)
            near_any |= sep < 22
            sc_ = sc_ + 0.3 * sep
        sc_ = np.where(near_any, -1, sc_)
        j = int(np.argmax(sc_))
        if sc_[j] < 0:
            break
        sx, sy = cand[j]
        chosen.append((float(sx), float(sy)))
        t_cap += R.SCREW_SHEAR * float(np.hypot(sx, sy)) / 1000.0
    # every hold of size M and up gets at least one anti-spin screw (report section 5)
    if not chosen and len(cand) and (cls in ('M', 'L') or True):
        d = np.hypot(cand[:, 0], cand[:, 1])
        j = int(np.argmax(d))
        chosen.append((float(cand[j, 0]), float(cand[j, 1])))
        t_cap += R.SCREW_SHEAR * float(d[j]) / 1000.0
    for (sx, sy) in chosen:
        H.hw.append(dict(t='screw', x=sx, y=sy, zs=zseat))
    rep.update(screws=len(chosen), rot_cap_Nm=round(t_cap, 1), rot_ok=bool(t_cap >= t_need))
    if cls in ('M', 'L') and not chosen:
        rep['rot_ok'] = False
    H.hull = hull2
    H.hm = (xs2, ys2, Hm)
    return rep


def f_bolt(H):
    return H.sdf
