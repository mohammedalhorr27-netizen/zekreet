"""Fill the measured numbers into README.md from generator/README.template.md.  usage: python docs_fill.py <out_dir>"""
import sys, json, glob, collections
import numpy as np
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if 'geometry' in r]
fe = [r['fea'] for r in reps if r.get('fea')]
g = lambda r, k: r['geometry'].get(k)
GPH = 27.0          # grams per printer-hour (a hold maker's published preset, as Set 03)


def light_g(r):
    """grams with 8 walls / 20 % gyroid / 40 mm solid core round the bolt; screw-on holds and holds under 60 g solid"""
    m = r['geometry']['mass_g_solid']
    if r['hardware']['cls'] == 'SO' or m < 60:
        return m
    V = r['geometry']['volume_cm3']
    A = r['geometry'].get('area_cm2') or 6.0 * V ** (2 / 3)
    shell = min(V, A * 0.36)
    core = min(V - shell, np.pi * 2.0 ** 2 * r['geometry']['height_mm'] / 10 * 0.55)
    inner = max(0.0, V - shell - core)
    return (shell + core + 0.20 * inner) * R.DENSITY


mass_solid = sum(g(r, 'mass_g_solid') for r in reps) / 1000
mass_light = sum(light_g(r) for r in reps) / 1000
sizes = [max(g(r, 'size_mm')[:2]) for r in reps]
by = collections.defaultdict(list)
for r in reps:
    by[r['type']].append(r)
NAME = {'jug': 'Jugs', 'minijug': 'Mini jugs', 'finish': 'Finish jugs', 'edge': 'Edges', 'undercling': 'Underclings',
        'rail': 'Rails', 'crimp': 'Crimps', 'micro': 'Micro crimps (screw-on)', 'fingeredge': 'Finger edges',
        'pinch': 'Pinches', 'sloper': 'Slopers', 'chip': 'Foot chips (screw-on)', 'smear': 'Smear pads (screw-on)'}
TIER = {'easy': 'easy', 'int': 'V2', 'adv': 'V3', 'hard': 'V4–5'}


def rng(v, fmt='{:.0f}'):
    v = [x for x in v if x is not None]
    if not v:
        return ''
    a, b = min(v), max(v)
    return fmt.format(a) if fmt.format(a) == fmt.format(b) else f"{fmt.format(a)}–{fmt.format(b)}"


rows = ['| Type | Holds | Grip | Size (mm across) and weight (solid) | Tiers at 0° |', '| --- | --- | --- | --- | --- |']
for t in NAME:
    L = by.get(t, [])
    if not L:
        continue
    p = lambda k: [r['spec']['p'].get(k) for r in L]
    if t in R.EDGE_TYPES:
        grip = (f"{rng([g(r, 'depth_mm') for r in L])} mm deep, {rng([g(r, 'incut_deg') for r in L])}° incut, "
                f"lip R{rng(p('lip_a'), '{:.1f}')}")
        if t == 'fingeredge':
            n2 = sum(1 for r in L if r['spec']['p']['fingers'] == 2)
            grip = f"{n2} two-finger, {len(L) - n2} three-finger (open between rounded side walls), " + grip
        else:
            grip += f", {rng(p('w'))} mm wide"
    elif t == 'pinch':
        grip = f"{rng(p('w'))} mm wide at the top; easier ones have incut faces or a thumb catch, the hardest lean in up to {max(p('taper')):.0f}°"
    elif t == 'sloper':
        grip = f"{rng(p('b'))}° slope, rolled edge R{rng(p('R'))}"
    else:
        grip = f"face {rng([90 - b for b in p('b')])}° off the wall, {rng([g(r, 'height_mm') for r in L])} mm thick"
    cen = sum(1 for r in L if r.get('hand') == 'C')
    size = f"{rng([max(g(r, 'size_mm')[:2]) for r in L])}, {rng([g(r, 'mass_g_solid') for r in L])} g"
    tiers = collections.Counter(r['grade'].get('tier') for r in L if r['grade'].get('tier'))
    tt = ', '.join(f"{tiers[k]} {TIER[k]}" for k in ('easy', 'int', 'adv', 'hard') if tiers.get(k)) or 'feet'
    nn = f"{len(L)}" + (f" ({cen} centre)" if cen else '')
    rows.append(f"| {NAME[t]} | {nn} | {grip} | {size} | {tt} |")
