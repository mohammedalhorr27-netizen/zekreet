"""Zekreet Board Set 04 (v13): design rules as code.

Set 04 keeps every Set 03 (v12) safety rule and applies the research report "Zekreet Board Set 04: Design Rules
Learned from MoonBoard, Kilter and Tension" (2 Dec 2026). Numbers marked "ours" are engineering choices made while
implementing it. The generator refuses to export a hold that breaks any rule (see checks.py). Units: mm, deg, N, MPa.
"""
import math

# ---------------------------------------------------------------- safety (EN 12572-3 + skin/pulley limits)
R_MIN_ANY = 0.5          # EN 12572-3: no accessible edge sharper than this
R_CONTACT = 3.2          # report 3.4: every hand-hold surface a finger or palm loads (Tension's 1/8 in on 8-10 mm edges)
R_CONTACT_FOOT = 2.0     # foot chips and smear pads
R_MEASURE = 0.85         # the field-curvature measurement reads tight radii low: allowance (ours, calibrated on Set 03)
R_MIN_SHELL = 2.0        # decorative convex edges (ours)
GAP_BAN = (8.0, 25.0)    # EN: no gap 8-25 mm wide ...
GAP_DEPTH = 15.0         # ... deeper than 15 mm
SPIKE = (15.0, 40.0)     # EN: no point < 15 mm across sticking out > 40 mm
CREASE_GRIP_DEG = 20.0   # largest angle between neighbouring triangles where fingers go (mesh check)
# lip: smallest radius of the elliptical lip per type (report 3.3/3.4: jug >= 6, mini jug >= 5, edge 4-5, crimp 3-4,
# micro crimp 3.2, side-wall edge >= 4, foot chip >= 2)
LIP_MIN = {'jug': 6.0, 'minijug': 5.0, 'finish': 5.0, 'edge': 4.2, 'undercling': 4.2, 'rail': 4.2, 'fingeredge': 4.0,
           'crimp': 3.5, 'micro': 3.3, 'chip': 2.2}

# ---------------------------------------------------------------- edge comfort (Dec 2026, tester feedback on Set 04)
# A tester found some holds, jugs above all, "too sharp on the outside": the lip was round enough, but the outer
# shoulders, lip ends and theme relief (limestone pits, rose facets) were only held to R_MIN_ANY. comfort.py rounds
# every convex edge of the finished shape with a morphological opening (a ball rolled over the outside), so concave
# parts (the incut, pockets) and the mounting face stay as they are. Two radii per type, in mm:
#   contact: where fingers or the palm load the hold (the grip zone); for crimps and edges this is their LIP_MIN, so
#            the lip stays as crisp as the grade needs
#   wrap:    everywhere else above the wall band: shoulders, sides, lip ends, back edges a thumb or palm wraps over
# Sources: Bourne et al. 2011 (J Appl Biomech 27:40, fingertip skin pressure rises steeply as contact narrows);
# Schweizer 2001 (J Biomech 34:217, crimping loads the A2 pulley about 3 x the fingertip force; open grips load it
# less); Lattice Training, MXedge part 2 (front-edge radius is among the strongest comfort factors, 10 mm on their
# test rung); EN 12572-3 (no sharp accessible edges). The numbers are ours, to be checked by hand on reprinted pilots.
COMFORT_ON = True
COMFORT = {
    'jug':        {'contact': 8.0, 'wrap': 8.0},
    'finish':     {'contact': 7.0, 'wrap': 7.0},
    'minijug':    {'contact': 6.5, 'wrap': 6.0},
    'rail':       {'contact': 5.0, 'wrap': 6.0},
    'edge':       {'contact': 4.5, 'wrap': 5.0},
    'undercling': {'contact': 4.5, 'wrap': 5.0},
    'fingeredge': {'contact': 4.0, 'wrap': 5.0},
    'crimp':      {'contact': 3.5, 'wrap': 4.0},
    'micro':      {'contact': 3.3, 'wrap': 4.0},
    'pinch':      {'contact': 4.0, 'wrap': 5.0},
    'sloper':     {'contact': 10.0, 'wrap': 6.0},
    'chip':       {'contact': 2.2, 'wrap': 3.0},
    'smear':      {'contact': 2.0, 'wrap': 3.0},
}
COMFORT_CAP = 2.5        # where the full radius would take off more than this, use COMFORT_FALLBACK there (ours)
COMFORT_FALLBACK = 2.5   # radius for thin details (towers, crystal tips, finger-edge walls) so they stay (ours)
COMFORT_THIN_NEAR = 3.0  # thin details and this far round them get the fallback radius ...
COMFORT_THIN_FAR = 20.0  # ... fading back to the full radius by here: a slow change of radius leaves no tight spot (ours)
COMFORT_WALL_BAND = 4.0  # up to 4 mm above the wall the small COMFORT_FALLBACK radius: the footprint stays (ours) ...
COMFORT_WALL_RAMP = 12.0 # ... changing to the full radius over the next 12 mm (ours)
COMFORT_BLEND = 10.0     # mm over which the contact radius fades into the wrap radius outside the grip zone (ours)
R_WRAP_CHECK = 2.0       # checks.py: smallest measured radius outside the grip zone once the pass is on (ours)

