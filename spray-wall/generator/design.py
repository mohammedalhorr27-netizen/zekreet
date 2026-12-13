"""Zekreet Board spray wall v2 (2.80 x 3.95 m, 0-40 deg) - single source of truth.
Units: mm unless noted.  Side view: u = horizontal distance in front of the hinge axis
(toward the climber), v = height above the ground.  Front view: X from the panel's left edge
(seen from the front), Y up the panel face from its bottom edge.
"""
import math, csv, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('ZEKREET_REPO', os.path.join(HERE, '..', '..', 'repo'))  # this bundle's repo/ folder

# ---------------- panel ----------------
W, H = 2800, 3950            # face
PLY = 18
JOIST_B, JOIST_D = 45, 145   # joist width (along X) x depth (behind ply)
PLATE_T = 45                 # top/bottom plate thickness along Y
JOIST_X = [22.5, 450, 850, 1250, 1550, 1950, 2350, 2777.5]   # centre lines
SEAM_X = [850, 1950]
SHEET_COLS = [(0, 850), (850, 1950), (1950, 2800)]
SB_S = 3500                  # steel strongback centre, along the face from the bottom
SB = dict(h=120, b=60, t=4)  # RHS 120x60x4, 120 deep behind the joists
SB_D = PLY + JOIST_D + SB['h'] / 2      # depth of strut pin behind the face = 223
HP = 310                     # hinge axis height (at the face plane, bottom edge)
ANGLES = [0, 10, 20, 30, 40]

# ---------------- steel base ----------------
G = (-400, 2200)             # strut top pin on each rear post (u, v)
POST_U = -400
RAIL_U0, RAIL_U1 = -500, 3200   # side rail ends
DIAG_FOOT_U = 1200
SIDE_X = -150                # side frame centre plane (left); right = W + 150
STRUT_X = -50                # strut plane (left); right = W + 50
HINGE_X = [150, 650, 1150, 1650, 2150, 2650]
HB = dict(h=100, b=100, t=5) # hinge beam RHS
HB_TOP = HP - 15             # beam top (barrel radius 15)

def face(s, th):
    t = math.radians(th); return (s * math.sin(t), HP + s * math.cos(t))
def back(s, d, th):
    t = math.radians(th); u, v = face(s, th); return (u - d * math.cos(t), v + d * math.sin(t))
def A(th): return back(SB_S, SB_D, th)

def strut_len(th):
    a = A(th); return math.hypot(a[0] - G[0], a[1] - G[1])

# ---------------- grid / LEDs (from the app's drill map) ----------------
def load_leds():
    path = os.path.join(REPO, 'project/board/set01-v8-led-drill-map.csv')
    if not os.path.exists(path):   # in this repo the current map is the app's (v10: 85 mm below every T-nut)
        path = os.path.join(HERE, '..', '..', 'app', 'tools', 'holds', 'led-drill-map.csv')
    rows = list(csv.DictReader(open(path)))
    out = []
    for r in rows:
        x = int(r['led_x_mm_from_left']); ly = int(r['led_y_mm_from_bottom']); d = int(r['mm_below_tnut'])
        out.append(dict(n=int(r['led_number']), s=int(r['string']), hole=r['hole'], grid=r['grid'],
                        x=x, ty=ly + d, ly=ly, d=d, hold=r['hold_id'], feed=r['power_feed_here'] == 'yes'))
    return out
LEDS = load_leds()
assert len(LEDS) == 463

def seam_conflicts(ys, half=25, led_r=6.5):
    hits = [l for l in LEDS if abs(l['ly'] - ys) <= half + led_r + 2]
    tn = [l for l in LEDS if abs(l['ty'] - ys) <= half + 12.5 + 2]
    return hits, tn

def choose_seam():
    best = None
    for ys in range(1550, 2400, 100):
        hits, tn = seam_conflicts(ys)
        key = (len(tn), len(hits), abs(ys - 2350))
        if best is None or key < best[0]: best = (key, ys, hits)
    return best[1]
BACKER_HALF = 25
SEAM_Y = 2255   # 45 mm below the offset row at 2300: clear of every T-nut and LED (see seam_conflicts)

