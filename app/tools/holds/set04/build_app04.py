# Set 04 (v13) into the app: writes src/data.js (set S04v13b, the 2.44 x 3.66 m board) and one picture per hold, src/holds/Z4-###.webp.
# Reads holds-v13/holds.csv, layout.csv and stl/, and data04.json (build04.py: the grade curves with the angle
# recalibration). Run build04.py first. Pictures: python3 build_app04.py --pics (about 3 minutes).
import csv, json, math, os, re, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(HERE, '..', '..', '..'); V13 = os.path.join(APP, '..', 'holds-v13')
H = {x['id']: x for x in csv.DictReader(open(os.path.join(V13, 'holds.csv')))}
L = {x['id']: x for x in csv.DictReader(open(os.path.join(V13, 'layout.csv')))}
D = {h['id']: h for h in json.load(open(os.path.join(HERE, 'data04.json')))['holds']}
P = json.load(open(os.path.join(HERE, 'data04.json')))['place']

FAM = {
  'T0': ('Sand', '#E8D5B0', '#B9A47C', 'Easy with the board upright (V0–V1): jugs, mini jugs and finish jugs. Print them in sand.'),
  'T2': ('Olive brown', '#6B5A36', '#463A22', 'V2 with the board upright: 17 to 22 mm edges, rails, underclings and the first pinches. Print them in olive brown.'),
  'T3': ('Stone gray', '#8C8A85', '#5E5C58', 'V3 with the board upright: crimps, harder pinches and the first slopers. Print them in stone gray.'),
  'T4': ('Maroon', '#8A1538', '#5A0D24', 'V4–V5 with the board upright: micro crimps, finger edges and the hardest slopers. Print them in maroon.'),
  'TF': ('Black', '#1A0D10', '#000000', 'Feet only: foot chips and smear pads screwed on in the bottom 0.45 m. Print them in black.'),
}
NOTE = {  # English templates with numbers (tnum() translates them; src/lang/_extra.json lists them)
  'jug': '{0} mm jug · {1}° incut · R{2}', 'finish': '{0} mm jug · {1}° incut · R{2}', 'minijug': '{0} mm mini-jug · {1}° incut · R{2}',
  'edge': '{0} mm edge · {1}° incut · R{2}', 'rail': '{0} mm rail · {1}° incut · R{2}', 'undercling': '{0} mm undercling · {1}° incut · R{2}',
  'crimp': '{0} mm crimp · {1}° incut · R{2}', 'micro': '{0} mm advanced crimp · {1}° incut · R{2} · screw-on',
  'fingeredge': '{0} mm {1}-finger edge · {2}° incut', 'pinch': '{0} mm pinch span · {1}° incut · R{2}', 'sloper': '{0}° sloper · R{1} roll',
  'chip': '{0} mm foot chip · {1}° incut · R{2}', 'smear': 'Smear pad · face {0}° off the wall',
}
def num(s, pat, d=0):
    m = re.search(pat, s); return float(m.group(1)) if m else d
def fmt(x): return ('%.1f' % x).rstrip('0').rstrip('.')
def note(t, h):
    g = h['grip']; dep = num(g, r'([\d.]+) mm deep'); inc = num(g, r'(-?\d+) deg incut'); lip = num(g, r'lip ([\d.]+) x')
    v = {'pinch': [num(g, r'(\d+) mm wide'), num(g, r'faces (\d+)'), float(h['min_contact_radius_mm'] or 0)],
         'sloper': [num(g, r'(\d+) deg slope'), num(g, r'roll R(\d+)')], 'smear': [num(g, r'face (\d+) deg')],
         'fingeredge': [dep, num(g, r'(\d) fingers'), inc]}.get(t, [dep, inc, lip])
    s = NOTE[t]
    for k, x in enumerate(v): s = s.replace('{%d}' % k, fmt(x))
    return s

