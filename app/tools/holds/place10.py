# Step 2 (Set 01 v10). Lays the v10 shapes out on the board and writes placement.json.
#
# v10 is a kit of 25 shapes, each printed several times (holdgen10/shapes10.py). Every shape stays within 70 mm of its
# fixing and every LED sits 85 mm below its T-nut, so any hold can go on any T-nut at any turn: the layout has no
# clearance rules to satisfy, and it can be re-set later without drilling.
#
# The layout is mirrored about column G (a hold at column c turned by rot has its twin at 12 - c turned by -rot).
#   rows 1-3     the foot band: 14 mini-jugs and 22 mm edges (the app uses them as feet only)
#   rows 4-19    164 hand holds on 208 T-nuts. Each grade's holds (V0 to V4 at 0 degrees) are spread evenly over the
#                whole board, so every grade has holds within reach everywhere and jug lines run bottom to top;
#                the same shape is never next to itself; rows 18-19 carry the finishes (V0-V2 holds only, upright);
#                every V0 or V1 hold has another within reach below it, so easy lines run from the bottom to the top
#   offset grid  foot chips: three of every four spots in rows 1.5-4.5, then one in four up to row 9.5 for feet higher up
# Turns: most holds are downpulls; from mini-jugs on, some are tilted, sidepulls (mostly facing away from the centre,
# the natural way to lean off them) and a few underclings between rows 5 and 11.
# Seeded: the same seed gives the same layout. Run: python3 place10.py [seed]
import json, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'repo', 'holdgen10'))
from shapes10 import SHAPES, BY

SEED = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 13   # 13 scored best of 12 seeds in layout_eval.cjs
rnd = random.Random(SEED); rng = np.random.default_rng(SEED)
CENTRE = ['J1', 'J1', 'J2', 'J2', 'M1', 'M1', 'E19', 'E19', 'E14', 'E14', 'E10', 'E10']     # column G
tier = lambda code: -1 if code is None else int(BY[code]['tier'][1])

