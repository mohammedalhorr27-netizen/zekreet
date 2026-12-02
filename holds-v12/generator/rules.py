"""Zekreet Board Set 03 (v12): design rules as code.

Set 03 keeps every Set 02 (v11) safety rule and applies the Set 03 research report
("Zekreet Board Set 03: Fixing the Negatives of Set 02", 1 Dec 2026). Numbers marked "ours" are
engineering choices made while implementing it. The generator refuses to export a hold that breaks any
rule (see checks.py). Units: mm, degrees, N, MPa.
"""

# ---------------------------------------------------------------- safety (EN 12572-3 + skin/pulley limits)
R_MIN_ANY = 0.5          # EN 12572-3: no accessible edge sharper than this
R_MIN_GRIP = 1.5         # any surface a finger or palm loads
R_MIN_SHELL = 2.0        # decorative convex edges (ours)
GAP_BAN = (8.0, 25.0)    # EN: no gap 8-25 mm wide ...
GAP_DEPTH = 15.0         # ... deeper than 15 mm
SPIKE = (15.0, 40.0)     # EN: no point < 15 mm across sticking out > 40 mm
RELIEF_MAX = 3.0         # theme relief amplitude in the shell
CREASE_GRIP_DEG = 20.0   # largest angle between neighbouring triangles where fingers go (mesh check)

# ---------------------------------------------------------------- hardware (M10 T-nut on every hold)
BORE_R = 5.5             # 11 mm bore
CB_R = 16.0              # 32 mm washer pocket / counterbore for the DIN 9021 washer (30 mm OD x 2.5)
WASHER_T = 2.5
POCKET_H = 2.8           # captive washer pocket height (washer + 0.3 mm); the print pauses at its top
HEAD_H = 5.5             # ISO 7380 M10 button head (dk 17.5 mm, k 5.5 mm)
HEAD_D = 17.5
HB_R = 10.0              # 20 mm bore for the button head above a captive washer
HB_WIDE_R = 13.0         # 26 mm above the head where the bore is deep (out of the 8-25 mm finger-trap band)
HEAD_RECESS = 1.0        # head sits at least 1 mm below the surface
CB_WALL = 5.0            # solid plastic round an open 32 mm counterbore (ours, as Set 02)
POCKET_WALL = 4.0        # solid plastic round a captive washer pocket (ours)
HB_WALL = 5.0            # solid plastic round the 20 mm head bore (ours)
POCKET_ROOF = 2.5        # plastic over a captive washer pocket (ours)
BOSS_R = 25.0            # 50 mm solid core round the bolt (slicer modifier, report section 8)
# size class -> floor under the washer (report: 10 XS/S, 12 M, 15 L; floor-ladder test may raise them to 12/15/18)
FLOOR = {'XS': 10.0, 'S': 10.0, 'M': 12.0, 'L': 15.0}
CAPTIVE = {'XS': True, 'S': True, 'M': True, 'L': False}   # captive washer + 20 mm head bore (L: open 32 mm counterbore)
TORQUE = {'XS': 8, 'S': 8, 'M': 10, 'L': 10}              # Nm (report: 8-10 Nm, re-torque after the first hot week)
PLY = 18.0
BOLT_LENGTHS = [30, 35, 40]                               # ISO 7380-1 M10 stock lengths used
BOLT_PAST_PLY = (2.0, 8.0)   # bolt tip runs 2-8 mm past the back of the ply: the whole T-nut thread is engaged (ours)
K_NUT = 0.20             # torque coefficient
MU_PLY = 0.30            # ASA on plywood (friction is reported but not counted, report section 1)
# anti-spin wood screws, 5 mm countersunk; 15 mm of every screw goes into the 18 mm ply
SCREW_R = 2.75
SCREW_HEAD_R = 5.0
SCREW_LENGTHS = [25, 30, 35, 40]
SCREW_EMBED = 15.0       # mm in the ply (3 mm short of the back face)
SCREW_T_MIN = 10.0       # report: through >= 10 mm of solid ASA
SCREW_BEARING = 15.0     # MPa in-plane bearing in ASA at 2x the EN rotation load (report section 1)
SCREW_F_MAX = 1500.0     # N per screw cap (ours: EC5 Johansen estimate for 5 mm in birch ply ~1.6 kN design)
SCREW_MIN_DIST = 26.0    # from the bolt axis (clear of the washer pocket)
SCREW_MAX = 4
SCREW_REACH = {'dense': 46.0, 'mainline': 52.0}   # outline room round the bolt for the screws (ours)
ROT_FACTOR = 2.0         # screws alone carry 2x the EN rotation torque (report section 1)

# ---------------------------------------------------------------- structure
F_EN = 2400.0            # EN 12572-3:2017 breakage-in-use, 1 minute
F_INSERT = 1500.0        # EN: insert force < 5 kN when the hold is loaded with 1.5 kN
INSERT_MAX = 5000.0
F_ROT = 1500.0           # EN rotation test
PULL_OUT_DEG = 20.0      # load tilted 20 deg out from the wall
ALLOW_Z = 7.0            # MPa across layers at 2.4 kN, 99.9th percentile (report: SF >= 1.5 vs 11 MPa interlayer)
ALLOW_Z_MAX = 10.0       # MPa across layers, largest element outside modelling singularities
ALLOW_VM = 12.0          # MPa von Mises, 99.9th percentile (report)
ALLOW_SUSTAINED = 4.0    # MPa largest principal tension under bolt preload alone (creep at 60 C)
BREAK_MIN_KN = 7.2       # estimated breaking load >= 3 x 2.4 kN
STRIP = (20.0, 12.0)     # concentrated lip load: 2.4 kN on 20 mm of lip x 12 mm of finger pad (report section 2)
E_MOD = 2100.0           # MPa, Bambu ASA Z modulus (conservative, isotropic model)
NU = 0.35
DENSITY = 1.07           # g/cm3 ASA
STRENGTH_Z = 31.0        # MPa Bambu ASA Z tensile (TDS v3), for the breaking-load estimate
STRENGTH_XY = 37.0

