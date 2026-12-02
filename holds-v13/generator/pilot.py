"""Pick the Set 04 pilot batch from the reports and write PILOT.md (report section 6, validation plan).

usage: python pilot.py <out_dir>   (copies the pilot STLs into <out>/pilot/, writes <out>/PILOT.md; run coupons.py too)
"""
import sys, os, json, glob, shutil
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if r.get('ok') and r.get('fea')]
by = {}
for r in reps:
    by.setdefault(r['type'], []).append(r)
worst = lambda L: max(L, key=lambda r: r['fea'].get('szz_max_corr', r['fea']['szz_max']))
NAME = {'jug': 'jug', 'minijug': 'mini jug', 'finish': 'finish jug', 'edge': 'edge', 'undercling': 'undercling',
        'rail': 'rail', 'crimp': 'crimp', 'micro': 'micro crimp (screw-on)', 'fingeredge': 'finger edge', 'pinch': 'pinch',
        'sloper': 'sloper', 'chip': 'foot chip (screw-on)', 'smear': 'smear pad (screw-on)'}
pick = []
for t in NAME:
    if by.get(t):
        pick.append((worst(by[t]), f"{NAME[t]} with the highest stress"))
os.makedirs(f'{out}/pilot', exist_ok=True)
rows = []
for r, why in pick:
    shutil.copy(f"{out}/stl/{r['stem']}.stl", f"{out}/pilot/{r['stem']}.stl")
    hw, fe = r['hardware'], r['fea']
    fix = 'screw-on' if hw['cls'] == 'SO' else f"bolt + {hw['screws']} pin{'s' if hw['screws'] > 1 else ''}"
    rows.append(f"| {r['id']} | {r['name']} | {why} | {fix} | {r['geometry']['mass_g_solid']:.0f} | {fe.get('szz_max_corr')} | "
                f"{fe.get('ultimate_kN_corr')} |")
n = len(pick)
text = f"""# Set 04 pilot: print and test these before the other {264 - n} holds

The checks in `README.md` are calculations. The pilot is the proof. It follows section 6 of the Set 04 research report and EN 12572-3 as closely as a garage can. Nothing here has been printed or loaded yet.

## What to print

- **{n} archetypes**: the hold of each type with the highest stress (after the mesh factor). Print **3 copies of each**:
  - copy A, solid, for tests 1-5;
  - copy B, solid, broken in test 6;
  - copy C, with the light recipe (8 walls, 20 % gyroid, 100 % cylinder 40 mm round the bolt), broken in test 6. Screw-on holds stay solid in that recipe, so their copy C is solid too.

  Their STLs are in `pilot/` and in `zip/zekreetboard_set04_PILOT_STL.zip`.
- **Floor-ladder discs** `pilot/coupon_floor08/10/12/15.stl`: 3 solid and 3 with the light recipe of each. Press a DIN 9021 washer into each.
- **Material bars** `pilot/coupon_bar_standing` and `coupon_bar_lying`: 10 of each (5 for 23 °C, 5 for 65 °C).

| ID | Hold | Why | Fixing | Grams (solid) | Across-layer stress at 2.4 kN, mesh factor applied (MPa) | Estimated breaking load (kN) |
| --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}

## Equipment

- An 18 mm untreated birch-ply panel with T-nuts, bolted to a steel frame.
- A ratchet or bottle jack, and a 1-2 t digital crane scale (or an S-type load cell).
- A sling or a 10-15 mm rubber-tipped pusher.
- An oven (70 °C), a freezer (-20 to -30 °C), a torque wrench, an IR thermometer and calipers.

## Tests

| Step | Test | Load or condition | Pass |
| --- | --- | --- | --- |
| 0 | Material (bars) | 3-point bend, 64 mm span, at 23 °C and after 1 h at 65 °C | Record the strength across the layers (standing bars). Design value = measured / 3. If it is below 7 MPa, tell me: the stress limit drops and the set is rebuilt |
| 1 | Conditioning (A) | 10 min in water, then 5 × (1 h freezer / 1 h oven at 70 °C) | No crack, warp or delamination |
| 2 | Torque (A) | Bolt to the hold's torque + 10 % on the ply, leave 24 h | No crack; the washer stays seated |
| 3 | Rotation (A) | Bolt finger-tight (pins only), 1.5 kN for 1 min at the grip point furthest from the bolt | No rotation |
| 4 | Proof (A) | 2.4 kN for 1 min, down and 20° out, then each sidepull | No crack or whitening |
| 5 | Screw-on holds (A) | 2.4 kN for 1 min: down and 20° out on the micro crimp; down along the wall on the foot chip and the smear pad | No screw pulls out; no crack round the screws |
| 6 | Break (B and C) | Pull down and 20° out, slowly, until it breaks. Foot chip: copy B down along the wall (the load it was checked for), copy C down and 20° out (how far a hand-type pull is from breaking it) | Solid copies: at least 7.2 kN and none under 6.0 kN. Light copies: the same, or that type stays solid. Foot chip copy C: record the load, no pass mark |
| 7 | Floor ladder | Pull each disc off through the four holes until the floor punches through | The thinnest floor that holds 15 kN at room temperature, and 10 kN after an hour at 65 °C |
| 8 | Heat and UV | 8 holds in full sun on the board for 3 summer months. Weekly: IR surface temperature and the torque to loosen | Then break them: at most 15 % weaker than test 6; base flat within 0.3 mm |
| 9 | Friction | The sloper and a 15 mm crimp at 40°, 5 climbers, timed dead hangs: at about 25 °C and 60 °C surface; fresh and after 20 min of use | Keep the texture with the longest hangs (fuzzy-skin settings A/B/C in `README.md`) |
| 10 | Grades | About 70 benchmark problems over 0-40° (`README.md`, grades) | A problem becomes a benchmark after 5 ascents by 3 climbers with grade votes within one V-grade |

## What to do with the results

- **A hold fails tests 1-6:** tell me which and how. The rule for that type gets fixed and the whole type is rebuilt (both twins of every pair), not just that hold.
- **The light copy breaks lower than the solid one:** print that type solid. If all light copies pass, the light recipe can be used for the whole set.
- **Test 7 rejects a floor:** change `FLOOR` in `generator/rules.py` (10/12/15 → 12/15/18) and rebuild.
- **Test 0 gives less than 21 MPa across the layers:** the 7 MPa limit is too high for this printer. Send me the number.
"""
open(f'{out}/PILOT.md', 'w').write(text)
print('pilot', [(r['id'], why) for r, why in pick])
