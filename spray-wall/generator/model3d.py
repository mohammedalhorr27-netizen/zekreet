"""3-D model of the whole wall for illustrations. World: x = X (panel width, left->right seen from the
front), y = -u (so the climber stands at negative y), z = height."""
import math, json, random
import design as D
from scene3d import Scene, v_add, v_mul, v_sub
from svgkit import TIMBER, PLY, STEEL, MAT, MAROON, RUBBER

HOLD_COLS = ['#8a1538', '#e8d5b0', '#2a9d8f', '#e9c46a', '#1a0d10', '#f4a261', '#6d597a']
STRUT_OUT, STRUT_IN = '#b23a2e', '#d9735a'

def W3(u, v, X=0.0): return (X, -u, v)
def panel_frame(th):
    t = math.radians(th)
    es = (0, -math.sin(t), math.cos(t)); ed = (0, math.cos(t), math.sin(t)); ex = (1, 0, 0)
    return (0, 0, D.HP), ex, es, ed
def P(fr, X, s, d):
    o, ex, es, ed = fr
    return v_add(o, v_add(v_mul(ex, X), v_add(v_mul(es, s), v_mul(ed, d))))

def side_frame(sc, xc, layer, tile, color=STEEL):
    sc.box(W3(D.RAIL_U1, 0, xc - 50), (1, 0, 0), (0, 1, 0), (0, 0, 1), 100, (D.RAIL_U1 - D.RAIL_U0), 150, color, tile=tile, layer=layer)
    sc.box(W3(D.POST_U + 40, 150, xc - 40), (1, 0, 0), (0, 1, 0), (0, 0, 1), 80, 80, D.G[1] + 60 - 150, color, tile=tile, layer=layer)
    sc.beam(W3(D.POST_U, D.G[1], xc), W3(D.DIAG_FOOT_U, 150, xc), (1, 0, 0), 80, 80, color, tile=tile, layer=layer)

def build(th=30, parts=('base', 'panel', 'struts', 'holds', 'mats'), view='front', yaw=None, pitch=22,
          tile=300, sheets=True, frame=True, highlight=None, mats_op=0.55, panel_parts=None):
    """view 'front' (camera on the climber side, front-left) or 'back' (camera behind, rear-right)."""
    if yaw is None: yaw = -38 if view == 'front' else 145
    sc = Scene(yaw=yaw, pitch=pitch)
    near_left = (view == 'front')
    hl = highlight or set()
    def col(name, c):
        return '#d1495b' if name in hl else c
    LBACK, LMAT, LPLY, LHOLD, LNEAR = 0, 1, 2, 3, 4
    if view == 'back': LBACK, LPLY, LHOLD = 4, 2, 0
    if 'base' in parts:
        for xc in (D.SIDE_X, D.W - D.SIDE_X):
            near = (xc < 0) == near_left
            side_frame(sc, xc, LNEAR if near else (LBACK if view == 'front' else 1), tile, col('side', STEEL))
        sc.box(W3(-20, 195, -100), (1, 0, 0), (0, 1, 0), (0, 0, 1), D.W + 200, 100, 100, col('hinge_beam', STEEL), tile=tile, layer=LMAT if view == 'front' else 1)
        rear_layer = LBACK if view == 'front' else 5
        sc.box(W3(D.POST_U + 40, 2000, -110), (1, 0, 0), (0, 1, 0), (0, 0, 1), D.W + 220, 80, 80, col('rear', STEEL), tile=tile, layer=rear_layer)
        for (x1, z1, x2, z2) in ((-110, 2000, D.W + 110, 300), (D.W + 110, 2000, -110, 300)):
            sc.beam((x1, -(D.POST_U) + 3, z1), (x2, -(D.POST_U) + 3, z2), (0, 1, 0), 50, 6, col('rear', STEEL), tile=tile, layer=rear_layer)
    if 'mats' in parts:
        sc.box(W3(D.RAIL_U1, 0, -95), (1, 0, 0), (0, 1, 0), (0, 0, 1), D.W + 190, D.RAIL_U1 - 10, 280, MAT, tile=700, layer=LMAT, op=mats_op)
    fr = panel_frame(th)
    o, ex, es, ed = fr
    pp = panel_parts or {'ply', 'joists', 'plates', 'strongback'}
    if 'panel' in parts:
        if 'ply' in pp:
            for p in D.PIECES:
                sc.box(P(fr, p['x0'], p['y0'], 0), ex, es, ed, p['w'], p['h'], 18, col(p['name'], PLY), tile=tile if view == 'back' else 99999, layer=LPLY)
        fl = LBACK if view == 'front' else 3
        if 'joists' in pp:
            for x in D.JOIST_X:
                sc.box(P(fr, x - 22.5, 45, 18), ex, es, ed, 45, D.H - 90, 145, col('joists', TIMBER), tile=tile, layer=fl)
        if 'plates' in pp:
            for s0 in (0, D.H - 45):
                sc.box(P(fr, 0, s0, 18), ex, es, ed, D.W, 45, 145, col('plates', TIMBER), tile=tile, layer=fl)
        if 'backers' in pp:
            for b in D.backer_pieces():
                sc.box(P(fr, b['x0'], D.SEAM_Y - 25, 18), ex, es, ed, b['x1'] - b['x0'], 50, 18, col('backers', '#c9a56a'), tile=tile, layer=fl)
        if 'strongback' in pp:
            sc.box(P(fr, -40, D.SB_S - 30, 18 + 145), ex, es, ed, D.W + 80, 60, 120, col('strongback', '#6f7b87'), tile=tile, layer=fl + (1 if view == 'back' else 0))
    if 'holds' in parts and 'panel' in parts:
        place = json.load(open(D.REPO + '/project/board/set01-v8-placement.json'))['place']
        rnd = random.Random(4)
        for hid, c, r, rot in place:
            X = 200 + 200 * c; Y = 200 * r
            w = rnd.choice([70, 90, 110]); h = rnd.choice([50, 70, 90]); dep = rnd.choice([30, 40, 55])
            sc.box(P(fr, X - w / 2, Y - h / 2, -dep), ex, es, ed, w, h, dep, HOLD_COLS[sum(map(ord, hid)) % 7], tile=99999, layer=LHOLD)
    if 'struts' in parts:
        for xs in (D.STRUT_X, D.W - D.STRUT_X):
            near = (xs < 0) == near_left
            L = LNEAR if near else (LBACK if view == 'front' else 1)
            a = D.A(th); A3 = W3(a[0], a[1], xs); G3 = W3(D.G[0], D.G[1], xs)
            d = v_sub(A3, G3); Ln = math.sqrt(sum(c * c for c in d))
            sc.beam(G3, v_add(G3, v_mul(d, 1310 / Ln)), (1, 0, 0), 60, 60, col('struts', STRUT_OUT), tile=tile, layer=L)
            sc.beam(v_add(G3, v_mul(d, 1250 / Ln)), A3, (1, 0, 0), 50, 50, col('struts', STRUT_IN), tile=tile, layer=L)
    return sc
