"""The 180 holds of Zekreet Board Set 02 (v11): one spec per hold, deterministic.

Difficulty parameters are spread evenly (stratified) inside each type's range from rules.TYPES,
so no two holds of a type sit on the same depth/incut; shape parameters and theme details are random
per hold. Themes are balanced inside every type, so no theme means one difficulty.
"""
import math
import numpy as np
import rules as R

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
TYPE_NAME = {'jug': 'Jug', 'minijug': 'Mini Jug', 'edge': 'Edge', 'crimp': 'Crimp', 'smallcrimp': 'Micro Crimp',
             'sloper': 'Sloper', 'pinch': 'Pinch', 'pocket': 'Pocket', 'foot': 'Foot', 'smear': 'Smear Pad',
             'fingeredge': 'Finger Edge'}


def lerp(a, b, t):
    return a + (b - a) * t


CB = {'fingeredge': (0.3, 0.55), 'jug': (0.2, 0.4), 'minijug': (0.25, 0.5), 'edge': (0.3, 0.6), 'crimp': (0.3, 0.6), 'smallcrimp': (0.3, 0.6), 'foot': (0.3, 0.7)}


def edge_params(typ, th, t, rng, fingers=0):
    T = R.TYPES[typ]
    d0, d1 = T['d']
    d = lerp(d1, d0, t) + rng.uniform(-0.6, 0.6)          # stratified: easy (deep) to hard (shallow)
    d = float(np.clip(d, d0, d1))
    a = float(rng.uniform(*T['a']))
    if typ == 'jug':
        P = float(np.clip(d + rng.uniform(16, 24), *T['P'])); w = float(rng.uniform(85, 125))
        cheek = float(rng.choice([0, 10, 13], p=[0.4, 0.3, 0.3])); h_up = rng.uniform(24, 32); r_fil = rng.uniform(8, 10)
        h_low = 50
    elif typ == 'minijug':
        P = float(np.clip(d + rng.uniform(12, 18), *T['P'])); w = float(rng.uniform(55, 80))
        cheek = float(rng.choice([0, 9, 11], p=[0.5, 0.25, 0.25])); h_up = rng.uniform(18, 24); r_fil = rng.uniform(6, 8)
        h_low = 44
    elif typ == 'edge':
        P = float(np.clip(d + rng.uniform(9, 13), 32, 42)); w = float(rng.uniform(70, 120))
        cheek = float(rng.choice([0, 10], p=[0.8, 0.2])); h_up = rng.uniform(15, 20); r_fil = rng.uniform(5, 6)
        h_low = 40
    elif typ == 'crimp':
        P = float(np.clip(d + rng.uniform(12, 16), 30, 36)); w = float(rng.uniform(*T['w']))
        cheek = 0.0; h_up = rng.uniform(13, 17); r_fil = rng.uniform(4.5, 5.5)
        h_low = 42
    elif typ == 'smallcrimp':
        P = float(np.clip(d + rng.uniform(17, 21), 30, 34)); w = float(rng.uniform(*T['w']))
        cheek = 0.0; h_up = rng.uniform(12, 15); r_fil = 4.5
        h_low = 42
    elif typ == 'fingeredge':
        P = float(np.clip(d + rng.uniform(14, 18), 32, 44)); w = float(rng.uniform(*R.FINGER_W[fingers]))
        cheek = float(rng.uniform(12, 15)); h_up = rng.uniform(20, 26); r_fil = rng.uniform(6, 8)
        h_low = 40
    else:  # foot
        P = float(np.clip(d + rng.uniform(12, 16), 30, 44)); w = float(rng.uniform(48, 70))
        cheek = 0.0; h_up = rng.uniform(8, 12); r_fil = 4.0
        h_low = 30
    r_lip = float(np.clip(R.lip_radius(d) * rng.uniform(0.95, 1.1), 3.0, min(8.0, d / 2.2)))
    wedge = math.radians(90 - a) / 2
    r_lip = float(max(3.0, min(r_lip, 0.4 * d * math.tan(wedge))))
    if th == 'calligraphy':
        lip = (str(rng.choice(['wave', 'smile', 'tilt'])), float(rng.uniform(0.10, 0.18)))
        taper = float(rng.uniform(0.10, 0.18) * rng.choice([-1, 1]))
    elif th == 'limestone':
        lip = (str(rng.choice(['smile', 'frown', 'flat'])), float(rng.uniform(0.04, 0.10)))
        taper = float(rng.uniform(-0.06, 0.06))
    elif th == 'desertrose':
        lip = (str(rng.choice(['tilt', 'flat', 'frown'])), float(rng.uniform(0.05, 0.14)))
        taper = 0.0
    else:
        lip = (str(rng.choice(['flat', 'tilt'])), float(rng.uniform(0.03, 0.09)))
        taper = 0.0
    if lip[0] == 'tilt':
        lip = ('tilt', min(lip[1], 0.22))
    # taper keeps the whole ledge inside the type's depth range
    if taper:
        taper = float(np.sign(taper) * min(abs(taper), (T['d'][1] - d) / d * 0.95, (d - T['d'][0] * 0.95) / d))
    p = dict(d=d, a=a, P=P, w=w, cheek=cheek, h_up=float(h_up), r_fil=float(r_fil), r_lip=r_lip, h_low=float(h_low),
             kf=float(rng.uniform(0.03, 0.22)), kb=float(rng.uniform(0.10, 0.28)), br=float(rng.uniform(50, 56)),
             r_top=float(rng.uniform(8, 12)), cb=float(rng.uniform(*CB[typ])), r_bot=float(rng.uniform(6, 10)),
             r_side=float(rng.uniform(6, 8) if typ == 'foot' else rng.uniform(8, 12)),
             draft=float(rng.uniform(8, 14) if typ == 'foot' else rng.uniform(14, 26)), lip=lip, taper=taper,
             bulge=float(rng.uniform(5, 14)) * (0.5 if typ == 'foot' else 1.0),
             pillow_w=float(rng.uniform(10, 14) if typ == 'foot' else rng.uniform(18, 30)), pillow_h=float(rng.uniform(4, 9)))
    return p


