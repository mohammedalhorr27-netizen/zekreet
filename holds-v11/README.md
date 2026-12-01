# Zekreet Board Set 02 (v11): 180 bolt-on holds

180 holds for the Zekreet Board, and every one is different. Every hold bolts to an M10 T-nut. The set mixes four themes:
- **Calligraphy:** brush-stroke outlines and flowing lips
- **Desert Rose:** crystal facets
- **Doha Skyline:** towers and stepped bodies
- **Zekreet Limestone:** wind-carved layers and erosion pits

Each hold's geometry follows the numbers in the v11 research report. A hold's files are written only after it has passed every check below.

The set is designed for V1–V5 at 0°, plus V0 jugs. The steeper board angles add the difficulty.

`REVIEW.md` explains why the earlier sets (v6, v8, v10) fell short and which rule fixes each problem.

## What is in the set

Depth and incut are measured on the finished files, across the middle of each ledge. The lip radius is the design value.

| Type | Holds | Grip at 0° | Notes |
| --- | --- | --- | --- |
| Jugs | 20 | 34–45 mm deep, 24–40° incut, lip R7–8 | Some have side cheeks (a bucket). Still positive at 40°. |
| Mini jugs | 30 | 25–33 mm, 20–30°, lip R5–7 | |
| Edges and rails | 28 | 20–30 mm, 8–19°, lip R4–6 | Open-hand depth |
| Crimps | 12 | 15–20 mm, 2–13°, lip R3–4 | |
| Micro crimps | 5 | 11–14 mm, lip R3 | V4–V5 only. That is 3 % of the set; the limit is 8 %. The round lip and back corner leave little flat ledge, so these are rounded channels rather than incut (see `REVIEW.md`). |
| Pinches | 22 | 59–100 mm wide | V1–2 pinches have both faces incut and a 12–14 mm thumb catch. V3–4 have one face incut. V5 have parallel faces. |
| Slopers | 14 | 12–34° slope, rolled edge R17–27 | |
| Finger edges | 10 | 4 two-finger (40–42 mm between the side walls) and 6 three-finger (56–58 mm), 17–24 mm deep, 5–22° incut, lip R3–5 | An open edge with a rounded wall at each end, so only 2 or 3 fingers fit. There is no roof and nothing to get stuck in. |
| Foot holds | 27 | 10–32 mm deep | |
| Smear pads | 12 | 21–40° slope | |

Each type is spread evenly across its difficulty range. The four themes run through every type, so a theme never means one grade.

`holds.csv` lists every hold. It gives:
- **Grade:** estimated grade at 0, 10, 20, 30 and 40°
- **Grip and size:** measured grip and size
- **Fitting:** bolt, washer, torque and screws
- **Check results:** each check's result and the material use

## Files

| Path | What |
| --- | --- |
| `stl/` | One STL per hold, in millimetres, back flat at z = 0. Use them as they are: don't rescale. |
| `3mf/` | The same as 3MF |
| `zip/` | The files in four groups (jugs, edges, pinches/slopers/finger edges, feet), split into parts of 30 MB or less. Each zip includes this README and the CSV. |
| `holds.csv` | Every hold's spec, fitting and check results |
| `pictures/` | Every hold drawn at one scale, two views each, one sheet per type |
| `report/Z###.json` | Full check results per hold: geometry, hardware, each finite-element load case, any repairs |
| `generator/` | The code that made the set. Run `../run_all.sh` to rebuild. Change a number in `rules.py` and the whole set follows it. |
| `REVIEW.md` | Why the earlier sets fell short |

## Hardware (per hold, see `holds.csv`)

- **Bolt:** M10 socket cap screw, ISO 4762 grade 8.8. The length is per hold: 35 mm or 40 mm. It is chosen so the thread goes 12–17 mm into the T-nut and doesn't come out of the back of the 18 mm plywood.
- **Washer:** DIN 9021 M10, 30 mm across. Don't use the small 20 mm DIN 125 washer: it doubles the pressure on the plastic.
- **Torque:** 12 Nm for holds in size class XS/S, 15 Nm for M/L. Never more than 15 Nm, and never use an impact driver. Check again after the first two sessions, because printed plastic creeps.
- **Anti-spin screws:** 5 × 25 mm countersunk wood screws, 1–2 per hold.
  1. Bolt the hold on first.
  2. Drill a 3 mm pilot hole through the screw hole into the plywood.
  3. Drive the screw. Its head sits 9 mm above the back, so it goes 16 mm into the 18 mm ply.
