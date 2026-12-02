"""holds.csv and print zips for Set 03 (v12).  usage: python package.py <out_dir>

Zips are grouped by print group, because every plate needs one pause height for the captive washers:
  A  floor 10 mm (XS/S: feet, smear pads, crimps, micro crimps)  -> pause at 12.8 mm, drop the washers in
  B  floor 12 mm (M: mini jugs, edges, rails, finger edges, pinches, small slopers) -> pause at 14.8 mm
  C  floor 15 mm (L: jugs, big slopers) -> open 32 mm counterbore, no pause
"""
import sys, os, json, glob, csv, zipfile
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if 'stem' in r]
TYPE = {'jug': 'Jug', 'minijug': 'Mini jug', 'edge': 'Edge', 'rail': 'Rail', 'crimp': 'Crimp', 'smallcrimp': 'Micro crimp',
        'sloper': 'Sloper', 'pinch': 'Pinch', 'foot': 'Foot', 'smear': 'Smear pad', 'fingeredge': 'Finger edge'}
TIER = {'easy': 'easy (V0-V1)', 'int': 'intermediate (V2)', 'adv': 'advanced (V3)', 'hard': 'hard (V4-V5)', None: ''}
GROUP = {'XS': 'A', 'S': 'A', 'M': 'B', 'L': 'C'}


def print_settings(cls):
    if cls in ('XS', 'S'):
        return '6 walls, 100 % infill'
    return f'8 walls, 35 % gyroid + 100 % cylinder {2 * R.BOSS_R:.0f} mm round the bolt'


rows = []
for r in reps:
    g, hw, fe, sp = r['geometry'], r['hardware'], r.get('fea') or {}, r['spec']['p']
    gr = r.get('grade', {})

    def gv(k):
        v = gr.get(k)
        return '' if v is None else f'V{v:.1f}'
    grip = ''
    lip = f"lip {sp.get('lip_a', 0):.1f} x {sp.get('lip_b', 0):.1f} mm (ellipse)"
    if g.get('depth_mm') and r['type'] == 'fingeredge':
        grip = f"{sp['fingers']} fingers ({sp['w']:.0f} mm between side walls), {g['depth_mm']:.0f} mm deep, {g.get('incut_deg', 0):.0f} deg incut, {lip}"
    elif g.get('depth_mm'):
        grip = f"{g['depth_mm']:.0f} mm deep, {g.get('incut_deg', 0):.0f} deg incut, {lip}, {sp['w']:.0f} mm wide"
    elif r['type'] == 'pinch':
        grip = f"{sp['w']:.0f} mm wide, faces {sp['aL']:.0f}/{sp['aR']:.0f} deg" + (f", thumb catch {sp['cap']:.0f} mm" if sp.get('cap') else '')
    elif r['type'] == 'sloper':
        grip = f"{sp['b']:.0f} deg slope, roll R{sp['R']:.0f}"
    elif r['type'] == 'smear':
        grip = f"face {90 - sp['b']:.0f} deg off the wall"
    sus = fe.get('sustained') or {}
    sl = hw.get('screw_lengths') or []
    screws = ', '.join(f'5x{L}' for L in sl) + ' countersunk wood screws' if sl else 'none'
    rows.append(dict(
        id=r['id'], name=r['name'], type=TYPE[r['type']], theme=R.THEME_NAMES[r['theme']], role='foot' if 'role' in gr else 'hand',
        tier=TIER.get(gr.get('tier')), grade_0=gv('0'), grade_10=gv('10'), grade_20=gv('20'), grade_30=gv('30'), grade_40=gv('40'),
        grip=grip, size_mm=' x '.join(f'{v:.0f}' for v in g['size_mm']), envelope=sp.get('env'),
        envelope_radius_mm=g.get('env_r_mm'), volume_cm3=g['volume_cm3'], grams_solid=g['mass_g_solid'],
        print_group=GROUP[hw['cls']], size_class=hw['cls'], floor_mm=hw['floor'],
        washer='DIN 9021 M10 (30 x 2.5 mm), captive' if hw.get('captive') else 'DIN 9021 M10 (30 x 2.5 mm), loose',
        pause_at_mm=hw.get('pause_z') or '', print_settings=print_settings(hw['cls']),
        bolt=f"M10x{hw['bolt_len']} ISO 7380 button head 8.8 (or 10.9)", torque_Nm=R.TORQUE[hw['cls']],
        antispin_screws=screws, rotation_screws_Nm=hw['rot_cap_Nm'], rotation_needed_Nm_2x=hw['rot_need_Nm'],
        insert_kN_at_1_5kN=round(hw['insert_N'] / 1000, 2),
        stress_across_layers_MPa=fe.get('szz_max'), stress_across_layers_largest_MPa=fe.get('szz_reg_max'),
        von_mises_MPa=fe.get('vm_max'), preload_tension_MPa=sus.get('tension_p999'),
        est_breaking_load_kN=fe.get('ultimate_kN_est'), min_contact_radius_mm=g.get('r_min_contact_mm'),
        max_crease_where_fingers_go_deg=g.get('crease_contact_deg'),
        checks='PASS' if r['ok'] else 'FAIL: ' + '; '.join(r['fails']), stl=f"stl/{r['stem']}.stl", file3mf=f"3mf/{r['stem']}.3mf"))
with open(f'{out}/holds.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('holds.csv', len(rows), 'pass', sum(1 for r in reps if r['ok']))
os.makedirs(f'{out}/zip', exist_ok=True)
groups = [('A-floor10-pause12.8', ('XS', 'S')), ('B-floor12-pause14.8', ('M',)), ('C-floor15-nopause', ('L',))]
extra = [f for f in (f'{out}/README.md', f'{out}/holds.csv', f'{out}/PILOT.md') if os.path.exists(f)]
for name, classes in groups:
    for kind, ext in (('stl', 'stl'), ('3mf', '3mf')):
        part, size, zf = 1, 0, None
        for r in reps:
            if r['hardware']['cls'] not in classes:
                continue
            fpath = f"{out}/{kind}/{r['stem']}.{ext}"
            s = os.path.getsize(fpath)
            if zf is None or size + s > 27e6:
                if zf: zf.close()
                zf = zipfile.ZipFile(f'{out}/zip/zekreetboard_set03_{name}_{kind.upper()}_part{part}.zip', 'w', zipfile.ZIP_DEFLATED)
                for e in extra:
                    zf.write(e, os.path.basename(e))
                part += 1; size = 0
            zf.write(fpath, f'{kind}/{os.path.basename(fpath)}')
            size += s * (0.45 if ext == 'stl' else 1.0)
        if zf: zf.close()
# pilot batch and test coupons in one zip
if os.path.exists(f'{out}/pilot'):
    with zipfile.ZipFile(f'{out}/zip/zekreetboard_set03_PILOT_STL.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
        for e in extra:
            zf.write(e, os.path.basename(e))
        for f in sorted(glob.glob(f'{out}/pilot/*.stl')):
            zf.write(f, f'pilot/{os.path.basename(f)}')
for f in sorted(glob.glob(f'{out}/zip/*.zip')):
    print(os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), 'MB')
