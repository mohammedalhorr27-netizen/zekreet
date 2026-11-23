"""Zekreetboard Set 01 board placement for an adjustable 0-40 deg board.

Board (from the app): 2.80 m x 3.95 m, T-nuts on a 200 mm grid —
  main grid   13 columns x 19 rows (c = 0..12, r = 1..19)
  offset grid 12 columns x 18 rows (c = 0..11, j = 1..18), centred between main holes.
Coordinates below are grid-relative: main (c, r) at x = 200c, y = 200(r-1);
offset (c, j) at x = 200c + 100, y = 200(j-1) + 100.  Rows 1-3 are the foot band.

How the layout is chosen (training-board practice: Kilter / Tension / Moonboard):
  * Mirror symmetry about the centre column: holds go in left/right pairs of the
    same grip class and grade, rotations mirrored, so every problem can be mirrored
    at the same grade (Tension's approach).  Singles sit on the centre column.
  * Every 600 x 600 mm neighbourhood of the hand zone holds a mix of grades, so a
    problem of any grade can be set anywhere on the wall.
  * Angle-proof: at each board angle (0, 10, 20, 30, 40) the hold's grade comes from
    its 0/20/40 grade curve.  The optimiser keeps the count of holds that are <= V1,
    <= V2 ... at EVERY angle spread evenly, so the board still has a ladder of usable
    holds at 40 deg (where crimps and slopers grade up) and enough small holds at
    0 deg (where everything grades down).
  * Foot band (rows 1-3): the smallest holds (screw-on micros, small slopers and
    crimps), at least two feet within reach of each hand column.
  * Finish row: the top row carries the big V0 jugs.
  * Spacing: footprints may not overlap (8 mm clearance), measured with the real
    rotated footprint bounding circles.
  * Rotation: ~70 % upright, the rest sidepulls (+-90), diagonals (+-45) and a few
    underclings (180, jugs and mini-jugs only, never in the top 4 rows).
"""
import json, math, os, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ANGLES = [0, 10, 20, 30, 40]
NC, NR = 13, 19          # main grid
OC, OR = 12, 18          # offset grid


def gnum(v):
    return int(v[1:])


def grade_at(h, ang):
    a, b, c = (gnum(x) for x in h['gc'])
    if ang <= 20:
        return a + (b - a) * ang / 20
    return b + (c - b) * (ang - 20) / 20


def holes():
    H = []
    for c in range(NC):
        for r in range(1, NR + 1):
            H.append(dict(grid='main', c=c, r=r, x=200 * c, y=200 * (r - 1)))
    for c in range(OC):
        for j in range(1, OR + 1):
            H.append(dict(grid='off', c=c, r=j, x=200 * c + 100, y=200 * (j - 1) + 100))
    for i, h in enumerate(H):
        h['i'] = i
    return H


def mirror_hole(H, h):
    if h['grid'] == 'main':
        mc = NC - 1 - h['c']
    else:
        mc = OC - 1 - h['c']
    for q in H:
        if q['grid'] == h['grid'] and q['c'] == mc and q['r'] == h['r']:
            return q


def radius(h):
    return 0.5 * math.hypot(h['W'], h['H'])


def pair_key(h):
    # holds that can stand in for each other in a mirrored pair
    return (h['cls'], h['g'])