- **Counterbore:** each bolt head sits in a 32 mm counterbore on 15 mm (XS/S), 20 mm (M) or 25 mm (L) of solid plastic. The head is at least 1 mm below the surface. The rim is rounded to R2.

## Print settings (Bambu Lab X1C or P1S)

- **Material:** ASA (Bambu ASA, not ASA Aero). Light colours stay cooler in the sun.
- **Printer setup:** enclosure closed, auxiliary fan off.
- **Orientation:** the back goes flat on the bed, exactly as in the file. This is the orientation all the strength checks assume.
- **Nozzle and layers:** 0.4 mm nozzle, 0.20 mm layers.
  - Variable layer height (0.12 mm) on slopers and near-flat grip faces is optional.
- **Walls and shells:** 8 walls, 3 mm top and bottom shells.
- **Infill:** 100 % for every XS and S hold (feet, crimps, small edges). M and L holds can use 50 % gyroid, but only with a 100 % modifier cylinder, 40 mm across, round the bolt.
  - The stress check models solid plastic, so print-test one 50 % hold of each family (step 5 below) before printing the rest that way.
  - Printed all solid, the set is 48.1 litres, about 51 kg of ASA. With 50 % infill on the M and L holds it is about 42 kg.
  - Each hold's solid volume and weight are in `holds.csv`.
- **Supports: none.** No hold has more than 100 mm² of surface overhanging steeper than 60° from vertical.
- **Grip texture: fuzzy skin**, Contour only (not "Contour and hole", which keeps the counterbores smooth).
  - Hands: thickness 0.25 mm, point distance 0.4 mm.
  - Feet: 0.4 mm and 0.3 mm.
  - ASA is not in any published friction study. If holds feel slick in the friction test, try matte ASA or ASA-CF.

## Checks every hold passed before its file was written

| Check | Rule | Source |
| --- | --- | --- |
| Solid file | One closed, watertight body with consistent normals after reloading the file the way a slicer does. The number of through-holes equals the number of fixings. | — |
| Grip depth | Depth inside the type's range, measured on the finished shape. The measured incut sets the grade estimate. | Research Table A–D |
| Lip and contact radius | The lip radius is 0.2 × depth, 3–8 mm. That is rounder than the research minimum, after the first version felt sharp. Where a finger or palm loads, the radius must be at least 1.5 mm (the check allows 10 % for measurement error; the lowest in the set is 1.48 mm, on Z109). Everywhere else it must be at least 0.5 mm (lowest in the set: 0.96 mm). | Metric (skin tearing below 1.5 mm); Lattice (radius 0.5 × depth); EN 12572-3 (0.5 mm minimum) |
| No creases in the file | Checked on the exported STL itself, not just the design: where fingers go, neighbouring triangles may differ by at most 20° (largest in the set: 17°) | — |
| Finger traps | No slot 8–25 mm wide and deeper than 15 mm | EN 12572-3 |
| Points | No spike under 15 mm across that sticks out over 40 mm | EN 12572-3 |
| Insert (lever) force | At 1.5 kN in the worst pull direction, the bolt needs less than 5 kN. This is the 3:1 lever rule. | EN 12572-3 |
| Rotation | 1.5 kN at the most eccentric grip point is held by base friction (at the torque above) plus the anti-spin screws | EN 12572-3:2017 rotation test |
| Stress at 2.4 kN | A finite-element model of solid ASA, with 2.4 kN on each grip area in each pull direction (down and 20° outward, and both sidepulls; for pinches, sideways). On a finger edge, one finger's width of ledge takes the whole 2.4 kN sidepull. Limits: stress across the print layers ≤ 10 MPa and von Mises ≤ 15 MPa, about one third of Bambu ASA strength. | EN 12572-3:2017 (2.4 kN, 1 min); Bambu ASA data sheet V3 |
| Printing | No support needed | — |