# ---------------------------------------------------------------- hardware
# bolt-on: M10 ISO 7380 button head on a DIN 9021 washer (30 x 2.5) PRESSED IN after printing (report 3.6): an open
# 31 mm counterbore, 30.3 mm at the washer with three crush ribs to 29.7 mm. No print pause.
BORE_R = 5.5             # 11 mm bore
CB_R = 15.5              # 31 mm open counterbore above the washer
SEAT_R = 15.15           # 30.3 mm at the washer seat
RIB_R = 14.85            # crush ribs (0.15 mm interference on the 30 mm washer)
RIB_H = 3.0              # ribs run 3 mm up from the floor
WASHER_T = 2.5
WASHER_R = 15.0
HEAD_H = 5.5             # ISO 7380 M10 button head (dk 17.5 mm, k 5.5 mm)
HEAD_D = 17.5
HEAD_RECESS = 1.0        # head sits at least 1 mm below the surface
CB_WALL = 4.5            # solid plastic round the counterbore (ours)
FLOOR = {'XS': 10.0, 'S': 10.0, 'M': 12.0, 'L': 15.0}     # floor under the washer (floor-ladder test may raise them)
TORQUE = {'XS': 8, 'S': 8, 'M': 10, 'L': 10}              # Nm (re-torque after the first hot week)
PLY = 18.0
BOLT_LENGTHS = [30, 35, 40]                               # ISO 7380-1 M10 stock lengths used
BOLT_PAST_PLY = (2.0, 8.0)   # bolt tip runs 2-8 mm past the back of the ply: the whole T-nut thread is engaged
K_NUT = 0.20             # torque coefficient
MU_PLY = 0.30            # ASA on plywood
# wood screws: 5 mm countersunk for screw-on holds, 6 mm countersunk pins on bolt-on holds (ours: one 6 mm pin carries
# the EN rotation torque on most holds where one 5 mm pin cannot, report 3.6 aims for one pin per hold)
SCREW_R = 2.75
SCREW_HEAD_R = 5.0
SCREW_LENGTHS = [20, 25, 30, 35, 40]
PIN_R = 3.25             # 6.5 mm clearance hole
PIN_HEAD_R = 6.0         # 12 mm countersunk head
PIN_LENGTHS = [30, 35, 40, 45, 50]
SCREW_EMBED = 15.0       # pins: mm in the ply (3 mm short of the back face)
SCREW_T_MIN = 12.0       # a pin goes through >= 12 mm of solid ASA
SCREW_BEARING = 15.0     # MPa in-plane bearing in ASA (Set 03)
SCREW_F_MAX = 2000.0     # N per 6 mm pin (EC5 Johansen estimate for 6 mm in birch ply ~2.1 kN design; 5 mm was 1.6)
SCREW_MIN_DIST = 27.0    # pins from the bolt axis (clear of the counterbore wall)
# pins (report 3.6): one per bolt-on hold, two on jugs, rails and slopers; the pins ALONE carry the full EN rotation
# torque (1.5 kN at the most eccentric grip point); bolt friction is extra margin, not counted
PIN_MIN = {'jug': 2, 'rail': 2, 'sloper': 2}
PIN_MAX = {'jug': 3, 'rail': 3, 'sloper': 3}
PIN_MAX_DEFAULT = 2
ROT_FACTOR = 1.0
SCREW_REACH = {'dense': 39.0, 'mainline': 46.0}   # outline room round the bolt for the pins (ours)
# screw-on holds (micro crimps, foot chips, smear pads): two 5 mm countersunk screws, no T-nut (report 3.6)
SCREWON_TYPES = ('micro', 'chip', 'smear')
SCREWON_EMBED = (15.0, 16.5)   # mm in the 18 mm ply
SCREWON_T_MIN = 5.0      # ASA under the countersunk head: cone 2.25 mm + 2.75 mm (ours)
SCREW_PULL_MAX = 1600.0  # N per screw at 2.4 kN: EC5 design withdrawal of a 5 mm screw with 16 mm in birch ply ~1.7 kN
SCREW_PRELOAD = 800.0    # N per screw, snug (ours, for the clamped-base decision and the creep case)
# body carried on below the two screws of a screw-on hold: it moves the tipping edge away from the screws, which cuts
# their pull-out force (ours)
SCREWON_TAIL = {'micro': 30.0, 'chip': 18.0, 'smear': 4.0}

