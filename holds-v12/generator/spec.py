"""The 180 holds of Zekreet Board Set 03 (v12): one spec per hold, deterministic.

Every hand hold gets a grade tier from rules.COMPOSITION (easy / intermediate / advanced / hard at 0 deg) and a
target grade spread evenly inside the tier; its depth (or sloper angle, or pinch width) is solved from the grade
model in grading.py. Shape parameters and theme details are random per hold. Themes are balanced inside every
type, so no theme means one difficulty.
"""
import math
import numpy as np
import rules as R
import grading as G

NAMES = {
    'calligraphy': ['Alif', 'Ba', 'Nun', 'Ra', 'Waw', 'Sin', 'Ha', 'Kaf', 'Lam', 'Mim', 'Ya', 'Dal', 'Ayn', 'Qaf', 'Fa',
                    'Ta', 'Jim', 'Sad', 'Dad', 'Zay', 'Shin', 'Kha', 'Ghayn', 'Tha', 'Dhal', 'Zha', 'Hamza', 'Nuqta',
                    'Kashida', 'Diwani', 'Thuluth', 'Naskh', 'Kufi', 'Ruqaa', 'Maghribi', 'Muhaqqaq', 'Tughra', 'Qalam',
                    'Midad', 'Raqq', 'Sukun', 'Shadda', 'Tanwin', 'Madda', 'Fatha', 'Kasra', 'Damma'],
    'desertrose': ['Gypsum', 'Petal', 'Crystal', 'Sabkha', 'Selenite', 'Rosette', 'Dune', 'Blade', 'Prism', 'Facet',
                   'Bloom', 'Shard', 'Quartz', 'Barchan', 'Erg', 'Mirage', 'Khor', 'Saltpan', 'Sandrose', 'Calcite',
                   'Geode', 'Spire', 'Lattice', 'Twin', 'Cluster', 'Fan', 'Corolla', 'Sepal', 'Halo', 'Ember', 'Glint',
                   'Rime', 'Flake', 'Plate', 'Wedge', 'Arete', 'Crest', 'Thorn', 'Vane', 'Tablet', 'Lens', 'Sheaf',
                   'Gleam', 'Sliver', 'Tessera', 'Mica', 'Chert'],
    'skyline': ['West Bay', 'Lusail', 'Pearl', 'Msheireb', 'Corniche', 'Katara', 'Souq', 'Aspire', 'Torch', 'Dafna',
                'Marina', 'Doha Tower', 'Al Bidda', 'Rumeilah', 'Fanar', 'Sheraton', 'Tornado', 'Mina', 'Old Port',
                'Lagoona', 'Onaiza', 'Najma', 'Mushaireb', 'Wakra', 'Simaisma', 'Al Sadd', 'Bin Mahmoud', 'Fereej',
                'Najada', 'Hazm', 'Musheireb', 'Gharrafa', 'Duhail', 'Rayyan', 'Abu Hamour', 'Salwa', 'Energy City',
                'Waterfront', 'Fox Hills', 'Qetaifan', 'Viva Bahriya', 'Porto', 'Lusail Plaza', 'Al Wahda', 'Seef',
                'Tower 22', 'Crescent'],
    'limestone': ['Zekreet', 'Mushroom', 'Strata', 'Ras Abrouk', 'Film City', 'Dukhan', 'Wadi', 'Mesa', 'Bir Zekreet',
                  'Jebel', 'Khashm', 'Hoodoo', 'Ledge', 'Cap Rock', 'Fossil', 'Tafoni', 'Plinth', 'Shelf', 'Terrace',
                  'Bluff', 'Escarp', 'Cuesta', 'Butte', 'Pillar', 'Nub', 'Knob', 'Scarp', 'Overhang', 'Pedestal',
                  'Erosion', 'Bedding', 'Hardpan', 'Caliche', 'Marl', 'Coquina', 'Oolite', 'Chalk', 'Dolomite', 'Bench',
                  'Rim', 'Lip', 'Shoulder', 'Saddle', 'Notch', 'Cove', 'Hollow', 'Basin'],
}
TYPE_NAME = {'jug': 'Jug', 'minijug': 'Mini Jug', 'edge': 'Edge', 'rail': 'Rail', 'crimp': 'Crimp',
             'smallcrimp': 'Micro Crimp', 'sloper': 'Sloper', 'pinch': 'Pinch', 'foot': 'Foot', 'smear': 'Smear Pad',
             'fingeredge': 'Finger Edge'}
