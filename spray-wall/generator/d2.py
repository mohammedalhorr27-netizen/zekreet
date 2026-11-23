"""2-D drawings (paper mm). World->paper mapping via View."""
import math
import design as D
from svgkit import *

class View:
    def __init__(self, svg, k, ox, oy, flip=True, mirror=False):
        self.s, self.k, self.ox, self.oy, self.flip, self.mirror = svg, k, ox, oy, flip, mirror
    def p(self, x, y):
        px = self.ox - x * self.k if self.mirror else self.ox + x * self.k
        return (px, self.oy - y * self.k if self.flip else self.oy + y * self.k)
    def pts(self, pts): return [self.p(*q) for q in pts]
    def poly(self, pts, **kw): return self.s.poly(self.pts(pts), **kw)
    def line(self, a, b, **kw): return self.s.line(*self.p(*a), *self.p(*b), **kw)
    def rect(self, x0, y0, x1, y1, **kw):
        return self.s.poly(self.pts([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), **kw)
    def circle(self, x, y, r_world=None, r_paper=None, **kw):
        cx, cy = self.p(x, y); return self.s.circle(cx, cy, r_paper if r_paper is not None else r_world * self.k, **kw)
    def text(self, x, y, s, **kw):
        cx, cy = self.p(x, y); return self.s.text(cx, cy, s, **kw)
    def dim(self, a, b, label, off=6, **kw):
        # off in paper mm; with flip, "left" of a->b in paper coordinates
        pa, pb = self.p(*a), self.p(*b); return self.s.dim(*pa, *pb, label, off=off, **kw)
    def tag(self, x, y, n, **kw):
        cx, cy = self.p(x, y); return self.s.tag(cx, cy, n, **kw)
    def leader(self, a, b_paper_offset, n, **kw):
        x1, y1 = self.p(*a); return self.s.leader(x1, y1, x1 + b_paper_offset[0], y1 + b_paper_offset[1], n, **kw)

def panel_poly(th, s0, s1, d0, d1):
    return [D.back(s0, d0, th), D.back(s1, d0, th), D.back(s1, d1, th), D.back(s0, d1, th)]

def ground(v, u0, u1, k):
    v.line((u0, 0), (u1, 0), c=INK, w=0.45)
    x0, y0 = v.p(u0, 0); x1, _ = v.p(u1, 0)
    n = int((x1 - x0) / 2.2)
    for i in range(n):
        xa = x0 + i * 2.2
        v.s.line(xa, y0, xa - 1.6, y0 + 1.6, c=GROUND, w=0.18)

# ------------------------------------------------------------------ side view
def side_view(th, k=0.04, dims=True, mats=True, show_hoist=False, small=False, ghost=None, label=True, tags=False, hoist_only=False, wall=False):
    u0, u1 = -1000, (4250 if th >= 30 else 3700)
    if th > 45: u1 = 4600
    vmax = 4450 if th < 45 else 2500
    W_ = (u1 - u0) * k + 6; H_ = vmax * k + 16
    s = Svg(W_, H_)
    v = View(s, k, 3 - u0 * k, H_ - 11)
    ground(v, u0 + 60, u1 - 60, k)
    if wall:
        v.rect(-1000, 0, -880, 3000, fill='#e7e1d8', c=FAINT, sw=0.2)
    for g in (ghost or []):
        v.poly(panel_poly(g, 0, D.H, 0, 163), fill='none', c=FAINT, sw=0.22, dash='1.2 1')
    if mats:
        v.rect(0, 0, D.RAIL_U1, 280, fill='#cdd6dc', c='#8a9ba6', sw=0.22)
    # panel
    v.poly(panel_poly(th, 0, D.H, 18, 163), fill=TIMBER, c=TIMBER_DK, sw=0.25)
    v.poly(panel_poly(th, 0, D.H, 0, 18), fill=PLY, c=PLY_EDGE, sw=0.3)
    v.poly(panel_poly(th, D.SB_S - 30, D.SB_S + 30, 163, 283), fill='#6f7b87', c=STEEL_DK, sw=0.3)
    v.rect(-120, 195, -20, 295, fill=STEEL_DK, c=STEEL_DK, sw=0.3)
    v.circle(0, D.HP, 15, fill=STEEL_DK, c=INK, sw=0.2)
    # steel side frame (near side, drawn in front)
    op = 0.92
    v.rect(D.RAIL_U0, 0, D.RAIL_U1, 150, fill=STEEL, c=STEEL_DK, sw=0.3, op=op)
    v.rect(D.POST_U - 40, 150, D.POST_U + 40, D.G[1] + 60, fill=STEEL, c=STEEL_DK, sw=0.3, op=op)
    gx, gy = D.G; fx = D.DIAG_FOOT_U
    a = math.atan2(150 - gy, fx - gx); nx, ny = -math.sin(a) * 40, math.cos(a) * 40
    v.poly([(gx + nx, gy + ny), (fx + nx, 150 + ny), (fx - nx, 150 - ny), (gx - nx, gy - ny)], fill=STEEL, c=STEEL_DK, sw=0.3, op=op)
    v.rect(D.POST_U - 40, 2000, D.POST_U + 40, 2080, fill=STEEL_DK, c=STEEL_DK, sw=0.3)
    # strut
    A = D.A(th) if th <= 40 else None
    G = D.G
    if A and not hoist_only:
        L = math.hypot(A[0] - G[0], A[1] - G[1]); e = ((A[0] - G[0]) / L, (A[1] - G[1]) / L)
        mid = (G[0] + e[0] * 1310, G[1] + e[1] * 1310)
        v.line(G, mid, c='#b23a2e', w=60 * k + 0.5)
        v.line((G[0] + e[0] * 1250, G[1] + e[1] * 1250), A, c='#d9735a', w=50 * k + 0.35)
        v.circle(*A, r_paper=0.8 + k * 6, fill='#fff', c=INK, sw=0.3)
    v.circle(*G, r_paper=0.8 + k * 6, fill='#fff', c=INK, sw=0.3)
    if show_hoist or hoist_only:
        Ah = D.back(D.SB_S, 283, th)
        v.line((D.POST_U, 2080), Ah, c=MAROON, w=0.45, dash='1.6 1')
    if label:
        v.text(u0 + 120, vmax - 260, f'{th}°', size=5 if not small else 9, font=LAT, weight=700, c=MAROON, anchor='start')
    if dims and th <= 40:
        ft = D.face(D.H, th); tb = D.back(D.H, 163, th)
        hi = max(ft[1], tb[1]); tx = tb[0] if tb[1] >= ft[1] else ft[0]
        fs = 2.4 if not small else 6.5
        v.dim((u1 - 180, 0), (u1 - 180, hi), f'{round(hi)}', off=0, size=fs)
        v.line((tx, hi), (u1 - 180, hi), c=FAINT, w=0.18, dash='0.8 0.8')
        if th > 0:
            v.dim((0, -230), (ft[0], -230), f'{round(ft[0])}', off=0, size=fs)
            v.line((ft[0], ft[1]), (ft[0], -230), c=FAINT, w=0.18, dash='0.8 0.8')
            v.line((0, D.HP), (0, -230), c=FAINT, w=0.18, dash='0.8 0.8')
        if A and not small:
            L = math.hypot(A[0] - G[0], A[1] - G[1])
            v.dim(G, A, f'{round(L)}', off=-3.4 if th > 5 else 3.4, size=2.2, c='#b23a2e')
    return s, v

# ------------------------------------------------------------------ front view of the panel (face)
def front_panel(k=0.05, holes=True, leds=True, pieces=True, joists=True, dims=True, labels=True, seam_detail=False):
    W_ = D.W * k + 36; H_ = D.H * k + 26
    s = Svg(W_, H_)
    v = View(s, k, 18, H_ - 16)
    for p in D.PIECES:
        v.rect(p['x0'], p['y0'], p['x1'], p['y1'], fill=PLY, c=PLY_EDGE, sw=0.35)
        if labels and pieces:
            cx, cy = (p['x0'] + p['x1']) / 2, (p['y0'] + p['y1']) / 2
            v.text(cx, cy, p['name'], size=7, c=MAROON, font=LAT, weight=700, op=0.85)
            v.text(cx, cy - 210, f"{p['w']} × {p['h']}", size=2.6, c=MAROON)
    if joists:
        for x in D.JOIST_X:
            v.rect(x - 22.5, 0, x + 22.5, D.H, fill='none', c=TIMBER_DK, sw=0.25, dash='1.2 0.8')
        v.rect(0, 0, D.W, 45, fill='none', c=TIMBER_DK, sw=0.25, dash='1.2 0.8')
        v.rect(0, D.H - 45, D.W, D.H, fill='none', c=TIMBER_DK, sw=0.25, dash='1.2 0.8')
        v.rect(-40, D.SB_S - 30, D.W + 40, D.SB_S + 30, fill='none', c=STEEL_DK, sw=0.3, dash='2 1')
    if holes:
        for l in D.LEDS:
            v.circle(l['x'], l['ty'], r_paper=max(0.45, 6.5 * k * 1.6), fill='#fff', c=TNUT, sw=0.18)
    if leds:
        for l in D.LEDS:
            v.circle(l['x'], l['ly'], r_paper=max(0.35, 6.5 * k), fill=LED, c='none')
    if dims:
        v.dim((0, 0), (D.W, 0), f'{D.W}', off=10, size=2.6)
        v.dim((0, 0), (0, D.H), f'{D.H}', off=-13, size=2.6)
        v.dim((0, 0), (850, 0), '850', off=4.5, size=2.2)
        v.dim((850, 0), (1950, 0), '1100', off=4.5, size=2.2)
        v.dim((1950, 0), (2800, 0), '850', off=4.5, size=2.2)
        v.dim((D.W, 0), (D.W, D.SEAM_Y), f'{D.SEAM_Y}', off=5, size=2.2)
        v.dim((D.W, D.SEAM_Y), (D.W, D.H), f'{D.H - D.SEAM_Y}', off=5, size=2.2)
    return s, v

# ------------------------------------------------------------------ plan (top view)
def plan_view(k=0.03, th_outline=(0, 40), mats=True, dims=True, fall=False):
    x0, x1 = -500, D.W + 500; y0, y1 = -800, 4300
    W_ = (x1 - x0) * k + 8; H_ = (y1 - y0) * k + 8
    s = Svg(W_, H_)
    # paper: X to the right, u downward (front of the wall at the bottom)
    v = View(s, k, 4 - x0 * k, 4 - y0 * k, flip=False)
    if mats:
        v.rect(-95, 0, D.W + 95, D.RAIL_U1, fill='#cdd6dc', c='#8a9ba6', sw=0.25)
    if fall:
        v.rect(-95, 0, D.W + 95, 3200, fill='none', c=MAROON, sw=0.35, dash='2 1')
    for xc in (D.SIDE_X, D.W - D.SIDE_X):
        v.rect(xc - 50, D.RAIL_U0, xc + 50, D.RAIL_U1, fill=STEEL, c=STEEL_DK, sw=0.3)
        v.rect(xc - 40, D.POST_U - 40, xc + 40, D.POST_U + 40, fill=STEEL_DK, c=STEEL_DK, sw=0.3)
        v.rect(xc - 40, D.POST_U, xc + 40, D.DIAG_FOOT_U, fill='none', c=STEEL_DK, sw=0.25, dash='1 0.6')
    v.rect(-110, D.POST_U - 40, D.W + 110, D.POST_U + 40, fill=STEEL, c=STEEL_DK, sw=0.3)
    v.rect(-100, -120, D.W + 100, -20, fill=STEEL, c=STEEL_DK, sw=0.3)
    for th in th_outline:
        ft = D.face(D.H, th)[0]; bk = D.back(0, 163, th)[0]
        top_bk = D.back(D.H, 283, th)[0]
        v.rect(0, min(bk, -163), D.W, max(ft, 0), fill='none', c=TIMBER_DK, sw=0.3, dash='2 1')
        v.text(D.W / 2, max(ft, 0) - 120, f'{th}°', size=2.6, c=TIMBER_DK, font=LAT, weight=700)
    for xs in (D.STRUT_X, D.W - D.STRUT_X):
        v.line((xs, D.G[0]), (xs, D.A(40)[0]), c='#b23a2e', w=0.9)
    if dims:
        v.dim((-200, D.RAIL_U1), (D.W + 200, D.RAIL_U1), f'{D.W + 400}', off=7, size=2.4)
        v.dim((D.W + 200, D.RAIL_U0), (D.W + 200, D.RAIL_U1), f'{D.RAIL_U1 - D.RAIL_U0}', off=7, size=2.4)
        v.dim((0, -800), (D.W, -800), f'{D.W}', off=-3, size=2.2)
    return s, v

# ------------------------------------------------------------------ back view of the frame
def back_frame(k=0.05, callouts=True, dims=True, leds=False):
    W_ = D.W * k + 40; H_ = D.H * k + 34
    s = Svg(W_, H_)
    # seen from behind: X is mirrored (column A on the right)
    ox = 20 + D.W * k
    v = View(s, k, ox, H_ - 18, mirror=True)
    v.rect(0, 0, D.W, D.H, fill=PLY, c=PLY_EDGE, sw=0.3)
    if leds:
        for l in D.LEDS:
            v.circle(l['x'], l['ty'], r_paper=0.45, fill='#fff', c=TNUT, sw=0.12)
            v.circle(l['x'], l['ly'], r_paper=0.35, fill=LED, c='none')
    for b in D.backer_pieces():
        v.rect(b['x0'], D.SEAM_Y - 25, b['x1'], D.SEAM_Y + 25, fill='#c9a56a', c=TIMBER_DK, sw=0.25)
        for (x, y) in b['leds']:
            v.rect(x - 10, D.SEAM_Y - 25, x + 10, D.SEAM_Y - 5, fill=PLY, c=TIMBER_DK, sw=0.2)
    for x in D.JOIST_X:
        v.rect(x - 22.5, 45, x + 22.5, D.H - 45, fill=TIMBER, c=TIMBER_DK, sw=0.3)
    v.rect(0, 0, D.W, 45, fill=TIMBER, c=TIMBER_DK, sw=0.3)
    v.rect(0, D.H - 45, D.W, D.H, fill=TIMBER, c=TIMBER_DK, sw=0.3)
    # cable holes through inner joists
    for x in D.JOIST_X[1:-1]:
        for y in (100, D.H - 90):
            v.circle(x, y, r_paper=0.7, fill='#fff', c=INK, sw=0.2)
    # strongback + cleats + lugs
    v.rect(-40, D.SB_S - 30, D.W + 40, D.SB_S + 30, fill='#6f7b87', c=STEEL_DK, sw=0.3)
    for x in D.JOIST_X:
        v.rect(x - 22.5 - 6, D.SB_S - 30, x - 22.5, D.SB_S + 30, fill=STEEL_DK, c='none')
    for xl in (D.STRUT_X, D.W - D.STRUT_X):
        v.circle(xl, D.SB_S, r_paper=1.0, fill='#fff', c=INK, sw=0.3)
    # hinge leaves (under the bottom plate) and controller box
    for hx in D.HINGE_X:
        v.rect(hx - 75, -18, hx + 75, 0, fill=STEEL_DK, c=STEEL_DK, sw=0.2)
    v.rect(1275, 300, 1525, 500, fill='#3d3d3d', c=INK, sw=0.3)
    if dims:
        prev = 0
        for x in [0] + D.JOIST_X[1:-1] + [D.W]:
            pass
        xs = [0] + D.JOIST_X[1:-1] + [D.W]
        for a_, b_ in zip(xs, xs[1:]):
            v.dim((a_, D.H), (b_, D.H), f'{round(b_ - a_)}', off=4.5, size=2.0)
        v.dim((0, D.H), (D.W, D.H), f'{D.W}', off=9.5, size=2.4)
        v.dim((D.W, 0), (D.W, D.SB_S), f'{D.SB_S}', off=-5, size=2.2)
        v.dim((D.W, 0), (D.W, D.SEAM_Y), f'{D.SEAM_Y}', off=-10.5, size=2.2)
        v.dim((0, 0), (0, D.H), f'{D.H}', off=6, size=2.2)
    return s, v