# ---------------------------------------------------------------- structure
F_EN = 2400.0            # EN 12572-3:2017 breakage-in-use, 1 minute
F_INSERT = 1500.0        # EN: insert force < 5 kN when the hold is loaded with 1.5 kN
INSERT_MAX = 5000.0
F_ROT = 1500.0           # EN rotation test
PULL_OUT_DEG = 20.0      # load tilted 20 deg out from the wall
ALLOW_Z = 7.0            # MPa across layers at 2.4 kN, 99.9th percentile (SF >= 1.5 vs 11 MPa interlayer)
ALLOW_Z_MAX = 10.0       # MPa across layers, largest nodal-averaged value outside modelling singularities
ALLOW_VM = 12.0          # MPa von Mises, 99.9th percentile
ALLOW_SUSTAINED = 4.0    # MPa largest principal tension under preload alone (creep at 60 C)
BREAK_MIN_KN = 7.2       # estimated breaking load >= 3 x 2.4 kN
E_MOD = 2100.0           # MPa, Bambu ASA Z modulus (conservative, isotropic model)
NU = 0.35
DENSITY = 1.07           # g/cm3 ASA
STRENGTH_Z = 31.0        # MPa Bambu ASA Z tensile (TDS v3), for the breaking-load estimate
STRENGTH_XY = 37.0


def mesh_k(r_corner):
    """Set 03's mesh check: a 1.6-2x finer mesh read the across-layer stress 25 % higher at a 2.4 mm back corner,
    16 % at 2.3 mm (half as fine) and 10 % at an 11 mm corner. Set 04 multiplies the solver's stress by this factor
    before the limits are applied (and divides the breaking-load estimate by it)."""
    return float(min(1.25, max(1.10, 1.25 - 0.02 * (r_corner - 2.5))))


