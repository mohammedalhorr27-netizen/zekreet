"""Zekreetboard Set 01 hold recipes — true 3-D solids (signed distance fields).

Frame: X across the wall, Y up the wall, Z out of the wall (the flat back
is z = 0).  Fingers pull down (-Y) on a lip that faces +Y.

Every hold is built like a shaper builds a master:
  1. a MASS on the footprint (inflated surface, block or crystal), tilted
     so its high point is at the lip;
  2. the GRIP carved out of the mass: a finger slot whose shelf is incut
     by `inc` degrees and whose lip is rounded with the exact `r`
     (circular fillet), a pocket cavity, or flared pinch walls — these are
     real undercuts, which a heightfield cannot represent;
  3. THEME detail on the non-gripping faces only (flow grooves, crystal
     facets, eroded limestone, dual texture, neon channel);
  4. HARDWARE as exact solids of revolution in manifold3d (M10 clearance
     hole, counterbore with chamfered floor, countersunk wood-screw holes).
"""
import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.ndimage import map_coordinates, spline_filter, distance_transform_edt
import manifold3d as m3

from sdf import (union_round, inter_round, diff_round, smin, smax, ellipsoid,
                 capsule, plane, Poly2D, Noise3)
from outline import footprint

RB, RCB = 5.5, 11.0          # M10: 11 mm clearance (prints close up), 22 mm counterbore = 16 mm head + DIN 125 washer (20 mm OD)
WASHER_HEAD = 13.5           # 2 mm washer + 10 mm head + 1.5 mm recess
SRB, SCS = 2.75, 5.0         # 5 mm wood screw clearance / countersink head radius
BOLTS = [35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100]
PLY = 18                     # birch ply thickness
THEMES = {'CS': 'flow', 'DR': 'facets', 'ZX': 'facets', 'DN': 'block', 'JF': 'block',
          'MS': 'block', 'ZL': 'stone', 'DT': 'dual'}


# ----------------------------------------------------------------- 2-D grid
class Grid2:
    """Scalar fields on a regular 2-D grid, sampled with cubic splines."""

    def __init__(self, x0, y0, h, nx, ny):
        self.x0, self.y0, self.h, self.nx, self.ny = x0, y0, h, nx, ny
        xs = x0 + h * np.arange(nx)
        ys = y0 + h * np.arange(ny)
        self.X, self.Y = np.meshgrid(xs, ys, indexing='ij')
        self.coef = {}

    def put(self, name, A):
        self.coef[name] = spline_filter(np.asarray(A, np.float64), order=3, mode='nearest')

    def get(self, name, x, y):
        c = np.stack([(x - self.x0) / self.h, (y - self.y0) / self.h])
        return map_coordinates(self.coef[name], c, order=3, prefilter=False, mode='nearest')