EDGE_TYPES = ('jug', 'minijug', 'edge', 'rail', 'crimp', 'smallcrimp', 'foot', 'fingeredge')


def lerp(a, b, t):
    return a + (b - a) * t


CB = {'fingeredge': (0.15, 0.35), 'jug': (0.2, 0.4), 'minijug': (0.15, 0.35), 'edge': (0.15, 0.35), 'rail': (0.2, 0.4),
      'crimp': (0.15, 0.35), 'smallcrimp': (0.15, 0.35), 'foot': (0.15, 0.4)}
# body left behind the ledge (zb), upper-body height above the lip, per type (ours, sized to the height caps)
ZB = {'jug': (12, 15), 'minijug': (6, 9), 'edge': (8, 11), 'rail': (8, 11), 'crimp': (10, 13), 'smallcrimp': (13, 16),
      'fingeredge': (8, 11), 'foot': (6, 8)}
HUP = {'jug': (22, 28), 'minijug': (14, 18), 'edge': (12, 15), 'rail': (12, 15), 'crimp': (10, 13), 'smallcrimp': (10, 12),
       'fingeredge': (13, 16), 'foot': (7, 10)}


def zhead_of(cls):
    return R.FLOOR[cls] + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS


def size_cls(typ, P=0.0):
    if typ == 'sloper':
        return 'L' if P > 40 else 'M'
    return R.TYPES[typ]['cls']


def env_half_max(typ, d, a, P, td, r_side, cheek_ext, amp):
    """largest ledge half-width that keeps the footprint inside the envelope circle round the bolt (estimate;
    the outline is also clipped to the circle in shapes.py)"""
    T = R.TYPES[typ]
    cls = size_cls(typ, P)
    bore = R.HB_R if R.CAPTIVE[cls] else R.CB_R
    clear = max(7.0 if typ == 'foot' else 12.0, d * math.tan(math.radians(a)) + 4)
    du = clear + bore + 5.5 + 8.0
    Rr = R.ENV_R[T['env']] - 3.0 - amp
    return math.sqrt(max(Rr * Rr - du * du, 0.0)) - (P * td + r_side + 1.0) - cheek_ext


