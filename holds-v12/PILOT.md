# Set 03 pilot batch: print and test these before the other 167 holds

The checks in `README.md` are calculations. The pilot is the proof. It follows the Set 03 research report's validation plan, and EN 12572-3 as closely as a garage can.

## What to print

**13 holds**, the hardest cases in the set. Their STLs are in `pilot/` and in `zip/zekreetboard_set03_PILOT_STL.zip`.

| ID | Hold | Why it is in the pilot | Print group | Across-layer stress at 2.4 kN (MPa) | Estimated breaking load (kN) |
| --- | --- | --- | --- | --- | --- |
| Z3-006 | Lens Jug | jug with the highest stress | C (no pause) | 4.03 | 16.2 |
| Z3-017 | Sandrose Mini Jug | mini jug with the highest stress | B (pause 14.8 mm) | 6.92 | 10.3 |
| Z3-056 | Halo Edge | edge with the highest stress | B (pause 14.8 mm) | 7.0 | 10.6 |
| Z3-066 | Qalam Rail | rail with the highest stress | B (pause 14.8 mm) | 5.02 | 14.8 |
| Z3-081 | Lam Crimp | crimp with the highest stress | A (pause 12.8 mm) | 6.77 | 11.0 |
| Z3-090 | Ta Micro Crimp | micro crimp with the highest stress | A (pause 12.8 mm) | 6.97 | 10.7 |
| Z3-093 | Rayyan Pinch | pinch with the highest stress | B (pause 14.8 mm) | 6.24 | 8.8 |
| Z3-119 | Kashida Sloper | sloper with the highest stress | C (no pause) | 6.27 | 11.9 |
| Z3-137 | Saltpan 2-Finger Edge | 2-finger edge with the highest stress | B (pause 14.8 mm) | 6.6 | 11.3 |
| Z3-001 | Alif Jug | tallest hold | C (no pause) | 2.72 | 19.1 |
| Z3-067 | Mica Rail | longest rail | B (pause 14.8 mm) | 3.72 | 15.9 |
| Z3-173 | Rayyan Smear Pad | grip furthest from its bolt (rotation test) | A (pause 12.8 mm) | 0.18 | 48.3 |
| Z3-142 | Gypsum Foot | foot hold with the highest stress | A (pause 12.8 mm) | 6.79 | 11.0 |

- Print a second copy of Z3-056 Halo Edge, Z3-090 Ta Micro Crimp, Z3-081 Lam Crimp, Z3-093 Rayyan Pinch: test 9 breaks one of each. The edge and crimps have the smallest back corners, where the stress model is least certain (`REVIEW.md`, point 2). Z3-093 has the lowest estimated breaking load in the set.
- **Floor-ladder coupons:** `pilot/coupon_floor08…15_*.stl`, three of each. Print them with the same settings as group A (6 walls, 100 %) and pause at the height in the file name for the washer.
- **Texture tiles:** print the crimp Z3-081 three more times, with fuzzy skin 0.3/0.3, 0.5/0.5 and 0.8/0.2 (thickness/point distance).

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
| 9 | Break | The second copies (Z3-056, Z3-090, Z3-081, Z3-093), pulled down and 20° out until they break | At least 7.2 kN; the break is not in the bolt seat |
| 10 | Skin and friction | 50 chalked pulls on each texture tile, then timed hangs on the crimps | No skin abrasion; keep the texture with the longest hang |
| 11 | Field | 4 weeks of use on the board | No crack, spin or worn texture; re-measure the micro crimp incut |

## What to do with the results

- **A hold fails test 4–7:** tell me which and how. The generator rule for that type gets fixed, and the whole type is rebuilt, not just that hold.
- **Test 3 rejects the 10 mm floor:** change `FLOOR` in `generator/rules.py` to 12/15/18 and rebuild. The set keeps most of its height saving from the button heads.
- **Test 9 breaks below 7.2 kN:** lower that type's stress limit in proportion and rebuild it.
