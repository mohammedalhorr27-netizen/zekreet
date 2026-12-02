"""Set 04 board layout: every hold's T-nut (or screw position), turn and mirror twin (report 3.1, 3.9, 3.10).

usage: python layout.py <out_dir>   writes <out>/layout.csv, <out>/layout.json and <out>/pictures/layout-board.png

Board: 2.80 x 3.95 m, main grid 13 columns (A-M) x 19 rows at 200 mm, offset grid between them (12 x 18): 463 T-nuts.
x is measured from the centre line (column G), y from the bottom edge; row 1 is 175 mm up.
  * rows 3-19 of the main grid carry the 200 bolt-on hand holds: 96 mirrored pairs (left twin in columns A-F, right
    twin in M-H, opposite turn) and 8 symmetric centre holds on column G; row 19 carries the 8 finish holds.
  * rows 3-7 (0.45-1.35 m, the start zone) are kept mostly easy and intermediate, so 0-20 deg problems can start;
    every grade's holds are spread over the board; every easy hold has another easy hold within reach below it.
  * the 12 screw-on micro crimps sit on the offset grid (rows 6.5-14.5), mirrored; they need no T-nut.
  * the 52 foot chips and smear pads are screwed into the foot zone (bottom 0.45 m) in mirrored pairs; the 10 in the
    bottom row nearest the centre are kicker feet (always allowed).
Turns are degrees clockwise from upright (the grip's open side facing up the wall). Seeded: same seed, same layout.
"""
import sys, os, json, glob, math, collections, random
import numpy as np
import manifold3d as m3

out = sys.argv[1] if len(sys.argv) > 1 else '..'
SEED = 4
rnd = random.Random(SEED)
COLS = 'ABCDEFGHIJKLM'
X = lambda c: (c - 6) * 200.0
Y = lambda r: 175.0 + (r - 1) * 200.0
reps = {}
for f in sorted(glob.glob(f'{out}/report/*.json')):
    r = json.load(open(f))
    reps[r['id']] = r
from spec import make_specs
specs = {s['id']: s for s in make_specs()}
TI = {'easy': 0, 'int': 1, 'adv': 2, 'hard': 3}


def tier_of(i):
    r = reps.get(i)
    t = (r or {}).get('grade', {}).get('tier') if r else None
    return t or specs[i]['p'].get('tier')


# ---- units
pairs = collections.defaultdict(list)
for s in specs.values():
    if s['hand'] == 'L':
        pairs[s['type']].append((s['id'], s['twin']))
centre = [s['id'] for s in specs.values() if s['hand'] == 'C']
bolt_types = ('jug', 'minijug', 'finish', 'edge', 'undercling', 'rail', 'crimp', 'fingeredge', 'pinch', 'sloper')
finish_pairs = pairs['finish']
hand_pairs = [u for t in bolt_types if t != 'finish' for u in pairs[t]]
cells = [(c, r) for r in range(3, 19) for c in range(6)] + [(0, 19), (3, 19)]
finish_cells = [(1, 19), (2, 19), (4, 19), (5, 19)]
units = hand_pairs + [None] * (len(cells) - len(hand_pairs))
rnd.shuffle(units)
ctype = {s: specs[s]['type'] for s in centre}
cen_rows = {'jug': [4, 19], 'minijug': [7, 13], 'pinch': [9, 15], 'edge': [11, 17]}
centre_pos = {}
for t, rows in cen_rows.items():
    ids = [i for i in centre if ctype[i] == t]
    for i, rr in zip(ids, rows):
        centre_pos[i] = (6, rr)


def points(units_):
    P, T, S = [], [], []
    for (c, r), u in zip(cells, units_):
        if u is None:
            continue
        t = TI.get(tier_of(u[0]), 0); ty = specs[u[0]]['type']
        P += [(c, r), (12 - c, r)]; T += [t, t]; S += [ty, ty]
    for (c, r), u in zip(finish_cells, finish_pairs):
        t = TI.get(tier_of(u[0]), 0)
        P += [(c, r), (12 - c, r)]; T += [t, t]; S += ['finish', 'finish']
    for i, (c, r) in centre_pos.items():
        P.append((c, r)); T.append(TI.get(tier_of(i), 0)); S.append(ctype[i])
    return np.array(P, float), np.array(T), np.array(S)


