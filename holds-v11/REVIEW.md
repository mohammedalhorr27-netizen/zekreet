# Why the earlier Zekreet Board holds were not good enough

A review of every hold set made for the board so far (v6, v8, v10), written before Set 02 (v11). Each problem lists what it causes on the wall and the v11 rule that removes it. The rules are code in `generator/rules.py`, and the build refuses any hold that breaks one (`generator/checks.py`).

## v6: a picture pushed up into 3-D

**What it was:** each hold's outline was lifted into a height map.

**Why it failed:**
- A height map has one height per point, so it can't make an undercut. There were no real incut lips or finger hooks, so every hold was a flat edge or a sloper.
- The surface came out blobby and stair-stepped, which scrapes skin.
- The meshes had gaps, so the files weren't safe to slice.

**v11:** holds are true 3-D solids. Every grip is a measured profile with a set depth, incut angle and lip radius. Every file is checked as one closed, watertight solid after reloading it the way a slicer does.

## v8: 180 unique holds, sculpted in code

v8 fixed the geometry, but it still fell short in seven ways:

| Problem in v8 | What it causes | v11 rule |
| --- | --- | --- |
| 42 holds were screw-on only, with no T-nut (34 of the 35 advanced crimps, 7 training edges, 1 sloper) | They can't be moved or rotated like board holds. Every screw-in chews the plywood. | Every hold bolts to an M10 T-nut. Anti-spin screws are extra, never the only fixing. |
| Jug buckets were rectangular slots | Square inside corners pinch skin and concentrate stress | The ledge-to-back-wall corner is a fillet of 3–9 mm. The lip radius is 0.12 × depth (2–6 mm). |
| Washer DIN 125 (20 mm) in a 22 mm counterbore, tightened to only 4 Nm | Low clamp force, so rotation relied on one wood screw. A higher torque would crush the plastic under the small washer. | DIN 9021 washer (30 mm) in a 32 mm counterbore, with 15–25 mm of solid plastic under it, tightened to 12–15 Nm. Rotation is checked against friction plus screws. |
| The print guide said "15–20 Nm" in one place and "4 Nm" in another | Someone follows the wrong number | One torque per hold, in the CSV |
| Some edges had 0° incut | They become slopey at 20–40°, harder than their grade | Edges and crimps have 5–20° incut and jugs 25–40°, each from the research table |
| Several holds shared the same type, theme, size, depth and incut (for example two 100 × 150 × 55 block jugs; H099 and H100 were near-identical) | Wasted holds, less variety | Depth and incut are spread evenly across each type. Every hold has its own seed, outline and lip. |
| No structural check: no lever ratio, no rotation check, no stress check, no finger-trap check | Nothing showed whether a hold would survive a 2.4 kN pull | Every hold gets an EN insert-force check, a rotation check, a finite-element stress check at 2.4 kN, and a finger-trap scan |

## v10: 25 shapes printed many times

**What it was:** 25 shapes, each printed several times, for 228 holds.

**Why it was chosen:** to be simpler, cheaper, and to keep every hold within 70 mm of its fixing, so no hold covered an LED light.

**Why it failed:**

| Problem in v10 | What it causes | v11 rule |
| --- | --- | --- |
| Only 92 of 228 holds used a T-nut. 136 were fixed with 5 × 30 wood screws straight into the plywood: every edge, crimp, sloper and foot chip. | Not a real board system. Holds can't be swapped, the screws bite 17 mm into 18 mm ply (nearly through), and the plywood wears out. | All holds bolt to T-nuts |
| Plain rectangular blocks. All seven edges were the same 90 × 46 mm block in different thicknesses, and all four slopers had the same outline. | Boring, and one movement for every hold of a type | 180 different holds in four themes, each with its own outline, lip line and sculpting |
| The 70 mm LED limit kept everything small | No full-hand jugs, no wide pinches, every hold felt the same size | The laser replaced the LEDs, so the limit is gone. Size is set by the grip and the lever check. |
| Crimps from 10 to 14 mm and edges as screw-on slabs only 14 mm thick | Thin printed slabs bend round the screws. Small edges load the finger pulleys hard. | Edges under 14 mm are limited to 5 holds (3 %), all graded V4–V5. Every edge sits on a body thick enough for the bolt. |
| No load, lever or rotation check | Unknown margin | Same checks as for v8 above |
| Grades came only from the shape's dimensions | Uncertain, especially slopers and pinches | Grades are still estimated from the measured shape, now with a stated model. The app's grade votes correct them, and the test protocol says how to calibrate. |

## What was right and is kept

- Code-generated, watertight, exact-bore solids (v8, v10)
- One print profile in ASA, with the back flat on the bed
- Anti-spin screws
- Grades that depend on the board angle
- Mirror-friendly symmetric shapes, where the type allows it

## What v11 costs in return

The 30 mm washer, the 15–25 mm floor under it and the 3:1 lever rule make every hold carry a thick body round its bolt. So Set 02 is no lighter than v8:
- **Volume and weight:** 48.6 litres in all, about 52 kg of ASA printed solid, or about 41 kg if the medium and large holds use 50 % infill.
- **Size:** the holds run from 91 to 231 mm across.

This is the price of putting every hold on a T-nut with a washer the plastic can take. A smaller set would need a smaller head, for example a steel washer bonded into the hold, and that has to be tested first.

## What still can't be checked here

None of these holds, old or new, has been printed or loaded by a person. The finite-element check is a model of solid ASA, not a test.

The real proof is the physical test in `README.md`: print one hold of each family, load it to 2.4 kN for one minute, and run the heat and torque tests. Do that before printing the full set.