How the stress model works:
- **Mesh and supports:** quadratic tetrahedra on the real shape. The washer is clamped. The whole base is held by the bolt's clamp force while the bolt force the load needs stays under 70 % of the preload (30 % allowed for creep). Beyond that, the hold pivots on one base edge.
- **What counts as the limit:** the governing value is the 99.9th percentile of element stresses. Single-element peaks at fillets the mesh can't resolve are kept in the reports but don't decide the result.
- **Estimated breaking load:** `holds.csv` gives each hold's estimated breaking load (2.4 kN × strength ÷ stress).

**When a hold failed a check, the generator made the failing part rounder or thicker and rebuilt it.** The fixes were larger radii, more triangles on the curves, a thicker body, a lower bolt, a wider pinch root, or a wider and deeper finger slot. Any fixes are listed in the hold's report.

**Results:** all 180 holds pass. The highest values in the set are 9.6 MPa across the layers (limit 10), 15.0 MPa von Mises (limit 15) and a 17° crease where fingers go (limit 20). The lowest estimated breaking load is 5.9 kN (median 12.9 kN), printed solid.

## Grades

The grades in `holds.csv` are estimates from the measured shape:
- **At 0°:** set by depth and incut for edges, slope for slopers, width and catches for pinches, and finger count, depth and incut for finger edges.
- **Steeper angles:** 0° to 40° adds about 3–5 grades, more for shallow, less incut grips.
- **Slopers:** past about 55° of total slope a sloper is marked as unusable.

No published data maps millimetres to V-grades, so climb them and let the app's grade votes correct them.

## Physical test before printing the whole set

The checks above are calculations. These steps are the real proof. They follow EN 12572-3 as closely as a garage can.

1. **Print one hold of each family first:** one jug, mini jug, edge, crimp, micro crimp, pinch, sloper, finger edge, foot and smear pad, across the four themes. Print 2 of each, plus 1 extra for the break test.
2. **Condition:** 10 minutes in water, 1 hour in the freezer, then 1 hour in the oven at 70 °C. Repeat 5 times.
   - **Pass:** no crack, and the back still flat (within 0.3 mm).
3. **Torque:** bolt the hold to 18 mm birch ply through a T-nut at 16.5 Nm (the 15 Nm maximum plus 10 %) and leave it for 24 hours.
   - **Pass:** no white ring or crack at the counterbore.
4. **Rotation:** pull 1.5 kN parallel to the wall at the end of the grip for 1 minute.
   - **Pass:** no rotation against a pencil line.
5. **Breaking load in use:** with the hold mounted as on the board, hang 2.4 kN (245 kg) for 1 minute in the worst direction: on the lip, down and 20° outward, then as a sidepull. Use a 3:1 lever with 82 kg of plates, or a ratchet strap and a crane scale.
   - **Pass:** no fracture, and no new crack under a magnifying glass.
6. **Breaking margin:** load the extra hold until it breaks and write down how.
   - **Target:** at least 4.8 kN (twice EN).
7. **Heat creep:** tighten to 15 Nm, leave for 48 hours at 60 °C (or 2 weeks on the board in summer), then measure the torque needed to loosen it.
   - **Pass:** at least 70 % of the torque remains.
8. **Friction:** tilt a chalked silicone finger-pad sled on the hold's grip face until it slips.
   - **Pass:** μ = tan(angle) ≥ 0.6.

If a family fails, say which and how, and the generator rules will be changed for that family.

## Care

Check every 6 weeks (sooner in summer):
- Re-torque the bolts.
- Retire any hold that shows whitening or a crack.
- Keep the board shaded: dark holds in direct Qatar sun get much hotter than the air.

## Not done here

None of these holds has been printed, climbed or physically loaded. The app still uses the Set 01 holds. Putting Set 02 into the app (layout on the 463 T-nuts, hold data, problems) is a separate step.
