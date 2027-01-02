"""Edge-comfort pass (Set 04 hand-comfort update): round every outside edge of a hold to at least a per-type radius,
without changing anything that is already that round.

How it works (a morphological "opening" of the solid by a ball):
  1. true distance: the hold's field is not a true distance (relief, smooth blends), so its surface is sampled and
     the depth of every point inside is measured to those surface points;
  2. erode: the inner offset surface, rho mm deep (from the distance grid, plus each surface point moved rho
     inward along its normal where that ball fits, which keeps already-round parts exactly where they were);
  3. dilate back: the distance from a point to that inner surface, minus rho. A ball of radius rho rolled along the
     inside of the hold touches every point that is at least rho round, so those points stay where they are; only
     material the ball cannot reach (an edge sharper than rho) comes off, replaced by a round of radius rho;
  4. three radii, blended by position only (a blend driven by the amount removed would put new creases back):
     rules.COMFORT[type]['contact'] in the grip zone (crimp and edge lips keep their designed radius and grade),
     ['wrap'] on the rest of the hold, where the palm and the outer fingers wrap round it, and the small
     rules.COMFORT_FALLBACK radius next to the wall (the footprint stays) and on and around thin details the full
     radius would cut deeper than rules.COMFORT_CAP (towers, crystal tips, dots, finger-edge walls stay, rounder).

The mounting face never changes: below the bed the field is a straight prism (Hold.sdf clamps z), so no ball rounds the
face that sits on the wall. The pass runs after hardware.place and before the recesses are cut, so the bolt and screws
stay where they were and their recesses keep their own rims.

Rules and their sources: rules.COMFORT. Effect per hold: edge_comfort_report.py; summary in ../EDGE_COMFORT.md.
"""
import math
import numpy as np
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

import rules as R

SOFT_K = 8          # nearest inner-surface points blended into one smooth distance
SOFT_BETA = 14.0    # 1/mm: weight falloff of that blend. A weighted mean of the distances (not a smooth minimum, which
                    # sits up to ln(8)/14 = 0.15 mm off): on a test sphere rounder than the ball the surface moves 0.01 mm