def edge_params(typ, th, rng, g_target=None, t=0.5, fingers=0):
    T = R.TYPES[typ]
    d0, d1 = T['d']
    dense = T['env'] == 'dense'
    a = float(rng.uniform(*T['a']))
    zb = float(rng.uniform(*ZB[typ]))
    h_up = float(rng.uniform(*HUP[typ]))
    r_side = float(rng.uniform(6, 7.5) if dense else rng.uniform(6.5, 8))
    draft = float(rng.uniform(6, 10) if typ in ('foot', 'fingeredge') else (rng.uniform(8, 12) if dense else rng.uniform(12, 18)))
    td = math.tan(math.radians(draft))
    # lip shape along the edge: small for dense holds (it counts against the envelope)
    if th == 'calligraphy':
        lip = (str(rng.choice(['wave', 'smile', 'tilt'])), float(rng.uniform(0.06, 0.10) if dense else rng.uniform(0.10, 0.16)))
        taper = float(rng.uniform(0.04, 0.08) * rng.choice([-1, 1]))
    elif th == 'limestone':
        lip = (str(rng.choice(['smile', 'frown', 'flat'])), float(rng.uniform(0.03, 0.08)))
        taper = float(rng.uniform(-0.04, 0.04))
    elif th == 'desertrose':
        lip = (str(rng.choice(['tilt', 'flat', 'frown'])), float(rng.uniform(0.04, 0.10)))
        taper = 0.0
    else:
        lip = (str(rng.choice(['flat', 'tilt'])), float(rng.uniform(0.03, 0.07)))
        taper = 0.0
    if lip[0] == 'tilt':
        lip = ('tilt', min(lip[1], 0.12))
    cheek = 0.0
    if typ == 'jug':
        cheek = float(rng.choice([0, 10, 12], p=[0.5, 0.25, 0.25]))
    if typ == 'fingeredge':
        cheek = float(rng.uniform(6.5, 7.5))        # side-wall thickness at the top
        w = float(rng.uniform(*R.FINGER_W[fingers]))
    else:
        w = float(rng.uniform(*T['w']))
    # elliptical lip: a along the ledge, b down the face; smallest radius a^2/b >= 1.8 mm by design
    la0, lb0 = T['lip']
    lip_a = la0 * float(rng.uniform(1.0, 1.08))
    lip_b = min(lb0 * float(rng.uniform(0.92, 1.05)), lip_a * lip_a / 1.8)   # designed >= 1.8 so it measures >= 1.5
    Hmax = R.HEIGHT_MAX[typ] - 1.5

    def shape_for(d):
        # as much body behind the ledge as the height cap allows: it carries the back corner, where a lip breaks
        P_ = float(min(max(d + zb, Hmax - float(rng.uniform(0.3, 1.5))), Hmax))
        P_ = max(P_, zhead_of(size_cls(typ, P_)) + 2.5)
        return P_

    if g_target is None:                     # jugs, mini jugs, feet: depth spread over the range (deep -> shallow)
        d = float(np.clip(lerp(min(d1, Hmax - ZB[typ][0]), d0, t) + rng.uniform(-0.5, 0.5), d0, d1))
    else:
        amp_guess = abs(lip[1]) * 30
        for _ in range(3):                   # width fits the envelope, depth hits the grade
            d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers, lip_a), d0, d1, g_target)
            P = shape_for(d)
            if T['env'] == 'dense' and typ != 'fingeredge':
                hmax = env_half_max(typ, d, a, P, td, r_side, 0.0, amp_guess)
                w = float(min(w, max(2 * hmax, T['w'][0] - 8)))
        d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers, lip_a), d0, d1, g_target)
        if abs(G.edge_g0(d, a, w, typ, fingers, lip_a) - g_target) > 0.15:
            # the depth range alone can't reach the grade: move the incut inside its range too
            a = G.solve(lambda aa: G.edge_g0(d, aa, w, typ, fingers, lip_a), T['a'][0], T['a'][1], g_target)
            d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers, lip_a), d0, d1, g_target)
    P = shape_for(d)
    d = float(min(d, P - 5.0))
    # back fillet: as round as the 60 % flat-ledge rule allows (it carries the lip's root stress), within the type range
    r_fil = float(max(1.5, min(T['fil'][1] + 3.0, (1 - R.FLAT_MIN) * d - lip_a)))
    if taper:
        taper = float(np.sign(taper) * min(abs(taper), (d1 - d) / d * 0.9 + 1e-3, (d - d0 * 0.95) / d))
    p = dict(d=d, a=a, P=P, w=w, cheek=cheek, h_up=h_up, r_fil=r_fil, lip_a=lip_a, lip_b=lip_b, r_lip=lip_b,
             h_low=40.0, kf=float(rng.uniform(0.03, 0.15)), kb=float(rng.uniform(0.10, 0.22)),
             br=float(rng.uniform(38, 45) if dense else rng.uniform(45, 52)),
             r_top=float(rng.uniform(6, 8) if dense else rng.uniform(8, 11)), cb=float(rng.uniform(*CB[typ])),
             r_bot=float(rng.uniform(6, 9)), r_side=r_side, draft=draft, lip=lip, taper=taper,
             bulge=float(rng.uniform(3, 7) if dense else rng.uniform(5, 12)),
             pillow_w=float(rng.uniform(9, 13) if dense else rng.uniform(16, 24)), pillow_h=float(rng.uniform(4, 8)),
             env=T['env'], cls=size_cls(typ, P))
    if typ == 'fingeredge':
        p['fingers'] = fingers
        p['wall_h'] = R.FINGER_WALL_H
        if fingers == 3:                     # 56-58 mm between the walls does not fit the 110 mm dense circle
            p['env'] = 'mainline'
    return p