def cost(units_):
    P, T, S = points(units_)
    D2 = ((P[:, None] - P[None]) ** 2).sum(2) + np.eye(len(P)) * 1e9
    e = ((T[:, None] == T[None]) / D2).sum() / 2 + 0.6 * ((S[:, None] == S[None]) / D2).sum() / 2
    rows = P[:, 1]
    e += 2.0 * ((rows <= 7) & (T >= 2)).sum() - 0.4 * ((rows <= 7) & (T == 0)).sum()     # start zone: easy and V2
    easy = T == 0
    dr = rows[:, None] - rows[None]
    below = easy[None] & (dr > 0) & (dr <= 2) & (D2 <= 5.3)
    e += 3.0 * (easy & (rows >= 6) & ~below.any(1)).sum()                                  # easy lines bottom to top
    emp = [cells[k][1] for k, u in enumerate(units_) if u is None]
    e += 1.5 * sum(1 for r in emp if r <= 6)                                               # keep the start zone full
    return float(e)


cur = cost(units)
T0 = 0.5
N = 12000
for it in range(N):
    T = T0 * (1 - it / N) + 0.002
    i, j = rnd.sample(range(len(cells)), 2)
    if units[i] == units[j]:
        continue
    units[i], units[j] = units[j], units[i]
    new = cost(units)
    if new < cur or rnd.random() < math.exp((cur - new) / T):
        cur = new
    else:
        units[i], units[j] = units[j], units[i]


# ---- turns (clockwise degrees) for the left twin; the right twin gets the opposite turn
def turn(ty):
    u = rnd.random()
    if ty == 'undercling':
        return 180 + rnd.uniform(-15, 15)
    if ty in ('jug', 'minijug'):
        return rnd.uniform(-12, 12) if u < 0.8 else (rnd.choice([-1, 1]) * rnd.uniform(20, 40) if u < 0.95 else -rnd.uniform(55, 80))
    if ty == 'finish':
        return rnd.uniform(-8, 8)
    if ty == 'pinch':
        return rnd.uniform(-20, 20) if u < 0.7 else rnd.choice([-1, 1]) * rnd.uniform(60, 90)
    if ty == 'sloper':
        return rnd.uniform(-12, 12) if u < 0.7 else (rnd.choice([-1, 1]) * rnd.uniform(20, 40) if u < 0.9 else -rnd.uniform(50, 75))
    if ty in ('chip', 'smear'):
        return rnd.uniform(-20, 20) if ty == 'chip' else 0.0
    # edges, crimps, rails, finger edges, micro crimps: 50 % up, 30 % sidepulls (mostly leaning away from the centre),
    # 12 % diagonal, 8 % gastons
    if u < 0.50:
        return rnd.uniform(-15, 15)
    if u < 0.80:
        return (-1 if rnd.random() < 0.75 else 1) * rnd.uniform(55, 90)
    if u < 0.92:
        return rnd.choice([-1, 1]) * rnd.uniform(20, 45)
    return rnd.choice([-1, 1]) * rnd.uniform(100, 135)


rows_out = []


def add(i, c, r, rot, grid, kicker=False, xy=None):
    s = specs[i]
    x, y = (X(c), Y(r)) if xy is None else xy
    lab = (f"{COLS[int(c)]}{int(r)}" if grid == 'main' else
           (f"{COLS[int(math.floor(c))]}{COLS[int(math.floor(c)) + 1]}{r:g}" if grid == 'offset' else 'screwed'))
    rows_out.append(dict(id=i, name=s['name'], type=s['type'], tier=tier_of(i), hand=s['hand'], twin=s['twin'], pair=s['pair'],
                         fixing='screw-on' if s['type'] in ('micro', 'chip', 'smear') else 'bolt + pin',
                         grid=grid, c=round(float(c), 2), r=round(float(r), 2), position=lab, x_mm=round(float(x), 1),
                         y_mm=round(float(y), 1), turn_deg=round(float(rot), 1), kicker=kicker))


