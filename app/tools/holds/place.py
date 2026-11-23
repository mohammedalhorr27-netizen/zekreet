import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Places the 180 Set 01 ASA v6 holds on the Zekreet board.
# Design (from MoonBoard / Tension / Kilter / Grasshopper practice, see notes in the report):
#   mirrored about column G, foot band in rows 1-3, starts in rows 4-7, densest core in rows 8-15,
#   sparse row 17, matchable finish jugs in rows 18-19, an X of jugs corner to corner plus a centre
#   ladder of jugs on G, the macro volume in the centre (G10), crimps and pockets in the core.
import json, math, random, collections, sys, os
from tmpl import T, full

H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen', 'holds.json')))
CLS = {'Jug': 'J', 'Mini-jug': 'M', 'Training edge': 'E', 'Advanced crimp': 'C', 'Sloper': 'S', 'Pinch': 'P',
       'Pocket · 2-finger': 'K', 'Pocket · 3-finger': 'K'}
for h in H:
    h['k'] = CLS[h['Z']['cls']]
    h['n'] = int(h['id'][1:])
byN = {h['n']: h for h in H}
COLS = 'ABCDEFGHIJKLM'
N48 = 48

# ---- fixed choices ----
FOOT_PAIRS = [(155, 159), (177, 178), (123, 124), (145, 146), (163, 174), (110, 111), (120, 137), (167, 179)]
FIXED = {('G', 10): 180, ('G', 1): 175, ('G', 3): 166, ('G', 19): 14, ('G', 5): 23}
UNDER = (8, 17)
foot_ids = {n for p in FOOT_PAIRS for n in p} | {175, 166}
fixed_ids = set(FIXED.values()) | set(UNDER) | foot_ids

# ---- cells ----
cells = []  # (col index, row, class)
for r in range(1, 20):
    f = full(r)
    for c, ch in enumerate(f):
        if ch != '.': cells.append((c, r, ch))
cell_at = {(c, r): ch for c, r, ch in cells}

# units: pairs (left cell c<6 with mirror 12-c) and singles (c==6)
pair_cells = collections.defaultdict(list)   # class -> [(c,r)] left cells
single_cells = collections.defaultdict(list)  # class -> [(6,r)]
for c, r, ch in cells:
    if (COLS[c], r) in FIXED: continue
    if c < 6: pair_cells[ch].append((c, r))
    elif c == 6: single_cells[ch].append((6, r))

pool = collections.defaultdict(list)
for h in H:
    if h['n'] in fixed_ids: continue
    pool[h['k']].append(h['n'])
# check counts per class
for k in set(list(pair_cells) + list(single_cells) + list(pool)):
    if k in 'fdXU': continue
    need = 2 * len(pair_cells[k]) + len(single_cells[k])
    if need != len(pool[k]): print('COUNT MISMATCH', k, need, len(pool[k])); sys.exit(1)

SYM_SHAPES = {'ell', 'rect', 'sq', 'hex', 'dia', 'star', 'shield', 'trap', 'teq', 'chev', 'chevu', 'cres', 'cresf', 'half', 't', 'drop', 'tear'}
def symmetric(h): return h['shape'] in SYM_SHAPES and 'taper' not in h['feats'] and 'tilt' not in ''.join(h['feats'])

def xy(c, r): return 200 + 200 * c, 200 * r   # mm; y up

# front-view outline radius at angle a (radians, y up), hold rotated clockwise by rot degrees
def radius(h, a, rot):
    # front view mirrors local x: local angle = pi - (a + rot)
    la = math.pi - (a + math.radians(rot))
    k = (la / (2 * math.pi) * N48) % N48
    k0 = int(math.floor(k)) % N48; k1 = (k0 + 1) % N48; t = k - math.floor(k)
    return h['rad'][k0] * (1 - t) + h['rad'][k1] * t

def gap(h1, p1, rot1, h2, p2, rot2):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]; d = math.hypot(dx, dy); a = math.atan2(dy, dx)
    return d - radius(h1, a, rot1) - radius(h2, a + math.pi, rot2)

CLEAR = 22  # mm of clear space between holds for fingers and the hex key

