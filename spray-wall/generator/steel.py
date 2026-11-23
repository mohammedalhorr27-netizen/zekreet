"""Steel parts for the welder + plywood cutting plan + per-piece drilling maps."""
import math
import design as D
from svgkit import *
from d2 import View

def side_frame_elev(k=0.042):
    s = Svg(10, 10, autofit=True, pad=3); v = View(s, k, 0, 0)
    gx, gy = D.G; fx = D.DIAG_FOOT_U
    v.rect(D.RAIL_U0, 0, D.RAIL_U1, 150, fill=STEEL, c=STEEL_DK, sw=0.3)
    v.rect(D.POST_U - 40, 150, D.POST_U + 40, gy + 60, fill=STEEL, c=STEEL_DK, sw=0.3)
    a = math.atan2(150 - gy, fx - gx); nx, ny = -math.sin(a) * 40, math.cos(a) * 40
    v.poly([(gx + nx, gy + ny), (fx + nx, 150 + ny), (fx - nx, 150 - ny), (gx - nx, gy - ny)], fill=STEEL, c=STEEL_DK, sw=0.3)
    # lugs/plates: G lug, hinge-beam plate, cross-beam plate, x-brace lugs, rubber pads
    v.rect(gx - 40, gy - 50, gx + 70, gy + 50, fill='none', c=MAROON, sw=0.35)
    v.circle(gx, gy, r_paper=0.9, fill='#fff', c=INK, sw=0.3)
    v.rect(-130, 150, -10, 300, fill='none', c=MAROON, sw=0.35)          # hinge beam end plate zone
    v.rect(D.POST_U - 40, 1990, D.POST_U + 40, 2090, fill='none', c=MAROON, sw=0.35)
    for uu in (D.RAIL_U0 + 60, 400, 1500, 2600, D.RAIL_U1 - 60):
        v.rect(uu - 50, -10, uu + 50, 0, fill=RUBBER, c='none')
    v.dim((D.RAIL_U0, 0), (D.RAIL_U1, 0), f'{D.RAIL_U1 - D.RAIL_U0}', off=7, size=2.4)
    v.dim((D.RAIL_U0, 0), (D.POST_U, 0), '100', off=3, size=2.0)
    v.dim((D.POST_U, 0), (0, 0), '400', off=3, size=2.0)
    v.dim((0, 0), (fx, 0), f'{fx}', off=3, size=2.0)
    v.dim((D.RAIL_U1 + 120, 0), (D.RAIL_U1 + 120, gy), f'{gy}', off=0, size=2.2)
    v.line((gx, gy), (D.RAIL_U1 + 120, gy), c=FAINT, w=0.15, dash='0.8 0.8')
    v.dim((D.RAIL_U1 + 40, 0), (D.RAIL_U1 + 40, 150), '150', off=0, size=2.0)
    v.line((0, -250), (0, 400), c=MAROON, w=0.2, dash='2 1')
    s.text(*v.p(0, -330), 'hinge line · محور المفصلات', size=2.2, c=MAROON, font=AR)
    s.leader(*v.p(1600, 75), *v.p(1600, 650), '1'); s.leader(*v.p(D.POST_U, 1200), *v.p(-900, 1300), '2')
    s.leader(*v.p(400, 1150), *v.p(900, 1500), '3'); s.leader(*v.p(gx + 30, gy + 30), *v.p(-800, 2350), '4')
    s.leader(*v.p(-70, 230), *v.p(-800, 600), '5'); s.leader(*v.p(D.POST_U, 2040), *v.p(-900, 1900), '6')
    s.leader(*v.p(2600, -5), *v.p(2900, -300), '7')
    return s

