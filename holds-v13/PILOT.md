# Set 04 pilot: print and test these before the other 251 holds

The checks in `README.md` are calculations. The pilot is the proof. It follows section 6 of the Set 04 research report and EN 12572-3 as closely as a garage can. Nothing here has been printed or loaded yet.

## What to print

- **13 archetypes**: the hold of each type with the highest stress (after the mesh factor). Print **3 copies of each**:
  - copy A, solid, for tests 1-5;
  - copy B, solid, broken in test 6;
  - copy C, with the light recipe (8 walls, 20 % gyroid, 100 % cylinder 40 mm round the bolt), broken in test 6. Screw-on holds stay solid in that recipe, so their copy C is solid too.

  Their STLs are in `pilot/` and in `zip/zekreetboard_set04_PILOT_STL.zip`.
- **Floor-ladder discs** `pilot/coupon_floor08/10/12/15.stl`: 3 solid and 3 with the light recipe of each. Press a DIN 9021 washer into each.
- **Material bars** `pilot/coupon_bar_standing` and `coupon_bar_lying`: 10 of each (5 for 23 °C, 5 for 65 °C).

| ID | Hold | Why | Fixing | Grams (solid) | Across-layer stress at 2.4 kN, mesh factor applied (MPa) | Estimated breaking load (kN) |
| --- | --- | --- | --- | --- | --- | --- |
| Z4-002 | Mesa Jug | jug with the highest stress | bolt + 2 pins | 348 | 5.15 | 14.5 |
| Z4-031 | Ghayn Mini Jug | mini jug with the highest stress | bolt + 1 pin | 213 | 6.99 | 10.7 |
| Z4-047 | Sukun Finish | finish jug with the highest stress | bolt + 1 pin | 306 | 6.8 | 10.9 |
| Z4-078 | Ghayn Edge | edge with the highest stress | bolt + 1 pin | 193 | 6.84 | 10.9 |
| Z4-099 | Pedestal Undercling | undercling with the highest stress | bolt + 1 pin | 164 | 6.84 | 10.9 |
| Z4-106 | Musheireb Rail | rail with the highest stress | bolt + 2 pins | 264 | 4.81 | 15.5 |
| Z4-130 | Ya Crimp | crimp with the highest stress | bolt + 1 pin | 155 | 6.92 | 10.8 |
| Z4-156 | Film City Micro Crimp | micro crimp (screw-on) with the highest stress | screw-on | 89 | 6.75 | 9.3 |
| Z4-158 | Sandrose 3-Finger Edge | finger edge with the highest stress | bolt + 1 pin | 270 | 6.66 | 11.2 |
| Z4-193 | Najada Pinch | pinch with the highest stress | bolt + 1 pin | 277 | 6.41 | 11.6 |
| Z4-196 | Strata Sloper | sloper with the highest stress | bolt + 2 pins | 378 | 4.73 | 15.7 |
| Z4-213 | Overhang Foot Chip | foot chip (screw-on) with the highest stress | screw-on | 50 | 6.7 | 8.0 |
| Z4-254 | Flake Smear Pad | smear pad (screw-on) with the highest stress | screw-on | 16 | 0.19 | 38.1 |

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
