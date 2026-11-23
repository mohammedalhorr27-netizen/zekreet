# Step 1b (app 2.1). Brings the Set 01 v8 rebuild into gen/holds.json.
# v8 keeps every hold's id, family, grade, grip class, grip depth, footprint shape and grade curve, and
# rebuilds the solids (true 3-D, incut buckets on jugs, M10 + washer seat, anti-spin screws). The v8 export
# (v8/holds-v8.json, from the owner's hold generator "holdgen") carries the as-built numbers: the outline
# as 48 radii around the fixing point, the grip side, size, volume, fixings, incut and lip radius.
# The v6 file is kept as gen/holds-v6.json.
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, 'gen', 'holds.json'); v6 = os.path.join(HERE, 'gen', 'holds-v6.json')
if not os.path.exists(v6): shutil.copy(src, v6)
H = json.load(open(v6))
X = {x['id']: x for x in json.load(open(os.path.join(HERE, 'v8', 'holds-v8.json')))}

WORD = {'Jug': 'jug', 'Mini-jug': 'mini-jug', 'Training edge': 'training edge', 'Advanced crimp': 'advanced crimp'}
def note(h, x):
    Z = h['Z']; c = Z['cls']
    if c == 'Sloper': return f"{Z['d']} mm sloper lip"
    if c.startswith('Pocket'): return f"{Z['d']} mm {h['fingers'] or 2}-finger pocket"
    if c == 'Pinch': return f"{h['note'].split()[0]} mm pinch span · {x['inc']}° incut · R{x['lip']:.1f}"   # span from the v6 spec
    s = f"{Z['d']} mm {WORD[c]} · {x['inc']}° incut · R{x['lip']:.1f}"
    if x['screwOn'] and c in ('Training edge', 'Advanced crimp'): s += ' · screw-on'
    return s

out = []
for h in H:
    x = X[h['id']]
    k = h['vol'] and h['mass'] / h['vol']          # v6 grams per cm3 of solid (walls + infill)
    nt = note(h, x)
    h['dims'] = x['dims']; h['vol'] = x['vol']; h['mass'] = round(x['vol'] * k)
    h['rad'] = x['rad']; h['W48'] = x['W48']; h['spinExtra'] = 0
    h['bolt'] = x['bolt']; h['screwOn'] = x['screwOn']; h['screwLen'] = x['screwLen']
    h['screws'] = 1 if x['antiSpin'] else (x['screwOn'] or 0)
    h['screwLens'] = [x['antiSpin']] if x['antiSpin'] else []
    h['Z'] = dict(h['Z'], inc=x['inc'], r=x['lip'], bolt=x['bolt'], so=x['screwOn'], sl=x['screwLen'])
    h['incut'] = x['inc']
    h['note'] = nt
    h['v8'] = {'floor': x['floor'], 'converted': x['converted'], 'tris': x['tris']}
    out.append(h)
json.dump(out, open(src, 'w'), separators=(',', ':'))
print('gen/holds.json: v8 data for', len(out), 'holds;', sum(1 for h in out if h['bolt']), 'bolt-on,',
      sum(1 for h in out if h['screwOn']), 'screw-on')
