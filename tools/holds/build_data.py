# Step 3. Builds src/data.js from the hold file (gen/holds.json) and the placement (placement.json).
import json, math, re, os
from leds import drops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
H = json.load(open(os.path.join(HERE, 'gen/holds.json')))
P = json.load(open(os.path.join(HERE, 'placement.json')))['place']

FAM = {  # from the v6 file: name, top colour (the face you see), base colour (the layer on the wall), blurb
  'CS': ('Calligraffiti Sweep', '#e9c46a', '#1f1d36', 'Calligraphic sweeps in ink and gold. Brush-stroke grooves flow across the face, never across the grip.'),
  'DR': ('Desert Rose', '#ecd2b4', '#b86c52', 'Gypsum crystal: flat-shaded planes in rose sand with pale tips. Sharp to the eye, radiused where the hand goes.'),
  'DN': ('Doha Neon', '#ff3d7f', '#1b1b20', 'Skyline blocks: flat tops, tight shoulders, a neon crown over a black base.'),
  'ZL': ('Zekreet Limestone', '#efe8da', '#c49a62', 'Water-worn limestone: eroded terraces, organic relief and wind pits, chalk over ochre.'),
  'DT': ('Dual-Tex Street', '#f4f1ea', '#161514', 'Two surfaces: a black grip zone near the wall, a smooth white face above. Print the black zone with fuzzy skin.'),
  'MS': ('Moonboard Strict', '#f0bf2a', '#2c2b29', 'Plain training geometry: square blocks, one clean edge, yellow over black.'),
  'JF': ('Jedariart Feature', '#ff5a1f', '#161514', 'Feature pieces: screw-on rails and blockers in signal orange.'),
  'ZX': ('Zekreet Landscape', '#d9b28a', '#7a3a1c', 'One macro feature block: faceted rust-red landscape.'),
}
CLS = {'Jug': 'jug', 'Mini-jug': 'minijug', 'Training edge': 'edge', 'Advanced crimp': 'crimp', 'Sloper': 'sloper', 'Pinch': 'pinch',
       'Pocket · 2-finger': 'pocket', 'Pocket · 3-finger': 'pocket'}
V = lambda s: int(s[1:])

def front(arr):  # local hold coords -> the view from the front (the model's x axis points into the wall's -X)
    n = len(arr); return [arr[(n // 2 - k) % n] for k in range(n)]

holds = []
for h in H:
    rad = front(h['rad']); n = len(rad)
    pts = ';'.join(f"{round(r * math.cos(k / n * 2 * math.pi))},{round(r * math.sin(k / n * 2 * math.pi))}" for k, r in enumerate(rad))
    w = front(h['W48']); lip = ''.join(str(min(9, max(0, round(x * 9)))) for x in w)
    Z = h['Z']
    if h['screwOn']: fix = [0, h['screwOn'], h['screwLen'], 0]
    else: fix = [h['bolt'], 0, 0, h['screwLens'][0] if h['screwLens'] else 0]
    holds.append([h['id'], h['fam'], h['g'], h['num'], CLS[Z['cls']], round(h['grip'], 1), Z['inc'], h['fingers'] or None, h['note'],
                  h['dims'], fix, h['vol'], h['spec'], h['mass'], pts, lip, [V(x) for x in Z['gc']], h['cname']])

D = drops(H, P)  # LED hole: mm below each held T-nut (leds.py)
P = [[hid, c, r, rot, D[(c, r)]] for hid, c, r, rot in P]
data = {'set': {'id': 'S01v8', 'name': 'Set 01 ASA v8'},   # app 2.1: v8 holds, new layout (S01 problems are hidden)
        'fam': {k: {'name': v[0], 'hex': v[1], 'base': v[2], 'blurb': v[3]} for k, v in FAM.items()},
        'holds': holds, 'place': P}
js = 'const ZK_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(ROOT, 'src', 'data.js'), 'w').write(js)
print('data.js', len(js), 'bytes;', len(holds), 'holds;', len(P), 'placed')