def sloper_params(typ, th, t, rng):
    T = R.TYPES[typ]
    if typ == 'sloper':
        b = lerp(*T['b'], t) + rng.uniform(-0.8, 0.8)
        P = float(rng.uniform(*T['P'])); w = float(rng.uniform(*T['w'])); Rr = float(rng.uniform(*T['R']))
        h_low = 40.0
    else:
        b = lerp(*T['b'], t) + rng.uniform(-0.8, 0.8)
        P = float(rng.uniform(30, 36)); w = float(rng.uniform(*T['w'])); Rr = float(rng.uniform(15, 18))
        h_low = 32.0
    b = float(np.clip(b, *T['b']))
    lip = ('flat', 0.0)
    if th == 'calligraphy':
        lip = ('wave', float(rng.uniform(0.06, 0.12)))
    elif th == 'limestone':
        lip = ('smile', float(rng.uniform(0.03, 0.07)))
    return dict(b=b, P=P, w=w, R=Rr, h_low=h_low, kf=float(rng.uniform(0.05, 0.2)), cb=float(rng.uniform(0.35, 0.8)),
                r_bot=float(rng.uniform(7, 11)), r_side=float(rng.uniform(8, 12)), draft=float(rng.uniform(14, 26)), lip=lip, bulge=float(rng.uniform(4, 10)), pillow_w=float(rng.uniform(16, 26)), pillow_h=float(rng.uniform(3, 6)))


def pinch_params(typ, th, t, rng):
    P = float(rng.uniform(36, 48))
    L = float(rng.uniform(*R.TYPES['pinch']['L']))
    if t < 0.4:          # V1-2: both faces incut, thumb catch
        w_top = float(rng.uniform(58, 66)); aL = float(rng.uniform(8, 10)); aR = float(rng.uniform(8, 10))
        cap = float(rng.uniform(12, 14)); tcap = float(rng.uniform(13, 16))
    elif t < 0.8:        # V3-4: one face incut, one vertical
        w_top = float(rng.uniform(60, 85)); aL = 0.0; aR = float(rng.uniform(8, 12))
        cap = float(rng.choice([0.0, rng.uniform(7, 10)])); tcap = float(rng.uniform(13, 15))
    else:                # V5: wide, parallel
        w_top = float(rng.uniform(84, 100)); aL = 0.0; aR = 0.0; cap = 0.0; tcap = 0.0
    tl, tr_ = math.tan(aL * math.pi / 180), math.tan(aR * math.pi / 180)
    wb = w_top - P * (tl + tr_)
    if wb < 47:          # the bolt goes through the blade: keep the root >= 47 mm wide
        k = (w_top - 47) / max(1e-6, P * (tl + tr_))
        aL = math.degrees(math.atan(tl * k)); aR = math.degrees(math.atan(tr_ * k))
        wb = 47.0
    return dict(P=P, L=L, wb=float(wb), w=float(w_top), aL=float(aL), aR=float(aR), cap=cap, tcap=tcap,
                r_t=float(rng.uniform(5.0, 7.0)), r_e=float(rng.uniform(14, 22)), r_fil=5.5,
                acap=float(rng.uniform(10, 18)), ycap=float(rng.uniform(-0.15, 0.15) * L),
                bow=float(rng.uniform(7, 11) if th == 'calligraphy' else rng.uniform(0, 2)),
                arch=float(rng.uniform(3, 9)),
                steps=[[float(rng.uniform(-0.25, 0.3) * L), float(rng.uniform(4, 7))]] + ([[float(rng.uniform(0.3, 0.38) * L), float(rng.uniform(3, 5))]] if rng.random() < 0.5 else []),
                wave=float(rng.uniform(32, 50)), ph=float(rng.uniform(0, 6.28)))


