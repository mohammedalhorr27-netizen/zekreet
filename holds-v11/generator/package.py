"""holds.csv, checks summary and print zips for Set 02 (v11).  usage: python package.py <out_dir>"""
import sys, os, json, glob, csv, zipfile
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if 'stem' in r]
TYPE = {'jug': 'Jug', 'minijug': 'Mini jug', 'edge': 'Edge', 'crimp': 'Crimp', 'smallcrimp': 'Micro crimp', 'sloper': 'Sloper',
        'pinch': 'Pinch', 'pocket': 'Pocket', 'foot': 'Foot', 'smear': 'Smear pad', 'fingeredge': 'Finger edge'}
rows = []
for r in reps:
    g, hw, fe, sp = r['geometry'], r['hardware'], r.get('fea') or {}, r['spec']['p']
    gr = r.get('grade', {})
    def gv(k):
        v = gr.get(k)
        return '' if v is None else f'V{v:.1f}'
    grip = ''
    if g.get('depth_mm') and r['type'] == 'fingeredge':
        grip = f"{sp['fingers']} fingers ({sp['w']:.0f} mm between side walls), {g['depth_mm']:.0f} mm deep, {g.get('incut_deg', 0):.0f} deg incut, lip R{sp.get('r_lip', 0):.1f}"
    elif g.get('depth_mm'):
        grip = f"{g['depth_mm']:.0f} mm deep, {g.get('incut_deg', 0):.0f} deg incut, lip R{sp.get('r_lip', 0):.1f}"
    elif r['type'] == 'pinch':
        grip = f"{sp['w']:.0f} mm wide, faces {sp['aL']:.0f}/{sp['aR']:.0f} deg" + (f", thumb catch {sp['cap']:.0f} mm" if sp.get('cap') else '')
    elif r['type'] in ('sloper', 'smear'):
        grip = f"{sp['b']:.0f} deg slope, roll R{sp['R']:.0f}"
    elif r['type'] == 'pocket':
        grip = f"{sp['fingers']}-finger, {sp['wp']:.0f} x {sp['hp']:.0f} mm opening, {sp['pd']:.0f} mm deep, {sp['a']:.0f} deg incut"
    rows.append(dict(
        id=r['id'], name=r['name'], type=TYPE[r['type']], theme=R.THEME_NAMES[r['theme']], role='foot' if 'role' in gr else 'hand',
        grade_0=gv('0'), grade_10=gv('10'), grade_20=gv('20'), grade_30=gv('30'), grade_40=gv('40'), grip=grip,
        size_mm=' x '.join(f'{v:.0f}' for v in g['size_mm']), volume_cm3=g['volume_cm3'], grams_solid=g['mass_g_solid'],
        size_class=hw['cls'], bolt=f"M10x{hw['bolt_len']} ISO 4762 8.8", washer='DIN 9021 M10 (30 mm)', torque_Nm=R.TORQUE[hw['cls']],
        antispin_screws=f"{hw['screws']} x 5x{R.SCREW_LEN} countersunk wood screw" if hw['screws'] else 'none',
        floor_mm=hw['floor'], insert_kN_at_1_5kN=round(hw['insert_N'] / 1000, 2), rotation_capacity_Nm=hw['rot_cap_Nm'],
        rotation_needed_Nm=hw['rot_need_Nm'], stress_across_layers_MPa=fe.get('szz_max'), von_mises_MPa=fe.get('vm_max'),
        est_breaking_load_kN=fe.get('ultimate_kN_est'), min_contact_radius_mm=g.get('r_min_contact_mm'),
        max_crease_where_fingers_go_deg=g.get('crease_contact_deg'),
        checks='PASS' if r['ok'] else 'FAIL: ' + '; '.join(r['fails']), stl=f"stl/{r['stem']}.stl", file3mf=f"3mf/{r['stem']}.3mf"))
with open(f'{out}/holds.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('holds.csv', len(rows), 'pass', sum(1 for r in reps if r['ok']))
# zips by type group, each under 30 MB, each with the README and CSV
os.makedirs(f'{out}/zip', exist_ok=True)
groups = [('1-jugs-minijugs', ('jug', 'minijug')), ('2-edges-crimps', ('edge', 'crimp', 'smallcrimp')),
          ('3-pinches-slopers-fingeredges', ('pinch', 'sloper', 'pocket', 'fingeredge')), ('4-feet', ('foot', 'smear'))]
for name, types in groups:
    for kind, ext in (('stl', 'stl'), ('3mf', '3mf')):
        part, size, zf = 1, 0, None
        for r in reps:
            if r['type'] not in types:
                continue
            fpath = f"{out}/{kind}/{r['stem']}.{ext}"
            s = os.path.getsize(fpath)
            if zf is None or size + s > 27e6:
                if zf: zf.close()
                zf = zipfile.ZipFile(f'{out}/zip/zekreetboard_set02_v11_{name}_{kind.upper()}_part{part}.zip', 'w', zipfile.ZIP_DEFLATED)
                zf.write(f'{out}/README.md', 'README.md'); zf.write(f'{out}/holds.csv', 'holds.csv')
                part += 1; size = 0
            zf.write(fpath, f'{kind}/{os.path.basename(fpath)}')
            size += s * (0.45 if ext == 'stl' else 1.0)
        if zf: zf.close()
for f in sorted(glob.glob(f'{out}/zip/*.zip')):
    print(os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), 'MB')