def strut_drawing(k=0.06):
    info = D.strut_holes()
    s = Svg(10, 10, autofit=True, pad=3); v = View(s, k, 0, 0)
    # outer: G pin at x=0, tube from 60 to 1370; inner: A pin at x = L (shown at the 0 deg length + gap)
    v.rect(60, -30, 60 + info['outer_len'], 30, fill='#b23a2e', c=INK, sw=0.3)
    v.rect(0, -20, 60, -14, fill=STEEL_DK, c=INK, sw=0.2); v.rect(0, 14, 60, 20, fill=STEEL_DK, c=INK, sw=0.2)
    v.circle(0, 0, r_paper=0.9, fill='#fff', c=INK, sw=0.3)
    v.circle(D.STRUT_A_LOCK, 0, r_paper=0.8, fill='#fff', c=INK, sw=0.3)
    y2 = -150
    L0 = info['L'][40] + 200
    inner_start = L0 - info['inner_end']
    v.rect(inner_start, y2 - 25, L0 - 60, y2 + 25, fill='#d9735a', c=INK, sw=0.3)
    v.rect(L0 - 60, y2 - 20, L0, y2 - 14, fill=STEEL_DK, c=INK, sw=0.2); v.rect(L0 - 60, y2 + 14, L0, y2 + 20, fill=STEEL_DK, c=INK, sw=0.2)
    v.circle(L0, y2, r_paper=0.9, fill='#fff', c=INK, sw=0.3)
    for th, b in info['holes'].items():
        x = L0 - b
        v.circle(x, y2, r_paper=0.8, fill='#fff', c=INK, sw=0.3)
        v.text(x, y2 + 70, f'{th}°', size=2.4, c=MAROON, font=LAT, weight=700)
        v.text(x, y2 - 70, f'{b}', size=1.9, c=SOFT)
    v.dim((0, 40), (D.STRUT_A_LOCK, 40), f'{D.STRUT_A_LOCK}', off=-3, size=2.0)
    v.dim((60, 40), (60 + info['outer_len'], 40), f"{info['outer_len']}", off=-7, size=2.0)
    v.dim((inner_start, y2 + 40), (L0 - 60, y2 + 40), f"{info['inner_len']}", off=6, size=2.0)
    s.text(*v.p(-60, 0), 'G', size=3, anchor='end', font=LAT, weight=700)
    s.text(*v.p(L0 + 60, y2), 'A', size=3, anchor='start', font=LAT, weight=700)
    return s, info

def hinge_beam_drawing(k=0.04):
    s = Svg(10, 10, autofit=True, pad=3); v = View(s, k, 0, 0)
    v.rect(-100, 195, D.W + 100, 295, fill=STEEL, c=STEEL_DK, sw=0.3)
    for xf in (950, 1850):
        v.rect(xf - 50, 0, xf + 50, 195, fill=STEEL, c=STEEL_DK, sw=0.3); v.rect(xf - 75, -10, xf + 75, 0, fill=RUBBER, c='none')
    for xe in (-100, D.W + 100):
        v.rect(xe - 6 if xe > 0 else xe, 150, xe + (0 if xe > 0 else 6), 300, fill=STEEL_DK, c=INK, sw=0.2)
    for hx in D.HINGE_X:
        v.rect(hx - 75, 295, hx + 75, 325, fill=STEEL_DK, c=INK, sw=0.2)
        v.text(hx, 420, f'{hx}', size=2.0, c=SOFT)
    v.dim((-100, 0), (D.W + 100, 0), f'{D.W + 200}', off=6, size=2.2)
    v.dim((0, 0), (950, 0), '950', off=2.6, size=1.9); v.dim((950, 0), (1850, 0), '900', off=2.6, size=1.9)
    s.text(*v.p(D.W / 2, 560), 'X (mm) — hinge centres · مراكز المفصلات', size=2.1, c=SOFT, font=AR)
    return s

