# Set 09 R1 into the app: writes src/data.js (set S09r1) and, with --pics, one picture per hold (src/holds/Z8-###.webp, Z9-###.webp).
# Reads holds-set09/holds.csv, layout.csv, reports/ and stl/. Only the 224 holds on the 2.44 x 3.66 m wall go in; the 40 spares don't.
#
# Set 09 ships UNRATED. The hand grades here are estimates: Set 04's grade model (holds-v13/generator/grading.py) on Set 09's
# own measurements, then the angle offsets of tools/holds/set04/build04.py (Kilter and MoonBoard angle data). Both sets
# measure depth the same way (lip tangent to the back of the ledge; generator/shapes.py ledge()), so the model carries over.
import csv, importlib.util, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(HERE, '..', '..', '..'); ROOT = os.path.join(APP, '..')
S9 = os.path.join(ROOT, 'holds-set09')
def load(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
G = load('grading', os.path.join(ROOT, 'holds-v13', 'generator', 'grading.py'))
sys.path.insert(0, HERE)
import render as R
H = {x['id']: x for x in csv.DictReader(open(os.path.join(S9, 'holds.csv')))}
L = list(csv.DictReader(open(os.path.join(S9, 'layout.csv'))))
REP = {l['id']: json.load(open(os.path.join(S9, 'reports', l['id'] + '.json'))) for l in L}

CLS = {'jug': 'jug', 'finish': 'jug', 'minijug': 'minijug', 'edge': 'edge', 'rail': 'edge', 'undercling': 'edge', 'crimp': 'crimp',
       'micro': 'crimp', 'fingeredge': 'crimp', 'pinch': 'pinch', 'sloper': 'sloper', 'chip': 'foot', 'smear': 'foot'}
OFF = {}   # grades added at 0/10/20/30/40°, as build04.py
for ks, v in {('jug', 'minijug', 'finish'): [0, 0.3, 0.6, 0.9, 1.7], ('edge', 'rail', 'undercling'): [0, 0.5, 1.0, 2.0, 3.0],
              ('crimp', 'micro', 'fingeredge'): [0, 0.6, 1.2, 2.4, 3.6], ('pinch',): [0, 0.5, 1.0, 2.0, 3.0],
              ('sloper',): [0, 0.8, 1.6, 3.0, 4.4]}.items():
    for k in ks: OFF[k] = v
FINGERS = {'two': 2, 'three': 3}
FAM = {
  'T0': ('Sand', '#E8D5B0', '#B9A47C', 'Estimated V0–V1 with the board upright: jugs, mini jugs, most underclings and rails, and the gentle slopers.'),
  'T2': ('Olive brown', '#6B5A36', '#463A22', 'Estimated V2 with the board upright: most edges and pinches, and the steeper slopers.'),
  'T3': ('Stone gray', '#8C8A85', '#5E5C58', 'Estimated V3 with the board upright: crimps, small edges and the harder pinches.'),
  'T4': ('Maroon', '#8A1538', '#5A0D24', 'Estimated V4 and harder with the board upright: the smallest crimps and finger edges, and all the micro crimps.'),
  'TF': ('Black', '#1A0D10', '#000000', 'Feet only: foot chips and smear pads, screwed on.'),
}
NOTE = {
  'jug': '{0} mm jug · {1}° incut · R{2}', 'finish': '{0} mm jug · {1}° incut · R{2}', 'minijug': '{0} mm mini-jug · {1}° incut · R{2}',
  'edge': '{0} mm edge · {1}° incut · R{2}', 'rail': '{0} mm rail · {1}° incut · R{2}', 'undercling': '{0} mm undercling · {1}° incut · R{2}',
  'crimp': '{0} mm crimp · {1}° incut · R{2}', 'micro': '{0} mm advanced crimp · {1}° incut · R{2} · screw-on',
  'fingeredge': '{0} mm {1}-finger edge · {2}° incut', 'pinch': '{0} mm pinch span · {1}° incut · R{2}', 'sloper': '{0}° sloper · R{1} roll',
  'chip': '{0} mm foot chip · {1}° incut · R{2}', 'smear': 'Smear pad · face {0}° off the wall',
}
fmt = lambda x: ('%.1f' % x).rstrip('0').rstrip('.').replace('-0', '0') if abs(x) < 0.05 else ('%.1f' % x).rstrip('0').rstrip('.')

def edge_open(d, a, w):   # edge_g0 without its floor at 0: the big jugs are easier than V0, which matters once the board tips
    base = float(np.interp(d, [15, 17, 20, 25, 30, 35], [3.0, 2.6, 2.0, 1.1, 0.5, 0.0])) if d >= 15 else 3.0 + 3.18 * math.log(15.0 / max(d, 4.0))
    return base + (-0.1 * (a - 7.5) if a >= 0 else 0.75 - 0.15 * a) + 0.4 * max(0.0, (60.0 - w) / 20.0)

def grade0(h, p):
    t = h['type']; w = float(h['nominal_width_mm'])
    if t in ('chip', 'smear'): return None
    if t == 'pinch':   # the measured span 12 mm below the top; faces that open toward the top (tilt > 3°) catch, faces that close are harder
        a = p['a']; return G.pinch_g0(float(h['central_span_mm']), 2 if a > 3 else 0, 3.0 if p.get('thumb') else 0.0, max(0.0, -a))
    a = float(h['central_bed_incut_deg'])
    if t == 'sloper': return G.sloper_g0(-a, w)
    d = float(h['nominal_depth_mm'])
    if t in ('jug', 'finish', 'minijug'):
        g = edge_open(d, a, w); return min(0.0, g) if g <= 0.05 else g
    return G.edge_g0(d, a, w, t, FINGERS.get(h['variant'], 3 if w >= 55 else 2))

def curve(h, p):
    g0 = grade0(h, p)
    if g0 is None: return None
    out = [round(g0 + o, 2) for o in OFF[h['type']]]
    if h['type'] == 'sloper':   # friction runs out once the face lies about 55° off level (Set 04's rule)
        b = -float(h['central_bed_incut_deg']); out = [g if b + th < 55 else None for g, th in zip(out, (0, 10, 20, 30, 40))]
    return out

fam = lambda g0: 'TF' if g0 is None else 'T0' if g0 < 1.5 else 'T2' if g0 < 2.5 else 'T3' if g0 < 3.5 else 'T4'

def note(h, p):
    t = h['type']; r = float(h['contact_p0_2_mm']); a = float(h['central_bed_incut_deg'] or 0)
    v = {'pinch': lambda: [float(h['central_span_mm']), p['a'], r], 'sloper': lambda: [-a, r], 'smear': lambda: [90 + a],
         'fingeredge': lambda: [float(h['nominal_depth_mm']), FINGERS.get(h['variant'], 3), a]}.get(t, lambda: [float(h['nominal_depth_mm']), a, r])()
    s = NOTE[t]
    for k, x in enumerate(v): s = s.replace('{%d}' % k, fmt(round(x) if t in ('smear', 'sloper') and k == 0 else x))
    return s

def fixing(h):   # [bolt, screw-on screws, screw length, anti-spin, washer, torque (0: none approved), pins, pin length]
    n = re.findall(r'[56]x(\d+)', h['model_screws_mm']); ln = int(n[0]) if len(set(n)) == 1 else '/'.join(n)
    return [int(h['bolt_mm']), 0, 0, 0, 30, 0, len(n), ln] if h['bolt_mm'] else [0, len(n), ln, 0, 0, 0, 0, 0]

def main():
    pics = '--pics' in sys.argv; holds, place, jobs = [], [], []
    for l in L:
        i = l['id']; h = H[i]; p = REP[i]['params']; t = h['type']; gc = curve(h, p); g0 = gc and gc[0]; f = fam(g0)
        T = R.stl(os.path.join(S9, h['stl'])); rad = R.outline(T)
        pts = ';'.join(f"{round(r * math.cos(k / R.N * 2 * math.pi))},{round(r * math.sin(k / R.N * 2 * math.pi))}" for k, r in enumerate(rad))
        grip = {'pinch': 25, 'sloper': 20, 'smear': 7}.get(t) or float(h['nominal_depth_mm'])   # as Set 04: how good it is as a foothold
        holds.append([i, f, 0 if g0 is None else min(4, max(0, round(g0))), int(re.match(r'\d+', REP[i]['geometry']['base_mark']).group()), CLS[t], grip,
                      round(float(h['central_bed_incut_deg'] or p['a'])), FINGERS.get(h['variant']) if t == 'fingeredge' else None, note(h, p),
                      [round(float(h[k])) for k in 'XYZ'], fixing(h), round(REP[i]['geometry']['volume_cm3']), 0, round(float(h['estimated_filament_g'])),
                      pts, ''.join(map(str, R.lipmask(t))), gc, h['name'], i, 1, t, h['theme']])
        c, r = 6 + float(l['x_mm']) / 200, 1 + (float(l['y_mm']) - 145) / 200
        place.append([i, *(int(v) if abs(v - round(v)) < 1e-9 else round(v, 5) for v in (c, r)), float(l['turn_deg']), 0])
        if pics: jobs.append((T, FAM[f][1], h, os.path.join(APP, 'src', 'holds', i + '.webp')))
    if jobs:
        from multiprocessing import Pool
        with Pool() as pool: pool.starmap(R.picture, jobs)
    data = {'set': {'id': 'S09r1', 'name': 'Set 09 (R1)', 'unrated': True}, 'fam': {k: dict(zip(('name', 'hex', 'base', 'blurb'), v)) for k, v in FAM.items()}, 'holds': holds, 'place': place}
    js = 'const ZK_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(os.path.join(APP, 'src', 'data.js'), 'w').write(js); print('data.js', len(js), 'bytes;', len(holds), 'holds')
    import collections; by = collections.defaultdict(list)
    for h in holds:
        if h[16]: by[h[20]].append(h[16][0])
    for t, v in by.items(): print(f'{t:11s}{len(v):3d}  {min(v):5.2f} … {max(v):.2f}')
    print('families', dict(collections.Counter(h[1] for h in holds)))
if __name__ == '__main__': main()