# ---------------------------------------------------------------- envelopes (report section 6)
# dense: next-door T-nuts stay usable (141 mm diagonal grid, 30 mm clear gap) -> radius from the bolt <= 55
# mainline: 200 mm grid -> radius <= 85
ENV_R = {'dense': 55.0, 'mainline': 85.0}
HEIGHT_MAX = {'jug': 55, 'minijug': 40, 'edge': 35, 'rail': 35, 'crimp': 30, 'smallcrimp': 28, 'pinch': 55,
              'sloper': 45, 'fingeredge': 35, 'foot': 26, 'smear': 22}

# ---------------------------------------------------------------- geometry targets (report Set 03 table)
# d usable depth, a mid-ledge incut, lip = (ledge-side a, face-side b) of the elliptical lip, fil = back fillet
TYPES = {
    'jug':        dict(d=(35, 50), a=(15, 30), lip=(3.0, 6.0), fil=(6, 10), w=(70, 95), env='mainline', cls='L'),
    'minijug':    dict(d=(25, 35), a=(10, 20), lip=(2.8, 5.0), fil=(4, 6), w=(46, 60), env='dense', cls='M'),
    'edge':       dict(d=(15, 30), a=(0, 15), lip=(2.6, 4.4), fil=(3, 5), w=(48, 64), env='dense', cls='M'),
    'rail':       dict(d=(15, 30), a=(0, 15), lip=(2.6, 4.4), fil=(3, 5), w=(100, 130), env='mainline', cls='M'),
    'crimp':      dict(d=(12, 18), a=(5, 12), lip=(2.2, 3.2), fil=(2, 3), w=(46, 62), env='dense', cls='S'),
    'smallcrimp': dict(d=(8, 12), a=(5, 10), lip=(2.0, 2.6), fil=(2, 2), w=(42, 56), env='dense', cls='S'),
    'fingeredge': dict(d=(15, 25), a=(5, 10), lip=(2.5, 4.0), fil=(2, 3), env='dense', cls='M'),
    'foot':       dict(d=(12, 18), a=(5, 15), lip=(2.5, 4.0), fil=(2, 3), w=(40, 52), env='dense', cls='XS'),
    'sloper':     dict(b=(15, 40), P=(30, 45), w=(70, 100), R=(16, 26), env='mainline'),
    'smear':      dict(b=(10, 25), w=(55, 75), env='mainline', cls='XS'),
    'pinch':      dict(w=(36, 80), L=(90, 120), P=(36, 52), env='mainline', cls='M'),
}
FINGER_W = {2: (40.0, 42.0), 3: (56.0, 58.0)}   # open edge between two side walls: room for 2 or 3 fingers only
FINGER_WALL_H = 8.0      # side walls stand at most 8 mm above the ledge (report section 9)
FINGER_WALL_FLARE = 30.0 # inner wall faces lean out >= 30 deg so a finger can never wedge
FINGER_WALL_R = 3.0
FLAT_MIN = 0.6           # usable flat ledge (depth - lip - back fillet) >= 60 % of the depth
FLAT_MIN_STRENGTH = 0.5  # ... or >= 50 % where a rounder back corner is needed for strength (ours)


def lip_ok(a, b):
    """smallest radius of the elliptical lip is a^2/b (at the ledge side)"""
    return a * a / b


# ---------------------------------------------------------------- set composition and grade tiers (report section 5)
# hand holds at 0 deg: easy V0-V1, intermediate V2, advanced V3, hard V4-V5
COMPOSITION = [  # (type, count, {tier: count})
    ('jug', 16, {'easy': 16}),
    ('minijug', 20, {'easy': 20}),
    ('edge', 24, {'int': 12, 'adv': 12}),
    ('rail', 8, {'int': 6, 'adv': 2}),
    ('crimp', 18, {'int': 5, 'adv': 8, 'hard': 5}),
    ('smallcrimp', 6, {'hard': 6}),
    ('pinch', 25, {'int': 8, 'adv': 9, 'hard': 8}),
    ('sloper', 14, {'int': 7, 'adv': 4, 'hard': 3}),
    ('fingeredge', 10, {'int': 4, 'adv': 4, 'hard': 2}),
    ('foot', 27, {}),
    ('smear', 12, {}),
]
TIER_G = {'easy': (0.0, 1.6), 'int': (2.15, 2.85), 'adv': (3.15, 3.85), 'hard': (4.2, 5.0)}
THEMES = ['calligraphy', 'desertrose', 'skyline', 'limestone']
THEME_NAMES = {'calligraphy': 'Calligraphy', 'desertrose': 'Desert Rose', 'skyline': 'Doha Skyline',
               'limestone': 'Zekreet Limestone'}
assert sum(n for _, n, _ in COMPOSITION) == 180
assert all(sum(t.values()) in (0, n) for _, n, t in COMPOSITION)
