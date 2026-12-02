"""Re-read every report with the current limits: the breaking-load estimate takes the mesh factor on the
across-layer term only (reports built before that change carry a stricter figure), then the verdict again.
Usage: python3 recompute.py [--write]"""
import json, glob, sys, os
import rules as R, checks
HERE = os.path.dirname(os.path.abspath(__file__))
write = '--write' in sys.argv
changed = flipped = 0
for f in sorted(glob.glob(os.path.join(HERE, '..', 'report', '*.json'))):
    r = json.load(open(f))
    fe = r.get('fea')
    if not fe or 'cases' not in fe:
        continue
    k = fe.get('mesh_k', 1.0)
    szz_c = max(fe['szz_max'] * k, 1e-6)
    ult = round(R.F_EN / 1000 * min(R.STRENGTH_Z / szz_c, R.STRENGTH_XY / max(fe['vm_max'], 1e-6)), 1)
    ok0, f0 = r['ok'], list(r['fails'])
    if ult != fe.get('ultimate_kN_corr'):
        changed += 1
        fe['ultimate_kN_corr'] = ult
    r['ok'], r['fails'] = checks.verdict(r)
    if r['ok'] != ok0 or r['fails'] != f0:
        flipped += 1
        print(r['id'], ok0, f0, '->', r['ok'], r['fails'])
    if write:
        json.dump(r, open(f, 'w'), indent=1)
print('breaking load updated', changed, 'verdict changed', flipped, '(written)' if write else '(dry run)')