OFFSET_TOL = 0.03   # mm: an inner point offset from the surface counts if its ball stays this close to inside the hold
# outside the hold and farther than this from its surface the pass returns the hold's own field: the opened hold
# lies inside the hold, so the sign there is the same, and every use of the exact value (the mesh cells on the
# surface, the curvature stencil, the measuring rays) stays well inside this distance. Saves most of the time.
FAR = 3.0           # mm


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _sample(f, lo, hi, h, block=8, depth=0.0):
    """narrow-band grid sampling of f (same scheme as mesher.sample, kept here so this pass has no mesh-library
    dependency): coarse block corners first, fine samples only in blocks that can hold the level set"""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    nb = np.ceil((n - 1) / block).astype(int)
    n = nb * block + 1
    Hb = h * block
    cx, cy, cz = [lo[i] + Hb * np.arange(nb[i] + 1) for i in range(3)]
    C = np.stack(np.meshgrid(cx, cy, cz, indexing='ij'), -1).reshape(-1, 3)
    dc = f(C).reshape(nb[0] + 1, nb[1] + 1, nb[2] + 1)
    lim = max(1.6 * Hb * math.sqrt(3), depth + 2.0 * Hb * math.sqrt(3))   # exact values down to f = -depth
    near = np.abs(dc) < lim
    act = np.zeros(nb, bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                act |= near[dx:dx + nb[0], dy:dy + nb[1], dz:dz + nb[2]]
    F = np.empty(n, np.float32)
    idx = (np.arange(n[0]) + block // 2) // block
    idy = (np.arange(n[1]) + block // 2) // block
    idz = (np.arange(n[2]) + block // 2) // block
    F[:] = np.sign(dc[idx][:, idy][:, :, idz]) * lim
    bi = np.argwhere(act)
    g = np.arange(block + 1)
    loc = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    chunk = max(1, 3_000_000 // len(loc))
    for s in range(0, len(bi), chunk):
        b = bi[s:s + chunk]
        ijk = (b[:, None, :] * block + loc[None]).reshape(-1, 3)
        F[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = f(lo + ijk * h)
    return F, lo


def _project(f, V, level, iters=4, eps=1e-3, maxstep=0.5):
    """Newton steps onto f = level (removes the voxel stair-steps of marching cubes)"""
    for _ in range(iters):
        d = f(V) - level
        g = np.zeros_like(V)
        for k in range(3):
            e = np.zeros(3); e[k] = eps
            g[:, k] = (f(V + e) - f(V - e)) / (2 * eps)
        g2 = np.maximum((g * g).sum(1), 1e-9)
        step = -(d / g2)[:, None] * g
        L = np.linalg.norm(step, axis=1)
        step *= np.minimum(1, maxstep / np.maximum(L, 1e-12))[:, None]
        V = V + step
    return V


def _normals(f, V, eps=1e-3):
    """outward unit normals of the field at V"""
    g = np.zeros_like(V)
    for k in range(3):
        e = np.zeros(3); e[k] = eps
        g[:, k] = (f(V + e) - f(V - e)) / (2 * eps)
    return g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]


class Opening:
    """distance field of the opening of {f < 0} by a ball of radius rho, from a grid F of f (sampled once)"""

    def __init__(self, f, D, lo2, h, rho, zcut, S=None, N=None, surf=None):
        """D: true signed distance inside the hold on the grid (from its surface points).
        S, N, surf: the hold's surface points, their outward normals and a KD tree of S. The inner surface is the
        -rho level of D (good at edges, where the inner surface folds) plus every surface point moved rho inward
        whose ball stays inside the hold (exact on rounded parts, where the grid level alone cuts a few tenths of a
        millimetre off and tightens radii that were already rounder than rho)"""
        self.rho = rho
        pts = []
        if D.min() <= -rho:
            V, _, _, _ = marching_cubes(D, -rho, spacing=(h, h, h))
            V = V + lo2
            pts.append(V[V[:, 2] > zcut])         # drop the artificial floor of the sampling box
        if S is not None:
            Q = S - rho * N
            d, _ = surf.query(Q, workers=-1)
            ok = (d >= rho - OFFSET_TOL) & (Q[:, 2] > zcut)
            if ok.any():
                ok[ok] = f(Q[ok]) < 0
            pts.append(Q[ok])
        pts = [p for p in pts if len(p)]
        if not pts:                   # nothing is thicker than 2 rho: no inner surface (cannot happen on a real hold)
            self.tree = None
            return
        self.tree = cKDTree(np.vstack(pts))

    def __call__(self, P, depth):
        """opened field at P. depth: distance from P to the hold's surface where P is inside the hold, else -1.
        Points deeper than rho are inside the inner surface, where the opened hold is solid."""
        if self.tree is None:
            return np.full(len(P), 1e3)
        out = -depth.astype(float)
        m = depth <= self.rho
        if m.any():
            d, _ = self.tree.query(P[m], k=SOFT_K, workers=-1)
            wgt = np.exp(-SOFT_BETA * (d - d[:, :1]))
            out[m] = (wgt * d).sum(1) / wgt.sum(1) - self.rho
        return out


class Comfort:
    """f_new = a blend of three openings of the hold, with weights that depend on position only (so the blend adds
    no crease): the contact radius in the grip zone and the band next to the wall, the wrap radius elsewhere, and
    the small fallback radius on and around thin details that the full radius would take away"""

    def __init__(self, H, field, lo, hi, rule, h=0.3):
        self.H = H
        self.s0 = np.array(H.shift, float).copy()   # bolt frame the openings were built in
        self.rule = rule
        self.cap = rule['cap']
        self.zband = rule.get('wall_band', R.COMFORT_WALL_BAND)
        rc, rw = rule['contact'], rule['wrap']
        rs = min(R.COMFORT_FALLBACK, rc, rw)
        rmax = max(rc, rw)
        self.rmax = rmax
        lo = np.array(lo, float); hi = np.array(hi, float)
        lo[2] = -(rmax + 3.0)         # the prism below the bed carries the inner surface straight down
        F, lo2 = _sample(field, lo, hi, h)   # D below needs only the sign of the field away from its surface
        zcut = lo[2] + 1.0
        # the hold's field is not a true distance (relief, smooth blends), so its -rho level is not rho deep
        # everywhere: rebuild a true signed distance inside the hold from its own surface first
        S, _, _, _ = marching_cubes(F, 0.0, spacing=(h, h, h))
        S = _project(field, S + lo2, 0.0)
        S = S[S[:, 2] > zcut]
        self.surf = cKDTree(S)
        N = _normals(field, S)
        D = np.where(F < 0, -(rmax + 2.0), rmax + 2.0).astype(np.float32)
        band = (F < 0) & (F > -(2.0 * rmax + 2.0))
        ijk = np.argwhere(band)
        for a in range(0, len(ijk), 2_000_000):
            q = lo2 + ijk[a:a + 2_000_000] * h
            dist, _ = self.surf.query(q, workers=-1, distance_upper_bound=rmax + 2.0)
            D[tuple(ijk[a:a + 2_000_000].T)] = -np.minimum(dist, rmax + 2.0)
        self.oc = Opening(field, D, lo2, h, rc, zcut, S, N, self.surf)
        self.ow = Opening(field, D, lo2, h, rw, zcut, S, N, self.surf) if abs(rw - rc) > 1e-6 else self.oc
        self.os = Opening(field, D, lo2, h, rs, zcut, S, N, self.surf) if rs < rmax - 1e-6 else None
        self.thin = None
        self.n_thin = 0
        if self.os is not None:
            # thin details: points of the hold's own surface that the full radius would cut deeper than `cap`
            d0 = np.zeros(len(S))
            cut = self.oc(S, d0) if self.ow is self.oc else np.maximum(self.oc(S, d0), self.ow(S, d0))
            T = S[(cut > self.cap) & (S[:, 2] > 0.0)]
            self.thin = cKDTree(T) if len(T) else None
            self.n_thin = int(len(T))

    def __call__(self, P, f):
        gz = self.H.grip(P)
        w = _ss(0.0, R.COMFORT_BLEND, gz)                       # 0 in the grip zone, 1 outside it
        b = _ss(self.zband, self.zband + R.COMFORT_WALL_RAMP, P[:, 2])          # 0 next to the wall, 1 above the wall band
        P = P.copy()                  # same design point in the frame the openings were built in
        P[:, :2] += np.asarray(self.H.shift, float) - self.s0
        dS = np.minimum(self.surf.query(P, workers=-1, distance_upper_bound=self.rmax + 1.0)[0], self.rmax + 1.0)
        depth = np.where(f < 0, dS, -1.0)
        # deep inside the hold nothing changes: keep the hold's own field there (it is solid either way)
        out = f.copy()
        m = (depth < self.rmax + 0.5) & ((f < 0) | (dS <= FAR))
        if not m.any():
            return out
        Pm, dm, wm, bm = P[m], depth[m], w[m], b[m]
        fo = self.oc(Pm, dm)
        if self.ow is not self.oc:
            fo = fo + wm * (self.ow(Pm, dm) - fo)
        if self.os is not None:
            fs = self.os(Pm, dm)
            fo = fs + bm * (fo - fs)                              # small radius next to the wall: footprint stays
            if self.thin is not None:
                d, _ = self.thin.query(Pm, workers=-1)
                t = 1.0 - _ss(R.COMFORT_THIN_NEAR, R.COMFORT_THIN_FAR, d)
                fo = fo + t * (fs - fo)
        out[m] = fo
        return out


def rule_for(spec):
    r = dict(R.COMFORT[spec['type']])
    r.setdefault('cap', R.COMFORT_CAP)
    return r


def attach(H, spec):
    """compute the comfort pass for hold H (after hardware.place, so the bolt and screws stay where they were) and
    switch it on in H.sdf"""
    if not R.COMFORT_ON:
        return None
    rule = rule_for(spec)
    lo, hi = H.bounds()
    lo = np.asarray(lo, float) - 2.0
    hi = np.asarray(hi, float) + 2.0
    H.comfort = None
    field = H.body_field          # the hold's field with no recesses and no closing under the bed
    H.comfort = Comfort(H, field, lo, hi, rule)
    return rule
