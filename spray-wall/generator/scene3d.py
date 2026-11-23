"""Minimal shaded 3-D box renderer -> SVG polygons (orthographic, painter's algorithm on tiles)."""
import math
from svgkit import Svg, f

def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def v_norm(a):
    L = math.sqrt(v_dot(a, a)) or 1; return (a[0] / L, a[1] / L, a[2] / L)

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def shade(h, k):
    r, g, b = hexrgb(h)
    if k <= 1: return '#%02x%02x%02x' % tuple(int(c * k) for c in (r, g, b))
    k = k - 1; return '#%02x%02x%02x' % tuple(int(c + (255 - c) * k) for c in (r, g, b))

class Scene:
    def __init__(self, yaw=-35, pitch=28, light=(-0.4, -0.7, 0.9)):
        self.faces = []
        y, p = math.radians(yaw), math.radians(pitch)
        # camera basis: view from direction d (pointing from camera to scene)
        self.right = (math.cos(y), math.sin(y), 0)
        fwd = (-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), -math.sin(p))
        self.fwd = v_norm(fwd)
        self.up = v_norm(v_cross(self.right, self.fwd))
        self.light = v_norm(light)
    def proj(self, P):
        return (v_dot(P, self.right), -v_dot(P, self.up), v_dot(P, self.fwd))
    def box(self, origin, ex, ey, ez, sx, sy, sz, color, edge=None, tile=400, op=1, outline=True, layer=1):
        """box from corner `origin` spanning sx*ex, sy*ey, sz*ez (unit vectors)."""
        ex, ey, ez = v_norm(ex), v_norm(ey), v_norm(ez)
        X, Y, Z = v_mul(ex, sx), v_mul(ey, sy), v_mul(ez, sz)
        o = origin
        faces = [  # (corner, u-vector, v-vector, outward normal)
            (o, Y, Z, v_mul(ex, -1)), (v_add(o, X), Z, Y, ex),
            (o, Z, X, v_mul(ey, -1)), (v_add(o, Y), X, Z, ey),
            (o, X, Y, v_mul(ez, -1)), (v_add(o, Z), Y, X, ez)]
        for c, U, V, n in faces:
            if v_dot(n, self.fwd) >= 0: continue      # back face
            lu, lv = math.sqrt(v_dot(U, U)), math.sqrt(v_dot(V, V))
            nu, nv = max(1, int(lu / tile + 0.999)), max(1, int(lv / tile + 0.999))
            lam = 0.62 + 0.38 * max(0, v_dot(n, self.light)) + 0.08 * (v_dot(n, (0, 0, 1)))
            col = shade(color, lam)
            for i in range(nu):
                for j in range(nv):
                    p0 = v_add(v_add(c, v_mul(U, i / nu)), v_mul(V, j / nv))
                    pts = [p0, v_add(p0, v_mul(U, 1 / nu)), v_add(v_add(p0, v_mul(U, 1 / nu)), v_mul(V, 1 / nv)), v_add(p0, v_mul(V, 1 / nv))]
                    pr = [self.proj(P) for P in pts]
                    depth = sum(q[2] for q in pr) / 4
                    self.faces.append(dict(pts=[(q[0], q[1]) for q in pr], depth=depth, fill=col, edge=edge or shade(color, 0.55), op=op, outline=outline, whole=(nu * nv == 1), layer=layer))
    def beam(self, a, b, up, w, h, color, **kw):
        """rectangular member from point a to b; `w` across (perp. to up), `h` along up."""
        d = v_sub(b, a); L = math.sqrt(v_dot(d, d)); ex = v_norm(d)
        ez = v_norm(v_sub(up, v_mul(ex, v_dot(up, ex)))); ey = v_cross(ez, ex)
        o = v_add(a, v_add(v_mul(ey, -w / 2), v_mul(ez, -h / 2)))
        self.box(o, ex, ey, ez, L, w, h, color, **kw)
    def render(self, svg_w=200, pad=4, stroke=0.12):
        xs = [p[0] for fc in self.faces for p in fc['pts']]; ys = [p[1] for fc in self.faces for p in fc['pts']]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        k = (svg_w - 2 * pad) / (x1 - x0)
        h = (y1 - y0) * k + 2 * pad
        s = Svg(svg_w, h)
        self.k = k; self.ox = x0; self.oy = y0; self.pad = pad
        for fc in sorted(self.faces, key=lambda q: (q['layer'], -q['depth'])):
            pts = [((x - x0) * k + pad, (y - y0) * k + pad) for x, y in fc['pts']]
            c = fc['edge'] if fc['outline'] and fc['whole'] else fc['fill']
            sw = stroke if fc['outline'] and fc['whole'] else 0.05
            s.poly(pts, fill=fc['fill'], c=c, sw=sw, op=fc['op'])
        return s
    def to2d(self, P):
        x, y, _ = self.proj(P); return ((x - self.ox) * self.k + self.pad, (y - self.oy) * self.k + self.pad)