def sloper_params(typ, th, rng, g_target=None, t=0.5):
    T = R.TYPES[typ]
    if typ == 'sloper':
        w = float(rng.uniform(*T['w']))
        if g_target is None:
            b = lerp(*T['b'], t)
        else:
            b = G.solve(lambda bb: G.sloper_g0(bb, w), T['b'][0], T['b'][1], g_target)
        P = float(rng.uniform(*T['P'])); Rr = float(rng.uniform(*T['R']))
        Rr = min(Rr, P - 6)
        h_low = 40.0
        draft = float(rng.uniform(12, 18)); r_side = float(rng.uniform(8, 11))
        pw, ph = float(rng.uniform(14, 22)), float(rng.uniform(3, 6))
    else:   # smear pad: a low wedge, face 10-25 deg off the wall (code angle b = 90 - that)
        tilt = lerp(*T['b'], t) + rng.uniform(-0.8, 0.8)
        b = 90.0 - float(np.clip(tilt, *T['b']))
        P = R.HEIGHT_MAX['smear'] - 0.5         # flat top round the bolt: the head needs 19 mm
        w = float(rng.uniform(*T['w'])); Rr = float(rng.uniform(5, 7))
        h_low = 30.0
        draft = float(rng.uniform(8, 12)); r_side = float(rng.uniform(6, 8))
        pw, ph = 0.0, 0.0
    lip = ('flat', 0.0)
    if th == 'calligraphy':
        lip = ('wave', float(rng.uniform(0.05, 0.10)))
    elif th == 'limestone':
        lip = ('smile', float(rng.uniform(0.03, 0.06)))
    cls = size_cls(typ, P)
    return dict(b=float(b), P=float(P), w=w, R=float(Rr), h_low=h_low, kf=float(rng.uniform(0.03, 0.12)) if typ == 'sloper' else 0.0,
                cb=float(rng.uniform(0.35, 0.8)), r_bot=float(rng.uniform(6, 10)), r_side=r_side, draft=draft, lip=lip,
                bulge=float(rng.uniform(3, 8)), pillow_w=pw, pillow_h=ph, env=T['env'], cls=cls)


PINCH_CFG = {   # tier -> (faces incut, thumb catch mm, width range searched)
    'int': ((1, 2), (10, 14), (42, 66)),
    'adv': ((1, 1), (0, 9), (48, 74)),
    'hard': ((0, 0), (0, 0), (60, 80)),
}


def pinch_params(typ, th, rng, tier_, g_target):
    T = R.TYPES['pinch']
    P = float(rng.uniform(*T['P']))
    L = float(rng.uniform(*T['L']))
    (n0, n1), (c0, c1), (w0, w1) = PINCH_CFG[tier_]
    inc = int(rng.integers(n0, n1 + 1))
    cap = float(rng.uniform(c0, c1)) if c1 > 0 else 0.0
    if tier_ == 'adv' and rng.random() < 0.5:
        cap = 0.0
    if tier_ == 'int':
        # two incut faces and a big thumb catch can leave even the widest blade easier than V2: then one face,
        # then a smaller catch, then a wider blade (no extra random draws, so the other pinches don't change)
        short = lambda: G.pinch_g0(w1, inc, cap) < g_target - 0.05
        if short() and inc == 2:
            inc = 1
        if short() and cap >= 12:
            cap = 11.5
        if short():
            w1 = 72.0
    w_top = G.solve(lambda ww: G.pinch_g0(ww, inc, cap), w0, w1, g_target)
    ang = [float(rng.uniform(6, 9)) for _ in range(2)]
    aL = ang[0] if inc == 2 else 0.0
    aR = ang[1] if inc >= 1 else 0.0
    tl, tr_ = math.tan(math.radians(aL)), math.tan(math.radians(aR))
    # the captive washer pocket (32 mm + 4 mm walls) sits 12-15 mm up: the blade must be >= 40 mm wide there
    zpk = R.FLOOR['M'] + R.POCKET_H + 1.0
    if w_top - (P - zpk) * (tl + tr_) < 40.0:
        k = max(0.0, (w_top - 40.0) / max(1e-6, (P - zpk) * (tl + tr_)))
        aL = math.degrees(math.atan(tl * k)); aR = math.degrees(math.atan(tr_ * k))
        tl, tr_ = math.tan(math.radians(aL)), math.tan(math.radians(aR))
    wb = w_top - P * (tl + tr_)
    return dict(P=P, L=L, wb=float(wb), w=float(w_top), aL=float(aL), aR=float(aR), cap=cap,
                tcap=float(rng.uniform(13, 16)) if cap > 0 else 0.0,
                r_t=float(rng.uniform(4.5, 6.0)), r_e=float(rng.uniform(14, 20)), r_fil=5.0,
                acap=float(rng.uniform(10, 18)), ycap=float(rng.uniform(-0.15, 0.15) * L),
                bow=float(rng.uniform(5, 8) if th == 'calligraphy' else rng.uniform(0, 2)),
                arch=float(rng.uniform(3, 8)),
                steps=[[float(rng.uniform(-0.25, 0.3) * L), float(rng.uniform(4, 7))]] + ([[float(rng.uniform(0.3, 0.38) * L), float(rng.uniform(3, 5))]] if rng.random() < 0.5 else []),
                wave=float(rng.uniform(32, 50)), ph=float(rng.uniform(0, 6.28)), env=T['env'], cls='M', inc_faces=inc)