def solve_membrane(inside, fixed, fixed_val, src, h):
    """Solve  lap(u) = -src  on `inside` cells (5-point stencil) with
    u = fixed_val on `fixed` cells and u = 0 outside.  Smooth everywhere,
    so no medial-axis creases (the 'picture' look of distance blurs)."""
    nx, ny = inside.shape
    free = inside & ~fixed
    idx = -np.ones(inside.shape, np.int64)
    idx[free] = np.arange(free.sum())
    n = int(free.sum())
    rows, cols, vals = [], [], []
    b = np.full(n, 1.0) * 0
    I, J = np.nonzero(free)
    k = idx[I, J]
    rows.append(k); cols.append(k); vals.append(np.full(n, 4.0))
    b += (src[I, J] if np.ndim(src) else src) * h * h
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I2 = np.clip(I + di, 0, nx - 1); J2 = np.clip(J + dj, 0, ny - 1)
        nb = idx[I2, J2]
        m = nb >= 0
        rows.append(k[m]); cols.append(nb[m]); vals.append(np.full(m.sum(), -1.0))
        fx = (~m) & fixed[I2, J2]
        b[fx] += fixed_val[I2[fx], J2[fx]] if np.ndim(fixed_val) else fixed_val
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    u = np.zeros(inside.shape)
    u[free] = spla.spsolve(A.tocsc(), b)
    u[fixed & inside] = (fixed_val[fixed & inside] if np.ndim(fixed_val) else fixed_val)
    return u


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- hold
class Hold:
    def __init__(self, spec):
        s = self.s = spec
        self.theme = THEMES.get(s['th'], 'flow')
        self.kind = self._kind()
        self.poly, self.u = footprint(s)
        self.T = float(s['t'])
        self.r = float(s['r'] or 3.0)
        inc = s['inc'] or 0
        # Effective incut on the board is (incut - wall angle).  The 3-7 deg
        # 'goldilocks' incut stays on edges and crimps; jug and mini-jug buckets
        # need a real cavity incut or they turn into slopers at 30-40 deg.
        if s['cls'] == 'Jug':
            inc, self.r = 25, 4.0
        elif s['cls'] == 'Mini-jug':
            inc, self.r = 15, 3.5
        elif self.kind == 'pocket':
            inc, self.r = 8, 3.5
        elif self.kind == 'pinch':
            inc, self.r = 9, 4.0
        self.inc_deg = inc
        self.inc = math.radians(inc)
        self.rng = np.random.default_rng(s['n'] * 7919 + 311)
        self.noise = Noise3(s['n'])
        self._grids()
        self.hw = []      # hardware list, filled by place_hardware()
        self.converted = False

    # ---------------------------------------------------------- taxonomy
    def _kind(self):
        s = self.s
        if s['mt'] == 'pinch':
            return 'pinch'
        if s['mt'] == 'pocket':
            return 'pocket'
        if s['mt'] == 'sloper':
            return 'sloper'
        return 'edge'  # jugs, mini-jugs, training edges, crimps

    # ----------------------------------------------------------- 2-D prep
    def _grids(self):
        s = self.s
        P = self.poly
        pad = 14.0
        h = 0.5
        x0, y0 = P[:, 0].min() - pad, P[:, 1].min() - pad
        nx = int(math.ceil((P[:, 0].max() + pad - x0) / h)) + 1
        ny = int(math.ceil((P[:, 1].max() + pad - y0) / h)) + 1
        G = self.g = Grid2(x0, y0, h, nx, ny)
        self.d2f = Poly2D(P)
        d2 = self.d2f(G.X.ravel(), G.Y.ravel()).reshape(nx, ny)
        G.put('d2', d2)
        self.d2grid = d2
        inside = d2 < 0
        self.depth_in = -d2.min()

        # grip side of the outline: outward normal facing +Y (or +-X for pinches)
        gx, gy = np.gradient(d2, h)
        gl = np.maximum(np.hypot(gx, gy), 1e-9)
        nyo = gy / gl
        nxo = gx / gl
        if self.kind == 'pinch':
            facing = np.abs(nxo)
            gripedge = (np.abs(d2) < 0.8) & (facing > 0.55)
        else:
            gripedge = (np.abs(d2) < 0.8) & (nyo > 0.45)
        # distance to the grip-facing part of the outline (inside the footprint)
        dist_top = distance_transform_edt(~gripedge) * h
        self.dist_top = dist_top
        G.put('dtop', dist_top)

        H, W, T = s['H'], s['W'], self.T
        # ----- lip band and back strip (edges / jugs)
        if self.kind == 'edge':
            d = s['d']
            zb = T - d
            self.has_back = zb >= 6
            self.zb = zb if self.has_back else -20.0
            span = H
            self.b = float(np.clip(0.2 * span, 9, 20)) if self.has_back else self.r + 1.5
        elif self.kind == 'pocket':
            self.has_back = False; self.zb = -20.0; self.b = 0.0
        else:
            self.has_back = False; self.zb = -20.0; self.b = 0.0

        # ----- contour envelopes: lower/upper outline y as smooth functions of x
        xs = np.linspace(P[:, 0].min() - 1, P[:, 0].max() + 1, 600)
        a, b_ = P, np.roll(P, -1, 0)
        top_y = np.full(len(xs), np.nan); bot_y = np.full(len(xs), np.nan)
        for i, xv in enumerate(xs):
            m = (np.minimum(a[:, 0], b_[:, 0]) <= xv) & (np.maximum(a[:, 0], b_[:, 0]) > xv)
            if m.any():
                t = (xv - a[m, 0]) / (b_[m, 0] - a[m, 0])
                yy = a[m, 1] + t * (b_[m, 1] - a[m, 1])
                top_y[i], bot_y[i] = yy.max(), yy.min()
        ok = ~np.isnan(top_y)
        top_y = np.interp(xs, xs[ok], top_y[ok]); bot_y = np.interp(xs, xs[ok], bot_y[ok])
        from scipy.ndimage import gaussian_filter1d
        sig = 3.0 / (xs[1] - xs[0])
        self.env_x = xs
        self.env_top = gaussian_filter1d(top_y, sig, mode='nearest')
        self.env_bot = gaussian_filter1d(bot_y, sig, mode='nearest')
        # slightly blurred inward distance: rounds the medial creases of the
        # offset field at concave corners (linear parts are unchanged)
        from scipy.ndimage import gaussian_filter
        G.put('s', -gaussian_filter(d2, 1.2 / h))

        # ----- per-kind mass parameters
        mn = min(W, H)
        if self.kind == 'edge':
            self.a = 0.56 if s['d'] >= 30 else 0.42   # bottom-edge height / lip height
            self.Rs = float(np.clip(0.42 * T, 7, 18))
        elif self.kind == 'sloper':
            self.a = 0.55
            self.Rs = float(np.clip(0.45 * mn, 14, 45))
        elif self.kind == 'pocket':
            self.a = 0.7
            self.Rs = float(np.clip(0.45 * T, 9, 16))
        else:
            self.a = 0.88
            self.Rs = 6.0
        if self.theme == 'block' and self.kind != 'sloper':
            self.Rs = min(self.Rs, 9.0)
        # slot span: where the top contour stays within 7 mm of its peak
        self.slot = None
        if self.kind == 'edge':
            # measure the lip against its own straight-line trend so diagonal
            # lips (triangles, slashes) get a full-length bucket too
            et = self.env_top
            inside_x = (self.env_x > P[:, 0].min() + 2) & (self.env_x < P[:, 0].max() - 2)
            k, c0 = np.polyfit(self.env_x[inside_x], et[inside_x], 1)
            dev = et - (k * self.env_x + c0)
            ok = dev >= dev[inside_x].max() - 7.0
            xa, xb = self.env_x[ok].min(), self.env_x[ok].max()
            if (xb - xa) < 0.86 * W:
                self.slot = (0.5 * (xa + xb), 0.5 * (xb - xa))

    def lip_y(self, x):
        return np.interp(x, self.env_x, self.env_top) - self.b

    def bot_y(self, x):
        return np.interp(x, self.env_x, self.env_bot)

    # ------------------------------------------------------------ profile
    def top_height(self, x, y):
        """Height of the mass surface over the wall point (x, y): a tilted
        plateau (low at the bottom edge, high at the lip) with rounded
        shoulders of radius Rs all round the footprint."""
        T, skirt = self.T, 1.8
        yl, yb = self.lip_y(x), self.bot_y(x)
        v = np.clip((y - yb) / np.maximum(yl - yb, 1.0), 0, 1)
        if self.kind == 'sloper':
            # crowned dome, crest just below the top edge
            hw = max(np.ptp(self.poly[:, 0]) / 2, 1)
            rise = 1 - (1 - v) ** 2
            plat = T * (self.a + (1 - self.a) * rise) * (1 - 0.18 * (x / hw) ** 2)
        elif self.kind == 'pinch':
            hh = max(np.ptp(self.poly[:, 1]) / 2, 1)
            yc = 0.5 * (yl + yb)
            plat = T * (1 - 0.12 * ((y - yc) / hh) ** 2)
        else:
            rise = 1 - (1 - v) ** 2.5
            plat = T * (self.a + (1 - self.a) * rise)
        sdist = np.clip(self.g.get('s', x, y) / self.Rs, 0, 1)
        # rounded shoulder that meets the 1.8 mm skirt at a definite angle
        # (a vertical tangent there makes two sheets touch = non-manifold STL)
        sh = 1 - (1 - sdist) ** 2.4
        return skirt + (plat - skirt) * sh

    # ---------------------------------------------------------------- sdf
    def _cache_top(self):
        """Tabulate the mass surface and its slope on the 0.5 mm grid once;
        the 3-D field then needs two spline lookups per point instead of ten."""
        G = self.g
        TOP = self.top_height(G.X.ravel(), G.Y.ravel()).reshape(G.X.shape)
        gx, gy = np.gradient(TOP, G.h)
        G.put('top', TOP)
        G.put('gn', np.sqrt(1 + np.minimum(gx * gx + gy * gy, 400)))
        self._top_cached = True

    def mass(self, P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        if not getattr(self, '_top_cached', False):
            self._cache_top()
        d2 = self.g.get('d2', x, y)
        top = (z - self.g.get('top', x, y)) / np.maximum(self.g.get('gn', x, y), 1.0)
        # small 45-degree foot chamfer against elephant's foot
        side = d2 + np.maximum(0.0, 0.6 - z)
        if self.kind == 'pinch':
            # walls flare outward as they rise: a true undercut thumb/finger catch
            fl = math.tan(self.inc)
            zl = 0.72 * self.T
            side = d2 - fl * np.clip(z, 0, zl) + np.maximum(0.0, 0.6 - z)
            return inter_round(side, top, self.r)
        return inter_round(side, top, 0.8)

    def grip_cut(self, P):
        """Signed distance of the region removed to make the grip (neg inside)."""
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        if self.kind == 'edge':
            w = y - self.lip_y(x)                 # > 0 above the lip line
            ci, si = math.cos(self.inc), math.sin(self.inc)
            g1 = -(w * ci + (self.T - z) * si)     # above the incut shelf
            g2 = self.zb - z                       # in front of the back strip
            rc = 6.0 if self.s['d'] >= 30 else 4.5
            g = inter_round(g1, g2, rc)
            if self.slot is not None:   # closed ends = cheeks
                g = inter_round(g, np.abs(x - self.slot[0]) - self.slot[1], 7.0)
            return g
        if self.kind == 'pocket':
            return self.pocket_cut(P)
        return np.full(len(P), 1e3)

    def pocket_cut(self, P):
        """Stadium-section pocket, sheared down by the floor incut so the
        floor is positive; 6 mm interior fillet against the back."""
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        s = self.s
        wp = {1: 22.0, 2: 36.0, 3: 52.0}.get(s['fing'], 36.0)
        hp = 22.0
        top_y = float(np.interp(0.0, self.env_x, self.env_top))
        yc0 = top_y - 14.0 - hp / 2                # >= 14 mm roof
        self.pocket = (0.0, yc0, wp, hp)
        zs = self.T
        dep = float(min(s['d'], self.T - 9.0))     # keep >= 9 mm behind the pocket
        yc = yc0 - np.maximum(zs - z, 0) * math.tan(self.inc)
        half = wp / 2 - hp / 2
        qx = np.maximum(np.abs(x) - half, 0)
        st = np.hypot(qx, y - yc) - hp / 2        # stadium in the wall plane
        bk = (zs - dep) - z
        return inter_round(st, bk, 6.0)

    # ------------------------------------------------------ theme detail
    def detail(self, P, f, grip):
        """Apply theme detail to field f, faded out near the grip."""
        th = self.theme
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        keep = smoothstep(2.0, 9.0, grip)         # 0 at the grip, 1 away from it
        if th == 'stone':
            n = self.noise.fbm(P, 20.0, 3)
            base = smoothstep(2.5, 7.0, z) * smoothstep(0.5, 5.0, self.g.get('s', x, y))
            f = f + 1.4 * n * keep * base
            for c, r in self.pits:   # soft erosion dimples
                f = smax(f, -(np.linalg.norm(P - c, axis=1) - r), 2.5)
        elif th == 'flow':
            if self.grooves:
                g = np.min([capsule(P, a, b, r) for a, b, r in self.grooves], axis=0)
                f = smax(f, -g, 2.0)
        elif th == 'facets':
            for n_, d_ in self.facets:
                f = inter_round(f, P @ n_ - d_, 1.6)
        elif th == 'dual':
            # dual texture: fine ribs on the lower front face, smooth grip
            band = smoothstep(0.15, 0.35, -(y - self.poly[:, 1].min()) / max(np.ptp(self.poly[:, 1]), 1) + 0.6)
            rib = 0.45 * np.sin(2 * math.pi * (x * 0.8 + y * 0.6) / 4.0)
            f = f + rib * band * keep * smoothstep(1.0, 4.0, z)
        elif th == 'block':
            for a, b, r in self.grooves:
                f = smax(f, -capsule(P, a, b, r), 0.8)
        return f

    def build_details(self):
        """Pre-compute theme features (needs top_height)."""
        rng = self.rng
        P = self.poly
        th = self.theme
        self.pits, self.grooves, self.facets, self.neon = [], [], [], None
        ymin, ymax = P[:, 1].min(), P[:, 1].max()
        xmin, xmax = P[:, 0].min(), P[:, 0].max()
        lip_y = ymax - self.b if self.kind == 'edge' else ymax - 18

        def surf_pt(x, y, inset=0.6):
            z = float(self.top_height(np.array([x]), np.array([y]))[0])
            return np.array([x, y, z + inset])

        def inside(x, y, m=6):
            return self.d2f(np.array([x]), np.array([y]))[0] < -m
        if th == 'stone':
            for _ in range(40):
                if len(self.pits) >= 4:
                    break
                x = rng.uniform(xmin, xmax); y = rng.uniform(ymin, lip_y - 12)
                if inside(x, y, 13) and all(np.hypot(x - c[0], y - c[1]) > 22 for c, _ in self.pits):
                    r = rng.uniform(5.5, 8.5)
                    self.pits.append((surf_pt(x, y, r * 0.7), r))
        elif th == 'flow':
            # two sweeping calligraphic grooves across the front face
            for k in range(2):
                y0 = ymin + (0.22 + 0.25 * k) * (lip_y - ymin)
                pts = []
                xa = xmin + 0.12 * (xmax - xmin); xb = xmax - 0.12 * (xmax - xmin)
                ya = y0 + rng.uniform(-6, 2); yb = y0 + rng.uniform(4, 12)
                if not (inside(xa, ya, 4) and inside(xb, yb, 4)):
                    xa = xmin + 0.3 * (xmax - xmin); xb = xmax - 0.3 * (xmax - xmin)
                if inside(xa, ya, 3) and inside(xb, yb, 3):
                    r = 3.2 if self.T > 30 else 2.2
                    # calligraphic sweep: a bowed curve as a chain of capsules,
                    # its tip tapering out toward the far end
                    bow = rng.uniform(5, 10) * (1 if k == 0 else -1)
                    pts = []
                    for j in range(9):
                        t = j / 8
                        xx = xa + (xb - xa) * t
                        yy = ya + (yb - ya) * t + bow * 4 * t * (1 - t)
                        if not inside(xx, yy, 3):
                            break
                        pts.append((xx, yy, r * (1.0 - 0.45 * t)))
                    for (x1, y1, r1), (x2, y2, r2) in zip(pts, pts[1:]):
                        rr = 0.5 * (r1 + r2)
                        self.grooves.append((surf_pt(x1, y1, rr * 0.45), surf_pt(x2, y2, rr * 0.45), rr))
        elif th == 'facets':
            n = 5 if self.T > 35 else 3
            for k in range(n):
                ang = math.pi * (1.15 + 0.7 * k / max(n - 1, 1)) + rng.uniform(-0.15, 0.15)  # lower/side faces only
                tilt = math.radians(rng.uniform(32, 52))
                nrm = np.array([math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), math.cos(tilt)])
                # plane passes a little inside the surface toward that direction
                px = 0.42 * (xmax - xmin) / 2 * math.cos(ang); py = 0.42 * (ymax - ymin) / 2 * math.sin(ang)
                c = surf_pt(px, py, -1.4 if self.T > 30 else -0.8)
                self.facets.append((nrm, float(c @ nrm)))
        elif th == 'block':
            # 'neon tube': one crisp channel parallel to the lip on the front face
            if self.T >= 30 and (xmax - xmin) >= 80 and self.kind in ('edge', 'pocket'):
                yg = ymin + 0.42 * (lip_y - ymin)
                xa, xb = xmin + 0.2 * (xmax - xmin), xmax - 0.2 * (xmax - xmin)
                if inside(xa, yg, 8) and inside(xb, yg, 8):
                    r = 2.4
                    self.grooves.append((surf_pt(xa, yg, r * 0.35), surf_pt(xb, yg, r * 0.35), r))

    def body(self, P):
        m = self.mass(P)
        g = self.grip_cut(P)
        f = diff_round(m, g, self.r)
        return self.detail(P, f, g)

    # --------------------------------------------------------- hardware
    def place_hardware(self):
        s = self.s
        P = self.poly
        xs = np.linspace(P[:, 0].min(), P[:, 0].max(), 61)
        ys = np.linspace(P[:, 1].min(), P[:, 1].max(), 61)
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        X, Y = X.ravel(), Y.ravel()
        d2 = self.d2f(X, Y)
        cx, cy = self.centroid()

        def heights(xq, yq):
            zz = np.linspace(0, self.T + 4, 160)
            Q = np.stack([np.repeat(xq, len(zz)), np.repeat(yq, len(zz)), np.tile(zz, len(xq))], 1)
            f = self.body(Q).reshape(len(xq), len(zz))
            # height = first z (from the wall up) where we leave the solid
            out = f > 0
            first = np.argmax(out, axis=1)
            h = zz[first]
            h[~out.any(1)] = zz[-1]
            return h, f

        def ring(xq, yq, R, n=12):
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)
            return (xq[:, None] + R * np.cos(a)[None]).ravel(), (yq[:, None] + R * np.sin(a)[None]).ravel()

        def clear_of_grip(xq, yq, R, z0):
            # the bore (radius R, from z0 up) must stay clear of the grip cut
            n = len(xq)
            z0 = np.broadcast_to(np.asarray(z0, float), (n,))
            rx, ry = ring(xq, yq, R + 2.5)                      # (n*12,)
            Z = z0[:, None] + (self.T + 2 - z0[:, None]) * np.linspace(0, 1, 10)[None]  # (n,10)
            Q = np.stack([np.repeat(rx, 10), np.repeat(ry, 10),
                          np.repeat(Z, 12, axis=0).ravel()], 1)
            g = self.grip_cut(Q).reshape(n, -1)
            return g.min(1) > 0

        screw_on = s['so'] > 0
        if screw_on:
            return self._place_screws(X, Y, d2, heights, clear_of_grip)
        main_R = SCS if screw_on else RCB
        cand = d2 < -(main_R + (4.0 if screw_on else 5.0))
        Xc, Yc = X[cand], Y[cand]
        hc, _ = heights(Xc, Yc)
        if screw_on:
            ok = hc >= 9
        else:
            # min thickness over the counterbore footprint >= 25 mm (ASA rule)
            rx, ry = ring(Xc, Yc, RCB, 8)
            hr, _ = heights(rx, ry)
            rim = hr.reshape(len(Xc), -1).min(1)
            # ASA rule: >= 25 mm at the bolt; the bore rim must leave
            # >= 8 mm of floor under a sunk head + washer (13.5 mm)
            ok = (hc >= 25) & (rim >= 8 + WASHER_HEAD)
            hc = np.minimum(hc, rim + 1.5)
        zs_c = np.zeros_like(hc) if screw_on else np.minimum(20.0, hc - WASHER_HEAD)
        ok &= clear_of_grip(Xc, Yc, main_R, np.maximum(zs_c, 4.0))
        if not ok.any():
            # deep buckets undercut the only thick area of some outlines:
            # step the cavity incut down before giving up the M10 bolt
            if not screw_on and self.inc_deg > 8 and s['cls'] in ('Jug', 'Mini-jug'):
                self.inc_deg = {25: 15, 15: 8}.get(self.inc_deg, 8)
                self.inc = math.radians(self.inc_deg)
                self.build_details()
                return self.place_hardware()
            if not screw_on and self.kind == 'edge' and self.has_back and self.b > 9.5:
                self.b = 9.0          # narrower back strip frees room for the bore
                self._top_cached = False
                self.build_details()
                return self.place_hardware()
            if not screw_on:
                # too thin for an M10 bolt-on: convert to screw-on (owner's rule)
                self.converted = True
                s = self.s = dict(s, so=3 if s['W'] >= 90 else 2, sl=35)
                return self.place_hardware()
            raise RuntimeError(f"{s['id']}: no valid fixing position")
        # nearest to the area centroid, nudged below it (load path behind the lip)
        score = np.hypot(Xc - cx, (Yc - cy) * 1.0) + np.where(Yc > cy + 4, 6.0, 0)
        score[~ok] = 1e9
        i = int(np.argmin(score))
        bx, by, bh = float(Xc[i]), float(Yc[i]), float(hc[i])
        self.hw = []
        if screw_on:
            self.hw.append(dict(t='screw', x=bx, y=by, h=bh))
        else:
            zs = float(min(20.0, bh - WASHER_HEAD))
            bolt = next(b for b in BOLTS if b >= zs + 2 + PLY + 3)   # washer + ply + T-nut engagement
            self.hw.append(dict(t='bolt', x=bx, y=by, zs=zs, h=bh, bolt=bolt))
        # extra screws: screw-on holds (so-1 more) and anti-spin
        extra = 1   # bolt-on: one anti-spin screw wherever it fits (as v6 had on every bolt-on hold)
        if extra > 0:
            far = d2 < -(SCS + 4.0)
            Xe, Ye = X[far], Y[far]
            he, _ = heights(Xe, Ye)
            oke = (he >= 9) & clear_of_grip(Xe, Ye, SCS, 3.0)
            for k in range(extra):
                dmin = np.full(len(Xe), 1e9)
                for q in self.hw:
                    dmin = np.minimum(dmin, np.hypot(Xe - q['x'], Ye - q['y']))
                good = oke & (dmin >= (RCB + SCS + 8 if not screw_on else 2 * SCS + 14))
                if not good.any():
                    break
                if screw_on:   # spread along the long axis
                    sc = -dmin
                else:          # anti-spin: below the bolt, ~35-50 mm away
                    sc = np.abs(dmin - 40) + np.where(Ye < by, 0, 30)
                sc = np.where(good, sc, 1e9)
                j = int(np.argmin(sc))
                self.hw.append(dict(t='screw', x=float(Xe[j]), y=float(Ye[j]), h=float(he[j])))
        return self.hw

    def _place_screws(self, X, Y, d2, heights, clear_of_grip):
        """Screw-on holds: at least two countersunk 5 mm screws, as far apart
        as the solid allows (spin resistance), a third if specified."""
        want = max(2, self.s['so'])
        for margin, gclear, hmin in ((4.0, 0.0, 9), (2.5, 0.0, 9), (1.5, -1.5, 8)):
            m = d2 < -(SCS + margin)
            Xe, Ye = X[m], Y[m]
            if len(Xe) < 2:
                continue
            he, _ = heights(Xe, Ye)
            ok = (he >= hmin) & clear_of_grip(Xe, Ye, SCS + gclear, 3.0)
            Xe, Ye, he = Xe[ok], Ye[ok], he[ok]
            if len(Xe) < 2:
                continue
            if len(Xe) > 500:
                idx = np.linspace(0, len(Xe) - 1, 500).astype(int)
                Xe, Ye, he = Xe[idx], Ye[idx], he[idx]
            D = np.hypot(Xe[:, None] - Xe[None], Ye[:, None] - Ye[None])
            i, j = np.unravel_index(np.argmax(D), D.shape)
            if D[i, j] < 2 * SCS + 4:
                continue
            pick = [i, j]
            if want >= 3:
                dmin = np.minimum(D[i], D[j])
                k = int(np.argmax(dmin))
                if dmin[k] >= 2 * SCS + 4:
                    pick.append(k)
            self.hw = [dict(t='screw', x=float(Xe[k]), y=float(Ye[k]), h=float(he[k])) for k in pick]
            return self.hw
        raise RuntimeError(f"{self.s['id']}: no room for two fixing screws")

    def centroid(self):
        p = self.poly
        x1, y1 = p[:, 0], p[:, 1]
        x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
        c = x1 * y2 - x2 * y1
        A = c.sum() / 2
        return float(((x1 + x2) * c).sum() / (6 * A)), float(((y1 + y2) * c).sum() / (6 * A))

    def hardware_rims(self, P, f):
        """Round the top rims of the bores (SDF side, slightly undersized so
        the exact manifold cut defines the final bore walls)."""
        for q in self.hw:
            r = np.hypot(P[:, 0] - q['x'], P[:, 1] - q['y'])
            if q['t'] == 'bolt':
                bore = np.maximum(r - (RCB - 0.25), q['zs'] + 1.5 - P[:, 2])
            else:
                zc = self.screw_seat(q)
                bore = np.maximum(r - (SCS - 0.25), zc + 2.5 - P[:, 2])   # undersized: never coincident with the exact cutter
            f = diff_round(f, bore, 1.2)
        return f

    def screw_seat(self, q):
        # top of the countersink cone sits 1 mm under the local surface
        return max(3.0, q['h'] - 1.0 - (SCS - SRB))

    def sdf(self, P):
        # closed below z = -1 so the sampled volume is sealed; the exact
        # flat back is cut later at z = 0
        return np.maximum(self.hardware_rims(P, self.body(P)), -1.0 - P[:, 2])

    def cutters(self):
        cuts = []
        top = self.T + 20
        for q in self.hw:
            if q['t'] == 'bolt':
                zs = q['zs']
                prof = [(0, -2), (RB + 0.6 + 2, -2), (RB + 0.6, 0), (RB, 0.6), (RB, zs),
                        (RCB - 1.0, zs), (RCB, zs + 1.0), (RCB, top), (0, top)]
            else:
                zc = self.screw_seat(q)
                prof = [(0, -2), (SRB + 0.5 + 2, -2), (SRB + 0.5, 0), (SRB, 0.5), (SRB, zc),
                        (SCS, zc + (SCS - SRB)), (SCS, top), (0, top)]
            cs = m3.CrossSection([[(r, z) for r, z in prof]])
            cut = m3.Manifold.revolve(cs, 128).translate((q['x'], q['y'], 0))
            cuts.append(cut)
        return cuts

    def bounds(self):
        P = self.poly
        m = 4.0
        fl = math.tan(self.inc) * self.T if self.kind == 'pinch' else 0
        return ((P[:, 0].min() - m - fl, P[:, 1].min() - m - fl, -1.8),  # z=0 falls mid-cell at 0.4 mm
                (P[:, 0].max() + m + fl, P[:, 1].max() + m + fl, self.T + 4))
