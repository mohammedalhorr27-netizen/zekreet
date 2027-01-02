# Set 04 (v13) -> data04.json for the app's grade model (core04.js). Reads holds-v13/holds.csv and layout.csv.
import csv, json, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); V13 = os.path.join(HERE, '..', '..', '..', '..', 'holds-v13')
H = {x['id']: x for x in csv.DictReader(open(os.path.join(V13, 'holds.csv')))}
L = list(csv.DictReader(open(os.path.join(V13, 'layout.csv'))))
CLS = {'jug': 'jug', 'finish': 'jug', 'minijug': 'minijug', 'edge': 'edge', 'rail': 'edge', 'undercling': 'edge',
       'crimp': 'crimp', 'micro': 'crimp', 'fingeredge': 'crimp', 'pinch': 'pinch', 'sloper': 'sloper', 'chip': 'foot', 'smear': 'foot'}
TIERFAM = {'easy': 'T0', 'int': 'T2', 'adv': 'T3', 'hard': 'T4'}
# Angle calibration (CAL=1, the default): extra grades at 0/10/20/30/40° by hold type. Set 04's own curves add 3.2-5
# grades from 0° to 40° (linear, 0.08-0.13 per degree); Kilter community grades of the same climb at every angle and the
# MoonBoard 25°/40° reports show far less on big holds (about +1 from 0° to 40°) and about +1-1.5 per 10° above 25° on
# crimps, slopers and pinches. See the problem-set report. Provisional: climbers' votes in the app replace it.
CAL = os.environ.get('CAL', '1') == '1'
OFF = {}
for k, v in {('jug', 'minijug', 'finish'): [0, 0.3, 0.6, 0.9, 1.7],
             ('edge', 'rail', 'undercling'): [0, 0.5, 1.0, 2.0, 3.0],
             ('crimp', 'micro', 'fingeredge'): [0, 0.6, 1.2, 2.4, 3.6],
             ('pinch',): [0, 0.5, 1.0, 2.0, 3.0],
             ('sloper',): [0, 0.8, 1.6, 3.0, 4.4]}.items():
    for t in k: OFF[t] = v
import numpy as np, math
def unclamped(d, a, w):   # generator/grading.py edge_g0 without its floor at 0
    base = float(np.interp(d, [15, 17, 20, 25, 30, 35], [3.0, 2.6, 2.0, 1.1, 0.5, 0.0])) if d >= 15 else 3.0 + 3.18 * math.log(15.0 / max(d, 4.0))
    inc = -0.1 * (a - 7.5) if a >= 0 else 0.75 + 0.15 * (-a)
    return base + inc + 0.4 * max(0.0, (60.0 - w) / 20.0)
def g(s): return float(s[1:]) if s.startswith('V') else None
# A screw-on foot's position name: its height (row) after the column it sits on, or after the two columns it sits
# between ("FG0.6" between F and G), rounded to the nearest half column. Two feet on a row are 140 mm apart, so every
# foot gets its own name. Same rule as core.js.
def free_pos(c, r):
    k = max(0, min(24, round(c * 2)))
    col = 'ABCDEFGHIJKLM'[k // 2] if k % 2 == 0 else 'ABCDEFGHIJKLM'[k // 2:k // 2 + 2]
    return col + format(r, 'g')
holds, place = [], []
for p in L:
    h = H[p['id']]; t = p['type']; grip = h['grip']
    m = re.search(r'(\d+(?:\.\d+)?) mm deep', grip)
    depth = float(m.group(1)) if m else {'pinch': 25, 'sloper': 20, 'smear': 7}.get(t, 15)
    inc = re.search(r'(-?\d+) deg incut', grip); inc = int(inc.group(1)) if inc else 0
    gc = [g(h['grade_%d' % a]) for a in (0, 10, 20, 30, 40)] if h['role'] == 'hand' else None
    if gc and CAL:
        g0 = gc[0]
        if t in ('jug', 'minijug', 'finish') and g0 <= 0.05:   # Set 04 clamps the 0° grade at 0: undo it for the jugs
            w = re.search(r'(\d+) mm wide', grip); g0 = min(0.0, unclamped(depth, inc, float(w.group(1)) if w else 60))
        gc = [None if gc[k] is None else round(g0 + OFF[t][k], 2) for k in range(5)]
    holds.append({'id': p['id'], 'name': h['name'], 'type': t, 'cls': CLS[t], 'fam': 'TF' if h['role'] == 'foot' else TIERFAM[p['tier']],
                  'grip': depth, 'inc': inc, 'gc': gc, 'note': grip, 'theme': h['theme'], 'twin': p['twin'] or None})
    # core coordinates (the 2.44 x 3.66 m board): x = 20 + 200 c, y = 145 + 200 (r - 1), the board's real millimetres from its left and bottom edges
    place.append({'id': p['id'], 'c': float(p['c']), 'r': float(p['r']), 'rot': float(p['turn_deg']), 'pos': p['position'] if p['grid'] != 'free' else free_pos(float(p['c']), float(p['r'])), 'grid': p['grid']})
json.dump({'set': {'id': 'S04v13b', 'name': 'Set 04 (v13b)'}, 'holds': holds, 'place': place}, open(os.path.join(HERE, 'data04.json'), 'w'), indent=0)
print(len(holds), 'holds')