# ---------------- weights (kg) ----------------
RHO_PLY, RHO_TIM = 600, 520
def weights():
    w = {}
    w['plywood'] = W * H * PLY * 1e-9 * RHO_PLY
    jl = H - 2 * PLATE_T
    w['joists'] = len(JOIST_X) * jl * JOIST_B * JOIST_D * 1e-9 * RHO_TIM
    w['plates'] = 2 * W * PLATE_T * JOIST_D * 1e-9 * RHO_TIM
    w['backers'] = 0.06 * 2.8 * 0.018 * RHO_PLY
    w['strongback'] = 2.86 * 10.1 + 8 * 0.8 + 2 * 1.5
    w['tnuts_bolts'] = 463 * 0.02 + 180 * 0.06
    w['holds'] = 22
    w['leds_box'] = 10
    w['hinge_plates'] = 6 * 1.3
    return w
WT = weights(); PANEL_KG = sum(WT.values())
CG_S = 1990; CG_D = 120      # panel centre of gravity (approx.)

# ---------------- statics ----------------
g = 9.81e-3   # kN per kg
CASES = {
  'LC1': dict(name='normal use: one 100 kg climber, x1.5 dynamic, at the top holds', loads=[(3800, 1.5)]),
  'LC2': dict(name='overload: two 100 kg climbers, x2 dynamic, both at the top on one side', loads=[(3800, 4.0)]),
}
def panel_moment(th, case, side_share_climb=1.0):
    """moment about the hinge (kN*m, forward-tipping positive) for ONE side frame:
    half the panel weight + side_share_climb of the climber loads"""
    Wp = PANEL_KG * g
    cg = back(CG_S, CG_D, th)
    m = 0.5 * Wp * cg[0] / 1000
    vtot = 0.5 * Wp
    for s, P in CASES[case]['loads']:
        u = max(face(s, th)[0], 350)
        m += side_share_climb * P * u / 1000; vtot += side_share_climb * P
    return m, vtot

def strut_force(th, case, share=1.0):
    m, vtot = panel_moment(th, case, share)
    a = A(th); dx, dy = G[0] - a[0], G[1] - a[1]; L = math.hypot(dx, dy); ex, ey = dx / L, dy / L
    # tension T pulls the panel at A toward G; its moment about the hinge (0,HP), forward-tipping positive
    rx, ry = a[0], a[1] - HP
    mT = (rx * ey - ry * ex) / 1000   # cross(r, e): ccw positive; forward tipping = clockwise = negative ccw
    # forward-tipping positive convention: gravity moment +m (clockwise). T gives ccw moment cross(r,e)*T.
    T = m / mT
    return T, (ex, ey), L, mT, vtot

def side_frame(th, case, share=1.0):
    """forces in one steel side frame (pin-jointed triangle R-G-F on the rail), rail on two supports"""
    T, (ex, ey), L, arm, vtot = strut_force(th, case, share)
    Fg = (-T * ex, -T * ey)          # force of the strut ON the frame at G (pulls toward A)
    R = (POST_U, 0.0); Gp = G; F = (DIAG_FOOT_U, 0.0)
    eF = ((F[0] - Gp[0]), (F[1] - Gp[1])); lF = math.hypot(*eF); eF = (eF[0] / lF, eF[1] / lF)
    eR = (0.0, -1.0)
    # equilibrium at G: Fg + N_F*eF + N_R*eR = 0  (N = tension, force on joint along member away... use member pulling joint toward other end)
    # member tension N pulls joint G toward the other end: force = N * e
    det = eF[0] * eR[1] - eF[1] * eR[0]
    NF = (-Fg[0] * eR[1] + Fg[1] * eR[0]) / det
    NR = (-eF[0] * Fg[1] + eF[1] * Fg[0]) / det
    # loads on the rail (kN, down positive) at u positions, from the members and the hinge
    Wp = PANEL_KG * g
    hinge_v = vtot - T * ey * (-1)  # panel vertical equilibrium: hinge up = vtot + (strut pulls panel down: T*ey<0 when G below A)
    # strut force on panel = T*(ex,ey) (toward G).  Panel: hinge reaction Rh + T*e - loads = 0
    Rh_v = vtot - T * ey
    Rh_u = -T * ex
    pts = [(R[0], +NR * 1.0),           # post tension pulls rail at R up -> down-load = -NR... handled below
           ]
    # member forces on the rail: member tension N pulls rail point toward G (up) -> downward load = -N*|vertical comp|
    loads = [(R[0], -NR * (Gp[1] - R[1]) / math.hypot(Gp[0]-R[0], Gp[1]-R[1])),
             (F[0], -NF * (Gp[1] - F[1]) / lF),
             (0.0, Rh_v), (-0.0, 0)]
    steel_side_kN = 120 * g
    loads.append((800.0, steel_side_kN))
    # supports at rail ends
    u0, u1 = RAIL_U0, RAIL_U1
    Pt = sum(p for _, p in loads); Mt = sum(p * (u - u0) for u, p in loads)
    R1 = Mt / (u1 - u0); R0 = Pt - R1
    # bending moment diagram along the rail
    def M_at(x):
        m = R0 * (x - u0)
        for u, p in loads:
            if u < x: m -= p * (x - u)
        return m / 1000
    xs = [u0 + i * (u1 - u0) / 400 for i in range(401)]
    Mmax = max(xs, key=lambda x: abs(M_at(x)))
    return dict(T=T, L=L, arm=arm, NF=NF, NR=NR, R0=R0, R1=R1, Mmax=M_at(Mmax), at=Mmax, Rh=(Rh_u, Rh_v))