for (c, r), u in list(zip(cells, units)) + list(zip(finish_cells, finish_pairs)):
    if u is None:
        continue
    a, b = u
    rot = turn(specs[a]['type'])
    add(a, c, r, rot, 'main'); add(b, 12 - c, r, -rot, 'main')
for i, (c, r) in centre_pos.items():
    add(i, c, r, 0.0, 'main')
# micro crimps on the offset grid, mirrored (offset column i at x = (i + 0.5 - 6) * 200, twin at 11 - i)
offs = [(i + 0.5, j + 0.5) for j in range(6, 15) for i in range(6)]
rnd.shuffle(offs)
for (a, b), (c, r) in zip(pairs['micro'], offs):
    rot = turn('micro')
    add(a, c, r, rot, 'offset'); add(b, 12 - c, r, -rot, 'offset')
# feet: three staggered rows in the bottom 0.45 m, mirrored pairs; the five pairs nearest the centre of the bottom row
# are kicker feet
fp = pairs['chip'] + pairs['smear']
rnd.shuffle(fp)
slots = []
for k, yy in enumerate((95.0, 225.0, 355.0)):
    for n in range(9):
        xx = 75.0 + 140.0 * n + (70.0 if k == 1 else 0.0)
        if xx < 1330:
            slots.append((xx, yy, k == 0 and n < 5))
slots.sort(key=lambda q: (q[1], q[0]))
for (a, b), (xx, yy, kick) in zip(fp, slots):
    rot = turn(specs[a]['type'])
    add(a, 6 - xx / 200.0, (yy - 175.0) / 200.0 + 1, rot, 'free', kick, (-xx, yy))
    add(b, 6 + xx / 200.0, (yy - 175.0) / 200.0 + 1, -rot, 'free', kick, (xx, yy))
rows_out.sort(key=lambda q: q['id'])
assert len(rows_out) == len(specs), (len(rows_out), len(specs))


# ---- footprints on the board and clash check
def footprint(i):
    r = reps.get(i)
    if r is None:
        return None
    path = f"{out}/stl/{r['stem']}.stl"
    if not os.path.exists(path):
        return None
    import trimesh
    m = trimesh.load(path, force='mesh')
    v = m.vertices[m.vertices[:, 2] < 0.6][:, :2]
    if len(v) < 3:
        return None
    from scipy.spatial import ConvexHull
    return v[ConvexHull(v).vertices]


def placed(q, poly):
    th = math.radians(-q['turn_deg'])          # clockwise turn
    R2 = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    return poly @ R2.T + [q['x_mm'], q['y_mm']]


polys = {}
for q in rows_out:
    fpp = footprint(q['id'])
    if fpp is not None:
        polys[q['id']] = placed(q, fpp)
clash = []
ids = list(polys)
for a_ in range(len(ids)):
    for b_ in range(a_ + 1, len(ids)):
        A, B = polys[ids[a_]], polys[ids[b_]]
        if np.hypot(*(A.mean(0) - B.mean(0))) > 260:
            continue
        ca = m3.CrossSection([[tuple(p) for p in A]]); cb = m3.CrossSection([[tuple(p) for p in B]])
        ar = (ca ^ cb).area()
        if ar > 1.0:
            clash.append((ids[a_], ids[b_], round(ar)))
# free T-nuts: a nut is usable if no footprint covers a 32 mm circle round it
nuts = [(X(c), Y(r), 'main') for r in range(1, 20) for c in range(13)] + \
       [(X(i + 0.5), Y(j + 0.5), 'offset') for j in range(1, 19) for i in range(12)]
