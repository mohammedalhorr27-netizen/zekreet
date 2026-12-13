#!/usr/bin/env python3
"""Zekreet Board tilting frame, Rev 3 - parametric CAD model.

Builds every part of the 2.80 x 3.95 m board and its freestanding steel base as exact
flat-faced solids, then writes:
  out/zekreet-frame-rev3-<angle>deg.step   STEP AP214 assembly, one named, coloured part per piece
  out/zekreet-frame-rev3-<angle>deg.stl    mesh of the same, for viewers and slicers
  out/dxf/ply-P1.dxf ... P6.dxf            plywood cut sheets with T-nut (12 mm) and LED (13 mm) holes
  out/viewer-data.json                     meshes for the web viewer

Geometry, angles and loads come from design.py (the wall's single source of truth).
Rev 3 section sizes are set in SECTIONS below.  Pure Python, no CAD kernel needed.

World axes (mm): X across the board (0 = panel's left edge seen from the front),
Y forward toward the climber (0 = hinge axis), Z up (0 = underside of rails; floor = -10 under the pads).
"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
# design.py (the wall's geometry) lives in spray-wall/generator/. The LED holes come from the app's
# current map (v10: 85 mm below every T-nut); set ZEKREET_LED_MAP (or ZEKREET_REPO) to use another map.
if not os.environ.get('ZEKREET_LED_MAP') and not os.environ.get('ZEKREET_REPO'):
    os.environ['ZEKREET_LED_MAP'] = os.path.join(HERE, '..', 'app', 'tools', 'holds', 'led-drill-map.csv')
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'spray-wall', 'generator'))
import design as D

REV = 'Rev 3'
SECTIONS = dict(               # (width, height, wall) mm - Rev 3 proposal
    rail=(100, 150, 4),        # RHS 150x100x4   (Rev 2: x5)
    post=(60, 60, 3),          # SHS 60x60x3     (Rev 2: 80x80x4)
    diagonal=(60, 60, 3),      # SHS 60x60x3     (Rev 2: 80x80x4)
    rear_beam=(60, 60, 3),     # SHS 60x60x3     (Rev 2: 80x80x4)
    strut_outer=(50, 50, 3),   # SHS 50x50x3     (Rev 2: 60x60x3)
    strut_inner=(40, 40, 3),   # SHS 40x40x3     (Rev 2: 50x50x3)
    hinge_beam=(100, 100, 5),  # RHS 100x100x5   (unchanged)
    hinge_foot=(100, 100, 4),
    strongback=(60, 120, 4),   # RHS 120x60x4 (60 along the face, 120 deep)  (unchanged)
)
STEEL_DENSITY = 7.85e-6        # kg/mm3
COL = dict(ply=(0.86, 0.76, 0.58), timber=(0.72, 0.55, 0.36), steel=(0.42, 0.45, 0.49),
           strut=(0.62, 0.15, 0.12), strut_in=(0.80, 0.42, 0.30), pin=(0.85, 0.70, 0.20),
           rubber=(0.12, 0.12, 0.12), hinge=(0.30, 0.32, 0.35))

# ------------------------------------------------------------------ geometry kernel
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)); return (a[0] / l, a[1] / l, a[2] / l)

def area2(loop):  # signed area of a 2D loop
    return 0.5 * sum(loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1] for i in range(len(loop)))

class Part:
    """A closed polyhedral solid. faces: list of faces; face: [outer_loop, hole_loop...]; loop: [(x,y,z)...]
    Outer loops run counter-clockwise seen from outside, hole loops clockwise."""
    def __init__(self, name, color, faces, group, kind='steel', mass=None):
        self.name, self.color, self.faces, self.group, self.kind = name, color, faces, group, kind
        if self.volume() < 0:
            self.faces = [[list(reversed(l)) for l in f] for f in self.faces]
        self.mass = mass
    def volume(self):
        v = 0.0
        for f in self.faces:
            for l in f:
                p0 = l[0]
                for i in range(1, len(l) - 1):
                    v += dot(p0, cross(l[i], l[i + 1]))
        return v / 6.0
    def triangles(self):
        tris = []
        for f in self.faces:
            outer = f[0]
            if len(f) == 1:
                tris += triangulate(outer)
            else:   # ring cap: outer and one hole with the same vertex count
                hole = list(reversed(f[1])); n = len(outer)
                # align hole start to nearest outer vertex 0
                k = min(range(n), key=lambda j: dot(sub(hole[j], outer[0]), sub(hole[j], outer[0])))
                hole = hole[k:] + hole[:k]
                for i in range(n):
                    a, b, c, d = outer[i], outer[(i + 1) % n], hole[(i + 1) % n], hole[i]
                    tris += [(a, b, c), (a, c, d)]
        return tris
    def mirrored(self, name):   # mirror about the board's centre line X = W/2
        f2 = [[[(D.W - p[0], p[1], p[2]) for p in l] for l in f] for f in self.faces]
        return Part(name, self.color, f2, self.group, self.kind, self.mass)

def triangulate(loop):
    """ear clipping for a simple planar polygon (3D points)"""
    n = len(loop)
    if n == 3: return [tuple(loop)]
    nrm = (0.0, 0.0, 0.0)
    for i in range(n):
        a, b = loop[i], loop[(i + 1) % n]
        nrm = add(nrm, ((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])))
    idx = list(range(n)); out = []
    def convex(i0, i1, i2):
        return dot(cross(sub(loop[i1], loop[i0]), sub(loop[i2], loop[i1])), nrm) > 1e-9
    def inside(p, a, b, c):
        return all(dot(cross(sub(q2, q1), sub(p, q1)), nrm) >= -1e-9 for q1, q2 in ((a, b), (b, c), (c, a)))
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if not convex(i0, i1, i2): continue
            if any(inside(loop[j], loop[i0], loop[i1], loop[i2]) for j in idx if j not in (i0, i1, i2)): continue
            out.append((loop[i0], loop[i1], loop[i2])); idx.pop(k); break
        else:
            break
    if len(idx) == 3: out.append(tuple(loop[i] for i in idx))
    return out

def prism(loops2d, mapf, z0, z1):
    """extrude 2D loops (outer CCW + CW holes, in local a,b) from z0 to z1; mapf(a,b,z) -> world point"""
    loops2d = [l if (area2(l) > 0) == (i == 0) else list(reversed(l)) for i, l in enumerate(loops2d)]
    faces = [[[mapf(a, b, z0) for a, b in reversed(l)] for l in loops2d],
             [[mapf(a, b, z1) for a, b in l] for l in loops2d]]
    for l in loops2d:
        for i in range(len(l)):
            (a0, b0), (a1, b1) = l[i], l[(i + 1) % len(l)]
            faces.append([[mapf(a0, b0, z0), mapf(a1, b1, z0), mapf(a1, b1, z1), mapf(a0, b0, z1)]])
    return faces

def rect(a0, a1, b0, b1): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
def hollow(w, h, t): return [rect(-w / 2, w / 2, -h / 2, h / 2), rect(-w / 2 + t, w / 2 - t, -h / 2 + t, h / 2 - t)]
def circle(r, n=24): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def box(x0, x1, y0, y1, z0, z1):
    return prism([rect(x0, x1, y0, y1)], lambda a, b, z: (a, b, z), z0, z1)

def member(p1, p2, n1, loops, z0=0.0, z1=None):
    """straight member from p1 to p2 (world); section loops in (a along n1, b along e x n1)"""
    e = norm(sub(p2, p1)); n1 = norm(sub(n1, mul(e, dot(n1, e)))); n2 = cross(e, n1)
    L = math.sqrt(dot(sub(p2, p1), sub(p2, p1)))
    if z1 is None: z1 = L
    return prism(loops, lambda a, b, z: add(add(p1, mul(e, z)), add(mul(n1, a), mul(n2, b))), z0, z1)

def kg_hollow(w, h, t, L): return (w * h - (w - 2 * t) * (h - 2 * t)) * L * STEEL_DENSITY

# ------------------------------------------------------------------ the board
X_AX = (1.0, 0.0, 0.0)
def panel_map(th):
    """panel-local (X, s up the face, d depth behind the face) -> world"""
    def f(a, b, z):        # a = X, b = s, z = d  (callers pass their own ordering through lambdas)
        u, v = D.back(b, z, th); return (a, u, v)
    return f

def build(th):
    parts = []
    P = panel_map(th)
    def ppart(name, color, loops, order, lo, hi, kind='timber', group='panel', mass=None):
        """order: which panel-local axis the extrusion runs along ('d', 'X' or 's')"""
        if order == 'd':   m = lambda a, b, z: P(a, b, z)          # loops in (X, s)
        elif order == 'X': m = lambda a, b, z: P(z, a, b)          # loops in (s, d)
        else:              m = lambda a, b, z: P(a, z, b)          # loops in (X, d), along s
        parts.append(Part(name, color, prism(loops, m, lo, hi), group, kind, mass))

    # plywood: 6 sheets, bottom row notched 16 mm round each hinge knuckle
    for p in D.PIECES:
        if p['y0'] == 0:
            pts = [(p['x0'], 0)]
            for hx in D.HINGE_X:
                if p['x0'] < hx - 80 and hx + 80 < p['x1']:
                    pts += [(hx - 80, 0), (hx - 80, 16), (hx + 80, 16), (hx + 80, 0)]
            pts += [(p['x1'], 0), (p['x1'], p['y1']), (p['x0'], p['y1'])]
            loops = [pts]
        else:
            loops = [rect(p['x0'], p['x1'], p['y0'], p['y1'])]
        ppart(f"Plywood {p['name']} {p['w']}x{p['h']}x18", COL['ply'], loops, 'd', 0, D.PLY, 'ply')
    # joists and plates
    for i, x in enumerate(D.JOIST_X):
        x0 = max(0, x - D.JOIST_B / 2); x1 = min(D.W, x + D.JOIST_B / 2)
        ppart(f'Joist J{i + 1} 45x145x{D.H - 2 * D.PLATE_T}', COL['timber'],
              [rect(x0, x1, D.PLATE_T, D.H - D.PLATE_T)], 'd', D.PLY, D.PLY + D.JOIST_D)
    ppart('Bottom plate 45x145x2800', COL['timber'], [rect(0, D.W, 0, D.PLATE_T)], 'd', D.PLY, D.PLY + D.JOIST_D)
    ppart('Top plate 45x145x2800', COL['timber'], [rect(0, D.W, D.H - D.PLATE_T, D.H)], 'd', D.PLY, D.PLY + D.JOIST_D)
    # steel strongback RHS 120x60x4 across the back of the joists, ends 31 mm outside the panel
    w, h, t = SECTIONS['strongback']
    d0 = D.PLY + D.JOIST_D
    sb = [[(D.SB_S + a, d0 + h / 2 + b) for a, b in l] for l in hollow(w, h, t)]
    ppart('Strongback RHS 120x60x4 L2862', COL['steel'], sb, 'X', -31, D.W + 31, 'steel', mass=kg_hollow(w, h, t, D.W + 62))
    for nm, x0, x1 in (('left', -41, -31), ('right', D.W + 31, D.W + 41)):
        ppart(f'Strongback end plate / strut lug {nm} 10 mm', COL['steel'],
              [rect(D.SB_S - 60, D.SB_S + 60, d0, d0 + h)], 'X', x0, x1, 'steel', mass=120 * 120 * 10 * STEEL_DENSITY)
    ppart('Strongback lifting lug 10 mm', COL['steel'], [rect(D.SB_S - 40, D.SB_S + 40, d0 + h, d0 + h + 50)], 'X',
          D.W / 2 - 5, D.W / 2 + 5, 'steel', mass=80 * 50 * 10 * STEEL_DENSITY)
    # moving hinge leaves under the bottom plate
    for i, hx in enumerate(D.HINGE_X):
        ppart(f'Hinge leaf (panel) H{i + 1} 150x150x8', COL['hinge'], [rect(hx - 75, hx + 75, 10, 160)], 's', -8, 0,
              'steel', mass=150 * 150 * 8 * STEEL_DENSITY)

    # ---------------- base (does not move) ----------------
    def wpart(name, color, faces, kind='steel', mass=None, group='base'):
        parts.append(Part(name, color, faces, group, kind, mass))
    xs_left = D.SIDE_X
    for side, xc in (('L', xs_left), ('R', D.W - xs_left)):
        w, h, t = SECTIONS['rail']
        wpart(f'Floor rail {side} RHS 150x100x4 L{D.RAIL_U1 - D.RAIL_U0}', COL['steel'],
              prism(hollow(w, h, t), lambda a, b, z, xc=xc: (xc + a, z, h / 2 + b), D.RAIL_U0, D.RAIL_U1),
              mass=kg_hollow(w, h, t, D.RAIL_U1 - D.RAIL_U0))
        for k, uu in enumerate((D.RAIL_U0 + 60, 400, 1500, 2600, D.RAIL_U1 - 60)):
            wpart(f'Rubber pad rail {side}{k + 1} 150x100x10', COL['rubber'], box(xc - 75, xc + 75, uu - 50, uu + 50, -10, 0), 'rubber')
        w, h, t = SECTIONS['post']
        ztop = D.G[1] + 60
        wpart(f'Rear post {side} SHS 60x60x3 L{round(ztop - 150)}', COL['steel'],
              prism(hollow(w, h, t), lambda a, b, z, xc=xc: (xc + a, D.POST_U + b, z), 150, ztop), mass=kg_hollow(w, h, t, ztop - 150))
        w, h, t = SECTIONS['diagonal']
        g3 = (xc, D.G[0], D.G[1]); f3 = (xc, D.DIAG_FOOT_U, 150.0)
        Ld = math.dist(g3, f3)
        wpart(f'Rear diagonal {side} SHS 60x60x3 L{round(Ld)} (cut on site)', COL['steel'],
              member(g3, f3, X_AX, hollow(w, h, t), 40, Ld), mass=kg_hollow(w, h, t, Ld - 40))
    # strut lugs on the posts' inner faces (left built, right mirrored)
    lugG = Part('Strut lug on post L 10 mm', COL['steel'], box(-120, -110, D.G[0] - 50, D.G[0] + 50, D.G[1] - 50, D.G[1] + 70),
                'base', mass=100 * 120 * 10 * STEEL_DENSITY)
    parts += [lugG, lugG.mirrored('Strut lug on post R 10 mm')]
    # hinge beam and feet
    w, h, t = SECTIONS['hinge_beam']
    hb = [[(-70 + a, 245 + b) for a, b in l] for l in hollow(w, h, t)]   # Y centre -70, Z centre 245
    wpart('Hinge beam RHS 100x100x5 L2988', COL['steel'], prism(hb, lambda a, b, z: (z, a, b), -94, D.W + 94),
          mass=kg_hollow(w, h, t, D.W + 188))
    for nm, x0, x1 in (('L', -100, -94), ('R', D.W + 94, D.W + 100)):
        wpart(f'Hinge beam end plate {nm} 6 mm (bolts to rail)', COL['steel'], box(x0, x1, -120, -20, 60, 300),
              mass=100 * 240 * 6 * STEEL_DENSITY)
    w, h, t = SECTIONS['hinge_foot']
    for xf in (950, 1850):
        wpart(f'Hinge beam foot X{xf} SHS 100x100x4', COL['steel'],
              prism(hollow(w, h, t), lambda a, b, z, xf=xf: (xf + a, -70 + b, z), 0, 195), mass=kg_hollow(w, h, t, 195))
        wpart(f'Rubber pad foot X{xf} 150x150x10', COL['rubber'], box(xf - 75, xf + 75, -145, 5, -10, 0), 'rubber')
    wpart('Rubber strip on hinge beam 7 mm (panel rests here at 0 deg)', COL['rubber'], box(0, D.W, -120, -20, 295, 302), 'rubber')
    for i, hx in enumerate(D.HINGE_X):
        wpart(f'Hinge leaf (beam) H{i + 1} 150x70x14', COL['hinge'], box(hx - 75, hx + 75, -20, -6, 230, 300),
              mass=150 * 70 * 14 * STEEL_DENSITY)
        wpart(f'Hinge knuckle H{i + 1} dia 30 x 150', COL['hinge'],
              prism([circle(15)], lambda a, b, z: (z, a, D.HP + b), hx - 75, hx + 75), mass=math.pi * 15 ** 2 * 150 * STEEL_DENSITY)
    # rear cross beam, lift lug, cross bracing
    w, h, t = SECTIONS['rear_beam']
    rb = [[(D.POST_U + a, 2040 + b) for a, b in l] for l in hollow(w, h, t)]
    wpart(f'Rear cross beam SHS 60x60x3 L{D.W + 240}', COL['steel'], prism(rb, lambda a, b, z: (z, a, b), -120, D.W + 120),
          mass=kg_hollow(w, h, t, D.W + 240))
    wpart('Chain-block lug under rear beam 10 mm', COL['steel'], box(D.W / 2 - 5, D.W / 2 + 5, D.POST_U - 30, D.POST_U + 30, 1940, 2010),
          mass=60 * 70 * 10 * STEEL_DENSITY)
    flat = [rect(-3, 3, -25, 25)]
    for nm, (za, zb), yb in (('A', (300, 1950), -430), ('B', (1950, 300), -436)):
        p1 = (xs_left, yb - 3, za); p2 = (D.W - xs_left, yb - 3, zb)
        wpart(f'Cross brace {nm} flat 50x6 L{round(math.dist(p1, p2))}', COL['steel'], member(p1, p2, (0, 1, 0), flat),
              mass=300 * math.dist(p1, p2) * STEEL_DENSITY)

    # ---------------- telescopic struts (both sides) ----------------
    info = D.strut_holes()
    a2 = D.A(th); g2 = D.G
    e2 = norm((0.0, a2[0] - g2[0], a2[1] - g2[1]))
    XC = -73.0          # strut tube centre plane (left)
    def on_axis(p2d, dist): return (XC, p2d[0] + e2[1] * dist, p2d[1] + e2[2] * dist)
    left = []
    def lpart(name, color, faces, mass):
        left.append(Part(name, color, faces, 'strut', 'steel', mass))
    w, h, t = SECTIONS['strut_outer']
    Lo = info['outer_len']
    lpart(f'Strut outer tube SHS 50x50x3 L{Lo}', COL['strut'],
          member(on_axis(g2, 0), on_axis(g2, 1), X_AX, hollow(w, h, t), D.CLEV, D.CLEV + Lo), kg_hollow(w, h, t, Lo))
    w2, h2, t2 = SECTIONS['strut_inner']
    Li = info['inner_len']
    lpart(f'Strut inner tube SHS 40x40x3 L{Li}', COL['strut_in'],
          member(on_axis(a2, 0), on_axis(a2, -1), X_AX, hollow(w2, h2, t2), D.CLEV, D.CLEV + Li), kg_hollow(w2, h2, t2, Li))
    # tongues (single-shear plates welded to the tube faces) and pins
    def tongue(p0, direction, x0, x1, name):
        q0 = (0.0, p0[0], p0[1]); q1 = (0.0, p0[0] + e2[1] * direction, p0[1] + e2[2] * direction)
        faces = member(q0, q1, X_AX, [rect(x0, x1, -25, 25)], -30, 140)
        lpart(name, COL['steel'], faces, 10 * 50 * 170 * STEEL_DENSITY)
    tongue(g2, 1, -108, -98, 'Strut tongue at post 10 mm')
    tongue(a2, -1, -53, -43, 'Strut tongue at panel 10 mm')
    def pin(p2d, x0, x1, name, r=8):
        lpart(name, COL['pin'], prism([circle(r, 20)], lambda a, b, z: (z, p2d[0] + a, p2d[1] + b), x0, x1),
              math.pi * r * r * (x1 - x0) * STEEL_DENSITY)
    pin(g2, -130, -90, 'Pin M16 at post (bolted, nylock)')
    pin(a2, -60, -24, 'Pin M16 at panel (bolted, nylock)')
    lock = (g2[0] + e2[1] * D.STRUT_A_LOCK, g2[1] + e2[2] * D.STRUT_A_LOCK)
    pin(lock, -112, -34, f'Angle drop pin dia 16 + R-clip ({th} deg hole)')
    for p in left:
        p.name = p.name + ' L'
        parts.append(p)
        parts.append(p.mirrored(p.name[:-2] + ' R'))
    return parts

# ------------------------------------------------------------------ STEP AP214 writer
class Step:
    def __init__(self):
        self.lines = []; self.n = 0
    def add(self, s):
        self.n += 1; self.lines.append(f'#{self.n}={s};'); return f'#{self.n}'

def f(x):
    s = repr(float(round(x, 6)))
    if 'e' in s or 'E' in s:
        s = '%.6E' % x
    if '.' not in s and 'E' not in s: s += '.'
    return s

def step_name(s): return "'" + s.replace("'", "") + "'"

def write_step(parts, path, title):
    S = Step()
    ac = S.add("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    S.add(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{ac})")
    pc = S.add(f"PRODUCT_CONTEXT('',{ac},'mechanical')")
    pdc = S.add(f"PRODUCT_DEFINITION_CONTEXT('part definition',{ac},'design')")
    mm = S.add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    rad = S.add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    sr = S.add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = S.add(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),{mm},'distance_accuracy_value','confusion accuracy')")
    ctx = S.add(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({unc})) "
                f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{rad},{sr})) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') )")
    def axis0():
        o = S.add("CARTESIAN_POINT('',(0.,0.,0.))")
        z = S.add("DIRECTION('',(0.,0.,1.))"); x = S.add("DIRECTION('',(1.,0.,0.))")
        return S.add(f"AXIS2_PLACEMENT_3D('',{o},{z},{x})")
    def product(name):
        p = S.add(f"PRODUCT({step_name(name)},{step_name(name)},'',({pc}))")
        S.add(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({p}))")
        pdf = S.add(f"PRODUCT_DEFINITION_FORMATION('','',{p})")
        pd = S.add(f"PRODUCT_DEFINITION('design','',{pdf},{pdc})")
        pds = S.add(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
        return pd, pds
    # root assembly
    root_pd, root_pds = product(title)
    root_ax = axis0()
    root_rep = S.add(f"SHAPE_REPRESENTATION({step_name(title)},({root_ax}),{ctx})")
    S.add(f"SHAPE_DEFINITION_REPRESENTATION({root_pds},{root_rep})")
    styled = []
    for i, part in enumerate(parts):
        brep = brep_entities(S, part)
        pd, pds = product(part.name)
        ax = axis0()
        rep = S.add(f"ADVANCED_BREP_SHAPE_REPRESENTATION({step_name(part.name)},({brep},{ax}),{ctx})")
        S.add(f"SHAPE_DEFINITION_REPRESENTATION({pds},{rep})")
        nauo = S.add(f"NEXT_ASSEMBLY_USAGE_OCCURRENCE('{i + 1}',{step_name(part.name)},'',{root_pd},{pd},$)")
        npds = S.add(f"PRODUCT_DEFINITION_SHAPE('','',{nauo})")
        idt = S.add(f"ITEM_DEFINED_TRANSFORMATION('','',{root_ax},{ax})")
        rr = S.add(f"( REPRESENTATION_RELATIONSHIP('','',{rep},{root_rep}) "
                   f"REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION({idt}) SHAPE_REPRESENTATION_RELATIONSHIP() )")
        S.add(f"CONTEXT_DEPENDENT_SHAPE_REPRESENTATION({rr},{npds})")
        r, g, b = part.color
        col = S.add(f"COLOUR_RGB('',{f(r)},{f(g)},{f(b)})")
        fac = S.add(f"FILL_AREA_STYLE_COLOUR('',{col})")
        fas = S.add(f"FILL_AREA_STYLE('',({fac}))")
        ssfa = S.add(f"SURFACE_STYLE_FILL_AREA({fas})")
        sss = S.add(f"SURFACE_SIDE_STYLE('',({ssfa}))")
        ssu = S.add(f"SURFACE_STYLE_USAGE(.BOTH.,{sss})")
        psa = S.add(f"PRESENTATION_STYLE_ASSIGNMENT(({ssu}))")
        styled.append(S.add(f"STYLED_ITEM('color',({psa}),{brep})"))
    S.add(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{ctx})")
    hdr = ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('Zekreet Board tilting frame " + REV + "'),'2;1');\n"
           f"FILE_NAME({step_name(os.path.basename(path))},'2026-11-04T12:00:00',('Mohammed Alhorr'),('Zekreet Board'),"
           "'zekreet_frame_rev3.py','zekreet_frame_rev3.py','');\n"
           "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
    with open(path, 'w') as fh:
        fh.write(hdr + '\n'.join(S.lines) + '\nENDSEC;\nEND-ISO-10303-21;\n')

def brep_entities(S, part):
    vid = {}; verts = {}; edges = {}; cache_pt = {}
    def key(p): return (round(p[0], 4), round(p[1], 4), round(p[2], 4))
    def vertex(p):
        k = key(p)
        if k not in verts:
            cp = S.add(f"CARTESIAN_POINT('',({f(p[0])},{f(p[1])},{f(p[2])}))")
            verts[k] = S.add(f"VERTEX_POINT('',{cp})"); cache_pt[k] = cp
        return k
    def edge(p, q):
        kp, kq = vertex(p), vertex(q)
        if (kq, kp) in edges: return edges[(kq, kp)], '.F.'
        if (kp, kq) in edges: raise ValueError(f'edge used twice in the same direction in {part.name}')
        d = sub(q, p); L = math.sqrt(dot(d, d)); dn = mul(d, 1 / L)
        dr = S.add(f"DIRECTION('',({f(dn[0])},{f(dn[1])},{f(dn[2])}))")
        vec = S.add(f"VECTOR('',{dr},{f(L)})")
        ln = S.add(f"LINE('',{cache_pt[kp]},{vec})")
        e = S.add(f"EDGE_CURVE('',{verts[kp]},{verts[kq]},{ln},.T.)")
        edges[(kp, kq)] = e
        return e, '.T.'
    faces = []
    for fc in part.faces:
        bounds = []
        for li, loop in enumerate(fc):
            oes = []
            for i in range(len(loop)):
                e, sense = edge(loop[i], loop[(i + 1) % len(loop)])
                oes.append(S.add(f"ORIENTED_EDGE('',*,*,{e},{sense})"))
            el = S.add(f"EDGE_LOOP('',({','.join(oes)}))")
            bounds.append(S.add(f"{'FACE_OUTER_BOUND' if li == 0 else 'FACE_BOUND'}('',{el},.T.)"))
        outer = fc[0]
        nrm = (0.0, 0.0, 0.0)
        for i in range(len(outer)):
            a, b = outer[i], outer[(i + 1) % len(outer)]
            nrm = add(nrm, ((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])))
        nrm = norm(nrm)
        ref = norm(sub(outer[1], outer[0])); ref = norm(sub(ref, mul(nrm, dot(ref, nrm))))
        o = S.add(f"CARTESIAN_POINT('',({f(outer[0][0])},{f(outer[0][1])},{f(outer[0][2])}))")
        dz = S.add(f"DIRECTION('',({f(nrm[0])},{f(nrm[1])},{f(nrm[2])}))")
        dx = S.add(f"DIRECTION('',({f(ref[0])},{f(ref[1])},{f(ref[2])}))")
        pl = S.add(f"PLANE('',{S.add(f'AXIS2_PLACEMENT_3D({chr(39)}{chr(39)},{o},{dz},{dx})')})")
        faces.append(S.add(f"ADVANCED_FACE('',({','.join(bounds)}),{pl},.T.)"))
    if len(edges) * 2 != sum(len(l) for fc in part.faces for l in fc):
        raise ValueError(f'{part.name}: solid is not closed')
    shell = S.add(f"CLOSED_SHELL('',({','.join(faces)}))")
    return S.add(f"MANIFOLD_SOLID_BREP({step_name(part.name)},{shell})")

# ------------------------------------------------------------------ STL, DXF, viewer data
def write_stl(parts, path):
    import struct
    tris = [t for p in parts for t in p.triangles()]
    with open(path, 'wb') as fh:
        fh.write(b'Zekreet Board frame Rev 3'.ljust(80, b' ')); fh.write(struct.pack('<I', len(tris)))
        for a, b, c in tris:
            n = cross(sub(b, a), sub(c, a)); l = math.sqrt(dot(n, n)) or 1
            fh.write(struct.pack('<12fH', n[0] / l, n[1] / l, n[2] / l, *a, *b, *c, 0))
    return len(tris)

def write_dxf_sheet(p, path):
    tn, led = D.holes_in(p)
    out = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC',
           '0', 'SECTION', '2', 'TABLES', '0', 'TABLE', '2', 'LAYER', '70', '4']
    for name, colour in (('OUTLINE', 7), ('TNUT_12MM', 1), ('LED_13MM', 3), ('NOTES', 8)):
        out += ['0', 'LAYER', '2', name, '70', '0', '62', str(colour), '6', 'CONTINUOUS']
    out += ['0', 'ENDTAB', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    def line(x0, y0, x1, y1, layer='OUTLINE'):
        out.extend(['0', 'LINE', '8', layer, '10', f(x0), '20', f(y0), '30', '0.', '11', f(x1), '21', f(y1), '31', '0.'])
    def circ(x, y, r, layer):
        out.extend(['0', 'CIRCLE', '8', layer, '10', f(x), '20', f(y), '30', '0.', '40', f(r)])
    def text(x, y, hgt, s):
        out.extend(['0', 'TEXT', '8', 'NOTES', '10', f(x), '20', f(y), '30', '0.', '40', f(hgt), '1', s])
    w, h = p['w'], p['h']
    pts = [(0, 0)]
    if p['y0'] == 0:
        for hx in D.HINGE_X:
            if p['x0'] < hx - 80 and hx + 80 < p['x1']:
                x0 = hx - 80 - p['x0']; x1 = hx + 80 - p['x0']
                pts += [(x0, 0), (x0, 16), (x1, 16), (x1, 0)]
    pts += [(w, 0), (w, h), (0, h)]
    for i in range(len(pts)):
        line(*pts[i], *pts[(i + 1) % len(pts)])
    for l in tn: circ(l['x'] - p['x0'], l['ty'] - p['y0'], 6.0, 'TNUT_12MM')
    for l in led: circ(l['x'] - p['x0'], l['ly'] - p['y0'], 6.5, 'LED_13MM')
    text(20, h - 60, 30, f"Zekreet Board {REV} - plywood {p['name']} {w} x {h} x 18 mm - FRONT FACE UP - origin bottom-left")
    text(20, h - 100, 22, f"{len(tn)} T-nut holes 12 mm, {len(led)} LED holes 13 mm - board X {p['x0']}..{p['x1']}, Y {p['y0']}..{p['y1']}")
    out += ['0', 'ENDSEC', '0', 'EOF']
    open(path, 'w').write('\n'.join(out) + '\n')
    return len(tn), len(led)

def mesh_json(parts):
    out = []
    for p in parts:
        verts = []; idx = {}; ind = []
        for t in p.triangles():
            for v in t:
                k = (round(v[0], 1), round(v[1], 1), round(v[2], 1))
                if k not in idx: idx[k] = len(verts) // 3; verts += list(k)
                ind.append(idx[k])
        out.append(dict(name=p.name, color=[round(c, 3) for c in p.color], v=verts, i=ind))
    return out

def bom(parts):
    rows = {}
    for p in parts:
        if p.kind != 'steel' or p.mass is None: continue
        rows.setdefault(p.group, 0.0); rows[p.group] += p.mass
    return rows

if __name__ == '__main__':
    out = os.path.join(HERE, 'out'); os.makedirs(os.path.join(out, 'dxf'), exist_ok=True)
    summary = {}
    for th in D.ANGLES:
        parts = build(th)
        base = os.path.join(out, f'zekreet-frame-rev3-{th:02d}deg')
        write_step(parts, base + '.step', f'Zekreet Board frame {REV} at {th} deg')
        nt = write_stl(parts, base + '.stl')
        steel = sum(p.mass for p in parts if p.kind == 'steel' and p.mass)
        summary[th] = dict(parts=len(parts), triangles=nt, steel_kg=round(steel, 1),
                           step_mb=round(os.path.getsize(base + '.step') / 1e6, 2))
        print(th, summary[th])
    for p in D.PIECES:
        print(p['name'], write_dxf_sheet(p, os.path.join(out, 'dxf', f"ply-{p['name']}.dxf")))
    # viewer data: base once, panel once (at 0 deg, the viewer rotates it), struts per angle
    p0 = build(0)
    vd = dict(rev=REV, hinge=[0, D.HP], angles=D.ANGLES,
              base=mesh_json([p for p in p0 if p.group == 'base']),
              panel=mesh_json([p for p in p0 if p.group == 'panel']),
              struts={th: mesh_json([p for p in build(th) if p.group == 'strut']) for th in D.ANGLES},
              info={th: dict(strut=round(D.strut_len(th)), top=D.summary()[th]['top_h'], overhang=D.summary()[th]['overhang'])
                    for th in D.ANGLES})
    json.dump(vd, open(os.path.join(out, 'viewer-data.json'), 'w'), separators=(',', ':'))
    print('steel by group (kg, 40 deg):', {k: round(v, 1) for k, v in bom(build(40)).items()})
