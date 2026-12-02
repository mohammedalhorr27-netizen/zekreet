"""Fill the measured numbers into README.md (tokens like {MASS_SOLID}).  usage: python docs_fill.py <out_dir>"""
import sys, json, glob, collections
import numpy as np
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if 'geometry' in r]
fe = [r['fea'] for r in reps if r.get('fea')]
g = lambda r, k: r['geometry'].get(k)


def mixed_g(r):
    """grams with 8 walls / 35 % gyroid / 50 mm solid core on M and L holds (XS/S solid)"""
    m = r['geometry']['mass_g_solid']
    if r['hardware']['cls'] in ('XS', 'S'):
        return m
    V = r['geometry']['volume_cm3']
    A = r['geometry'].get('area_cm2') or 6.0 * V ** (2 / 3)        # surface area (cm2), or a cube estimate
    shell = min(V, A * 0.32 + 0.0)                                  # 8 x 0.4 mm walls (3 mm top/bottom shells)
    core = min(V - shell, np.pi * 2.5 ** 2 * r['geometry']['height_mm'] / 10 * 0.6)
    inner = max(0.0, V - shell - core)
    return (shell + core + 0.35 * inner) * R.DENSITY


mass_solid = sum(g(r, 'mass_g_solid') for r in reps) / 1000
mass_mixed = sum(mixed_g(r) for r in reps) / 1000
sizes = [max(g(r, 'size_mm')[:2]) for r in reps]
by = collections.defaultdict(list)
for r in reps:
    by[r['type']].append(r)
NAME = {'jug': 'Jugs', 'minijug': 'Mini jugs', 'edge': 'Edges', 'rail': 'Rails', 'crimp': 'Crimps', 'smallcrimp': 'Micro crimps',
        'pinch': 'Pinches', 'sloper': 'Slopers', 'fingeredge': 'Finger edges', 'foot': 'Foot holds', 'smear': 'Smear pads'}
TIER = {'easy': 'easy', 'int': 'V2', 'adv': 'V3', 'hard': 'V4–5'}


def rng(v, fmt='{:.0f}'):
    v = [x for x in v if x is not None]
    if not v:
        return ''
    a, b = min(v), max(v)
    return fmt.format(a) if fmt.format(a) == fmt.format(b) else f"{fmt.format(a)}–{fmt.format(b)}"


rows = ['| Type | Holds | Grip | Size (mm across) and weight | Tiers at 0° |', '| --- | --- | --- | --- | --- |']
for t in ('jug', 'minijug', 'edge', 'rail', 'crimp', 'smallcrimp', 'fingeredge', 'pinch', 'sloper', 'foot', 'smear'):
    L = by.get(t, [])
    if not L:
        continue
    p = lambda k: [r['spec']['p'].get(k) for r in L]
    if t in ('jug', 'minijug', 'edge', 'rail', 'crimp', 'smallcrimp', 'foot', 'fingeredge'):
        grip = (f"{rng([g(r, 'depth_mm') for r in L])} mm deep, {rng([g(r, 'incut_deg') for r in L])}° incut, "
                f"lip {rng(p('lip_a'), '{:.1f}')} × {rng(p('lip_b'), '{:.1f}')} mm")
        if t == 'fingeredge':
            n2 = sum(1 for r in L if r['spec']['p']['fingers'] == 2)
            grip = f"{n2} two-finger ({rng([r['spec']['p']['w'] for r in L if r['spec']['p']['fingers'] == 2])} mm between the walls), " \
                   f"{len(L) - n2} three-finger ({rng([r['spec']['p']['w'] for r in L if r['spec']['p']['fingers'] == 3])} mm), " + grip
        else:
            grip += f", {rng(p('w'))} mm wide"
    elif t == 'pinch':
        grip = f"{rng(p('w'))} mm wide; easier ones have incut faces and a thumb catch, the hardest have parallel faces"
    elif t == 'sloper':
        grip = f"{rng(p('b'))}° slope, rolled edge R{rng(p('R'))}"
    else:
        grip = f"face {rng([90 - b for b in p('b')])}° off the wall"
    size = f"{rng([max(g(r, 'size_mm')[:2]) for r in L])}, {rng([g(r, 'mass_g_solid') for r in L])} g"
    tiers = collections.Counter(r['grade'].get('tier') for r in L if r['grade'].get('tier'))
    tt = ', '.join(f"{tiers[k]} {TIER[k]}" for k in ('easy', 'int', 'adv', 'hard') if tiers.get(k)) or 'foot hold'
    rows.append(f"| {NAME[t]} | {len(L)} | {grip} | {size} | {tt} |")
tiers = collections.Counter(r['grade'].get('tier') for r in reps if r['grade'].get('tier'))
vals = dict(
    MASS_SOLID=f'{mass_solid:.0f}', MASS_MIXED=f'{mass_mixed:.0f}', SIZE_MIN=f'{min(sizes):.0f}', SIZE_MAX=f'{max(sizes):.0f}',
    HOURS=f'{round(mass_mixed * 1000 / 27 / 50) * 50:.0f}', TYPE_TABLE='\n'.join(rows),
    RC_MIN=f"{min(g(r, 'r_min_contact_mm') for r in reps):.2f}", CREASE_MAX=f"{max(g(r, 'crease_contact_deg') for r in reps):.0f}",
    INSERT_MAX=f"{max(r['hardware']['insert_N'] for r in reps) / 1000:.1f}",
    SZZ_MAX=f"{max(f['szz_max'] for f in fe):.1f}", REG_MAX=f"{max(f['szz_reg_max'] for f in fe):.1f}",
    VM_MAX=f"{max(f['vm_max'] for f in fe):.1f}", SUS_MAX=f"{max(f['sustained']['tension_p999'] for f in fe):.1f}",
    ULT_MIN=f"{min(f['ultimate_kN_est'] for f in fe):.1f}", ULT_MED=f"{np.median([f['ultimate_kN_est'] for f in fe]):.1f}",
    TIER_ACTUAL=f"{tiers['easy']} easy, {tiers['int']} V2, {tiers['adv']} V3, {tiers['hard']} V4–V5")
txt = open(f'{out}/generator/README.template.md').read()
for k, v in vals.items():
    txt = txt.replace('{' + k + '}', v)
open(f'{out}/README.md', 'w').write(txt)
print({k: v for k, v in vals.items() if k != 'TYPE_TABLE'})
print(vals['TYPE_TABLE'])