# ---- rotation rules ----
def rot_options(k, c, r, h):
    """candidate rotations for the LEFT-half (or G) cell, clockwise degrees, grip up = 0."""
    base = -math.degrees(h['spinExtra']) if abs(h['spinExtra']) > 0.01 else 0
    if h['n'] in UNDER: return [180]
    if r <= 3: return [base + a for a in (0, 10, -10, 20, -20)]
    if (k == 'J' and (r >= 17 or c == 6 or cell_role(c, r) == 'ladder')):
        return [base + a for a in (0, 8, -8, 15, -15)]
    if k == 'S': return [base + a for a in (0, 15, -15, 30, -30, 45, -45)]
    if k == 'K': return [base + a for a in (0, 10, -10, 20, -20)]
    if k == 'P': return [base + a for a in ((0, 20, -20, 30, -30) if (c + r) % 3 else (90, 75, 105, 0))]
    # edges, crimps, mini-jugs, side jugs: orientation drawn from the zone quota (see below)
    return None

LADDER = {(0, 5), (2, 7), (4, 9), (4, 13), (2, 15), (0, 17)}  # X of jugs (left half), mirrored automatically
def cell_role(c, r):
    cc = min(c, 12 - c)
    return 'ladder' if (cc, r) in LADDER else ''

# orientation quota by zone for E, C, M and non-ladder J cells (left-half cells)
rng = random.Random(2026)
ORIENT = {}
def zone(r): return 'foot' if r <= 3 else 'start' if r <= 7 else 'core' if r <= 15 else 'top'
free_cells = [(c, r, cell_at[(c, r)]) for c, r, ch in cells if c <= 6 and cell_at[(c, r)] in 'EMCJ'
              and (COLS[c], r) not in FIXED and r >= 4 and not (cell_at[(c, r)] == 'J' and (r >= 17 or c == 6 or cell_role(c, r)))]
# explicit side-pull jugs
SIDE_J = {(0, 12): 90, (2, 10): -70, (3, 12): 110, (3, 6): 0, (5, 16): 60}
by_zone = collections.defaultdict(list)
for c, r, ch in free_cells:
    if (c, r) in SIDE_J: ORIENT[(c, r)] = [SIDE_J[(c, r)]]; continue
    by_zone[zone(r)].append((c, r, ch))
# app 2.1: fewer underclings above the start zone. The board runs 0-40 deg and an undercling higher up is
# near-useless for V0-V4 climbers at 30-40 deg; low underclings still make good starts on a steep board.
QUOTA = {'start': {'under': 0.30, 'side': 0.20, 'angled': 0.15}, 'core': {'under': 0.12, 'side': 0.28, 'angled': 0.20},
         'top': {'under': 0.0, 'side': 0.15, 'angled': 0.30}}
for z, lst in by_zone.items():
    rng.shuffle(lst); n = len(lst); q = QUOTA[z]
    nu, ns, na = round(n * q['under']), round(n * q['side']), round(n * q['angled'])
    for i, (c, r, ch) in enumerate(lst):
        if i < nu: opts = [180, 160, -160, 140, -140]          # undercling / gaston
        elif i < nu + ns: s = rng.choice([1, -1]); opts = [s * 90, s * 75, s * 105, s * 60]   # side pull
        elif i < nu + ns + na: s = rng.choice([1, -1]); opts = [s * 30, s * 40, s * 20, s * 45]
        else: opts = [0, 10, -10, 15, -15]
        if c == 6 and opts[0] not in (0, 180): opts = [0, 10, -10]   # G singles stay symmetric: up or down
        ORIENT[(c, r)] = opts

def options(k, c, r, h):
    base0 = -math.degrees(h['spinExtra']) if abs(h['spinExtra']) > 0.01 else 0
    if c == 6 and r >= 4:   # holds on the mirror line stay symmetric: straight up, or straight down
        o = ORIENT.get((c, r), [0])
        return [base0 + (180 if o and abs(o[0]) >= 140 else 0)]
    o = rot_options(k, c, r, h)
    if o is not None: return o
    base = -math.degrees(h['spinExtra']) if abs(h['spinExtra']) > 0.01 else 0
    return [base + a for a in ORIENT.get((c, r), [0, 10, -10])]

