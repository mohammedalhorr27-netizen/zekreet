"""Zekreet Board Set 04 (v13) hold shapes as signed-distance fields.

Frame (mm): x across the hold, y up the wall, z out of the wall; the back (mounting face) is z = 0,
which is also the print bed. Every hold is built in a design frame and then shifted so its bolt is at
x = y = 0.

A hold = grip feature with exact geometry (depth, incut, lip radius set by rules.py)
       + body that carries the bolt
       + theme shell (outline, facets, relief) that is masked out of the contact zone.
"""
import math
import numpy as np
from sdf import union_round, inter_round, diff_round, smin, smax, Noise3, inter_ellip
import rules as R

D2R = math.pi / 180


def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def slab(v, lo, hi):
    """distance-like value, negative inside lo..hi"""
    return np.maximum(lo - v, v - hi)


# ======================================================================== 2-D outlines (in x, u)
class Grid2D:
    """A 2-D signed distance sampled once on a fine grid and read back bilinearly."""

    def __init__(self, f, x0, x1, u0, u1, h=0.25):
        self.x0, self.u0, self.h = x0, u0, h
        nx = int(math.ceil((x1 - x0) / h)) + 1
        nu = int(math.ceil((u1 - u0) / h)) + 1
        X, U = np.meshgrid(x0 + h * np.arange(nx), u0 + h * np.arange(nu), indexing='ij')
        self.G = f(X, U).astype(np.float64)
        self.nx, self.nu = nx, nu
        self.far = float(self.G.max())

    def __call__(self, x, u):
        fx = (x - self.x0) / self.h
        fu = (u - self.u0) / self.h
        ix = np.clip(np.floor(fx).astype(np.int64), 0, self.nx - 2)
        iu = np.clip(np.floor(fu).astype(np.int64), 0, self.nu - 2)
        tx = np.clip(fx - ix, 0, 1)
        tu = np.clip(fu - iu, 0, 1)
        G = self.G
        v = (G[ix, iu] * (1 - tx) * (1 - tu) + G[ix + 1, iu] * tx * (1 - tu)
             + G[ix, iu + 1] * (1 - tx) * tu + G[ix + 1, iu + 1] * tx * tu)
        # outside the sampled window: keep growing (never a false inside)
        ox = np.maximum(np.maximum(self.x0 - x, x - (self.x0 + (self.nx - 1) * self.h)), 0)
        ou = np.maximum(np.maximum(self.u0 - u, u - (self.u0 + (self.nu - 1) * self.h)), 0)
        return v + np.hypot(ox, ou)


def poly_sdf(pts):
    """exact 2-D polygon distance, negative inside (vectorised)."""
    a = np.asarray(pts, float)
    b = np.roll(a, -1, 0)
    e = b - a
    ee = np.maximum((e ** 2).sum(1), 1e-12)

    def f(X, U):
        x = X.ravel(); y = U.ravel()
        out = np.empty_like(x)
        step = max(1, 3_000_000 // len(a))
        for s in range(0, len(x), step):
            px = x[s:s + step, None]; py = y[s:s + step, None]
            t = np.clip(((px - a[None, :, 0]) * e[None, :, 0] + (py - a[None, :, 1]) * e[None, :, 1]) / ee[None], 0, 1)
            dx = px - a[None, :, 0] - e[None, :, 0] * t
            dy = py - a[None, :, 1] - e[None, :, 1] * t
            d = np.sqrt((dx * dx + dy * dy).min(1))
            cond = (a[None, :, 1] > py) != (b[None, :, 1] > py)
            xi = a[None, :, 0] + (py - a[None, :, 1]) / np.where(e[None, :, 1] == 0, 1e-12, e[None, :, 1]) * e[None, :, 0]
            inside = (cond & (px < xi)).sum(1) % 2 == 1
            out[s:s + step] = np.where(inside, -d, d)
        return out.reshape(X.shape)
    return f


def rrect2(X, U, cx, cu, hx, hu, r):
    qx = np.abs(X - cx) - (hx - r)
    qu = np.abs(U - cu) - (hu - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qu, 0)) + np.minimum(np.maximum(qx, qu), 0) - r


def smin_np(a, b, k):
    return smin(a, b, k)


# ---- theme outlines. Each returns f(X, U) for an outline that spans x0..x1, u0..u1 (the body box).
def outline_limestone(rng, x0, x1, u0, u1):
    """wind-carved limestone: a rounded superellipse whose edge wanders like eroded rock."""
    cx, cu = (x0 + x1) / 2, (u0 + u1) / 2
    a, b = (x1 - x0) / 2, (u1 - u0) / 2
    n = rng.uniform(2.6, 4.2)
    k = rng.integers(3, 7)
    amp = rng.uniform(0.03, 0.07)
    ph = rng.uniform(0, 2 * np.pi, 3)
    t = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    r = 1.0 / (np.abs(c) ** n + np.abs(s) ** n) ** (1 / n)
    r = r * (1 + amp * (np.sin(k * t + ph[0]) + 0.5 * np.sin((k + 2) * t + ph[1]) + 0.3 * np.sin(2 * t + ph[2]))) * 1.06
    return poly_sdf(np.stack([cx + a * r * c, cu + b * r * s], 1))


def outline_rose(rng, x0, x1, u0, u1, rr=5.0):
    """desert rose: an irregular crystal polygon (6-9 facets) with rounded corners."""
    cx, cu = (x0 + x1) / 2, (u0 + u1) / 2
    a, b = (x1 - x0) / 2 + rr, (u1 - u0) / 2 + rr
    k = int(rng.integers(6, 10))
    t = np.sort(rng.uniform(0, 2 * np.pi, k) * 0.35 + np.linspace(0, 2 * np.pi, k, endpoint=False))
    t = t + rng.uniform(0, 2 * np.pi)
    ca, sa = np.cos(t), np.sin(t)
    m = np.max(np.abs(ca) / 1.0 + 0 * sa)
    # circumscribe the body box: scale the polygon so its inscribed shape covers the ellipse
    rad = 1.0 / np.cos(np.pi / k) * rng.uniform(1.04, 1.12, k)
    pts = np.stack([cx + a * rad * ca * 1.02, cu + b * rad * sa * 1.02], 1)
    inner = (pts - [cx, cu]) * 0.94 + [cx, cu]
    f = poly_sdf(inner)
    return lambda X, U: f(X, U) - rr