# ---- units: 96 mirrored pairs (left cell, columns A-F) and 16 centre cells, rows 4-19
pairs = [(c, r) for r in range(4, 20) for c in range(6)]; singles = [(6, r) for r in range(4, 20)]
pair_shapes = []
for s in SHAPES:
    pair_shapes += [s['code']] * ((s['n'] - CENTRE.count(s['code'])) // 2)
pair_shapes += [None] * (len(pairs) - len(pair_shapes)); single_shapes = CENTRE + [None] * (len(singles) - len(CENTRE))
rnd.shuffle(pair_shapes); rnd.shuffle(single_shapes)


def cost(ps, ss):
    """Lower is better: same-grade holds spread out, same shapes apart, good finishes, gaps spread."""
    pts, ti, sh = [], [], []
    for (c, r), code in zip(pairs, ps):
        pts += [(c, r), (12 - c, r)]; ti += [tier(code)] * 2; sh += [code or '-'] * 2
    for (c, r), code in zip(singles, ss):
        pts.append((c, r)); ti.append(tier(code)); sh.append(code or '-')
    P = np.array(pts, float); ti = np.array(ti); sh = np.array(sh)
    D2 = ((P[:, None] - P[None]) ** 2).sum(2) + np.eye(len(P)) * 1e9
    same_t = ti[:, None] == ti[None]; same_s = sh[:, None] == sh[None]
    e = (same_t / D2).sum() / 2 + 2.0 * ((same_s & (ti[:, None] >= 0)) / D2).sum() / 2
    rows = P[:, 1]
    e += 6.0 * ((rows >= 18) & (ti >= 3)).sum() + 1.5 * ((rows == 19) & (ti < 0)).sum()      # finishes: good holds, top row mostly full
    e += 4.0 * ((rows == 19) & (ti == 2)).sum()
    e += 1.0 * ((rows <= 5) & (ti < 0)).sum()                                                 # starts: keep the low rows full
    # easy lines: every V0 or V1 hold from row 6 up has another one within reach one or two rows below it
    easy = (ti >= 0) & (ti <= 1); dr = rows[:, None] - rows[None]
    below = easy[None] & (dr > 0) & (dr <= 2) & (D2 <= 5.3)
    e += 3.0 * (easy & (rows >= 6) & ~below.any(1)).sum()
    return float(e)


cur = cost(pair_shapes, single_shapes); T0 = 0.6
for it in range(26000):
    T = T0 * (1 - it / 26000) + 0.002
    if rnd.random() < 0.88:
        i, j = rnd.sample(range(len(pairs)), 2); L = pair_shapes
    else:
        i, j = rnd.sample(range(len(singles)), 2); L = single_shapes
    if L[i] == L[j]: continue
    L[i], L[j] = L[j], L[i]
    new = cost(pair_shapes, single_shapes)
    if new < cur or rnd.random() < math.exp((cur - new) / T): cur = new
    else: L[i], L[j] = L[j], L[i]

# ---- turns (degrees clockwise) for a hold on the left half; its twin gets the opposite turn
def turn(code, r):
    k = BY[code]['cls']; x = rnd.random(); nat = -1 if rnd.random() < 0.75 else 1     # natural: the lip faces away from the centre
    if r >= 18: return 0 if x < 0.7 else nat * 20
    if k == 'Jug': a = 0 if x < 0.6 or code == 'J3' and x < 0.8 else 25 if x < 0.9 else 60
    elif k == 'Mini-jug': a = 0 if x < 0.4 else 30 if x < 0.7 else 90 if x < 0.9 else 180
    elif k == 'Training edge': a = 0 if x < 0.4 else 20 if x < 0.6 else 45 if x < 0.75 else 90 if x < 0.94 else 180
    elif k == 'Advanced crimp': a = 0 if x < 0.55 else 20 if x < 0.8 else 90
    elif k == 'Pinch': a = 0 if x < 0.5 else 25
    elif k == 'Sloper': a = 0 if x < 0.6 else 30
    else: a = 0 if x < 0.6 else 25 if x < 0.9 else 90
    if a == 180 and not 5 <= r <= 11: a = 90
    return a if a in (0, 180) else nat * a

place = []          # [shape, c, r, rot]
for (c, r), code in zip(pairs, pair_shapes):
    if code: t = turn(code, r); place += [[code, c, r, t], [code, 12 - c, r, -t if t != 180 else 180]]
for (c, r), code in zip(singles, single_shapes):
    if code: place.append([code, 6, r, 0])
# ---- foot band, rows 1-3: mirrored pairs on a fixed pattern
low = [s['code'] for s in SHAPES for _ in range(s['low'] // 2)]; rnd.shuffle(low)
LOW_CELLS = [(0, 2), (1, 1), (2, 3), (3, 1), (4, 2), (5, 3), (2, 1)]
for (c, r), code in zip(LOW_CELLS, low):
    place += [[code, c, r, 0], [code, 12 - c, r, 0]]
# ---- foot chips on the offset grid (column i + 0.5, row j + 0.5); mirror of i is 11 - i
chips = []
for j in range(1, 10):          # up to row 9.5: the library never used chips higher than that
    for i in range(6):
        if j <= 4: on = (i + 2 * j) % 4 != 0                       # rows 1.5-4.5: three of every four
        else: on = (i + 2 * j) % 4 == 1                             # higher up: one in four, staggered
        if on: chips.append((i, j))
kinds = ['F1' if j <= 2 or (i + j) % 2 == 0 else 'F2' for i, j in chips]
for (i, j), code in zip(chips, kinds):
    place += [[code, i + 0.5, j + 0.5, 0], [code, 11 - i + 0.5, j + 0.5, 0]]

# ---- ids: hand holds first (by shape, then bottom to top, left to right), then the foot band, then the chips
order = {s['code']: k for k, s in enumerate(SHAPES)}
grp = lambda p: 2 if BY[p[0]].get('foot') else 1 if p[2] <= 3 else 0
place.sort(key=lambda p: (grp(p), order[p[0]], p[2], p[1]))
out = [dict(id=f'H{k + 1:03d}', shape=p[0], c=p[1], r=p[2], rot=p[3]) for k, p in enumerate(place)]
json.dump({'seed': SEED, 'cost': round(cur, 2), 'holds': out}, open(os.path.join(HERE, 'placement.json'), 'w'), indent=0)
import collections
n = collections.Counter(p[0] for p in place)
print('seed', SEED, 'cost', round(cur, 2), '| holds', len(out), '| hand', sum(1 for p in place if grp(p) == 0), 'foot band', sum(1 for p in place if grp(p) == 1),
      'chips', sum(1 for p in place if grp(p) == 2), '|', ' '.join(f'{k}x{v}' for k, v in sorted(n.items(), key=lambda kv: order[kv[0]])))
rows = collections.defaultdict(dict)
for p in place:
    if grp(p) < 2: rows[p[2]][p[1]] = p[0]
if '-v' in sys.argv:
  for r in range(19, 0, -1): print(f'{r:2d} ' + ' '.join(f'{rows[r].get(c, "."):>3}' for c in range(13)))
