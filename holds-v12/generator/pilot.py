"""Pick the Set 03 pilot batch from the reports and write PILOT.md (report: physical validation plan).

usage: python pilot.py <out_dir>   (copies the pilot STLs into <out>/pilot/, writes <out>/PILOT.md)
"""
import sys, os, json, glob, shutil
import rules as R

out = sys.argv[1] if len(sys.argv) > 1 else '..'
reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
reps = [r for r in reps if r.get('ok') and r.get('fea')]
by = {}
for r in reps:
    by.setdefault(r['type'], []).append(r)
worst = lambda L: max(L, key=lambda r: r['fea']['szz_max'] / R.ALLOW_Z)
pick = []


def add(r, why):
    if r and r['id'] not in [p[0]['id'] for p in pick]:
        pick.append((r, why))


for t, why in (('jug', 'jug with the highest stress'), ('minijug', 'mini jug with the highest stress'),
               ('edge', 'edge with the highest stress'),
               ('rail', 'rail with the highest stress'), ('crimp', 'crimp with the highest stress'),
               ('smallcrimp', 'micro crimp with the highest stress'), ('pinch', 'pinch with the highest stress'),
               ('sloper', 'sloper with the highest stress')):
    if by.get(t):
        add(worst(by[t]), why)
fe2 = [r for r in by.get('fingeredge', []) if r['spec']['p'].get('fingers') == 2]
if fe2:
    add(worst(fe2), '2-finger edge with the highest stress')
add(max(reps, key=lambda r: r['geometry']['height_mm']), 'tallest hold')
if by.get('rail'):
    add(max(by['rail'], key=lambda r: max(r['geometry']['size_mm'][:2])), 'longest rail')
add(max(reps, key=lambda r: r['hardware']['ecc_mm']), 'grip furthest from its bolt (rotation test)')
if by.get('foot'):
    add(worst(by['foot']), 'foot hold with the highest stress')
os.makedirs(f'{out}/pilot', exist_ok=True)
rows = []
for r, why in pick:
    shutil.copy(f"{out}/stl/{r['stem']}.stl", f"{out}/pilot/{r['stem']}.stl")
    hw = r['hardware']
    grp = {'XS': 'A', 'S': 'A', 'M': 'B', 'L': 'C'}[hw['cls']]
    rows.append(f"| {r['id']} | {r['name']} | {why} | {grp} ({'pause ' + str(hw['pause_z']) + ' mm' if hw.get('pause_z') else 'no pause'}) "
                f"| {r['fea']['szz_max']} | {r['fea']['ultimate_kN_est']} |")
crimp = worst(by['crimp']) if by.get('crimp') else None
brk = [worst(by[t]) for t in ('edge', 'smallcrimp', 'crimp') if by.get(t)]
weak = min(reps, key=lambda r: r['fea']['ultimate_kN_est'])        # lowest estimated breaking load in the set
if weak['id'] not in [r['id'] for r in brk]:
    brk.append(weak)
brk_ids = ', '.join(f"{r['id']} {r['name']}" for r in brk)
text = f"""# Set 03 pilot batch: print and test these before the other {180 - len(pick)} holds

The checks in `README.md` are calculations. The pilot is the proof. It follows the Set 03 research report's validation plan, and EN 12572-3 as closely as a garage can.

## What to print

**{len(pick)} holds**, the hardest cases in the set. Their STLs are in `pilot/` and in `zip/zekreetboard_set03_PILOT_STL.zip`.

| ID | Hold | Why it is in the pilot | Print group | Across-layer stress at 2.4 kN (MPa) | Estimated breaking load (kN) |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}

- Print a second copy of {brk_ids}: test 9 breaks one of each. The edge and crimps have the smallest back corners, where the stress model is least certain (`REVIEW.md`, point 2).{(' ' + weak['id'] + ' has the lowest estimated breaking load in the set.') if weak in brk[3:] else ''}
- **Floor-ladder coupons:** `pilot/coupon_floor08…15_*.stl`, three of each. Print them with the same settings as group A (6 walls, 100 %) and pause at the height in the file name for the washer.
- **Texture tiles:** print the crimp {crimp['id'] if crimp else ''} three more times, with fuzzy skin 0.3/0.3, 0.5/0.5 and 0.8/0.2 (thickness/point distance).

## Equipment

- A 500 kg crane scale or S-type load cell, and a ratchet strap or bottle-jack frame. A 4:1 lever with about 60 kg of plates also gives about 2.4 kN.
- A spare 18 mm birch-ply panel with T-nuts.
- An oven (70 °C), a freezer, a torque wrench and an IR thermometer.

## Tests

| Step | Test | Load or condition | Pass |
| --- | --- | --- | --- |
| 1 | Conditioning | 10 min in water, then 5 × (1 h freezer / 1 h oven at 70 °C) | No crack, warp or delamination |
| 2 | Torque | Bolt to the hold's torque + 10 % on ply, leave 24 h | No crack; washer sinks less than 0.3 mm |
| 3 | Floor ladder | Pull each coupon off its bolt through the four holes until the floor punches through | The thinnest floor that holds at least 3 × the hold's insert force (`holds.csv`, up to 5 kN → 15 kN) at room temperature, and 2 × after an hour at 65 °C |
| 4 | Proof (EN) | 2.4 kN for 1 min, down and 20° out, then each sidepull | No damage, no rotation |
| 5 | Overload | 3.6 kN for 1 min | No crack or whitening |
| 6 | Hot proof | Hold at 65 °C (oven, then mount fast), 2.4 kN for 1 min | No damage; any bend recovers |
| 7 | Rotation, screws only | Bolt finger-tight, 1.5 kN at the grip point furthest from the bolt for 1 min; then 3.0 kN | No rotation at 1.5 kN; no screw pull-out at 3.0 kN |
| 8 | Preload relaxation | Torque to 10 Nm, 14 days in full sun, then measure the torque to loosen | Record it: it sets how often to re-torque |
| 9 | Break | The second copies ({', '.join(r['id'] for r in brk)}), pulled down and 20° out until they break | At least 7.2 kN; the break is not in the bolt seat |
| 10 | Skin and friction | 50 chalked pulls on each texture tile, then timed hangs on the crimps | No skin abrasion; keep the texture with the longest hang |
| 11 | Field | 4 weeks of use on the board | No crack, spin or worn texture; re-measure the micro crimp incut |

## What to do with the results

- **A hold fails test 4–7:** tell me which and how. The generator rule for that type gets fixed, and the whole type is rebuilt, not just that hold.
- **Test 3 rejects the 10 mm floor:** change `FLOOR` in `generator/rules.py` to 12/15/18 and rebuild. The set keeps most of its height saving from the button heads.
- **Test 9 breaks below 7.2 kN:** lower that type's stress limit in proportion and rebuild it.
"""
open(f'{out}/PILOT.md', 'w').write(text)
print('pilot', [(r['id'], why) for r, why in pick])