def layout(specs, seed=7):
    rng = random.Random(seed)
    H = holes()
    xc = 200 * (NC - 1) / 2
    left = [h for h in H if h['x'] < xc - 1]
    centre = [h for h in H if abs(h['x'] - xc) < 1]
    foot_y = 400          # rows 1-3 of the main grid / rows 1-2 offset
    top_y = 200 * (NR - 1)

    # ---- foot holds: the smallest, screw-ons first
    by_size = sorted(specs, key=lambda s: (s['so'] == 0, s['W'] * s['H']))
    n_feet = 30
    feet = by_size[:n_feet]
    hands = [s for s in specs if s not in feet]

    # ---- pair up hands (same class & grade), leftovers become centre singles
    from collections import defaultdict
    groups = defaultdict(list)
    for s in hands:
        groups[pair_key(s)].append(s)
    pairs, singles = [], []
    for k, g in groups.items():
        g = sorted(g, key=lambda s: s['W'] * s['H'])
        while len(g) >= 2:
            pairs.append((g.pop(0), g.pop(0)))
        singles += g
    # leftovers: pair within the same grade by size (a mirrored problem then
    # keeps its grade even if the grip class differs)
    left_ = []
    for gv in range(5):
        g = sorted([s for s in singles if s['g'] == gv], key=lambda s: s['W'] * s['H'])
        while len(g) >= 2:
            pairs.append((g.pop(0), g.pop(0)))
        left_ += g
    singles = left_
    fg = sorted(feet, key=lambda s: s['W'] * s['H'])
    fpairs = [(fg[i], fg[i + 1]) for i in range(0, len(fg) - 1, 2)]
    fsingles = fg[len(fpairs) * 2:]

    # ---- candidate sites (left half + centre column) for hands and feet
    hand_left = [h for h in left if h['y'] > foot_y]
    hand_ctr = [h for h in centre if h['y'] > foot_y]
    foot_left = [h for h in left if h['y'] <= foot_y]
    foot_ctr = [h for h in centre if h['y'] <= foot_y]

    # simulated annealing over assignments: state = dict site_index -> (spec, rot)
    def rotations(s, y):
        if s['mt'] == 'pinch':
            return [0, 0, 0, 30]
        opts = [0] * 7 + [45, 90, 90]
        if s['cls'] in ('Jug', 'Mini-jug') and y < top_y - 600 and y > foot_y + 200:
            opts += [180]
        return opts

    def place_initial():
        st = {}
        sites = hand_left[:]
        rng.shuffle(sites)
        # finish jugs on the top row first
        jp = [p for p in pairs if p[0]['cls'] == 'Jug']
        top_sites = [h for h in hand_left if h['y'] == top_y and h['grid'] == 'main']
        top_sites.sort(key=lambda h: h['x'])
        used = set()
        for site, p in zip(top_sites[1::2], jp[:3]):   # c = 1, 3, 5 and mirrors 11, 9, 7
            st[site['i']] = ('pair', p, 0)
            used.add(site['i'])
        rest = [p for p in pairs if not any(p is st[k][1] for k in st)]
        rest.sort(key=lambda p: -radius(p[0]))          # biggest first
        free = [h for h in sites if h['i'] not in used]
        free.sort(key=lambda h: rng.random())
        cs = hand_ctr[:]
        rng.shuffle(cs)
        for s in sorted(singles, key=lambda s: -radius(s)):
            for site in cs:
                if site['i'] in st or not fits(st, site, s, 0):
                    continue
                st[site['i']] = ('single', s, 0)
                break
            else:
                raise RuntimeError('no room for single ' + s['id'])
        for p in rest:
            for site in free:
                if site['i'] in st or not fits(st, site, p[0], 0):
                    continue
                st[site['i']] = ('pair', p, rng.choice(rotations(p[0], site['y'])))
                break
            else:
                raise RuntimeError('no room for pair ' + p[0]['id'])
        fl = foot_left[:]
        rng.shuffle(fl)
        for p in fpairs:
            for site in fl:
                if site['i'] in st or not fits(st, site, p[0], 0):
                    continue
                st[site['i']] = ('pair', p, 0)
                break
            else:
                raise RuntimeError('no room for foot pair')
        for s in fsingles:
            for site in foot_ctr:
                if site['i'] in st or not fits(st, site, s, 0):
                    continue
                st[site['i']] = ('single', s, 0)
                break
        return st

    def occupied(st):
        """Expand mirrored pairs to all physical positions: list of (hole, spec, rot)."""
        out = []
        for k, (kind, obj, rot) in st.items():
            h = H[k]
            if kind == 'pair':
                a, b = obj
                out.append((h, a, rot))
                out.append((mirror_hole(H, h), b, (-rot) % 360))
            else:
                out.append((h, obj, rot))
        return out

    def fits(st, site, s, rot, skip=None):
        r0 = radius(s)
        pts = [site]
        m = mirror_hole(H, site)
        if m is not None and m is not site:
            pts.append(m)
        if len(pts) == 2 and math.hypot(pts[0]['x'] - pts[1]['x'], pts[0]['y'] - pts[1]['y']) < 2 * r0 + 8:
            return False
        for (h, q, _) in occupied({k: v for k, v in st.items() if k != skip}):
            for p in pts:
                if math.hypot(h['x'] - p['x'], h['y'] - p['y']) < r0 + radius(q) + 8:
                    return False
        return True

    def cost(st):
        occ = occupied(st)
        hand = [(h, s, r) for h, s, r in occ if h['y'] > foot_y]
        c = 0.0
        # grade mix per window at each angle: every 600x600 window (stride 200)
        # should contain one hold <= each of V1..V4 (relative to angle)
        for ang in ANGLES:
            G = [(h['x'], h['y'], grade_at(s, ang)) for h, s, r in hand]
            for wx in range(0, 2400 - 600 + 1, 400):
                for wy in range(600, 3600 - 600 + 1, 400):
                    inwin = [g for x, y, g in G if wx <= x <= wx + 600 and wy <= y <= wy + 600]
                    n = len(inwin)
                    if n == 0:
                        c += 20
                        continue
                    easy = sum(g <= 1.0 for g in inwin)
                    mid = sum(1.0 < g <= 3.0 for g in inwin)
                    hard = sum(g > 3.0 for g in inwin)
                    c += 3.0 * (easy == 0) + 2.0 * (mid == 0) + 1.0 * (hard == 0 and ang <= 20)
                    c += 0.15 * abs(n - 5.5)
        # jugs evenly up the wall (V0 ladder at 40 deg)
        jy = sorted(h['y'] for h, s, r in hand if s['cls'] == 'Jug')
        gaps = np.diff([foot_y] + jy + [3600])
        c += 0.004 * float((np.maximum(gaps - 450, 0) ** 2).sum()) / 100
        # slopers and big pinches away from the top row; underclings low-mid only
        for h, s, r in hand:
            if s['cls'] == 'Sloper' and h['y'] >= top_y - 200:
                c += 2
        return c

    st = place_initial()
    best, bc = dict(st), cost(st)
    cur, cc = dict(st), bc
    locked = {k for k, v in st.items() if H[k]['y'] == top_y and v[0] == 'pair' and v[1][0]['cls'] == 'Jug'}
    keys = lambda d: [k for k in d if H[k]['y'] > foot_y and k not in locked]
    T0 = 4.0
    iters = 2500
    for it in range(iters):
        T = T0 * (1 - it / iters) + 0.02
        cand = dict(cur)
        ks = keys(cand)
        if rng.random() < 0.6:
            # swap the contents of two hand sites of the same kind
            a, b = rng.sample(ks, 2)
            if cand[a][0] != cand[b][0]:
                continue
            (ka, oa, ra), (kb, ob, rb) = cand[a], cand[b]
            cand[a], cand[b] = (kb, ob, rb), (ka, oa, ra)
            sa = ob[0] if kb == 'pair' else ob
            sb = oa[0] if ka == 'pair' else oa
            if not (fits(cand, H[a], sa, 0, skip=a) and fits(cand, H[b], sb, 0, skip=b)):
                continue
        else:
            # move one site to a free hole of the same type (pair/centre)
            a = rng.choice(ks)
            kind, obj, rot = cand[a]
            pool = hand_left if kind == 'pair' else hand_ctr
            site = rng.choice(pool)
            if site['i'] in cand:
                continue
            spec = obj[0] if kind == 'pair' else obj
            del cand[a]
            if not fits(cand, site, spec, 0):
                continue
            cand[site['i']] = (kind, obj, rng.choice(rotations(spec, site['y'])) if kind == 'pair' else 0)
        c2 = cost(cand)
        if c2 < cc or rng.random() < math.exp((cc - c2) / T):
            cur, cc = cand, c2
            if c2 < bc:
                best, bc = dict(cand), c2
    return H, occupied(best), bc