# ---- state: assignment per class ----
state = {}
for k in pool:
    ids = pool[k][:]; rng.shuffle(ids); state[k] = ids

def build(state):
    place = {}  # (c,r) -> hold n
    for (cn, r), n in FIXED.items(): place[(COLS.index(cn), r)] = n
    place[(3, 4)], place[(9, 4)] = UNDER
    # foot band pairs: fill the f cells in order
    fcells = sorted([(c, r) for c, r, ch in cells if ch == 'f' and c < 6])
    for (c, r), (a, b) in zip(fcells, FOOT_ORDER): place[(c, r)] = a; place[(12 - c, r)] = b
    for k, ids in state.items():
        pc, sc = pair_cells[k], single_cells[k]
        for i, (c, r) in enumerate(pc): place[(c, r)] = ids[2 * i]; place[(12 - c, r)] = ids[2 * i + 1]
        for j, (c, r) in enumerate(sc): place[(c, r)] = ids[2 * len(pc) + j]
    return place

FOOT_ORDER = FOOT_PAIRS[:]

def solve_rot(place):
    """choose rotations greedily (left half + G), mirror to the right; returns rot map and collision list"""
    rot = {}
    order = sorted([p for p in place if p[0] <= 6], key=lambda p: (-(byN[place[p]]['dims'][0] * byN[place[p]]['dims'][1]), p[1]))
    for (c, r) in order:
        h = byN[place[(c, r)]]; k = h['k'] if h['n'] not in foot_ids else 'f'
        best, bestv = None, -1e9
        for i, a in enumerate(options(k, c, r, h)):
            worst = 1e9
            for (c2, r2), n2 in place.items():
                if (c2, r2) == (c, r) or abs(c2 - c) > 2 or abs(r2 - r) > 2: continue
                if (c2, r2) not in rot and not (c2 > 6 and (12 - c2, r2) in rot): continue
                a2 = rot.get((c2, r2), None)
                if a2 is None: a2 = -rot[(12 - c2, r2)]
                g = gap(h, xy(c, r), a, byN[n2], xy(c2, r2), a2)
                # the mirror partner of this very hold (same row) uses -a
                worst = min(worst, g)
            if c < 6:  # also check against own mirror image across G (only matters for F/H with G)
                pass
            v = min(worst, 60) - i * 1.5   # prefer the first (preferred) option when there is room
            if v > bestv: bestv, best = v, a
        rot[(c, r)] = best
    full_rot = {}
    for (c, r), a in rot.items():
        full_rot[(c, r)] = a
        if c < 6: full_rot[(12 - c, r)] = -a
    col = []
    ps = list(place)
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            p, q = ps[i], ps[j]
            if abs(p[0] - q[0]) > 2 or abs(p[1] - q[1]) > 2: continue
            g = gap(byN[place[p]], xy(*p), full_rot[p], byN[place[q]], xy(*q), full_rot[q])
            if g < CLEAR: col.append((p, q, g))
    return full_rot, col

FAM_OF = {h['n']: h['fam'] for h in H}

# ---- app 2.1: the board is adjustable 0-40 deg, so check the grade mix at 0, 10, 20, 30 and 40 deg ----
import numpy as np
ANGLES = (0, 10, 20, 30, 40)
def grade_at(h, a):
    g0, g20, g40 = (int(x[1:]) for x in h['Z']['gc'])
    return g0 + (g20 - g0) * a / 20 if a <= 20 else g20 + (g40 - g20) * (a - 20) / 20
GA = {h['n']: np.array([grade_at(h, a) for a in ANGLES]) for h in H}
TIER_W = np.array([1.0, 0.6, 0.3])
def angle_mix(place):
    """Every 3x3-hole patch (600 mm) of the hand zone should hold an easy (<= V1), a medium (V1-V3)
    and, up to 20 deg, a hard (> V3) hand hold at every board angle."""
    T = np.zeros((len(ANGLES), 3, 13, 20))
    for (cc, r), n in place.items():
        if r < 4 or n in foot_ids: continue
        g = GA[n]
        T[:, 0, cc, r] += g <= 1.0; T[:, 1, cc, r] += (g > 1.0) & (g <= 3.0); T[:, 2, cc, r] += g > 3.0
    W = sum(T[:, :, 1 + dc:12 + dc, 5 + dr:19 + dr] for dc in (-1, 0, 1) for dr in (-1, 0, 1))   # windows centred on B5..L18
    miss = (W == 0).astype(float)
    miss[3:, 2] = 0   # hard holds are plentiful at 30-40 deg; no need to ask for them
    return float((miss * TIER_W[None, :, None, None]).sum())