def summary():
    out = {}
    for th in ANGLES:
        a = A(th); top_face = face(H, th); top_back = back(H, PLY + JOIST_D, th)
        out[th] = dict(strut=round(strut_len(th)), A=(round(a[0]), round(a[1])),
                       top_h=round(max(top_face[1], top_back[1])), overhang=round(top_face[0]),
                       lc1=side_frame(th, 'LC1'), lc2=side_frame(th, 'LC2'))
    return out

if __name__ == '__main__':
    print('panel kg', round(PANEL_KG), {k: round(v, 1) for k, v in WT.items()})
    print('seam y', SEAM_Y, [ (l['x'], l['ly']) for l in seam_conflicts(SEAM_Y)[0]])
    for ys in range(1550, 2400, 100):
        h, t = seam_conflicts(ys); print('  ys', ys, 'leds in band', len(h), 'tnuts', len(t))
    for th, d in summary().items():
        l1, l2 = d['lc1'], d['lc2']
        print(th, 'strut', d['strut'], 'A', d['A'], 'top', d['top_h'], 'over', d['overhang'],
              '| LC1 T %.2f  LC2 T %.2f kN  arm %.2f m | LC2 diag %.1f post %.1f | rail R0 %.2f R1 %.2f Mmax %.2f kNm at %d' % (
               l1['T'], l2['T'], l2['arm'], l2['NF'], l2['NR'], l2['R0'], l2['R1'], l2['Mmax'], l2['at']))

# ---------------- telescopic strut ----------------
CLEV = 60            # clevis length (pin centre to tube end)
STRUT_A_LOCK = 1320  # outer tube lock hole, from the G pin
def strut_holes():
    Ls = {th: strut_len(th) for th in ANGLES}
    b = {th: round(Ls[th] - STRUT_A_LOCK) for th in ANGLES}     # inner holes from the A pin
    inner_end = max(b.values()) + 215                            # inner tube end, from the A pin
    clear0 = STRUT_A_LOCK - (inner_end - b[0])                   # inner end to G pin at 0 deg
    overlap40 = inner_end - b[40]
    return dict(L={k: round(v) for k, v in Ls.items()}, holes=b, inner_end=inner_end,
                outer_len=STRUT_A_LOCK + 50 - CLEV, inner_len=inner_end - CLEV, clear0=round(clear0), overlap40=overlap40)

# ---------------- plywood pieces ----------------
def pieces():
    out = []
    names = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6']
    i = 0
    for row, (y0, y1) in enumerate([(0, SEAM_Y), (SEAM_Y, H)]):
        for (x0, x1) in SHEET_COLS:
            out.append(dict(name=names[i], x0=x0, x1=x1, y0=y0, y1=y1, w=x1 - x0, h=y1 - y0)); i += 1
    return out
PIECES = pieces()
def holes_in(p):
    t = [l for l in LEDS if p['x0'] < l['x'] < p['x1'] and p['y0'] < l['ty'] < p['y1']]
    e = [l for l in LEDS if p['x0'] < l['x'] < p['x1'] and p['y0'] < l['ly'] < p['y1']]
    return t, e

def backer_pieces():
    gaps = []
    edges = [(x - JOIST_B / 2, x + JOIST_B / 2) for x in JOIST_X]
    edges[0] = (0, JOIST_B); edges[-1] = (W - JOIST_B, W)
    for (a0, a1), (b0, b1) in zip(edges, edges[1:]):
        lo, hi = a1 + 2, b0 - 2
        leds = [l for l in seam_conflicts(SEAM_Y)[0] if lo < l['x'] < hi]
        gaps.append(dict(x0=lo, x1=hi, len=round(hi - lo), leds=[(l['x'], l['ly']) for l in leds]))
    return gaps