def outline_stroke(rng, x0, x1, u0, u1, curve):
    """calligraphy: a brush stroke, thick in the middle and thinning to one end, following the lip curve."""
    cu = (u0 + u1) / 2
    half = (u1 - u0) / 2 + 3
    taper = rng.uniform(0.55, 0.8)
    side = rng.choice([-1, 1])
    xs = np.linspace(x0 + half * (taper if side < 0 else 1.0) * 0.8, x1 - half * (taper if side > 0 else 1.0) * 0.8, 48)
    tt = (xs - xs[0]) / (xs[-1] - xs[0])
    prof = np.where(side > 0, 1 - (1 - taper) * ss(0.55, 1.0, tt), 1 - (1 - taper) * ss(0.55, 1.0, 1 - tt))
    rads = half * prof
    ys = cu + 0 * xs
    segs = [(xs[i], ys[i], rads[i], xs[i + 1], ys[i + 1], rads[i + 1]) for i in range(len(xs) - 1)]

    def f(X, U):
        d = np.full(X.shape, 1e9)
        for (ax, ay, ra, bx, by, rb) in segs:
            px, py = X - ax, U - ay
            ex, ey = bx - ax, by - ay
            L2 = ex * ex + ey * ey
            t = np.clip((px * ex + py * ey) / L2, 0, 1)
            dd = np.hypot(px - ex * t, py - ey * t) - (ra + (rb - ra) * t)
            d = np.minimum(d, dd)
        return d
    return f


def outline_towers(rng, x0, x1, u0, u1, ucore):
    """Doha skyline: a podium plus 2-4 towers of different heights (setbacks), corners rounded >= 4 mm."""
    w = x1 - x0
    n = int(rng.integers(2, 5))
    cuts = np.sort(rng.uniform(0.2, 0.8, n - 1))
    edges = np.concatenate([[0], cuts, [1]]) * w + x0
    tops = rng.uniform(0.55, 1.0, n) * (u1 - ucore) + ucore
    tops[rng.integers(0, n)] = u1
    r = 5.0

    def f(X, U):
        d = rrect2(X, U, (x0 + x1) / 2, (u0 + ucore) / 2, w / 2 + 2, (ucore - u0) / 2 + 2, r)
        for i in range(n):
            cx = (edges[i] + edges[i + 1]) / 2
            hx = (edges[i + 1] - edges[i]) / 2 + 2
            d = np.minimum(d, rrect2(X, U, cx, (u0 + tops[i]) / 2, hx, (tops[i] - u0) / 2 + 2, r))
        return d
    return f