ANGLE_W = 0.6

def cost(state):
    place = build(state); c = ANGLE_W * angle_mix(place)
    for k in state:
        pc, sc = pair_cells[k], single_cells[k]; ids = state[k]
        for i, (cc, r) in enumerate(pc):
            a, b = byN[ids[2 * i]], byN[ids[2 * i + 1]]
            c += 3 * abs(a['g'] - b['g']) + abs(a['dims'][0] - b['dims'][0]) / 35 + abs(a['dims'][1] - b['dims'][1]) / 35
            c += 0.6 * (a['fam'] != b['fam'])
            for h in (a, b):  # height preferences within a class
                g = h['g']
                if k == 'S' and g >= 3 and r <= 6: c += 1.5
                if k == 'S' and g <= 2 and r >= 14: c += 1.0
                if k == 'K' and g >= 4 and r <= 8: c += 1.0
                if k == 'C' and g >= 4 and (r <= 6 or r >= 18): c += 1.2
                if k == 'E' and g >= 3 and r <= 5: c += 0.8
                if k == 'J' and r >= 18 and h['dims'][0] < 150: c += 1.0   # finish jugs you can match
                if k == 'J' and r >= 18 and h['n'] in (8, 17): c += 5
        for j, (cc, r) in enumerate(sc):
            h = byN[ids[2 * len(pc) + j]]
            if not symmetric(h): c += 2.5
            if k == 'S' and h['g'] >= 3 and r <= 7: c += 1.5
    # neighbouring holds: different family colours and not the same class twice in a row
    for (cc, r), n in place.items():
        for dc, dr in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            q = (cc + dc, r + dr)
            if q in place:
                if FAM_OF[place[q]] == FAM_OF[n]: c += 0.35
    # rough collision proxy: big neighbours in the same row
    for (cc, r), n in place.items():
        q = (cc + 1, r)
        if q in place:
            w = byN[n]['dims'][0] / 2 + byN[place[q]]['dims'][0] / 2
            if w > 200 - CLEAR: c += (w - (200 - CLEAR)) / 8
        q = (cc, r + 1)
        if q in place:
            w = byN[n]['dims'][1] / 2 + byN[place[q]]['dims'][1] / 2
            if w > 200 - CLEAR: c += (w - (200 - CLEAR)) / 12
    return c

def anneal(state, iters=60000, T0=3.0):
    cur = cost(state); best = (cur, {k: v[:] for k, v in state.items()})
    ks = [k for k in state if len(state[k]) > 1]
    for it in range(iters):
        Tt = T0 * (1 - it / iters) + 0.01
        k = rng.choice(ks); ids = state[k]; i, j = rng.sample(range(len(ids)), 2)
        ids[i], ids[j] = ids[j], ids[i]
        new = cost(state)
        if new <= cur or rng.random() < math.exp((cur - new) / Tt): cur = new
        else: ids[i], ids[j] = ids[j], ids[i]
        if cur < best[0]: best = (cur, {k: v[:] for k, v in state.items()})
    return best

if __name__ == '__main__':
    best_c, st = anneal(state)
    # foot band: try orders of the pairs to minimise collisions (small, try a few shuffles)
    place = build(st); rot, col = solve_rot(place)
    print('cost', round(best_c, 2), 'collisions', len(col))
    for p, q, g in sorted(col, key=lambda x: x[2])[:40]:
        print('  ', COLS[p[0]] + str(p[1]), byN[place[p]]['id'], COLS[q[0]] + str(q[1]), byN[place[q]]['id'], round(g))
    json.dump({'place': [[byN[n]['id'], c, r, round(rot[(c, r)])] for (c, r), n in sorted(place.items(), key=lambda x: (x[0][1], x[0][0]))],
               'state': st}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'))
