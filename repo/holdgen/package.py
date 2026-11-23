"""Collect build reports into holds.csv + README and zip print files per grade."""
import csv, glob, io, json, os, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GR = ['V0', 'V1', 'V2', 'V3', 'V4']

README = """ZEKREETBOARD · Set 01 · {grade} · v8 print files (code-CAD rebuild)

WHAT CHANGED FROM v6/v7
  v6/v7 lifted a 2-D outline into a height map (a "2.5-D" relief), which cannot
  represent undercuts and printed as blobby, stepped shapes with gaps. v8 is
  modelled as true 3-D solids (signed-distance modelling): real incut shelves
  and pocket cavities, exact lip radii, exact-cylinder bolt bores, and a
  perfectly flat back. Every file is checked automatically (see VERIFIED).

FILES
  stl/   one binary STL per hold, millimetres, Z-up, back flat on the bed.
  3mf/   the same solids as 3MF (carries units; ~5x smaller). Use either.
  holds.csv  per-hold size, grip, fixing hardware and print notes.
  DO NOT RESCALE. Orientation: grip lip toward +Y (wall up).

PRINT (ASA; PETG-CF also fine, plain PLA is not)
  0.4 mm nozzle, 0.16-0.20 mm layers.
  6-8 walls (Arachne), 3 mm top / bottom shells.
  Infill 30-35 % gyroid; 45 % for jugs taller than 60 mm and for all pinches.
  No supports needed: steepest overhang is the 25 deg incut inside jug buckets.
  Brim 5 mm and an enclosure for ASA. Optional fuzzy skin 0.3 mm / 0.5 mm point
  distance, painted on grip faces only - never inside the bolt or screw holes.

HARDWARE (per hold in holds.csv)
  Bolt-on: M10 socket-head cap screw ISO 4762 8.8 + M10 washer DIN 125 (20 mm OD)
    under the head. Counterbore 22 mm, clearance hole 11 mm, floor >= 8 mm.
    Tighten firmly with a short hex key, about 4 Nm max: more crushes the
    infill under the washer. The anti-spin screw, not bolt torque, stops the
    hold turning. Printed plastic creeps: re-check after the first two
    sessions. Never use an impact driver.
  Anti-spin / screw-on: 5 mm countersunk (90 deg) wood screws, length per
    holds.csv (each bites ~12-17 mm into the 18 mm ply). On tall jugs the
    anti-spin screw sits at the bottom of a 10 mm bore: use a long PZ2 bit.
  Screw-on holds are holds thinner than 25 mm at the fixing (owner's ASA rule).

BEFORE CLIMBING
  Proof-load every hold (hang body weight, bounce gently) and look for white
  stress marks or cracks around the bore. Retire any hold that shows them.

VERIFIED (automatically, on the written file)
  closed watertight solid · one body · consistent normals · genus = number of
  fixing holes · no zero-area faces · flat back at z = 0 · millimetres.
"""


def main(out=os.path.join(HERE, '..', 'print')):
    rep = {}
    for f in sorted(glob.glob(os.path.join(out, 'report', '*.json'))):
        rep[os.path.basename(f)[:-5]] = json.load(open(f))
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    rows = []
    for h in specs:
        r = rep.get(h['id'])
        if not r or 'error' in r:
            rows.append(dict(id=h['id'], name=h['name'], status='MISSING'))
            continue
        hw = r['hardware']
        bolt = [q for q in hw if q['t'] == 'bolt']
        scr = [q for q in hw if q['t'] == 'screw']
        dims = [r['bbox_max'][i] - r['bbox_min'][i] for i in range(3)]
        def slen(q):   # head sits 1 mm under the surface; ~17 mm into the 18 mm ply
            return int(np.clip(5 * np.floor((q['h'] - 1 + 17) / 5), 25, 100))
        if bolt:
            fix = f"M10x{bolt[0]['bolt']} SHCS + M10 washer"
            if scr:
                fix += f" + {len(scr)}x 5x{slen(scr[0])} countersunk wood screw (anti-spin)"
        else:
            ls = sorted({slen(q) for q in scr})
            fix = f"screw-on: {len(scr)}x 5x{'/'.join(map(str, ls))} countersunk wood screw"
        rows.append(dict(
            id=h['id'], name=h['name'], grade=GR[h['g']], cls=h['cls'], kind=r['kind'], theme=r['theme'],
            size_mm=f"{dims[0]:.0f} x {dims[1]:.0f} x {dims[2]:.0f}", grip_depth_mm=h['d'],
            incut_deg=r.get('incut_built', h['inc']), lip_r_mm=r.get('lip_r', h['r']), fixing=fix,
            grade_0_20_40='/'.join(h['gc']), volume_cm3=round(r['volume'] / 1000, 1),
            triangles=r['tris'], status='OK' if r.get('ok') else 'CHECK',
            converted='converted to screw-on' if r.get('converted') else '',
            stl=os.path.basename(r.get('stl', ''))))
    keys = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(out, 'holds.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    os.makedirs(os.path.join(out, 'zip'), exist_ok=True)
    for g, gn in enumerate(GR):
        ids = [h['id'] for h in specs if h['g'] == g]
        zp = os.path.join(out, 'zip', f'zekreetboard_set01_v8_{gn}.zip')
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('README.txt', README.format(grade=gn))
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=keys)
            w.writeheader()
            w.writerows([r for r in rows if r['id'] in ids])
            z.writestr('holds.csv', buf.getvalue())
            for sub in ('stl', '3mf'):
                for f in sorted(glob.glob(os.path.join(out, sub, '*'))):
                    if os.path.basename(f)[:4] in ids:
                        z.write(f, f'{sub}/' + os.path.basename(f))
        print(zp, round(os.path.getsize(zp) / 1e6, 1), 'MB')
    bad = [r['id'] for r in rows if r.get('status') != 'OK']
    print('rows', len(rows), 'not OK:', bad)


if __name__ == '__main__':
    main()