tiers = collections.Counter(r['grade'].get('tier') for r in reps if r['grade'].get('tier'))
bolt = [r for r in reps if r['hardware']['cls'] != 'SO']
so = [r for r in reps if r['hardware']['cls'] == 'SO']
pins = collections.Counter(r['hardware']['screws'] for r in bolt)
vals = dict(
    N_HOLDS=str(len(reps)), N_BOLT=str(len(bolt)),
    TIER_ACTUAL=f"{tiers['easy']} easy (V0–V1), {tiers['int']} V2, {tiers['adv']} V3 and {tiers['hard']} V4–V5",
    TYPE_TABLE='\n'.join(rows), LABELS=str(sum(1 for r in reps if r['mesh'].get('label_at'))),
    RC_MIN=f"{min(g(r, 'r_min_contact_mm') for r in reps if r['type'] not in ('chip', 'smear')):.2f}",
    SCREWS_TOTAL=str(sum(r['hardware']['screws'] for r in reps)),
    PINS_1=str(pins.get(1, 0)), PINS_2=str(pins.get(2, 0)), PINS_3=str(pins.get(3, 0)),
    SIZE_MIN=f'{min(sizes):.0f}', SIZE_MAX=f'{max(sizes):.0f}', MEAN_G=f"{np.mean([g(r, 'mass_g_solid') for r in reps]):.0f}",
    MASS_SOLID=f'{mass_solid:.0f}', MASS_LIGHT=f'{mass_light:.0f}', TORQUE='8 (size S) or 10 (M and L)',
    PIN_LENGTHS=rng([L for r in bolt for L in r['hardware']['screw_lengths']]),
    SO_LENGTHS=rng([L for r in so for L in r['hardware']['screw_lengths']]),
    HOURS_SOLID=f'{round(mass_solid * 1000 / GPH / 50) * 50:.0f}', HOURS_LIGHT=f'{round(mass_light * 1000 / GPH / 50) * 50:.0f}',
    CREASE_MAX=f"{max(g(r, 'crease_contact_deg') for r in reps):.0f}",
    INSERT_MAX=f"{max(r['hardware']['insert_N'] for r in bolt) / 1000:.1f}",
    PULL_MAX=f"{max(r['hardware']['pull_N'] for r in so) / 1000:.2f}",
    SZZ_MAX=f"{max(f_['szz_max_corr'] for f_ in fe if f_.get('szz_max_corr') is not None):.1f}",
    REG_MAX=f"{max(f_['szz_reg_max_corr'] for f_ in fe if f_.get('szz_reg_max_corr') is not None):.1f}",
    VM_MAX=f"{max(f_['vm_max'] for f_ in fe):.1f}", SUS_MAX=f"{max(f_['sustained']['tension_p999'] for f_ in fe):.1f}",
    ULT_MIN=f"{min(f_['ultimate_kN_corr'] for f_ in fe if f_.get('ultimate_kN_corr')):.1f}",
    ULT_MED=f"{np.median([f_['ultimate_kN_corr'] for f_ in fe if f_.get('ultimate_kN_corr')]):.1f}")
import os
lay = json.load(open(f'{out}/layout.json'))['summary'] if os.path.exists(f'{out}/layout.json') else {}
cl = lay.get('clashes', [])
vals.update(
    CRIMP_G=rng([g(r, 'mass_g_solid') for r in by.get('crimp', [])]), EDGE_G=rng([g(r, 'mass_g_solid') for r in by.get('edge', [])]),
    SCREWS_PER=f"{sum(r['hardware']['screws'] for r in reps) / len(reps):.2f}",
    CLASHES='no overlapping footprints' if not cl else f"{len(cl)} overlapping footprint pairs (listed in layout.json)",
    FREE_NUTS=str(lay.get('t_nuts_free_for_more_holds', '?')))
txt = open(f'{out}/generator/REVIEW.template.md').read()
for k, v in vals.items():
    txt = txt.replace('{' + k + '}', v)
open(f'{out}/REVIEW.md', 'w').write(txt)
txt = open(f'{out}/generator/README.template.md').read()
for k, v in vals.items():
    txt = txt.replace('{' + k + '}', v)
open(f'{out}/README.md', 'w').write(txt)
print({k: v for k, v in vals.items() if k != 'TYPE_TABLE'})
print(vals['TYPE_TABLE'])