# ---------------------------------------------------------------- envelopes
# dense: next-door T-nuts stay usable (141 mm diagonal grid) -> radius from the bolt <= 55; mainline (200 mm) <= 85;
# screw-on holds sit off the grid: free, radius <= 70 from their screw centre
# ---------------------------------------------------------------- rolled jug lip (Dec 18 2026, tester feedback on Set 04)
# The tester, holding a printed Mesa Jug: the lip stood up like a wall, so even rounded it pressed into the fingers
# where they wrap over it. On the jugs the ledge rose 20-30 deg to the lip and the face below it was nearly vertical:
# the fingers wrapped a corner of about 60-70 deg. Now the top of the face leans back (k mm in per mm of height over
# the top h mm, smoothed over e mm), so the lip falls away outward in a slope, and the incut is capped at a_max: the
# corner the fingers wrap opens to about 100 deg or more. The depth lost to the lean is put back behind the ledge where
# the body allows (spec.py). Numbers are ours, to be checked by hand on a reprinted jug.
ROLL = {'jug':     dict(k=0.80, h=12.0, e=8.0, a_max=18.0, m=1.0),
        'minijug': dict(k=0.90, h=8.0, e=6.0, a_max=14.0, m=1.0),
        'finish':  dict(k=0.70, h=8.0, e=6.0, a_max=14.0, m=1.0)}
ROLL_N_LOW = 2.0    # below the widest point the belly is a plain ellipse too, still thick at the bolt and screws
ROLL_R_TOP, ROLL_R_FIL = 14.0, 10.0   # the hollow of the S: rounder top over the pocket and a softer pocket floor
# Second look, same day: seen from the side the jug still read as a Z (lip, flat upright face, corner). The tester
# wants an S: the pocket hollow on the inside and, outside, one round belly from the bottom of the hold to the lip,
# with no upright face and no 90 deg corner. So the face is now part of an ellipse whose widest point (the full
# thickness P) sits partway down the face; at the lip it has fallen back by roll_setback and leans back m mm per mm
# of height (m = 1 is 45 deg). It reads a little more like a sloper, which the tester accepted.


def roll_setback(typ):
    """how far the lean moves the top of the lip back from the face (mm)"""
    r = ROLL[typ]
    return r['k'] * 0.5 * (r['h'] + math.sqrt(r['h'] ** 2 + r['e'] ** 2))


ENV_R = {'dense': 55.0, 'mainline': 85.0, 'free': 70.0}
# proud of the wall (report 3.3)
# (ours: edges, underclings, rails and crimps 2 mm over the report's estimates, because the stricter stress check
# (mesh factor) needs the body behind the ledge)
HEIGHT_MAX = {'jug': 45, 'minijug': 38, 'finish': 40, 'edge': 34, 'undercling': 34, 'rail': 32, 'crimp': 28, 'micro': 21,
              'fingeredge': 34, 'pinch': 45, 'sloper': 45, 'chip': 20, 'smear': 10}

