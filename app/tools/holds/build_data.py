# Step 3. Builds src/data.js from the hold file (gen/holds.json, v10.py) and the placement (placement.json, place10.py).
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
H = json.load(open(os.path.join(HERE, 'gen/holds.json')))
P = json.load(open(os.path.join(HERE, 'placement.json')))['holds']

# Set 01 v10: the family is the hold's colour, one per grade at 0° (the brand palette), black for the foot chips
FAM = {
  'T0': ('Sand', '#E8D5B0', '#B9A47C', 'V0 with the board upright: the jugs. Print them in sand.'),
  'T1': ('Army green', '#4B5320', '#2F3414', 'V1 with the board upright: mini-jugs and the deepest edges. Print them in army green.'),
  'T2': ('Olive brown', '#6B5A36', '#463A22', 'V2 with the board upright: 17 to 22 mm edges, the first pinch, sloper and two-finger pocket. Print them in olive brown.'),
  'T3': ('Stone gray', '#8C8A85', '#5E5C58', 'V3 with the board upright: 12 and 14 mm edges, harder pinches, slopers and pockets. Print them in stone gray.'),
  'T4': ('Maroon', '#8A1538', '#5A0D24', 'V4 with the board upright: the 10 mm crimp and the hardest pinch, sloper and pocket. Print them in maroon.'),
  'TF': ('Black', '#1A0D10', '#000000', 'Foot chips: feet only, on the offset T-nuts. Print them in black.'),
}
CLS = {'Jug': 'jug', 'Mini-jug': 'minijug', 'Training edge': 'edge', 'Advanced crimp': 'crimp', 'Sloper': 'sloper', 'Pinch': 'pinch',
       'Pocket · 2-finger': 'pocket', 'Pocket · 3-finger': 'pocket', 'Foot chip': 'foot'}

holds = []
for h in H:
    rad = h['rad']; n = len(rad)
    pts = ';'.join(f"{round(r * math.cos(k / n * 2 * math.pi))},{round(r * math.sin(k / n * 2 * math.pi))}" for k, r in enumerate(rad))
    lip = ''.join(str(min(9, max(0, round(x * 9)))) for x in h['W48'])
    Z = h['Z']
    fix = [0, h['screwOn'], h['screwLen'], 0] if h['screwOn'] else [h['bolt'], 0, 0, h['screwLens'][0] if h['screwLens'] else 0, h['washer']]
    holds.append([h['id'], h['fam'], h['g'], h['num'], CLS[Z['cls']], round(h['grip'], 1), Z['inc'], h['fingers'] or None, h['note'],
                  h['dims'], fix, h['vol'], h['spec'], h['mass'], pts, lip, Z['gc'], h['cname'], h['shape'], h['copies']])
# every LED sits 85 mm below its T-nut (core.js LED_DROP), whatever hold is above it: drop 0 = the default
place = [[p['id'], p['c'], p['r'], p['rot'], 0] for p in P]
# a new layout: problems set on earlier sets (S01v9, S01v8) are hidden, not misread
data = {'set': {'id': 'S01v10', 'name': 'Set 01 ASA v10'},
        'fam': {k: {'name': v[0], 'hex': v[1], 'base': v[2], 'blurb': v[3]} for k, v in FAM.items()},
        'holds': holds, 'place': place}
js = 'const ZK_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(ROOT, 'src', 'data.js'), 'w').write(js)
print('data.js', len(js), 'bytes;', len(holds), 'holds;', len(place), 'placed')