def led(h):
    if h['grid'] == 'main':
        return 37 * h['c'] + h['r'] - 1
    return 37 * h['c'] + 19 + 18 - h['r']


def report(occ):
    rows = []
    for h, s, rot in sorted(occ, key=lambda t: (t[0]['y'], t[0]['x'])):
        rows.append(dict(id=s['id'], name=s['name'], grid=h['grid'], c=h['c'], r=h['r'],
                         x=h['x'], y=h['y'], rot=rot, led=led(h), foot=h['y'] <= 400,
                         grade=['V0', 'V1', 'V2', 'V3', 'V4'][s['g']],
                         grade_by_angle={a: round(grade_at(s, a), 1) for a in ANGLES}))
    return rows


if __name__ == '__main__':
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    best = None
    for seed in (3, 7, 11):
        H, occ, c = layout(specs, seed)
        print('seed', seed, 'cost', round(c, 1), 'holds', len(occ))
        if best is None or c < best[2]:
            best = (H, occ, c)
    H, occ, c = best
    rows = report(occ)
    assert len({r['id'] for r in rows}) == 180, 'every hold placed exactly once'
    json.dump(rows, open(os.path.join(HERE, '..', 'project', 'board', 'set01-v8-placement.json'), 'w'), indent=1)
    print('written', len(rows))