used_nuts = {(q['x_mm'], q['y_mm']) for q in rows_out if q['grid'] in ('main',)}
free = 0
for (x, y, g) in nuts:
    if (x, y) in used_nuts:
        continue
    blocked = False
    for P in polys.values():
        if np.hypot(*(P.mean(0) - [x, y])) > 150:
            continue
        c = m3.CrossSection([[tuple(p) for p in P]])
        if (c ^ m3.CrossSection.circle(16.0, 24).translate((x, y))).area() > 0.5:
            blocked = True
            break
    free += not blocked
summary = dict(holds=len(rows_out), bolt_on=sum(q['fixing'] == 'bolt + pin' for q in rows_out),
               screw_on=sum(q['fixing'] == 'screw-on' for q in rows_out), t_nuts=len(nuts),
               t_nuts_used=len(used_nuts), t_nuts_free_for_more_holds=free, clashes=clash)
print(summary)
import csv
with open(f'{out}/layout.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
    w.writeheader()
    w.writerows(rows_out)
json.dump(dict(board=dict(width_mm=2800, height_mm=3950, grid_mm=200, columns=COLS, row1_y_mm=175,
                          note='x from the centre line (column G), y from the bottom edge; turn = degrees clockwise'),
               summary=summary, holds=rows_out), open(f'{out}/layout.json', 'w'), indent=1)

# ---- picture
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
COL = {'easy': '#E8C872', 'int': '#7FB069', 'adv': '#4F86C6', 'hard': '#B5446E', None: '#8C8A85'}
fig, ax = plt.subplots(figsize=(14, 19.6), dpi=110)
ax.add_patch(Rectangle((-1400, 0), 2800, 3950, fc='#F3EEE4', ec='#555', lw=1.2))
ax.add_patch(Rectangle((-1400, 0), 2800, 450, fc='#E6DED0', ec='none'))
ax.text(-1380, 425, 'foot zone (screw-on feet)', fontsize=9, color='#666', va='top')
ax.axvline(0, color='#bbb', lw=0.8, ls='--')
for (x, y, g) in nuts:
    ax.plot(x, y, 'o', ms=2.2 if g == 'main' else 1.6, color='#999' if g == 'main' else '#c4c4c4')
for q in rows_out:
    P = polys.get(q['id'])
    col = COL.get(q['tier'], '#8C8A85') if q['type'] not in ('chip', 'smear') else '#5b5b5b'
    if P is not None:
        ax.add_patch(Polygon(P, closed=True, fc=col, ec='#333', lw=0.6, alpha=0.9))
    ax.text(q['x_mm'], q['y_mm'], q['id'][-3:], fontsize=5.5, ha='center', va='center', color='#111')
    tc = math.radians(q['turn_deg'])
    ax.annotate('', xy=(q['x_mm'] + 34 * math.sin(tc), q['y_mm'] + 34 * math.cos(tc)), xytext=(q['x_mm'], q['y_mm']),
                arrowprops=dict(arrowstyle='->', lw=0.5, color='#222'))
for k, c in enumerate(COLS):
    ax.text(X(k), 3950 + 40, c, ha='center', fontsize=9)
for r in range(1, 20):
    ax.text(-1400 - 50, Y(r), str(r), va='center', ha='right', fontsize=8)
handles = [Rectangle((0, 0), 1, 1, fc=COL[k]) for k in ('easy', 'int', 'adv', 'hard')] + [Rectangle((0, 0), 1, 1, fc='#5b5b5b')]
ax.legend(handles, ['easy (V0-V1 at 0°)', 'V2', 'V3', 'V4-V5', 'feet'], loc='upper center', fontsize=9, ncol=5,
          bbox_to_anchor=(0.5, 0.0), frameon=False)
ax.set_xlim(-1500, 1450); ax.set_ylim(-60, 4060)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Zekreet Board Set 04: layout (mirrored about column G; arrows point to each grip\'s open side)', fontsize=12, pad=26)
os.makedirs(f'{out}/pictures', exist_ok=True)
fig.savefig(f'{out}/pictures/layout-board.png', bbox_inches='tight')
print('written', f'{out}/layout.csv', f'{out}/pictures/layout-board.png')