def pocket_params(typ, th, t, rng, fingers):
    pd = float(rng.uniform(*R.TYPES['pocket']['d']))
    a = float(rng.uniform(*R.TYPES['pocket']['a']))
    wp = R.POCKET_W[fingers] + float(rng.uniform(0, 6))
    hp = float(rng.uniform(*R.POCKET_H))
    P = pd + float(rng.uniform(14, 18))
    w = wp + 32
    return dict(fingers=fingers, pd=pd, a=a, wp=wp, hp=hp, P=P, w=w, d=0.0, roof=float(rng.uniform(13, 16)),
                r_in=float(rng.uniform(3.5, 5.0)), r_lip=float(np.clip(R.lip_radius(pd) * 1.2, 2.5, 4.0)),
                h_up=0.0, h_low=48.0, kf=float(rng.uniform(0.03, 0.12)), kb=float(rng.uniform(0.04, 0.10)),
                br=float(rng.uniform(52, 60)), r_top=float(rng.uniform(5, 8)), r_fil=4.0, cb=float(rng.uniform(0.35, 0.7)),
                r_bot=float(rng.uniform(6, 10)), r_side=float(rng.uniform(7, 10)), draft=float(rng.uniform(12, 22)), bulge=float(rng.uniform(4, 10)), pillow_w=float(rng.uniform(18, 28)), pillow_h=float(rng.uniform(4, 8)),
                lip=('flat', 0.0), cheek=0.0)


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


def make_specs():
    specs = []
    idx = 0
    pocket_fingers = [3, 2, 3, 4, 3, 2, 3, 4, 3, 2]
    finger_count = [3, 2, 3, 2, 3, 2, 3, 3, 2, 3]
    for ti, (typ, n) in enumerate(R.COMPOSITION):
        rng = np.random.default_rng(20261130 + ti)
        order = rng.permutation(n)
        used = set()
        for i in range(n):
            th = R.THEMES[(i + ti) % 4]
            t = (order[i] + 0.5) / n
            hrng = np.random.default_rng(5000 + idx)
            if typ in ('jug', 'minijug', 'edge', 'crimp', 'smallcrimp', 'foot'):
                p = edge_params(typ, th, t, hrng)
            elif typ == 'fingeredge':
                fz = finger_count[i]
                p = edge_params(typ, th, t, hrng, fingers=fz)
                p['fingers'] = fz
                if fz == 2:                     # two fingers: the hold is harder, keep it deeper and more incut
                    p['d'] = max(p['d'], 19.0); p['a'] = max(p['a'], 15.0)
            elif typ in ('sloper', 'smear'):
                p = sloper_params(typ, th, t, hrng)
            elif typ == 'pinch':
                p = pinch_params(typ, th, t, hrng)
            else:
                p = pocket_params(typ, th, t, hrng, pocket_fingers[i])
            q = theme_params(th, hrng, p)
            words = NAMES[th]
            k = (idx * 7 + i) % len(words)
            while (th, words[k]) in used:
                k = (k + 1) % len(words)
            used.add((th, words[k]))
            name = f"{words[k]} {TYPE_NAME[typ]}"
            if typ == 'pocket':
                name = f"{words[k]} {p['fingers']}-Finger Pocket"
            if typ == 'fingeredge':
                name = f"{words[k]} {p['fingers']}-Finger Edge"
            specs.append(dict(id=f'Z{idx + 1:03d}', type=typ, theme=th, seed=7000 + idx, t=float(t), p=p, q=q, name=name))
            idx += 1
    return specs


if __name__ == '__main__':
    S = make_specs()
    import collections
    print(len(S), collections.Counter((s['type'], s['theme']) for s in S).most_common(5))
    for s in S[:3]:
        print(s['id'], s['name'], {k: (round(v, 1) if isinstance(v, float) else v) for k, v in s['p'].items()})
