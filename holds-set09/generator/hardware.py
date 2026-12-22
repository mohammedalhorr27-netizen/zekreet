"""Zekreet rigid-body estimates from holds-v13, for screening only."""
import numpy as np
import rules as R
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


