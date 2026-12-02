"""Signed-distance modelling kernel (numpy).

Convention: negative inside, positive outside, units = mm.
Every function takes points P of shape (N, 3) and returns (N,) distances,
so shapes compose as plain Python closures.  Blends use the exact
circular fillets from hg_sdf (Mercury) so a radius parameter is a real
fillet radius in mm, not a fudge factor.
"""
import numpy as np

# ---------------------------------------------------------------- blends
def union_round(a, b, r):
    """Union with a concave fillet of radius r."""
    if r <= 0:
        return np.minimum(a, b)
    ua = np.maximum(r - a, 0.0)
    ub = np.maximum(r - b, 0.0)
    return np.maximum(r, np.minimum(a, b)) - np.sqrt(ua * ua + ub * ub)


def inter_round(a, b, r):
    """Intersection with a convex round-over of radius r."""
    if r <= 0:
        return np.maximum(a, b)
    ua = np.maximum(r + a, 0.0)
    ub = np.maximum(r + b, 0.0)
    return np.minimum(-r, np.maximum(a, b)) + np.sqrt(ua * ua + ub * ub)


def diff_round(a, b, r):
    """a minus b; the new convex edge is rounded with radius r."""
    return inter_round(a, -b, r)


def smin(a, b, k):
    """Polynomial smooth-min (organic melt between masses)."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


# ------------------------------------------------------------ primitives
def ellipsoid(P, c, r):
    """Approximate (bound-corrected) ellipsoid distance, iq's formula."""
    q = (P - np.asarray(c)) / np.asarray(r)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def capsule(P, a, b, r):
    a = np.asarray(a, float); b = np.asarray(b, float)
    pa = P - a; ba = b - a
    h = np.clip(pa @ ba / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - (r if np.isscalar(r) else r)


def round_box(P, c, half, r, R=None):
    """Rounded box centred at c with half-size `half`, rotation matrix R
    (world->local applied as P @ R)."""
    q = P - np.asarray(c)
    if R is not None:
        q = q @ R
    q = np.abs(q) - (np.asarray(half) - r)
    out = np.linalg.norm(np.maximum(q, 0.0), axis=1)
    inn = np.minimum(np.max(q, axis=1), 0.0)
    return out + inn - r


def plane(P, n, d):
    """Half-space n.p <= d (n is normalised)."""
    n = np.asarray(n, float)
    n = n / np.linalg.norm(n)
    return P @ n - d


def cyl_z(P, cx, cy, r):
    return np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r


def rot(ax, ay, az):
    """Rotation matrix (applied to local->world as R @ v)."""
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


# --------------------------------------------------------------- 2-D sdf
class Poly2D:
    """Exact signed distance to a closed 2-D polygon (neg inside),
    evaluated in vectorised chunks."""

    def __init__(self, pts):
        p = np.asarray(pts, float)
        self.a = p
        self.b = np.roll(p, -1, axis=0)
        self.e = self.b - self.a
        self.ee = np.maximum((self.e ** 2).sum(1), 1e-12)

    def __call__(self, x, y):
        out = np.empty_like(x)
        n = x.size
        step = max(1, 4_000_000 // len(self.a))
        for s in range(0, n, step):
            X = x[s:s + step, None]; Y = y[s:s + step, None]
            ax, ay = self.a[None, :, 0], self.a[None, :, 1]
            ex, ey = self.e[None, :, 0], self.e[None, :, 1]
            t = np.clip(((X - ax) * ex + (Y - ay) * ey) / self.ee[None], 0, 1)
            dx = X - ax - ex * t; dy = Y - ay - ey * t
            d = np.sqrt((dx * dx + dy * dy).min(1))
            by = self.b[None, :, 1]
            cond = (ay > Y) != (by > Y)
            xi = ax + (Y - ay) / np.where(by - ay == 0, 1e-12, by - ay) * ex
            inside = (cond & (X < xi)).sum(1) % 2 == 1
            out[s:s + step] = np.where(inside, -d, d)
        return out


# ----------------------------------------------------------------- noise
class Noise3:
    """Smooth value-noise fbm, seeded, C2 (quintic) so it never creates
    creases.  Used only for low-amplitude sculpted variation."""

    def __init__(self, seed, n=64):
        rng = np.random.default_rng(seed)
        self.n = n
        self.t = rng.random((n, n, n)).astype(np.float64) * 2 - 1

    def _v(self, P):
        n = self.n
        f = np.floor(P)
        i = f.astype(np.int64)
        u = P - f
        u = u * u * u * (u * (u * 6 - 15) + 10)
        out = 0
        for dx in (0, 1):
            wx = u[:, 0] if dx else 1 - u[:, 0]
            for dy in (0, 1):
                wy = u[:, 1] if dy else 1 - u[:, 1]
                for dz in (0, 1):
                    wz = u[:, 2] if dz else 1 - u[:, 2]
                    out = out + wx * wy * wz * self.t[(i[:, 0] + dx) % n, (i[:, 1] + dy) % n, (i[:, 2] + dz) % n]
        return out

    def fbm(self, P, scale, octaves=3):
        amp, tot, s = 1.0, 0.0, 1.0 / scale
        res = 0
        for o in range(octaves):
            res = res + amp * self._v(P * s + 17.3 * o)
            tot += amp; amp *= 0.5; s *= 2.03
        return res / tot


def inter_ellip(a, b, ra, rb):
    """intersection of two half-spaces with an elliptical fillet: it leaves surface b (a = 0 side) ra from the
    corner and surface a rb from the corner; smallest radius min(ra, rb)^2 / max(ra, rb)"""
    A = a / ra
    B = b / rb
    u = np.maximum(1.0 + A, 0.0)
    v = np.maximum(1.0 + B, 0.0)
    g = np.minimum(-1.0, np.maximum(A, B)) + np.sqrt(u * u + v * v)
    return g * min(ra, rb)