# ======================================================================== the hold
class Hold:
    def __init__(self, spec):
        self.s = spec
        self.t = spec['type']
        self.theme = spec['theme']
        self.rng = np.random.default_rng(spec['seed'])
        self.noise = Noise3(spec['seed'] + 7)
        self.shift = np.zeros(2)          # design -> bolt frame
        self.hw = []                      # hardware: bolt + screws
        self.facets = []
        self.extra = []                   # dots, bosses
        self.boss = None
        self.comfort = None               # edge-comfort pass (comfort.py), switched on by comfort.attach
        self.setup()

    # ------------------------------------------------------------------ parameters
    def setup(self):
        s = self.s
        t = self.t
        if t in R.EDGE_TYPES:
            self.family = 'edge'
        elif t in ('sloper', 'smear'):
            self.family = 'sloper'
        else:
            self.family = t
        p = dict(s['p'])
        self.p = p
        if 'draft' in p:                      # keep the base no more than 18 mm wider than the top on each side
            p['draft'] = min(p['draft'], math.degrees(math.atan(18.0 / p['P'])))
        self.boss = tuple(p['boss']) if p.get('boss') else None
        # lip line: y_l(x) = c2 x^2 + c1 x + c3 sin
        w = p['w']
        self.half = w / 2
        lip = p.get('lip', ('flat', 0.0))
        kind, amt = lip
        hw = self.half

        def lip_y(x, kind=kind, amt=amt, hw=hw):
            xn = x / hw
            if kind == 'smile':
                return amt * hw * xn * xn
            if kind == 'frown':
                return -amt * hw * xn * xn
            if kind == 'tilt':
                return amt * x
            if kind == 'wave':
                return amt * hw * 0.5 * np.sin(np.pi * np.clip(xn, -1.3, 1.3))
            return 0.0 * x
        self.lip_y = lip_y
        self.plan_bolt()
        self.build_outline()

    # ------------------------------------------------------------------ bolt plan (sets the body size)
    def plan_bolt(self):
        """where the bolt will go, so the body is sized for it in one pass (the search in hardware.py confirms it)"""
        p = self.p
        cls = p['cls']
        self.cls = cls
        self.captive = False                  # Set 04: washers press into an open counterbore after printing
        self.screwon = bool(p.get('screwon'))
        if self.screwon:
            # screw-on hold: two countersunk screws in the body below the grip, no T-nut (report 3.6)
            p['zhead'] = 0.0
            xs = np.linspace(-self.half, self.half, 41)
            drop = max(0.0, -float(np.min(self.lip_y(xs))))
            if self.family == 'edge':
                a = math.tan(p['a'] * D2R)
                clear = max(4.0, p['d'] * a + 3.0)
            else:
                clear = 4.0
            ub = -(clear + R.SCREW_HEAD_R + 2.5) - drop - p.get('ub_extra', 0.0)
            p['u_b'] = ub
            p['h_low'] = max(p.get('h_low_min', 0.0), -ub + R.SCREW_HEAD_R + 4.5 + R.SCREWON_TAIL.get(self.t, 0.0)
                             + p['cb'] * min(p['P'], 12.0))
            p['kf'] = 0.0
            self.ring_base = R.SCREW_HEAD_R + 3.0
            return
        zhead = R.FLOOR[cls] + p.get('floor_extra', 0.0) + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS
        p['zhead'] = zhead
        if self.family == 'pinch':
            self.boss = None
            p['u_b'] = 0.0
            return
        bore = R.CB_R
        ring_top = R.CB_R + R.CB_WALL
        ring_base = R.CB_R + R.CB_WALL
        xs = np.linspace(-ring_base - 2, ring_base + 2, 41)
        drop = max(0.0, -float(np.min(self.lip_y(xs))))
        if self.family == 'edge':
            a = math.tan(p['a'] * D2R)
            clear = max(12.0, p['d'] * (1 + abs(p.get('taper', 0))) * a + 4)
            ub = -(clear + bore + 4 + 1.5) - drop
            # the head-bore ring must also stay under the ledge surface at head height
            ub = min(ub, (zhead - p['P']) * a - ring_top - 1.0 - drop)
        else:
            ub = -(14 + bore + 4 + 1.5) - drop
        ub -= p.get('ub_extra', 0.0)
        p['u_b'] = ub
        cb = p['cb']
        reach = max(ring_base, R.SCREW_REACH[p.get('env', 'mainline')])     # room for the anti-spin screws round the bolt
        p['h_low'] = max(p.get('h_low_min', 0.0), -ub + reach + cb * zhead + 3.0)
        # front face must stay above the head all round the bore
        p['kf'] = float(min(p['kf'], max(0.0, (p['P'] - zhead - 1.5) / (bore + 3 - ub))))
        self.ring_base = ring_base

    def depth(self, x):
        p = self.p
        tap = p.get('taper', 0.0)
        return p['d'] * (1 + tap * np.clip(x / self.half, -1.2, 1.2))

    def cheek(self, x):
        p = self.p
        cw = p.get('cheek', 0.0)
        if cw <= 0:
            return 0.0 * x
        return ss(self.half, self.half + cw * 0.6, np.abs(x))

    # ------------------------------------------------------------------ outlines
    def body_box(self):
        """x0, x1, u0, u1 of the body (base footprint) in the design frame"""
        p = self.p
        if self.family == 'edge' or self.family == 'pocket':
            ext = p.get('cheek', 0.0)
            hx = self.half + ext + p['P'] * math.tan(p['draft'] * D2R) + p['r_side'] + 2
            u0 = -p['h_low']
            u1 = p['h_up'] + (p['P'] - (0 if self.family == 'pocket' else p['d'])) * math.tan(p['br'] * D2R)
            if self.family == 'pocket':
                u1 = p['hp'] + p['roof'] + p['P'] * math.tan(p['br'] * D2R)
            return -hx, hx, u0, u1
        if self.family == 'sloper':
            hx = self.half + p['P'] * math.tan(p['draft'] * D2R) + p['r_side'] + 2
            return -hx, hx, -p['h_low'], p['P'] * math.tan(p['b'] * D2R) + 2
        if self.family == 'pinch':
            hx = p['wb'] / 2 + p['P'] * max(math.tan(p['aL'] * D2R), math.tan(p['aR'] * D2R)) + p.get('cap', 0) + 4
            return -hx, hx, -p['L'] / 2 - 2, p['L'] / 2 + 2

    def build_outline(self):
        rng = self.rng
        th = self.theme
        if self.family == 'pinch':
            self.fp = None
            return
        p = self.p
        x0, x1, u0, u1 = self.body_box()
        td = math.tan(p['draft'] * D2R)
        zhead = p['zhead']
        ub = p['u_b']
        if p.get('screwon'):                      # two screws side by side under the grip
            ring = max(self.half + 4.0, 2 * R.SCREW_HEAD_R + 6.0)   # full width under the grip: screws far apart
        else:
            ring = max(R.CB_R + R.CB_WALL, R.SCREW_REACH[p.get('env', 'mainline')])   # bolt ring + pins
        endm = p.get('end_margin', 0.0)            # body carried on past the ends of the ledge (supports the lip ends)
        hx_top = self.half + endm + p.get('cheek', 0.0) + max(p['P'] * td + p['r_side'], 0.75 * p.get('pillow_w', 0.0)) + 1
        hx_b = ring + (2 if p.get('screwon') else 6) + max((zhead if zhead else p['P'] * 0.5) * td + p['r_side'] * 0.5, 0.6 * p.get('pillow_w', 0.0))
        u_sh = -14.0 if self.family != 'pocket' else -12.0
        if self.family == 'sloper':
            u_sh = -10.0
        if p.get('screwon'):
            u_bot = (-p['h_low'] - 2) if self.family == 'edge' else (ub - R.SCREW_HEAD_R - 4 - R.SCREWON_TAIL.get(self.t, 0.0)
                                                                  - max(p['P'] * 0.5 * td + p['r_side'] * 0.4, 0.6 * p.get('pillow_w', 0.0)))
        else:
            u_bot = ub - ring - 4 - max(zhead * td + p['r_side'] * 0.4, 0.6 * p.get('pillow_w', 0.0))
        u_top = u1
        n = 160
        us = np.linspace(u_bot, u_top, n)
        rt = min(18.0, 0.45 * (u_top - u_sh))
        hw = np.where(us >= u_sh, hx_top, hx_b + (hx_top - hx_b) * ss(ub, u_sh, us))
        top_round = us > u_top - rt
        hw = np.where(top_round, hw * np.sqrt(np.clip(1 - ((us - (u_top - rt)) / rt) ** 2, 0.02, 1)), hw)
        bot = us < ub
        hw = np.where(bot, hx_b * np.sqrt(np.clip(1 - ((ub - us) / (ub - u_bot)) ** 2, 0.02, 1)), hw)
        hwR, hwL, xc = hw.copy(), hw.copy(), np.zeros(n)
        if th == 'limestone':
            k = rng.uniform(0.02, 0.05)
            ph = rng.uniform(0, 6.28, 4)
            tt = (us - u_bot) / (u_top - u_bot)
            hwR *= 1 + k * (np.sin(9 * tt + ph[0]) + 0.6 * np.sin(17 * tt + ph[1]))
            hwL *= 1 + k * (np.sin(8 * tt + ph[2]) + 0.6 * np.sin(15 * tt + ph[3]))
            xc += rng.uniform(-6, 6) * ss(ub, u_bot, us)
        elif th == 'calligraphy':
            side = rng.choice([-1, 1])
            sweep = rng.uniform(14, 26)
            ext = rng.uniform(10, 22)
            # brush tail: the bottom sweeps to one side and runs on past the bolt
            u_bot2 = u_bot - ext
            us = np.linspace(u_bot2, u_top, n)
            hw2 = np.where(us >= u_sh, hx_top, hx_b + (hx_top - hx_b) * ss(ub, u_sh, us))
            hw2 = np.where(us > u_top - rt, hw2 * np.sqrt(np.clip(1 - ((us - (u_top - rt)) / rt) ** 2, 0.02, 1)), hw2)
            lowt = np.clip((ub - us) / (ub - u_bot2), 0, 1)
            hw2 = np.where(us < ub, hx_b * (1 - 0.8 * lowt ** 1.4) * np.sqrt(np.clip(1 - lowt ** 6, 0.02, 1)), hw2)
            # thick-thin top band: one end of the stroke thinner
            hwR, hwL = hw2.copy(), hw2.copy()
            xc = side * sweep * lowt ** 1.6
            u_bot = u_bot2
        elif th == 'skyline':
            # ziggurat: the body narrows in steps below the lip, towers on top
            steps = int(rng.integers(2, 4))
            lev = np.linspace(u_sh, ub, steps + 1)[1:]
            hstep = np.full(n, hx_top)
            prev = hx_top
            for i, lv in enumerate(lev):
                hws = hx_top + (hx_b - hx_top) * (i + 1) / steps
                hstep = hstep + (hws - prev) * ss(lv + 9, lv + 3, us)      # setbacks with 6 mm rounded transitions
                prev = hws
            hstep = np.where(us < ub, np.minimum(hstep, hw + 0 * hstep) if False else hstep * (1 - ss(ub, ub - 8, us)) + hw * ss(ub, ub - 8, us), hstep)
            hwR, hwL = hstep.copy(), hstep.copy()
        pts = np.concatenate([np.stack([xc + hwR, us], 1), np.stack([xc - hwL, us], 1)[::-1]])
        for _ in range(8):                        # smooth the outline: no corners where its pieces join
            pts = 0.5 * pts + 0.25 * (np.roll(pts, 1, 0) + np.roll(pts, -1, 0))
        if th == 'desertrose':
            # crystal: the hull of 7-10 jittered outline points, so the outline is a few straight facets
            from scipy.spatial import ConvexHull
            k = int(rng.integers(7, 11))
            idx = np.linspace(0, len(pts), k, endpoint=False).astype(int) + rng.integers(-6, 6, k)
            idx = np.clip(idx, 0, len(pts) - 1)
            c = pts.mean(0)
            q = (pts[idx] - c) * rng.uniform(1.0, 1.07, (k, 1)) + c
            q = np.concatenate([q, (pts[::8] - c) * 1.0 + c])
            hv = ConvexHull(q).vertices
            f0 = poly_sdf(q[hv])
            f = lambda X, U, f0=f0: f0(X, U) - 3.0
        elif th == 'skyline':
            f0 = poly_sdf(pts)
            # towers rise above the top band: 2-4 rounded blocks of different heights
            nt = int(rng.integers(2, 5))
            cuts = np.sort(rng.uniform(0.15, 0.85, nt - 1))
            for _ in range(50):
                e_ = np.concatenate([[0], cuts, [1]])
                if np.diff(e_).min() >= 0.22:
                    break
                nt = max(2, nt - (1 if _ % 10 == 9 else 0))
                cuts = np.sort(rng.uniform(0.2, 0.8, nt - 1))
            edges = np.concatenate([[0], cuts, [1]]) * (2 * hx_top) - hx_top
            hts = rng.uniform(-12, 4, nt)
            hts[rng.integers(0, nt)] = 4.0
            towers = [((edges[i] + edges[i + 1]) / 2, (edges[i + 1] - edges[i]) / 2, u_top + hts[i]) for i in range(nt)]

            def f(X, U, f0=f0, towers=towers):
                F0 = f0(X, U)
                band = inter_round(F0, U - (u_top - rt), 6.0)
                d = band
                for (cx, hx, ut) in towers:
                    d = union_round(d, rrect2(X, U, cx, (u_sh + ut) / 2, hx + 0.5, (ut - u_sh) / 2, 6.0), 3.0)
                return inter_round(d, F0 - 30, 6.0)
        else:
            f = poly_sdf(pts)
        # the grip core must stay whole: union a rounded box over the ledge / contact area
        if self.family in ('edge', 'pocket', 'sloper'):
            m_ = p['P'] * td + p['r_side'] + 1        # the outline shrinks by P*tan(draft) at the grip: keep it clear
            hx = self.half + m_ + p.get('end_margin', 0.0) + (p.get('cheek', 0.0) if self.t == 'fingeredge' else 0.0)
            core_u0, core_u1 = -16.0 - m_, min(24.0, p.get('h_up', 24.0) + 2.0) + m_
            if self.family == 'pocket':
                core_u0, core_u1 = -14 - m_, p['hp'] + 10 + m_
            if self.family == 'sloper':
                core_u0, core_u1 = -12.0 - m_, u_top - 2
            g = lambda X, U, f=f: smin(f(X, U), rrect2(X, U, 0, (core_u0 + core_u1) / 2, hx, (core_u1 - core_u0) / 2, 6), 6)
        else:
            g = f
        # envelope: the footprint stays inside a circle round the bolt (dense 55 mm, mainline 85 mm radius)
        if p.get('env') in R.ENV_R:
            # the circle is round the bolt in the wall's frame: y = u + lip_y(x) (u is measured from the lip line)
            Renv = R.ENV_R[p['env']] - 1.5
            g0_ = g
            ly = self.lip_y
            g = lambda X, U, g0_=g0_, Renv=Renv, ubb=ub, ly=ly: smax(g0_(X, U), np.hypot(X, U + ly(X) - ubb) - Renv, 4.0)
        pad = 20
        xa = min(x0, float(pts[:, 0].min())) - pad; xb = max(x1, float(pts[:, 0].max())) + pad
        ua = min(u_bot, u0) - pad; ub_ = u1 + 12 + pad
        self.fp = Grid2D(g, xa, xb, ua, ub_, h=0.3)
        # The drafted sides and the pillow sit on inner level sets of this field. Inner level sets of an exact
        # distance keep sharp corners wherever the outline bends tighter than the offset, so blur the field:
        # its level sets are then smooth all the way in (no vertical creases on the sides).
        from scipy.ndimage import gaussian_filter
        self.fp.G = gaussian_filter(self.fp.G, sigma=5.0 / self.fp.h, mode='nearest')
        neg = self.fp.G < 0
        gx = self.fp.x0 + self.fp.h * np.nonzero(neg.any(1))[0]
        gu = self.fp.u0 + self.fp.h * np.nonzero(neg.any(0))[0]
        self.fp_box = (float(gx.min()), float(gx.max()), float(gu.min()), float(gu.max()))

    # ------------------------------------------------------------------ bodies
    def edge_core(self, x, u, z, P, d, ch):
        p = self.p
        a = p['a'] * D2R
        ca, sa = math.cos(a), math.sin(a)
        kf, kb = p['kf'], p['kb']
        zb = P - (d - 6.0 * kb) * (1 - ch)
        bul = p.get('bulge', 0.0) * (x / (self.half + 20)) ** 2 * ss(-10, -30, u)
        rk = p.get('roll_k', 0.0)
        if p.get('roll_m', 0.0) > 0:       # round belly (rules.ROLL): the face is part of an ellipse, widest partway down
            c0 = (P - p['roll_sb']) / P    # and fallen back by roll_sb at the lip, where it leans back roll_m per mm.
            s0 = math.sqrt(1 - c0 * c0)    # Above the widest point a quarter ellipse (the roll over the lip); below it a
            H1 = P * s0 / (p['roll_m'] * c0)   # fuller curve (exponent ROLL_N_LOW) that runs into the wall at -h_low
            uc = -s0 * H1
            H2 = max(p['h_low'] - s0 * H1, 0.5 * H1)
            qx, qz = u - uc, np.maximum(z + bul, 0.0)
            up = qx > 0
            Hh = np.where(up, H1, H2)
            n = np.where(up, 2.0, R.ROLL_N_LOW)
            ax_, az = np.abs(qx) / Hh + 1e-9, qz / P + 1e-9
            r = (ax_ ** n + az ** n) ** (1 / n)
            gx = (ax_ / r) ** (n - 1) / Hh
            gz = (az / r) ** (n - 1) / P
            front = (r - 1) / np.sqrt(gx * gx + gz * gz)
        elif rk > 0:                        # rolled lip (rules.ROLL): the top of the face leans back, so the lip falls away
            t_ = u + p['roll_h']          # outward in a slope instead of standing up like a wall
            q_ = np.sqrt(t_ * t_ + p['roll_e'] ** 2)
            lean = rk * 0.5 * (t_ + q_)
            dl = kf * (u < 0) - rk * 0.5 * (1 + t_ / q_)          # slope of the face, dz/du
            front = (z - (P + kf * np.minimum(u, 0) - bul - lean)) / np.sqrt(1 + dl * dl)
        else:
            front = (z - (P + kf * np.minimum(u, 0) - bul)) / math.sqrt(1 + kf * kf)
        ledge = u * ca - (z - P) * sa
        lower = inter_ellip(front, ledge, p['lip_a'], p['lip_b'])     # elliptical lip: tight on the ledge, full on the face
        back = (z - (zb - kb * np.maximum(u, 0))) / math.sqrt(1 + kb * kb)
        br = p['br'] * D2R
        ramp = (u - p['h_up'] - (zb - z) * math.tan(br)) * math.cos(br)
        upper = inter_round(back, ramp, p['r_top'])
        return union_round(lower, upper, p['r_fil'])

    def body_design(self, P3):
        x, y, z = P3[:, 0], P3[:, 1], P3[:, 2]
        p = self.p
        u = y - self.lip_y(x)
        fam = self.family
        if fam == 'edge':
            f = self.edge_core(x, u, z, p['P'], self.depth(x), 0.0 * x)
            cw = p.get('cheek', 0.0)
            if self.t == 'fingeredge':            # low side walls: at most 8 mm above the ledge, inner faces flared 30 deg
                tf = math.tan(R.FINGER_WALL_FLARE * D2R)
                cf = math.cos(R.FINGER_WALL_FLARE * D2R)
                for sgn in (-1.0, 1.0):
                    xin = self.half + np.maximum(u, 0.0) * tf
                    side = (xin - sgn * x) * cf
                    top = u - p.get('wall_h', R.FINGER_WALL_H)
                    front = z - (p['P'] - 1.0)
                    blk = inter_round(inter_round(side, top, R.FINGER_WALL_R + 0.5), front, 5.0)
                    f = union_round(f, blk, p.get('r_cheek', 3.0))   # concave floor-to-wall corner
            elif cw > 0:                          # bucket cheeks (jugs): rounded blocks either side of the ledge
                for sgn in (-1.0, 1.0):
                    xc = sgn * (self.half + cw / 2 + 3)
                    side = np.abs(x - xc) - (cw / 2 + 3)
                    top = u - p['h_up']
                    front = z - (p['P'] - 1.5)
                    if p.get('roll_k', 0.0) > 0:    # the cheeks lean back with the face, so they never stand proud of the lip
                        t_ = u + p['roll_h']
                        front = (front + p['roll_k'] * 0.5 * (t_ + np.sqrt(t_ * t_ + p['roll_e'] ** 2))) / math.sqrt(1 + p['roll_k'] ** 2)
                    blk = inter_round(inter_round(side, top, 9.0), front, 7.0)
                    f = union_round(f, blk, p.get('r_cheek', max(4.0, p['r_fil'])))   # concave floor-to-wall corner
        elif fam == 'pocket':
            f = self.edge_core(x, u, z, p['P'], 0.0 * x, 1.0 + 0 * x)
        elif fam == 'sloper':
            b = p['b'] * D2R
            kf = p['kf']
            front = (z - (p['P'] + kf * np.minimum(u, 0))) / math.sqrt(1 + kf * kf)
            top = u * math.cos(b) + (z - p['P']) * math.sin(b)
            f = inter_round(front, top, p['R'])
        elif fam == 'pinch':
            return self.pinch_body(x, y, z)
        # underside chamfer
        cb = p['cb']
        bot = (-p['h_low'] + cb * z - u) / math.sqrt(1 + cb * cb)
        f = inter_round(f, bot, p['r_bot'])
        # outline with draft
        fpv = self.fp(x, u)
        fp = fpv + z * math.tan(p['draft'] * D2R)
        f = inter_round(f, fp, p['r_side'])
        # pillow: an elliptic rim of width wr rising to Pe, so no face reads as a flat slab
        wr, Pe = p.get('pillow_w', 0.0), p['P'] + max(p.get('pillow_h', 6.0), 7.5)   # >= 7.5 above the grip: never bends the lip
        if wr > 0:
            qx = np.maximum(wr + fpv, 0.0)
            qz = np.maximum(z, 0.0)
            k0 = np.sqrt((qx / wr) ** 2 + (qz / Pe) ** 2)
            k1 = np.sqrt((qx / wr ** 2) ** 2 + (qz / Pe ** 2) ** 2)
            env = k0 * (k0 - 1) / np.maximum(k1, 1e-9)
            f = inter_round(f, env, 5.0)
        for pl in self.facets:
            f = inter_round(f, P3 @ pl[:3] - pl[3], pl[4])
        if fam == 'pocket':
            f = diff_round(f, self.pocket_cavity(x, u, z), p['r_lip'])
        return f

    def pocket_cavity(self, x, u, z):
        p = self.p
        a = p['a'] * D2R
        floor = -(u * math.cos(a) - (z - p['P']) * math.sin(a))
        roof = u - (p['hp'] + (z - (p['P'] - p['pd'])) * 0.12)
        back = (p['P'] - p['pd']) - z
        side = np.abs(x) - p['wp'] / 2
        c = inter_round(floor, roof, p['r_in'])
        c = inter_round(c, side, p['r_in'])
        return inter_round(c, back, p['r_in'])

    def pinch_body(self, x, y, z):
        p = self.p
        aL, aR = p['aL'] * D2R, p['aR'] * D2R
        hb = p['wb'] / 2
        # gentle arch along the blade and a slight bow so the faces are not flat slabs
        yl_ = np.clip(2 * y / p['L'], -1.2, 1.2)
        if self.theme == 'calligraphy':           # an S-shaped brush stroke
            bow = p.get('bow', 0.0) * np.sin(np.pi * yl_ * 0.9)
        else:
            bow = p.get('bow', 0.0) * (1 - yl_ ** 2)
        xs = x - bow
        faceR = (xs - (hb + z * math.tan(aR))) * math.cos(aR)
        faceL = (-xs - (hb + z * math.tan(aL))) * math.cos(aL)
        Ptop = p['P'] - p.get('arch', 0.0) * yl_ ** 2
        if self.theme == 'skyline':               # tower setbacks along the blade
            for (yc_, dh) in p.get('steps', []):     # setbacks ramp over 20 mm: the thumb wraps the top edge
                Ptop = Ptop - dh * ss(yc_ - 10, yc_ + 10, y)
        elif self.theme == 'limestone':           # wavy, eroded top
            Ptop = Ptop - 2.5 * (0.5 + 0.5 * np.sin(2 * np.pi * y / p.get('wave', 40.0) + p.get('ph', 0.0)))
        top = z - Ptop
        ends = np.abs(y) - p['L'] / 2
        sides = inter_round(inter_round(faceR, faceL, 2.0), ends, p['r_e'])
        f = inter_round(sides, top, p['r_t'])
        if p.get('cap', 0) > 0:                   # thumb catch: a buttress ridge on the +x face, top incut
            ac = p.get('acap', 12.0) * D2R
            yc = p.get('ycap', 0.0)
            xo = hb + p['cap']
            topc = (y - (yc - (xo - xs) * math.tan(ac))) * math.cos(ac)
            ridge = inter_round(inter_round(topc, xs - xo, p['r_t']), (yc - p['tcap']) - y, 4.5)
            ridge = inter_round(ridge, z - (Ptop - 5), 5.0)
            ridge = np.maximum(ridge, hb - 4 - xs)
            f = union_round(f, ridge, p['r_fil'])
        # base flare so the root is not a sharp corner
        for pl in self.facets:
            f = inter_round(f, np.stack([x, y, z], 1) @ pl[:3] - pl[3], pl[4])
        if self.boss is not None:
            bx, by, br_, bh = self.boss
            cyl = np.maximum(np.hypot(x - bx, y - by) - br_, z - bh)
            cyl = inter_round(np.hypot(x - bx, y - by) - br_, z - bh, 6.0)
            f = union_round(f, cyl, 8.0)
        return f

    # ------------------------------------------------------------------ theme relief (shell only)
    def relief(self, P3, gz):
        th = self.theme
        x, y, z = P3[:, 0], P3[:, 1], P3[:, 2]
        mask = ss(1.5, 9.0, gz) * ss(1.0, 4.0, z)          # 0 in the contact zone and at the bed
        if self.boss is not None:
            mask = mask * ss(24, 30, np.hypot(x - self.boss[0], y - self.boss[1]))
        q = self.s['q']
        out = 0.0 * x
        if th == 'limestone':
            lam = q['lam']
            A = min(q['strata'], 0.6, 0.5 * (lam / (2 * np.pi)) ** 2)
            wav = 2.5 * self.noise.fbm(P3 * np.array([1, 0.2, 1]), 30.0, 2)
            out = out + A * np.sin(2 * np.pi * (y + wav) / lam + q['ph'])
            out = out + q['erode'] * self.noise.fbm(P3, 11.0, 3)
            out = out + self.pits(P3)
        elif th == 'skyline':
            u_ = y - self.lip_y(x)
            out = out + self.windows(x, y, z) * ss(-14, -20, u_ - 0 * x) if self.family != 'pinch' else out + self.windows(x, y, z)
        elif th == 'calligraphy':
            ug = q['groove_u']
            uu = y - self.lip_y(x) - ug
            out = out + q['groove'] * np.exp(-(uu / 2.6) ** 2) * ss(-self.half * 0.95, -self.half * 0.6, x) * ss(-self.half * 0.95, -self.half * 0.6, -x)
            out = out + 0.5 * self.noise.fbm(P3, 18.0, 2)
        elif th == 'desertrose':
            out = out + 0.6 * self.noise.fbm(P3, 9.0, 2)
        return out * mask

    def pits(self, P3):
        q = self.s['q']
        sp = q['pit_sp']
        rp = q['pit_r']
        A = q['pit_a']
        cell = np.floor(P3 / sp).astype(np.int64)
        best = np.full(len(P3), 1e9)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = cell + np.array([dx, dy, dz])
                    h = (c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ self.s['seed'] * 2654435761) & 0xFFFFFF
                    keep = (h % 100) < q['pit_keep']
                    jit = np.stack([(h >> 4) % 997, (h >> 8) % 991, (h >> 12) % 983], 1) / 1000.0
                    fpnt = (c + 0.2 + 0.6 * jit) * sp
                    dd = np.linalg.norm(P3 - fpnt, axis=1)
                    dd = np.where(keep, dd, 1e9)
                    best = np.minimum(best, dd)
        t = np.clip(1 - (best / rp) ** 2, 0, 1)
        return A * t * t

    def windows(self, x, y, z):
        q = self.s['q']
        cx, cy = q['win'][0], q['win'][1]
        wx, wy = q['win'][2], q['win'][3]
        A = q['win_a']
        ribs = 0.5 + 0.5 * np.cos(2 * np.pi * x / cx)
        floors = ss(0.6, 1.0, 0.5 + 0.5 * np.cos(2 * np.pi * y / (cy * 2.2)))
        return A * (0.75 * ribs + 0.25 * floors)

    # ------------------------------------------------------------------ grip (contact) zone, negative inside
    def grip_design(self, P3):
        x, y, z = P3[:, 0], P3[:, 1], P3[:, 2]
        p = self.p
        u = y - self.lip_y(x)
        fam = self.family
        if fam == 'edge':
            d = self.depth(x)
            zb = p['P'] - d
            wl = self.half
            a = math.tan(p['a'] * D2R)
            foot = self.t == 'chip'
            if self.t == 'fingeredge':
                wl = self.half + 6.0                  # the wall faces a finger presses on count as contact
            utop = {'chip': 12, 'micro': 14, 'crimp': 16, 'edge': 20, 'undercling': 20, 'rail': 20, 'fingeredge': 20}.get(self.t, 24)
            g1 = np.maximum.reduce([np.abs(x) - wl, slab(u, -d * a - 4, utop), slab(z, zb - 5, p['P'] + 4)])
            g2 = np.maximum.reduce([np.abs(x) - wl, slab(u, -7 if foot else -12, 3), slab(z, p['P'] - 9, p['P'] + 4)])
            return np.minimum(g1, g2)
        if fam == 'pocket':
            g1 = np.maximum.reduce([np.abs(x) - (p['wp'] / 2 + 10), slab(u, -14, p['hp'] + 8),
                                    slab(z, p['P'] - p['pd'] - 3, p['P'] + 4)])
            return g1
        if fam == 'sloper':
            b = math.tan(p['b'] * D2R)
            top = u + (z - p['P']) * b
            return np.maximum.reduce([np.abs(x) - (self.half - 10), slab(top, -14, 6), slab(z, 6, p['P'] + 4)])
        if fam == 'pinch':
            hb = p['wb'] / 2
            yl = p['L'] / 2 - 4
            xr = hb + z * math.tan(p['aR'] * D2R)
            xl = hb + z * math.tan(p['aL'] * D2R)
            gR = np.maximum.reduce([slab(x, xr - 3, xr + p.get('cap', 0) + 25), slab(y, -yl, yl), slab(z, 3, p['P'] + 4)])
            gL = np.maximum.reduce([slab(-x, xl - 3, xl + 25), slab(y, -yl, yl), slab(z, 3, p['P'] + 4)])
            return np.minimum(gR, gL)

    # ------------------------------------------------------------------ public fields (bolt frame)
    def to_design(self, P3):
        Q = P3.copy()
        Q[:, 0] += self.shift[0]
        Q[:, 1] += self.shift[1]
        return Q

    def grip(self, P3):
        return self.grip_design(self.to_design(P3))

    def sdf_nodetail(self, P3):
        return self.body_design(self.to_design(P3))

    def body_field(self, P3):
        """the hold's field in the bolt frame: shape, theme relief and extras, no recesses, no closing under the bed.
        Below the bed it is a straight prism of the section at z = 0.15."""
        P3 = P3.copy()
        P3[:, 2] = np.maximum(P3[:, 2], 0.15)
        Q = self.to_design(P3)

        def field(Q):
            f = self.body_design(Q)
            gz = self.grip_design(Q)
            f = f + self.relief(Q, gz)
            for (c, r, k) in self.extra:      # calligraphy dots
                f = smin(f, np.linalg.norm(Q - np.asarray(c), axis=1) - r, k)
            return f
        if self.p.get('sym'):
            # centre holds: mirror-symmetric about the bolt's vertical line. The mean of the field and its mirror image
            # is smooth across the centre line (taking |x| would leave a crease there)
            Qm = Q.copy(); Qm[:, 0] = -Qm[:, 0]
            return 0.5 * (field(Q) + field(Qm))
        return field(Q)

    def sdf(self, P3):
        zr = P3[:, 2].copy()
        P3 = P3.copy()
        P3[:, 2] = np.maximum(zr, 0.15)       # below the bed: a straight prism of the section at z = 0.15,
                                              # so the trim at z = 0 always cuts one clean wall (nothing above changes)
        f = self.body_field(P3)
        if self.comfort is not None:          # edge-comfort pass: outside edges rounded to the type's minimum
            f = self.comfort(P3, f)
        for q in self.hw:                     # round the rim of every recess, exact walls are cut later
            if q['t'] == 'bolt':
                rr = R.CB_R + 0.25
            else:
                rr = q.get('rh', R.SCREW_HEAD_R) + 0.2 + 0.25
            # the recess in the field stops at the top of the installed head (washer + button head): that is the
            # hole a finger meets on the wall (gap check); the exact pocket and bores are cut later
            zbot = q['zs'] + (R.WASHER_T + R.HEAD_H if q['t'] == 'bolt' else 0.3)
            cyl = np.maximum(np.hypot(P3[:, 0] - q['x'], P3[:, 1] - q['y']) - rr, zbot - P3[:, 2])
            f = diff_round(f, cyl, 3.0 if q['t'] == 'bolt' else 2.5)
        return np.maximum(f, -0.85 - zr)  # close below the bed (trimmed to z = 0 later); -0.85 is never on a 0.3 grid plane

    # ------------------------------------------------------------------ contact patches (design frame)
    def patches(self):
        """where 2.4 kN goes: center, box half-size (x,y,z), force directions, facet normal hint"""
        p = self.p
        c20, s20 = math.cos(R.PULL_OUT_DEG * D2R), math.sin(R.PULL_OUT_DEG * D2R)
        down_out = np.array([0, -c20, s20])
        out = []
        fam = self.family
        if fam == 'edge':
            wl = self.half
            hx = min(40.0, wl)
            zc = p['P'] - min(10.0, p['d'] / 2)
            uc = (zc - p['P']) * math.tan(p['a'] * D2R)
            # sidepulls load one end of the ledge: half of it, but never less than two fingers' width (40 mm), since
            # no hand can pull 2.4 kN through less than that
            sw = min(2 * wl, max(hx, 40.0))
            if self.t == 'chip':
                # a foot loads a foot chip down along the wall (its sole pushes into the ledge, not off the wall):
                # 2.4 kN straight down, and 30 deg to each side
                dset = ([np.array([0.0, -1.0, 0.0])], [np.array([-0.5, -0.866, 0.0])], [np.array([0.5, -0.866, 0.0])])
            else:
                dset = ([down_out], [np.array([-0.70, -0.66, 0.27])], [np.array([0.70, -0.66, 0.27])])
            for xc, hxx, dirs in ((0.0, hx, dset[0]),
                                  (wl - sw * 0.5, sw * 0.5, dset[1]),
                                  (-(wl - sw * 0.5), sw * 0.5, dset[2])):
                yc = uc + float(self.lip_y(np.array([xc]))[0])
                out.append(dict(c=np.array([xc, yc, zc]), half=np.array([hxx, 6.0, min(10.0, p['d'] / 2) + 1]),
                                dirs=[d / np.linalg.norm(d) for d in dirs], n=np.array([0, 1.0, 0])))
        elif fam == 'pocket':
            zc = p['P'] - p['pd'] / 2
            uc = (zc - p['P']) * math.tan(p['a'] * D2R)
            out.append(dict(c=np.array([0, uc, zc]), half=np.array([p['wp'] / 2 - 3, 6.0, p['pd'] / 2]),
                            dirs=[down_out], n=np.array([0, 1.0, 0])))
        elif fam == 'sloper' and self.t == 'smear':
            # a foot stands on the wedge face: it presses into the face with a downward shear of 0.6 (rubber on ASA)
            b = p['b'] * D2R
            n = np.array([0, math.cos(b), math.sin(b)])
            press = -n + 0.6 * np.array([0, -1.0, 0])
            zc = p['P'] * 0.5
            uc = -(zc - p['P']) * math.tan(b)
            uc = min(uc, 24.0)
            zc = p['P'] - uc / math.tan(b)
            out.append(dict(c=np.array([0.0, uc, zc]), half=np.array([min(25.0, self.half), 15.0, 8.0]),
                            dirs=[press / np.linalg.norm(press)], n=n))
        elif fam == 'sloper':
            b = p['b'] * D2R
            zc = p['P'] - p['R'] * 0.6
            uc = -(zc - p['P']) * math.tan(b) - 2
            hx = min(40.0, self.half)
            out.append(dict(c=np.array([0, uc, zc]), half=np.array([hx, 10.0, 12.0]),
                            dirs=[down_out], n=np.array([0, math.cos(b), math.sin(b)])))
            out.append(dict(c=np.array([self.half - 20, uc, zc]), half=np.array([20, 10.0, 12.0]),
                            dirs=[np.array([-0.7, -0.66, 0.27]) / np.linalg.norm([-0.7, -0.66, 0.27])], n=np.array([0, math.cos(b), math.sin(b)])))
        elif fam == 'pinch':
            zc = p['P'] - 12
            hb = p['wb'] / 2
            hy = min(p['L'] / 2 - 15, 40.0)
            xr = hb + zc * math.tan(p['aR'] * D2R)
            xl = -(hb + zc * math.tan(p['aL'] * D2R))
            for yc in (0.0, p['L'] / 2 - 15 - 20):
                out.append(dict(c=np.array([xl, yc, zc]), half=np.array([6.0, hy if yc == 0 else 20.0, 10.0]),
                                dirs=[np.array([c20, 0, s20]), np.array([0.35, -0.9, 0.25]) / np.linalg.norm([0.35, -0.9, 0.25])], n=np.array([-1.0, 0, 0])))
            out.append(dict(c=np.array([xr, 0.0, zc]), half=np.array([6.0, hy, 10.0]),
                            dirs=[np.array([-c20, 0, s20])], n=np.array([1.0, 0, 0])))
        return out

    # ------------------------------------------------------------------ sampling bounds (bolt frame)
    def bounds(self):
        x0, x1, u0, u1 = self.body_box()
        if getattr(self, 'fp', None) is not None:
            fx0, fx1, fu0, fu1 = self.fp_box
            x0, x1 = fx0, fx1
            u0, u1 = max(u0, fu0), min(u1, fu1)
        p = self.p
        amp = 0.0
        if self.family in ('edge', 'pocket', 'sloper'):
            xs = np.linspace(x0, x1, 80)
            amp = float(np.max(np.abs(self.lip_y(xs))))
        top = p['P'] + 6
        if self.family == 'pinch':
            top = p['P'] + 6
        if self.boss is not None:
            x0 = min(x0, self.boss[0] - self.boss[2] - 4); x1 = max(x1, self.boss[0] + self.boss[2] + 4)
            u0 = min(u0, self.boss[1] - self.boss[2] - 4); u1 = max(u1, self.boss[1] + self.boss[2] + 4)
            top = max(top, self.boss[3] + 4)
        if getattr(self, 'fp', None) is not None:
            u0 = min(u0, self.fp_box[2])
        for (c, r, k) in self.extra:
            x0 = min(x0, c[0] - r - 3); x1 = max(x1, c[0] + r - 3); top = max(top, c[2] + r + 3)
        lo = np.array([x0 - 8 - self.shift[0], u0 - amp - 8 - self.shift[1], -1.6])
        hi = np.array([x1 + 8 - self.shift[0], u1 + amp + 8 - self.shift[1], top])
        return lo, hi
