"""The 264 holds of Zekreet Board Set 04 (v13): one spec per hold, deterministic.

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
TYPE_NAME = {'jug': 'Jug', 'minijug': 'Mini Jug', 'finish': 'Finish', 'edge': 'Edge', 'undercling': 'Undercling',
             'rail': 'Rail', 'crimp': 'Crimp', 'micro': 'Micro Crimp', 'sloper': 'Sloper', 'pinch': 'Pinch',
             'chip': 'Foot Chip', 'smear': 'Smear Pad', 'fingeredge': 'Finger Edge'}
EDGE_TYPES = R.EDGE_TYPES


def lerp(a, b, t):
    return a + (b - a) * t


CB = {'fingeredge': (0.15, 0.35), 'jug': (0.2, 0.4), 'minijug': (0.15, 0.35), 'finish': (0.2, 0.4), 'edge': (0.15, 0.35),
      'undercling': (0.15, 0.35), 'rail': (0.2, 0.4), 'crimp': (0.15, 0.35), 'micro': (0.2, 0.4), 'chip': (0.25, 0.45)}
# body left behind the ledge (zb) and upper-body height above the lip, per type (ours, sized to the height caps)
ZB = {'jug': (5, 8), 'minijug': (4, 7), 'finish': (5, 8), 'edge': (6, 9), 'undercling': (5, 8), 'rail': (7, 10),
      'crimp': (7, 10), 'micro': (5, 8), 'fingeredge': (6, 9), 'chip': (5, 8)}
HUP = {'jug': (18, 24), 'minijug': (12, 16), 'finish': (14, 18), 'edge': (11, 14), 'undercling': (11, 14), 'rail': (11, 14),
       'crimp': (9, 12), 'micro': (8, 10), 'fingeredge': (12, 15), 'chip': (5, 8)}


def zhead_of(cls):
    if cls == 'SO':
        return 0.0
    return R.FLOOR[cls] + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS


def size_cls(typ, P=0.0):
    if typ == 'sloper':
        return 'L' if P > 40 else 'M'
    return R.TYPES[typ]['cls']


def env_half_max(typ, d, a, P, td, r_side, cheek_ext, amp):
    """largest ledge half-width that keeps the footprint inside the envelope circle round the bolt (estimate;
    the outline is also clipped to the circle in shapes.py)"""
    T = R.TYPES[typ]
    clear = max(12.0, d * math.tan(math.radians(a)) + 4)
    du = clear + R.CB_R + 5.5           # lip to bolt
    Rr = R.ENV_R[T['env']] - 3.0 - amp
    return math.sqrt(max(Rr * Rr - du * du, 0.0)) - (P * td + r_side + 1.0) - cheek_ext


def lip_style(th, rng, dense, sym=False):
    if sym:
        return (str(rng.choice(['flat', 'smile', 'frown'])), float(rng.uniform(0.03, 0.06))), 0.0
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
    return lip, taper


def edge_params(typ, th, rng, g_target=None, t=0.5, fingers=0, sym=False):
    T = R.TYPES[typ]
    d0, d1 = T['d']                          # effective depth range (from the lip tangent)
    dense = T['env'] in ('dense', 'free')
    screwon = typ in R.SCREWON_TYPES
    a = a0 = float(rng.uniform(*T['a']))
    if typ in R.ROLL:                        # rolled lip: incut capped (rules.ROLL); the draw stays the same
        a = min(a, R.ROLL[typ]['a_max'])
    zb = float(rng.uniform(*ZB[typ]))
    h_up = float(rng.uniform(*HUP[typ]))
    r_side = float(rng.uniform(5, 6) if typ == 'chip' else (rng.uniform(6, 7.5) if dense else rng.uniform(6.5, 8)))
    draft = float(rng.uniform(6, 10) if typ in ('chip', 'fingeredge', 'micro') else (rng.uniform(8, 12) if dense else rng.uniform(12, 16)))
    td = math.tan(math.radians(draft))
    lip, taper = lip_style(th, rng, dense, sym)
    cheek = 0.0
    if typ in ('jug', 'finish') and not sym:
        cheek = float(rng.choice([0, 10, 12], p=[0.5, 0.25, 0.25]))
    if typ == 'fingeredge':
        cheek = float(rng.uniform(6.5, 7.5))        # side-wall thickness at the top
        w = float(rng.uniform(*R.FINGER_W[fingers]))
    else:
        w = float(rng.uniform(*T['w']))
    # elliptical lip: a along the ledge, b down the face; smallest radius a^2/b >= LIP_MIN by design
    lmin = R.LIP_MIN[typ] * (1.0 + 0.5 * math.sin(math.radians(max(a0, 0.0))))  # incut makes the lip corner acute (rolled lips keep the radius of the uncapped incut)
    lip_a = lmin * float(rng.uniform(1.05, 1.12))
    lip_b = min(lip_a * float(rng.uniform(1.0, 1.12)), lip_a * lip_a / lmin)
    Hmax = R.HEIGHT_MAX[typ] - 1.0
    cls = size_cls(typ)

    def shape_for(de):
        dg = de + lip_a
        # as much body behind the ledge as the height cap allows: it carries the back corner, where a lip breaks
        P_ = float(min(max(dg + zb, Hmax - float(rng.uniform(0.3, 1.2))), Hmax))
        P_ = max(P_, zhead_of(cls) + 2.5, dg + 3.0)
        return P_

    if g_target is None:                     # jugs, mini jugs, finish jugs, feet: depth spread over the range
        d = float(np.clip(lerp(d1, d0, t) + rng.uniform(-0.5, 0.5), d0, d1))
    else:
        amp_guess = abs(lip[1]) * 30
        for _ in range(3):                   # width fits the envelope, depth hits the grade
            d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers), d0, d1, g_target)
            P = shape_for(d)
            if T['env'] == 'dense' and typ != 'fingeredge':
                hmax = env_half_max(typ, d + lip_a, a, P, td, r_side, 0.0, amp_guess)
                w = float(min(w, max(2 * hmax, T['w'][0] - 8)))
        d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers), d0, d1, g_target)
        if abs(G.edge_g0(d, a, w, typ, fingers) - g_target) > 0.15:
            # the depth range alone can't reach the grade: move the incut inside its range too
            a = G.solve(lambda aa: G.edge_g0(d, aa, w, typ, fingers), T['a'][0], min(T['a'][1], R.ROLL.get(typ, {}).get('a_max', 90)), g_target)
            d = G.solve(lambda dd: G.edge_g0(dd, a, w, typ, fingers), d0, d1, g_target)
    P = shape_for(d)
    d = float(min(d, P - ZB[typ][0] - lip_a))          # keep at least the type's minimum body behind the ledge
    # back fillet >= max(3 mm, 0.25 x depth) (report 3.4), never more than the 60 % flat-ledge rule allows
    r_fil = float(min(R.fillet_for(typ, d) + rng.uniform(0.0, 0.6), (1 - R.FLAT_MIN) * d))
    if taper:
        taper = float(np.sign(taper) * min(abs(taper), (d1 - d) / d * 0.9 + 1e-3, (d - d0 * 0.95) / d))
    p = dict(d=d + lip_a, d_eff=d, a=a, P=P, w=w, cheek=cheek, h_up=h_up, r_fil=r_fil, lip_a=lip_a, lip_b=lip_b, r_lip=lip_b,
             h_low=40.0, kf=float(rng.uniform(0.03, 0.15)), kb=float(rng.uniform(0.10, 0.22)),
             br=float(rng.uniform(38, 45) if dense else rng.uniform(45, 52)),
             r_top=float(rng.uniform(6, 8) if dense else rng.uniform(8, 11)), cb=float(rng.uniform(*CB[typ])),
             r_bot=float(rng.uniform(5, 7) if typ == 'chip' else rng.uniform(6, 9)), r_side=r_side, draft=draft, lip=lip, taper=taper,
             bulge=float(rng.uniform(2, 5) if dense else rng.uniform(4, 9)),
             pillow_w=float(rng.uniform(6, 9) if typ == 'chip' else (rng.uniform(9, 13) if dense else rng.uniform(14, 20))),
             pillow_h=float(rng.uniform(4, 8)), env=T['env'], cls=cls, screwon=screwon, sym=bool(sym))
    if typ in R.ROLL:
        # rolled lip: the lean takes the top of the lip back by roll_setback; deepen the pocket by as much as the
        # body behind the ledge allows, so the usable depth stays close to what it was
        rl = R.ROLL[typ]
        p['roll_k'], p['roll_h'], p['roll_e'] = rl['k'], rl['h'], rl['e']
        sb = R.roll_setback(typ)
        p['roll_m'], p['roll_sb'] = rl['m'], sb
        dg = float(min(p['d'] + sb, P - ZB[typ][0]))
        p['d'] = dg; p['d_eff'] = dg - lip_a
        p['r_fil'] = float(min(max(p['r_fil'], R.fillet_for(typ, p['d_eff']), R.ROLL_R_FIL), (1 - R.FLAT_MIN) * p['d_eff']))
        p['r_top'] = float(max(p['r_top'], R.ROLL_R_TOP))
    if typ == 'fingeredge':
        p['fingers'] = fingers
        p['wall_h'] = R.FINGER_WALL_H
        p['r_cheek'] = R.FINGER_WALL_R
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
        draft = float(rng.uniform(12, 16)); r_side = float(rng.uniform(8, 10))
        pw, ph = float(rng.uniform(12, 18)), float(rng.uniform(3, 6))
        screwon = False
    else:   # smear pad: a low screw-on wedge, face 10-25 deg off the wall (code angle b = 90 - that)
        tilt = lerp(*T['b'], t) + rng.uniform(-0.8, 0.8)
        b = 90.0 - float(np.clip(tilt, *T['b']))
        P = R.HEIGHT_MAX['smear'] - 1.5
        w = float(rng.uniform(*T['w'])); Rr = 3.0
        h_low = 22.0
        draft = float(rng.uniform(14, 20)); r_side = float(rng.uniform(3.5, 4.5))
        pw, ph = 0.0, 0.0
        screwon = True
    lip = ('flat', 0.0)
    if th == 'calligraphy':
        lip = ('wave', float(rng.uniform(0.05, 0.10)))
    elif th == 'limestone':
        lip = ('smile', float(rng.uniform(0.03, 0.06)))
    cls = size_cls(typ, P)
    return dict(b=float(b), P=float(P), w=w, R=float(Rr), h_low=h_low, kf=float(rng.uniform(0.03, 0.12)) if typ == 'sloper' else 0.0,
                cb=float(rng.uniform(0.35, 0.8)) if typ == 'sloper' else 0.3, r_bot=float(rng.uniform(6, 10)) if typ == 'sloper' else 3.0,
                r_side=r_side, draft=draft, lip=lip,
                bulge=float(rng.uniform(3, 8)) if typ == 'sloper' else 0.0, pillow_w=pw, pillow_h=ph, env=T['env'], cls=cls,
                screwon=screwon, sym=False)


PINCH_CFG = {   # tier -> (faces incut, thumb catch mm, width range searched, taper range)
    'int': ((1, 2), (10, 14), (42, 70), (0, 0)),
    'adv': ((0, 1), (0, 9), (52, 70), (0, 8)),
    'hard': ((0, 0), (0, 0), (56, 70), (4, 18)),
}


def pinch_params(typ, th, rng, tier_, g_target, sym=False):
    T = R.TYPES['pinch']
    P = float(rng.uniform(*T['P']))
    L = float(rng.uniform(*T['L']))
    (n0, n1), (c0, c1), (w0, w1), (t0, t1) = PINCH_CFG[tier_]
    inc = int(rng.integers(n0, n1 + 1))
    cap = float(rng.uniform(c0, c1)) if c1 > 0 else 0.0
    if tier_ == 'adv' and rng.random() < 0.5:
        cap = 0.0
    if sym:
        inc = 2 if inc else 0                 # both faces alike, no thumb catch
        cap = 0.0
    taper = 0.0
    if tier_ == 'hard':
        # a sloping pinch: the faces lean in towards the top (report 3.3), so the blade stays 70 mm or less
        taper = float(rng.uniform(8, 13))
        w_top = G.solve(lambda ww: G.pinch_g0(ww, 0, 0.0, taper), w0, w1, g_target)
        if abs(G.pinch_g0(w_top, 0, 0.0, taper) - g_target) > 0.05:
            taper = G.solve(lambda tt: G.pinch_g0(w_top, 0, 0.0, tt), t0, t1, g_target)
    elif tier_ == 'adv':
        w_top = G.solve(lambda ww: G.pinch_g0(ww, inc, cap), w0, w1, g_target)
        if G.pinch_g0(w_top, inc, cap) < g_target - 0.05:      # still too easy at 70 mm: lean the faces in a little
            inc = 0
            taper = G.solve(lambda tt: G.pinch_g0(w_top, inc, cap, tt), t0, t1, g_target)
    else:
        if tier_ == 'int':
            short = lambda: G.pinch_g0(w1, inc, cap) < g_target - 0.05
            if short() and inc == 2:
                inc = 1
            if short() and cap >= 12:
                cap = 11.5
            if short():
                w1 = 68.0
        w_top = G.solve(lambda ww: G.pinch_g0(ww, inc, cap), w0, w1, g_target)
    ang = [float(rng.uniform(6, 9)) for _ in range(2)]
    if sym:
        ang[1] = ang[0]
    if taper > 0:
        aL = aR = -taper
        inc = 0
    else:
        aL = ang[0] if inc == 2 else 0.0
        aR = ang[1] if inc >= 1 else 0.0
    tl, tr_ = math.tan(math.radians(aL)), math.tan(math.radians(aR))
    # the bolt counterbore (31 mm + 4.5 mm walls) runs up to the head: the blade must be >= 40 mm wide there
    wmin = 2 * (R.CB_R + R.CB_WALL)
    if tl + tr_ > 0 and w_top - P * (tl + tr_) < wmin:
        k = max(0.0, (w_top - wmin) / max(1e-6, P * (tl + tr_)))
        aL = math.degrees(math.atan(tl * k)); aR = math.degrees(math.atan(tr_ * k))
        tl, tr_ = math.tan(math.radians(aL)), math.tan(math.radians(aR))
    wb = w_top - P * (tl + tr_)
    return dict(P=P, L=L, wb=float(wb), w=float(w_top), aL=float(aL), aR=float(aR), cap=cap, taper=float(taper),
                tcap=float(rng.uniform(13, 16)) if cap > 0 else 0.0,
                r_t=float(rng.uniform(5.5, 7.0)), r_e=float(rng.uniform(14, 20)), r_fil=6.0,
                acap=float(rng.uniform(10, 18)), ycap=float(rng.uniform(-0.15, 0.15) * L),
                bow=0.0 if sym else float(rng.uniform(5, 8) if th == 'calligraphy' else rng.uniform(0, 2)),
                arch=float(rng.uniform(3, 7)),
                steps=[[float(rng.uniform(-0.25, 0.3) * L), float(rng.uniform(4, 6))]] + ([[float(rng.uniform(0.3, 0.38) * L), float(rng.uniform(3, 5))]] if rng.random() < 0.5 else []),
                wave=float(rng.uniform(32, 50)), ph=float(rng.uniform(0, 6.28)), env=T['env'], cls='M', inc_faces=inc,
                screwon=False, sym=bool(sym))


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


FINGER_PLAN = [(3, 'adv'), (2, 'adv'), (3, 'hard'), (2, 'hard')]     # one entry per mirrored pair


def params_for(typ, th, rng, tier_, gt, t, fingers=0, sym=False):
    if typ in ('jug', 'minijug', 'chip') or (typ == 'finish' and tier_ == 'easy'):
        return edge_params(typ, th, rng, None, t, sym=sym)
    if typ == 'fingeredge':
        return edge_params(typ, th, rng, gt, fingers=fingers)
    if typ in R.EDGE_TYPES:
        return edge_params(typ, th, rng, gt, sym=sym)
    if typ in ('sloper', 'smear'):
        return sloper_params(typ, th, rng, gt, t)
    return pinch_params(typ, th, rng, tier_, gt, sym=sym)


def make_specs():
    """264 holds: per type, the centre holds (mirror-symmetric, on the board's centre column) and then mirrored pairs.
    The two holds of a pair share one grip core (same shape parameters, mirrored) but carry different theme skins,
    so every file is unique while problems can be mirrored exactly (report 3.9)."""
    import copy
    specs = []
    idx = 0
    pair_no = 0
    used = set()

    def name_for(th, typ, extra=''):
        words = NAMES[th]
        k = (idx * 7) % len(words)
        while (words[k], typ) in used:
            k = (k + 1) % len(words)
        used.add((words[k], typ))
        return f"{words[k]} {TYPE_NAME[typ]}" if not extra else f"{words[k]} {extra}"

    for ti, (typ, n, tiers, ncent) in enumerate(R.COMPOSITION):
        rng = np.random.default_rng(20261202 + ti)
        npair = (n - ncent) // 2
        ct = R.CENTRE_TIER.get(typ)
        ptiers = []
        for k in ('easy', 'int', 'adv', 'hard'):
            ptiers += [k] * ((tiers.get(k, 0) - (ncent if ct == k else 0)) // 2)
        if typ == 'fingeredge':
            ptiers = [tq for _, tq in FINGER_PLAN]
        elif ptiers:
            ptiers = [ptiers[j] for j in rng.permutation(len(ptiers))]
        # target grade of every pair, spread evenly inside its tier
        ptarget = [None] * npair
        for k in ('easy', 'int', 'adv', 'hard'):
            ii = [j for j in range(npair) if ptiers and ptiers[j] == k]
            g0, g1 = R.TIER_G[k]
            for r_, j in enumerate(rng.permutation(len(ii))):
                ptarget[ii[j]] = g0 + (g1 - g0) * (r_ + 0.5) / len(ii)
        order = rng.permutation(max(npair, 1))
        # centre holds: mirror-symmetric skyline or limestone centrepieces (report 3.9)
        for c in range(ncent):
            th = ('skyline', 'limestone')[c % 2]
            hrng = np.random.default_rng(6000 + idx)
            g0, g1 = R.TIER_G[ct]
            gt = None if ct == 'easy' else g0 + (g1 - g0) * (c + 0.5) / ncent
            p = params_for(typ, th, hrng, ct, gt, (c + 0.5) / ncent, sym=True)
            p['tier'] = ct
            p['g_target'] = None if gt is None else round(float(gt), 2)
            q = theme_params(th, hrng, p)
            specs.append(dict(id=f'Z4-{idx + 1:03d}', type=typ, theme=th, seed=9000 + idx, t=(c + 0.5) / ncent, p=p, q=q,
                              name=name_for(th, typ), hand='C', twin=None, mirror=False, pair=None))
            idx += 1
        for j in range(npair):
            thA = R.THEMES[(j + ti) % 4]
            thB = R.THEMES[(j + ti + 1 + (j % 3)) % 4]
            if thB == thA:
                thB = R.THEMES[(R.THEMES.index(thA) + 2) % 4]
            hrng = np.random.default_rng(7000 + pair_no)
            tier_ = ptiers[j] if ptiers else None
            gt = ptarget[j] if tier_ not in (None, 'easy') or typ == 'rail' else None
            if tier_ == 'easy' and typ == 'rail':
                gt = ptarget[j]
            t = (order[j] + 0.5) / npair
            fz = FINGER_PLAN[j][0] if typ == 'fingeredge' else 0
            p = params_for(typ, thA, hrng, tier_, gt, t, fingers=fz)
            p['tier'] = tier_
            p['g_target'] = None if gt is None else round(float(gt), 2)
            qA = theme_params(thA, hrng, p)
            qB = theme_params(thB, np.random.default_rng(8000 + pair_no), p)
            idA, idB = f'Z4-{idx + 1:03d}', f'Z4-{idx + 2:03d}'
            extra = f"{p['fingers']}-Finger Edge" if typ == 'fingeredge' else ''
            specs.append(dict(id=idA, type=typ, theme=thA, seed=9000 + idx, t=float(t), p=p, q=qA,
                              name=name_for(thA, typ, extra), hand='L', twin=idB, mirror=False, pair=pair_no + 1))
            idx += 1
            specs.append(dict(id=idB, type=typ, theme=thB, seed=9000 + idx, t=float(t), p=copy.deepcopy(p), q=qB,
                              name=name_for(thB, typ, extra), hand='R', twin=idA, mirror=True, pair=pair_no + 1))
            idx += 1
            pair_no += 1
    return specs


if __name__ == '__main__':
    S = make_specs()
    import collections
    print(len(S), collections.Counter(s['type'] for s in S))
    print(collections.Counter(s['p'].get('tier') for s in S))
    for s in S[:4]:
        print(s['id'], s['name'], s['hand'], s['twin'], {k: (round(v, 1) if isinstance(v, float) else v) for k, v in s['p'].items()})