def theme_params(th, rng, p):
    if th == 'limestone':
        return dict(lam=float(rng.uniform(10, 14)), strata=float(rng.uniform(0.7, 1.1)), ph=float(rng.uniform(0, 6.28)),
                    erode=float(rng.uniform(0.5, 0.9)), pit_sp=float(rng.uniform(14, 20)), pit_r=float(rng.uniform(4.5, 6.0)),
                    pit_a=float(rng.uniform(1.4, 2.4)), pit_keep=int(rng.integers(35, 60)))
    if th == 'skyline':
        return dict(win=[float(rng.uniform(8, 10)), float(rng.uniform(9, 12)), 0, 0], win_a=float(rng.uniform(0.6, 0.8)))
    if th == 'calligraphy':
        return dict(groove=float(rng.uniform(0.8, 1.0)), groove_u=float(p.get('h_up', 10) * rng.uniform(0.5, 0.9) + 6),
                    dot=bool(rng.random() < 0.6))
    return dict(nfacets=int(rng.integers(4, 7)))


FINGER_PLAN = [(3, 'int'), (2, 'adv'), (3, 'int'), (2, 'hard'), (3, 'adv'), (2, 'adv'), (3, 'int'), (3, 'adv'),
               (2, 'hard'), (3, 'int')]


def make_specs():
    specs = []
    idx = 0
    for ti, (typ, n, tiers) in enumerate(R.COMPOSITION):
        rng = np.random.default_rng(20261201 + ti)
        order = rng.permutation(n)
        # tier of every hold of this type, then a target grade spread evenly inside each tier
        tl = []
        for k in ('easy', 'int', 'adv', 'hard'):
            tl += [k] * tiers.get(k, 0)
        if typ == 'fingeredge':
            tl = [tq for _, tq in FINGER_PLAN]
        tl = [tl[j] for j in rng.permutation(len(tl))] if tl and typ != 'fingeredge' else tl
        targets = [None] * n
        for k in sorted(set(tl)):              # sorted: a bare set iterates in a different order every run
            ii = [j for j in range(n) if tl[j] == k]
            g0, g1 = R.TIER_G[k]
            for r_, j in enumerate(rng.permutation(len(ii))):
                targets[ii[j]] = g0 + (g1 - g0) * (r_ + 0.5) / len(ii)
        used = set()
        for i in range(n):
            th = R.THEMES[(i + ti) % 4]
            t = (order[i] + 0.5) / n
            hrng = np.random.default_rng(6000 + idx)
            tier_ = tl[i] if tl else None
            gt = targets[i] if tier_ not in (None, 'easy') else None
            if typ in ('jug', 'minijug', 'foot'):
                p = edge_params(typ, th, hrng, None, t)
            elif typ in ('edge', 'rail', 'crimp', 'smallcrimp'):
                p = edge_params(typ, th, hrng, gt)
            elif typ == 'fingeredge':
                fz = FINGER_PLAN[i][0]
                p = edge_params(typ, th, hrng, gt, fingers=fz)
            elif typ in ('sloper', 'smear'):
                p = sloper_params(typ, th, hrng, gt, t)
            else:
                p = pinch_params(typ, th, hrng, tier_, gt)
            p['tier'] = tier_
            p['g_target'] = None if gt is None else round(float(gt), 2)
            q = theme_params(th, hrng, p)
            words = NAMES[th]
            k = (idx * 7 + i) % len(words)
            while (th, words[k]) in used:
                k = (k + 1) % len(words)
            used.add((th, words[k]))
            name = f"{words[k]} {TYPE_NAME[typ]}"
            if typ == 'fingeredge':
                name = f"{words[k]} {p['fingers']}-Finger Edge"
            specs.append(dict(id=f'Z3-{idx + 1:03d}', type=typ, theme=th, seed=9000 + idx, t=float(t), p=p, q=q, name=name))
            idx += 1
    return specs


if __name__ == '__main__':
    S = make_specs()
    import collections
    print(len(S), collections.Counter((s['type'], s['theme']) for s in S).most_common(5))
    for s in S[:3]:
        print(s['id'], s['name'], {k: (round(v, 1) if isinstance(v, float) else v) for k, v in s['p'].items()})