def stl(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(np.float64)

N = 48
def outline(T):
    V = T.reshape(-1, 3); ang = np.arctan2(V[:, 1], V[:, 0]) % (2 * np.pi); r = np.hypot(V[:, 0], V[:, 1])
    k = np.round(ang / (2 * np.pi) * N).astype(int) % N
    rad = np.zeros(N); np.maximum.at(rad, k, r)
    for _ in range(2):   # fill empty bins from neighbours
        z = rad == 0; rad[z] = np.maximum(np.roll(rad, 1), np.roll(rad, -1))[z]
    return rad
def lipmask(t):
    th = np.arange(N) / N * 2 * np.pi
    if t in ('chip', 'smear'): return np.zeros(N, int)
    if t == 'pinch': return ((np.abs(np.cos(th)) > 0.8) * 9).astype(int)
    return ((np.sin(th) > 0.55) * 9).astype(int)   # the grip is on top in the hold's own frame (rot 0 = downpull)

def render(T, rgb, view, px=300, mm=150.0):
    """splat render of a triangle mesh: centroids, vertices and edge midpoints into a z-buffer, Lambert shading"""
    ss = 2; W = px * ss; s = W / mm
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    B = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1/3, 1/3, 1/3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5],
                  [2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3], [.4, .4, .2], [.2, .4, .4], [.4, .2, .4]])
    E = np.einsum('bk,tkd->tbd', B, T).reshape(-1, 3); Nn = np.repeat(n, len(B), 0)
    if view == 'three':   # from above the grip, tilted toward the viewer
        a = math.radians(-50); Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        b = math.radians(-20); Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
        R = Ry @ Rx; E = E @ R.T; Nn = Nn @ R.T
        E[:, 1] -= (E[:, 1].max() + E[:, 1].min()) / 2
    f = Nn[:, 2] > -0.05; E, Nn = E[f], Nn[f]   # back faces can't be seen
    x = np.round(W / 2 + E[:, 0] * s).astype(int); y = np.round(W / 2 - E[:, 1] * s).astype(int)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < W); x, y, z, Nn = x[ok], y[ok], E[ok, 2], Nn[ok]
    o = np.argsort(z); x, y, Nn = x[o], y[o], Nn[o]   # nearest (largest z) written last
    img = np.zeros((W, W, 4)); L = np.array([-0.35, 0.55, 0.76]); L /= np.linalg.norm(L)
    sh = np.clip(Nn @ L, 0, 1) * 0.7 + 0.3 * np.clip(Nn[:, 2], 0, 1) + 0.12
    img[y, x, :3] = np.clip(np.outer(np.clip(sh, 0, 1.15), rgb), 0, 255); img[y, x, 3] = 255
    for _ in range(3):   # close pinholes between splats
        a = img[:, :, 3] == 0; best = np.zeros_like(img)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh2 = np.roll(np.roll(img, dy, 0), dx, 1); take = a & (sh2[:, :, 3] > 0) & (best[:, :, 3] == 0); best[take] = sh2[take]
        cnt = sum((np.roll(np.roll(img[:, :, 3], dy, 0), dx, 1) > 0).astype(int) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        fill = a & (cnt >= 2); img[fill] = best[fill]
    return img.reshape(px, ss, px, ss, 4).mean((1, 3))

def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

holds, place = [], []
pics = '--pics' in sys.argv
if pics:
    from PIL import Image
    os.makedirs(os.path.join(APP, 'src', 'holds'), exist_ok=True)
for p in P:
    i = p['id']; h = H[i]; d = D[i]; t = d['type']; fam = d['fam']
    T = stl(os.path.join(V13, h['stl']))
    rad = outline(T)
    pts = ';'.join(f"{round(r * math.cos(k / N * 2 * math.pi))},{round(r * math.sin(k / N * 2 * math.pi))}" for k, r in enumerate(rad))
    dims = [round(float(v)) for v in h['size_mm'].split(' x ')]
    bolt = int(num(h['bolt'], r'M10x(\d+)')) if h['bolt'] else 0
    pins = re.findall(r'6x(\d+)', h['screws']) if h['fixing'].startswith('bolt') else []
    scr = re.findall(r'5x(\d+)', h['screws']) if not h['fixing'].startswith('bolt') else []
    # fixing: [bolt length, screw-on screws, screw length, anti-spin (0 = see pins), washer mm, torque Nm, pins, pin length]
    fix = [bolt, len(scr), int(scr[0]) if scr else 0, 0, 30 if bolt else 0, int(float(h['torque_Nm'] or 0)), len(pins), int(pins[0]) if pins else 0]
    gc = d['gc']
    g = 0 if gc is None else min(4, max(0, round(gc[0])))
    grip = d['grip']; fingers = int(num(h['grip'], r'(\d) fingers')) or None
    holds.append([i, fam, g, int(i[3:]), d['cls'], grip, d['inc'], fingers, note(t, h), dims, fix, round(float(h['volume_cm3'])),
                  100, round(float(h['grams_solid'])), pts, ''.join(map(str, lipmask(t))), gc, h['name'], i, 1, t, h['theme']])
    place.append([i, p['c'], p['r'], p['rot'], 0])
    if pics:
        rgb = hexrgb(FAM[fam][1]); mm = max(150.0, max(dims[:2]) * 1.12)
        a = render(T, rgb, 'face', 300, mm); b = render(T, rgb, 'three', 300, mm)
        im = Image.fromarray(np.concatenate([a, b], 1).astype(np.uint8), 'RGBA')
        im.save(os.path.join(APP, 'src', 'holds', i + '.webp'), 'WEBP', quality=72, method=6)
data = {'set': {'id': 'S04v13b', 'name': 'Set 04 (v13b)'}, 'fam': {k: {'name': v[0], 'hex': v[1], 'base': v[2], 'blurb': v[3]} for k, v in FAM.items()},
        'holds': holds, 'place': place}
js = 'const ZK_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(APP, 'src', 'data.js'), 'w').write(js)
print('data.js', len(js), 'bytes;', len(holds), 'holds', '(pictures written)' if pics else '')