# ---------------------------------------------------------------- geometry targets (report 3.3)
# d = EFFECTIVE depth, from the lip's tangent point to the back of the ledge (report 3.4), a = mid-ledge incut,
# fil = minimum back fillet, w = ledge width across the fingers
TYPES = {
    'jug':        dict(d=(26, 34), a=(15, 30), w=(70, 95), env='mainline', cls='L'),
    'minijug':    dict(d=(19, 27), a=(10, 20), w=(48, 62), env='dense', cls='M'),
    'finish':     dict(d=(18, 30), a=(10, 20), w=(72, 90), env='mainline', cls='M'),
    'edge':       dict(d=(13, 24), a=(0, 15), w=(48, 62), env='dense', cls='M'),
    'undercling': dict(d=(13, 22), a=(5, 15), w=(48, 62), env='dense', cls='M'),
    'rail':       dict(d=(12, 22), a=(0, 10), w=(100, 135), env='mainline', cls='M'),
    'crimp':      dict(d=(8.5, 17), a=(0, 10), w=(46, 58), env='dense', cls='S'),
    'micro':      dict(d=(7.5, 11), a=(0, 5), w=(60, 66), env='free', cls='SO'),
    'fingeredge': dict(d=(13, 22), a=(0, 15), env='dense', cls='M'),
    'chip':       dict(d=(7, 11), a=(3, 10), w=(30, 42), env='free', cls='SO'),
    'sloper':     dict(b=(25, 42), P=(30, 43), w=(70, 105), R=(12, 20), env='mainline'),
    'smear':      dict(b=(10, 25), w=(55, 80), env='free', cls='SO'),
    'pinch':      dict(w=(42, 70), L=(84, 110), P=(30, 43), env='mainline', cls='M'),
}
EDGE_TYPES = ('jug', 'minijug', 'finish', 'edge', 'undercling', 'rail', 'crimp', 'micro', 'fingeredge', 'chip')
FINGER_W = {2: (40.0, 42.0), 3: (56.0, 58.0)}   # open edge between two side walls: room for 2 or 3 fingers only
FINGER_WALL_H = 8.0      # side walls stand at most 8 mm above the ledge
FINGER_WALL_FLARE = 30.0 # inner wall faces lean out >= 30 deg so a finger can never wedge
FINGER_WALL_R = 4.0      # report 3.4: >= 4 mm on side-wall edges
FLAT_MIN = 0.6           # flat ledge (effective depth - back fillet) >= 60 % of the effective depth
FLAT_MIN_STRENGTH = 0.5  # ... or >= 50 % where a rounder back corner is needed for strength (ours)
FIL_MIN = 3.0            # back fillet >= max(3 mm, 0.25 x depth) (report 3.4); foot chips >= 2.5
FIL_FRAC = 0.25


def fillet_for(typ, d_eff):
    lo = FIL_MIN
    return min(max(lo, FIL_FRAC * d_eff), (1 - FLAT_MIN) * d_eff)


# ---------------------------------------------------------------- set composition (report 3.2), mirrored pairs (3.9)
# hand holds at 0 deg: easy V0-V1, intermediate V2, advanced V3, hard V4-V5. Every count except the centre holds is
# even: holds come in mirrored pairs (one core, two theme skins). (type, count, {tier: count}, centre holds)
COMPOSITION = [
    ('jug', 14, {'easy': 14}, 2),
    ('minijug', 28, {'easy': 28}, 2),
    ('finish', 8, {'easy': 6, 'int': 2}, 0),
    ('edge', 34, {'int': 22, 'adv': 12}, 2),
    ('undercling', 16, {'int': 10, 'adv': 6}, 0),
    ('rail', 10, {'easy': 4, 'int': 6}, 0),
    ('crimp', 34, {'int': 8, 'adv': 22, 'hard': 4}, 0),
    ('micro', 12, {'hard': 12}, 0),
    ('fingeredge', 8, {'adv': 4, 'hard': 4}, 0),
    ('pinch', 30, {'int': 12, 'adv': 10, 'hard': 8}, 2),
    ('sloper', 18, {'int': 4, 'adv': 8, 'hard': 6}, 0),
    ('chip', 40, {}, 0),
    ('smear', 12, {}, 0),
]
CENTRE_TIER = {'jug': 'easy', 'minijug': 'easy', 'edge': 'int', 'pinch': 'int'}
TIER_G = {'easy': (0.0, 1.6), 'int': (2.15, 2.85), 'adv': (3.15, 3.85), 'hard': (4.2, 5.0)}
THEMES = ['calligraphy', 'desertrose', 'skyline', 'limestone']
THEME_NAMES = {'calligraphy': 'Calligraphy', 'desertrose': 'Desert Rose', 'skyline': 'Doha Skyline',
               'limestone': 'Zekreet Limestone'}
assert sum(n for _, n, _, _ in COMPOSITION) == 264
assert sum(sum(t.values()) for _, _, t, _ in COMPOSITION) == 212
assert all(sum(t.values()) in (0, n) for _, n, t, _ in COMPOSITION)
assert all((n - c) % 2 == 0 for _, n, _, c in COMPOSITION)
