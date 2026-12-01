"""Zekreet Board Set 02 (v11): design rules as code.

Every number here comes from the v11 research report (Nov 2026) unless marked "ours".
The generator refuses to export a hold that breaks any of them (see checks.py).
Units: mm, degrees, N, MPa.
"""

# ---------------------------------------------------------------- safety (EN 12572-3 + skin/pulley limits)
R_MIN_ANY = 0.5          # EN 12572-3: no accessible edge sharper than this
R_MIN_GRIP = 1.5         # any surface a finger or palm loads (Metric: skin tearing below 1.5)
R_MIN_SHELL = 2.0        # decorative convex edges (ours, report section 7)
GAP_BAN = (8.0, 25.0)    # EN: no gap 8-25 mm wide ...
GAP_DEPTH = 15.0         # ... deeper than 15 mm
SPIKE = (15.0, 40.0)     # EN: no point < 15 mm across sticking out > 40 mm
MIN_HAND_EDGE_V1_V3 = 14.0   # no hand edge under 14 mm on holds meant for V1-V3 (pulley load)
SMALL_EDGE_SHARE = 0.08      # holds under 14 mm limited to about 8 % of the set
RELIEF_MAX = 3.0         # theme relief amplitude in the shell
TEXTURE_IN_GRIP = 0.0    # no decoration in contact zones

# ---------------------------------------------------------------- hardware (M10 T-nut on every hold)
BORE_R = 5.5             # 11 mm bore
CB_R = 16.0              # 32 mm counterbore for the DIN 9021 washer (30 mm OD)
WASHER_T = 2.5
HEAD_H = 10.0            # ISO 4762 M10 head height
HEAD_RECESS = 1.0        # head sits at least 1 mm below the surface
CB_WALL = 5.0            # solid plastic round the counterbore (ours)
FLOOR = {'XS': 15.0, 'S': 15.0, 'M': 20.0, 'L': 25.0}   # plastic under the washer (Atomik 1/2", 3/4", 1")
BOSS_R = 20.0            # 100 % solid cylinder round the bolt (slicer modifier)
TORQUE = {'XS': 12, 'S': 12, 'M': 15, 'L': 15}          # Nm, printed ASA (declared max 15)
TNUT_ENGAGE = (12.0, 17.0)   # thread engagement in an 18 mm ply T-nut (Rock City: >= 10 mm)
BOLT_LENGTHS = [35, 40, 45, 50, 55, 60, 65, 70]
PLY = 18.0
# anti-spin wood screw 5 x 25 countersunk
SCREW_R = 2.75
SCREW_HEAD_R = 5.0
SCREW_SEAT = 9.0         # plastic under the head top -> 16 mm into the ply
SCREW_LEN = 25
SCREW_MIN_DIST = 25.0    # from the bolt axis
SCREW_SHEAR = 800.0      # N per screw in birch ply (design value, ours)
MU_PLY = 0.30            # ASA on plywood (ours, conservative)
K_NUT = 0.20             # torque coefficient

# ---------------------------------------------------------------- structure
F_EN = 2400.0            # EN 12572-3:2017 breakage-in-use, 1 minute
F_INSERT = 1500.0        # EN: insert force < 5 kN when the hold is loaded with 1.5 kN
INSERT_MAX = 5000.0
F_ROT = 1500.0           # EN rotation test
PULL_OUT_DEG = 20.0      # load tilted 20 deg out from the wall
ALLOW_Z = 10.0           # MPa across layers at 2.4 kN (Bambu ASA Z 31 MPa / ~3)
ALLOW_VM = 15.0          # MPa von Mises at 2.4 kN (XY 37 MPa / ~2.5)
E_MOD = 2100.0           # MPa, Bambu ASA Z modulus (conservative, isotropic model)
NU = 0.35
DENSITY = 1.07           # g/cm3 ASA

# ---------------------------------------------------------------- geometry targets (report Table A-D)
TYPES = {
    #            depth          incut       lip r     projection  width        grade at 0 deg
    'jug':       dict(d=(35, 45), a=(25, 40), P=(48, 75), w=(100, 175), g=(0.0, 1.0)),
    'minijug':   dict(d=(25, 34), a=(20, 30), P=(36, 52), w=(60, 95),   g=(0.8, 2.0)),
    'edge':      dict(d=(20, 30), a=(10, 20), P=(32, 42), w=(70, 150),  g=(1.8, 3.0)),
    'crimp':     dict(d=(14, 20), a=(5, 15),  P=(30, 36), w=(50, 90),   g=(2.8, 4.0)),
    'smallcrimp':dict(d=(10, 14), a=(5, 10),  P=(30, 34), w=(45, 70),   g=(4.0, 5.0)),
    'sloper':    dict(b=(10, 35), P=(34, 55), w=(90, 160), R=(16, 28),  g=(1.0, 4.0)),
    'pinch':     dict(w=(40, 100), P=(34, 50), L=(90, 135), g=(1.0, 4.5)),
    'pocket':    dict(fingers=(2, 4), d=(16, 24), a=(10, 25), g=(2.0, 4.0)),
    'fingeredge':dict(fingers=(2, 3), d=(16, 24), a=(10, 25), g=(2.0, 4.0)),
    'foot':      dict(d=(9, 32), a=(8, 18), w=(55, 85), g=(None, None)),
    'smear':     dict(b=(20, 40), w=(60, 85), g=(None, None)),
}
POCKET_W = {2: 42.0, 3: 58.0, 4: 78.0}   # opening width (2-finger >= 40, 3 >= 55, 4 >= 75)
POCKET_H = (28.0, 34.0)                  # opening height > 25 so it is never an entrapment gap
FINGER_W = {2: (38.0, 44.0), 3: (54.0, 60.0)}   # open edge between two side walls: room for 2 or 3 fingers only
CREASE_GRIP_DEG = 20.0                   # largest angle between neighbouring triangles where fingers go (mesh check)


def lip_radius(d):
    """Lip radius: 0.2 x depth, 3-8 mm (rounder than the report's 0.12 d minimum after hand testing;
    Lattice uses 0.5 d on its training rungs, Metric 1.5-4 mm)."""
    return max(3.0, min(8.0, 0.2 * d, d / 2.2))


# ---------------------------------------------------------------- set composition (report section 8)
COMPOSITION = [  # (type, count)
    ('jug', 20), ('minijug', 30), ('edge', 28), ('crimp', 12), ('smallcrimp', 5),
    ('pinch', 22), ('sloper', 14), ('fingeredge', 10), ('foot', 27), ('smear', 12),
]
THEMES = ['calligraphy', 'desertrose', 'skyline', 'limestone']
THEME_NAMES = {'calligraphy': 'Calligraphy', 'desertrose': 'Desert Rose', 'skyline': 'Doha Skyline',
               'limestone': 'Zekreet Limestone'}
assert sum(n for _, n in COMPOSITION) == 180
