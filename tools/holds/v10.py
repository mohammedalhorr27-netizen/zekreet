# Step 1 (Set 01 v10, app 2.4). Writes gen/holds.json: one entry per hold on the board.
# v10 is a kit of 25 shapes (holdgen10/shapes10.py), each printed several times; placement.json (place10.py) says which
# shape sits on which T-nut. Every copy of a shape carries the same data: outline, grip, grade curve, fixing and print
# figures come from the shape table and the build reports (set01-v10/report/<code>.json).
import json, math, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('ZK_HOLDGEN', os.path.join(HERE, '..', '..', '..', '..', 'repo'))
sys.path.insert(0, os.path.join(REPO, 'holdgen10'))
from shapes10 import SHAPES, BY
REP = os.path.join(REPO, 'set01-v10', 'report')
P = json.load(open(os.path.join(HERE, 'placement.json')))['holds']
copies = collections.Counter(p['shape'] for p in P)

# what one print weighs: 6 walls and 1 mm top and bottom make a shell of about 2 mm over the whole surface,
# the rest is 30 % gyroid; ASA 1.07 g/cm3
def grams(vol_cm3, area_cm2):
    shell = min(vol_cm3, 0.2 * area_cm2 * 0.85)
    return round(1.07 * (shell + 0.30 * (vol_cm3 - shell)))

def note(s):
    c = s['cls']
    if c == 'Sloper': return f"{s['d']} mm dome · {s['beta']}° rim"
    if c.startswith('Pocket'): return f"{s['dep']} mm {s['fing']}-finger pocket"
    if c == 'Pinch': return f"{round(s['W'] + 2 * math.tan(math.radians(s['inc'])) * (s['d'] - s['z0']))} mm pinch span · {s['inc']}° incut · R{s['r']:.1f}"
    word = {'Jug': 'jug', 'Mini-jug': 'mini-jug', 'Training edge': 'training edge', 'Advanced crimp': 'advanced crimp', 'Foot chip': 'foot chip'}[c]
    return f"{s['d']} mm {word} · {s['inc']}° incut · R{s['r']:.1f}" + (' · screw-on' if s['fix'] == 'screw' and c in ('Training edge', 'Advanced crimp') else '')

shape = {}
for s in SHAPES:
    r = json.load(open(os.path.join(REP, s['code'] + '.json')))
    assert r['ok'], s['code']
    dims = [round(r['bbox_max'][i] - r['bbox_min'][i]) for i in range(3)]
    vol = round(r['volume'] / 1000, 1); n_scr = sum(1 for q in r['hardware'] if q['t'] == 'screw')
    bolt = s['fix'] == 'bolt'
    grip = s['dep'] if s['kind'] == 'pocket' else 18 if s['kind'] == 'pinch' else s['d']     # what a foot gets from it
    shape[s['code']] = dict(
        fam=s['tier'], g=s['g'], num=s['code'], cname=s['name'], shape=s['code'], copies=copies[s['code']],
        Z=dict(cls=s['cls'], inc=s.get('inc', 0), gc=s['gc']), dims=dims, vol=vol, mass=grams(vol, r['area'] / 100), spec=30,
        bolt=35 if bolt else 0, washer=30 if bolt else 0, screwOn=0 if bolt else n_scr, screwLen=0 if bolt else 30, screwLens=[30] if bolt else [],
        grip=grip, incut=s.get('inc', 0), fingers=s['fing'] if s['kind'] == 'pocket' else 0, note=note(s), rad=r['rad'], W48=r['lip'],
        foot=bool(s.get('foot')), file=r['file'], tris=r['tris'], area=round(r['area'] / 100, 1))
out = []
for p in P:
    h = dict(shape[p['shape']], id=p['id'], rot=p['rot'])
    if h['foot']: h['hole'] = [p['c'], p['r']]
    out.append(h)
os.makedirs(os.path.join(HERE, 'gen'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'gen', 'holds.json'), 'w'), separators=(',', ':'))
json.dump({k: {x: v[x] for x in ('cname', 'copies', 'fam', 'vol', 'mass', 'dims', 'file')} for k, v in shape.items()}, open(os.path.join(HERE, 'gen', 'shapes.json'), 'w'), indent=0)
tot = lambda k: sum(h[k] for h in out)
print(f"gen/holds.json: {len(out)} holds of {len(shape)} shapes; {sum(1 for h in out if h['bolt'])} bolt-on, {sum(1 for h in out if h['screwOn'])} screw-on;",
      f"{sum(h['screwOn'] + len(h['screwLens']) for h in out)} screws; solid volume {tot('vol') / 1000:.1f} L; about {tot('mass') / 1000:.1f} kg of ASA")