def strongback_drawing(k=0.04):
    s = Svg(10, 10, autofit=True, pad=3); v = View(s, k, 0, 0)
    v.rect(-40, 0, D.W + 40, 60, fill='#6f7b87', c=STEEL_DK, sw=0.3)
    for x in D.JOIST_X:
        xx = x - 22.5 - 5 if x > 30 else x + 22.5
        v.rect(xx, -15, xx + 5, 75, fill=STEEL_DK, c=INK, sw=0.2)
        v.text(x, 150, f'{x:g}', size=1.9, c=SOFT)
    for xl in (D.STRUT_X, D.W - D.STRUT_X):
        v.circle(xl, 30, r_paper=0.8, fill='#fff', c=INK, sw=0.3)
    v.rect(D.W / 2 - 30, 60, D.W / 2 + 30, 110, fill=STEEL_DK, c=INK, sw=0.2); v.circle(D.W / 2, 90, r_paper=0.5, fill='#fff', c=INK, sw=0.2)
    v.dim((-40, 0), (D.W + 40, 0), f'{D.W + 80}', off=5, size=2.2)
    v.dim((D.STRUT_X, 0), (D.W - D.STRUT_X, 0), f'{D.W - 2 * D.STRUT_X}', off=9, size=2.2)
    return s

# ---------------- plywood ----------------
def cutting_plan(k=0.03):
    s = Svg(10, 10, autofit=True, pad=3); v = View(s, k, 0, 0)
    gap = 220
    for i, p in enumerate(D.PIECES):
        x0 = i * (1220 + gap)
        v.rect(x0, 0, x0 + 1220, 2440, fill='#f7f2ea', c=FAINT, sw=0.3, dash='1.2 0.8')
        v.rect(x0, 0, x0 + p['w'], p['h'], fill=PLY, c=PLY_EDGE, sw=0.35)
        v.text(x0 + p['w'] / 2, p['h'] / 2 + 120, p['name'], size=5.5, c=MAROON, font=LAT, weight=700)
        v.text(x0 + p['w'] / 2, p['h'] / 2 - 120, f"{p['w']}×{p['h']}", size=2.2, c=MAROON)
        v.text(x0 + 610, -190, f'لوح {i + 1}', size=2.4, c=SOFT, font=AR)
        if i >= 3:   # top pieces: offcut 745 high -> backer strips
            y = p['h'] + 40
            for j in range(3):
                v.rect(x0 + 20, y + j * 70, x0 + 20 + 1180, y + j * 70 + 50, fill='#c9a56a', c=TIMBER_DK, sw=0.2)
            v.text(x0 + 610, y + 330, 'شرائح 50 مم', size=2.0, c=TIMBER_DK, font=AR)
    return s

def piece_map(p, k=0.075, pad_to=None):
    t, e = D.holes_in(p)
    s = Svg(10, 10, autofit=True, pad=2); v = View(s, k, 0, 0)
    W_, H_ = p['w'], p['h']
    v.rect(0, 0, W_, H_, fill=PLY, c=PLY_EDGE, sw=0.35)
    xs = sorted(set(l['x'] - p['x0'] for l in t)); ys = sorted(set(l['ty'] - p['y0'] for l in t))
    for x in xs: v.line((x, -40), (x, H_ + 40), c=FAINT, w=0.12, dash='0.6 0.6')
    for y in ys: v.line((-40, y), (W_ + 40, y), c=FAINT, w=0.12, dash='0.6 0.6')
    for l in t: v.circle(l['x'] - p['x0'], l['ty'] - p['y0'], r_paper=6.5 * k * 1.3, fill='#fff', c=TNUT, sw=0.22)
    for l in e:
        lx, ly = l['x'] - p['x0'], l['ly'] - p['y0']
        v.circle(lx, ly, r_paper=6.5 * k, fill=LED, c='none')
        if l['d'] != 60:
            v.text(lx + 22, ly - 2, str(l['d']), size=1.55, c=LED, anchor='start', weight=600)
    for x in xs: v.text(x, -95, f'{x:g}', size=1.7, c=SOFT, rot=-90)
    for y in ys: v.text(-30, y, f'{y:g}', size=1.7, c=SOFT, anchor='end')
    v.text(W_ / 2, H_ + 120, p['name'], size=5, c=MAROON, font=LAT, weight=700)
    v.text(W_ / 2, H_ + 60, f"{W_} × {H_}", size=2.2, c=MAROON)
    if pad_to: s._bb(*v.p(W_ / 2, pad_to + 160))
    return s, len(t), len(e)
