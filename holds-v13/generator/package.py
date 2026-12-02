"""holds.csv and print zips for Set 04 (v13).  usage: python package.py <out_dir>   (run layout.py first)

No print pauses in Set 04: washers press in after printing. Zips are grouped by how the holds print and fix:
  A  screw-on holds (micro crimps, foot chips, smear pads): small, print solid
  B  bolt-on holds, size S and M (crimps, edges, underclings, rails, finger edges, mini jugs, finish holds, pinches,
     small slopers)
  C  bolt-on holds, size L (jugs, big slopers)
"""
import sys, os, json, glob, csv, zipfile
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if 'stem' in r]
TYPE = {'jug': 'Jug', 'minijug': 'Mini jug', 'finish': 'Finish jug', 'edge': 'Edge', 'undercling': 'Undercling',
        'rail': 'Rail', 'crimp': 'Crimp', 'micro': 'Micro crimp', 'sloper': 'Sloper', 'pinch': 'Pinch', 'chip': 'Foot chip',
        'smear': 'Smear pad', 'fingeredge': 'Finger edge'}
TIER = {'easy': 'easy (V0-V1)', 'int': 'intermediate (V2)', 'adv': 'advanced (V3)', 'hard': 'hard (V4-V5)', None: ''}
GROUP = {'SO': 'A', 'XS': 'B', 'S': 'B', 'M': 'B', 'L': 'C'}
LAY = {}
if os.path.exists(f'{out}/layout.csv'):
    for q in csv.DictReader(open(f'{out}/layout.csv')):
        LAY[q['id']] = q


def print_settings(r):
    if r['hardware']['cls'] == 'SO' or r['geometry']['mass_g_solid'] < 60:
        return 'solid: 6 walls, 100 % infill'
    return 'solid (as checked); light after the pilot: 8 walls, 20 % gyroid, 100 % cylinder 40 mm round the bolt'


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
        grip = f"{sp['w']:.0f} mm wide at the top, faces {sp['aL']:.0f}/{sp['aR']:.0f} deg" + (f", thumb catch {sp['cap']:.0f} mm" if sp.get('cap') else '')
    elif r['type'] == 'sloper':
        grip = f"{sp['b']:.0f} deg slope, roll R{sp['R']:.0f}"
    elif r['type'] == 'smear':
        grip = f"face {90 - sp['b']:.0f} deg off the wall"
    sus = fe.get('sustained') or {}
    sl = hw.get('screw_lengths') or []
    so = hw['cls'] == 'SO'
    screws = (', '.join(f'5x{L}' for L in sl) + ' countersunk wood screws (the fixing)') if so else \
        (', '.join(f'6x{L}' for L in sl) + ' countersunk wood screw pins')
    lay = LAY.get(r['id'], {})
    rows.append(dict(
        id=r['id'], name=r['name'], type=TYPE[r['type']], theme=R.THEME_NAMES[r['theme']], role='foot' if 'role' in gr else 'hand',
        hand={'L': 'left twin', 'R': 'right twin (mirror)', 'C': 'centre (symmetric)'}.get(r.get('hand'), ''), twin=r.get('twin') or '',
        position=lay.get('position', ''), x_mm=lay.get('x_mm', ''), y_mm=lay.get('y_mm', ''), turn_deg=lay.get('turn_deg', ''),
        tier=TIER.get(gr.get('tier')), grade_0=gv('0'), grade_10=gv('10'), grade_20=gv('20'), grade_30=gv('30'), grade_40=gv('40'),
        grip=grip, size_mm=' x '.join(f'{v:.0f}' for v in g['size_mm']), envelope=sp.get('env'),
        envelope_radius_mm=g.get('env_r_mm'), volume_cm3=g['volume_cm3'], grams_solid=g['mass_g_solid'],
        print_group=GROUP[hw['cls']], size_class=hw['cls'], fixing='screw-on' if so else 'bolt + pin',
        floor_mm='' if so else hw['floor'], washer='' if so else 'DIN 9021 M10 (30 x 2.5 mm), pressed in',
        print_settings=print_settings(r), bolt='' if so else f"M10x{hw['bolt_len']} ISO 7380 button head 8.8 (or 10.9)",
        torque_Nm='' if so else R.TORQUE[hw['cls']], screws=screws, screw_count=len(sl),
        rotation_pins_Nm='' if so else hw['rot_cap_Nm'], rotation_needed_Nm='' if so else hw['rot_need_Nm'],
        insert_kN_at_1_5kN='' if so else round(hw['insert_N'] / 1000, 2),
        screw_pullout_kN_at_2_4kN=round(hw['pull_N'] / 1000, 2) if so else '',
        stress_across_layers_MPa=fe.get('szz_max'), mesh_factor=fe.get('mesh_k'),
        stress_across_layers_corrected_MPa=fe.get('szz_max_corr'), stress_across_layers_largest_MPa=fe.get('szz_reg_max'),
        von_mises_MPa=fe.get('vm_max'), preload_tension_MPa=sus.get('tension_p999'),
        est_breaking_load_kN=fe.get('ultimate_kN_est'), est_breaking_load_corrected_kN=fe.get('ultimate_kN_corr'),
        min_contact_radius_mm=g.get('r_min_contact_mm'), label_on_base='yes' if r['mesh'].get('label_at') else 'no (too small)',
        max_crease_where_fingers_go_deg=g.get('crease_contact_deg'),
        checks='PASS' if r['ok'] else 'FAIL: ' + '; '.join(r['fails']), stl=f"stl/{r['stem']}.stl", file3mf=f"3mf/{r['stem']}.3mf"))
with open(f'{out}/holds.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('holds.csv', len(rows), 'pass', sum(1 for r in reps if r['ok']))
os.makedirs(f'{out}/zip', exist_ok=True)
groups = [('A-screw-on', ('SO',)), ('B-bolt-on-S-M', ('XS', 'S', 'M')), ('C-bolt-on-L', ('L',))]
extra = [f for f in (f'{out}/README.md', f'{out}/holds.csv', f'{out}/PILOT.md', f'{out}/layout.csv') if os.path.exists(f)]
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
                zf = zipfile.ZipFile(f'{out}/zip/zekreetboard_set04_{name}_{kind.upper()}_part{part}.zip', 'w', zipfile.ZIP_DEFLATED)
                for e in extra:
                    zf.write(e, os.path.basename(e))
                part += 1; size = 0
            zf.write(fpath, f'{kind}/{os.path.basename(fpath)}')
            size += s * (0.45 if ext == 'stl' else 1.0)
        if zf: zf.close()
# pilot batch and test coupons in one zip
if os.path.exists(f'{out}/pilot'):
    with zipfile.ZipFile(f'{out}/zip/zekreetboard_set04_PILOT_STL.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
        for e in extra:
            zf.write(e, os.path.basename(e))
        for f in sorted(glob.glob(f'{out}/pilot/*.stl')):
            zf.write(f, f'pilot/{os.path.basename(f)}')
for f in sorted(glob.glob(f'{out}/zip/*.zip')):
    print(os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), 'MB')
