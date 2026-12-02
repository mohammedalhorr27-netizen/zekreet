# Zekreet Board Set 03 (v12): 180 bolt-on holds

180 holds for the Zekreet Board, every one different, in four mixed themes:
- **Calligraphy:** brush-stroke outlines and flowing lips
- **Desert Rose:** crystal facets
- **Doha Skyline:** towers and stepped bodies
- **Zekreet Limestone:** wind-carved layers and erosion pits

Set 03 replaces Set 02 (v11). It applies the research report "Zekreet Board Set 03: Fixing the Negatives of Set 02" (1 Dec 2026). `REVIEW.md` lists what was wrong with Set 02, what changed, and where Set 03 departs from the report and why.

Before printing everything, print the pilot batch in `PILOT.md` and test it.

## What changed from Set 02, in one list

- **Smaller and a little lighter:** holds are 76–151 mm across (Set 02: 91–212 mm). The set is 42 kg of ASA printed solid, or 30 kg with the infill below (Set 02: 51 kg and 42 kg). That is about a fifth lighter, not the two-thirds the report hoped for: holding rotation with the screws alone and the stricter stress limits both need body.
- **Button-head bolts and captive washers:** ISO 7380 M10 button heads. On every XS, S and M hold the washer is captive in a pocket. The print pauses once per plate so you can drop the washers in.
- **No spinning:** the anti-spin screws alone hold twice the EN rotation load, so the holds stay put even when the bolt loosens in the heat.
- **Stricter strength limits on a finer stress model:** see "Checks" below.
- **Envelopes:** every hold fits a circle round its bolt, so neighbouring T-nuts stay usable.
- **Positive small edges:** elliptical lips are tight where the finger pad meets the ledge and full down the face, and every ledge keeps 60 % of its depth flat.
- **Graded on purpose:** every hand hold is built to a target grade, for a spread of 36 easy / 42 V2 / 39 V3 / 24 V4–V5 at 0°.

## What is in the set

Depth and incut are measured on the finished files, across the flat middle of each ledge. The lip is the design ellipse: the first number is how far it runs along the ledge, the second how far down the face.

| Type | Holds | Grip | Size (mm across) and weight | Tiers at 0° |
| --- | --- | --- | --- | --- |
| Jugs | 16 | 35–40 mm deep, 17–30° incut, lip 3.0–3.4 × 5.0–5.6 mm, 70–94 mm wide | 115–151, 376–618 g | 16 easy |
| Mini jugs | 20 | 25–32 mm deep, 11–19° incut, lip 2.8–3.2 × 4.4–5.0 mm, 48–60 mm wide | 83–104, 136–213 g | 20 easy |
| Edges | 24 | 14–22 mm deep, 0–14° incut, lip 2.6–2.8 × 3.8–4.4 mm, 40–53 mm wide | 76–103, 102–198 g | 12 V2, 12 V3 |
| Rails | 8 | 15–19 mm deep, 0–14° incut, lip 2.6–2.8 × 3.8–4.3 mm, 103–127 mm wide | 129–149, 291–335 g | 6 V2, 2 V3 |
| Crimps | 18 | 12–18 mm deep, 2–12° incut, lip 2.2–2.4 × 2.7–3.1 mm, 41–48 mm wide | 80–103, 104–161 g | 5 V2, 8 V3, 5 V4–5 |
| Micro crimps | 6 | 9–12 mm deep, 3–10° incut, lip 2.1 × 2.3–2.5 mm, 44–47 mm wide | 79–103, 85–150 g | 6 V4–5 |
| Finger edges | 10 | 4 two-finger (40–42 mm between the walls), 6 three-finger (56–58 mm), 15–21 mm deep, 4–10° incut, lip 2.5–2.7 × 3.5–4.0 mm | 85–128, 140–301 g | 4 V2, 3 V3, 3 V4–5 |
| Pinches | 25 | 65–80 mm wide; easier ones have incut faces and a thumb catch, the hardest have parallel faces | 92–118, 229–394 g | 8 V2, 9 V3, 8 V4–5 |
| Slopers | 14 | 24–40° slope, rolled edge R16–25 | 130–148, 254–481 g | 7 V2, 4 V3, 3 V4–5 |
| Foot holds | 27 | 12–19 mm deep, 3–14° incut, lip 2.5–2.7 × 3.5–4.0 mm, 40–52 mm wide | 85–103, 86–137 g | foot hold |
| Smear pads | 12 | face 10–24° off the wall | 130–149, 230–284 g | foot hold |

`holds.csv` lists every hold: grade and tier, grip, size, envelope, weight, print group and pause height, bolt, torque, screws, and every check result.

## Files

| Path | What |
| --- | --- |
| `stl/` | One STL per hold, in millimetres, back flat at z = 0. Print as is: don't rescale or rotate. |
| `3mf/` | The same as 3MF |
| `zip/` | The files in three print groups (below), in parts of 30 MB or less, plus `PILOT_STL.zip` with the pilot holds and the test coupons |
| `pilot/` | The pilot holds and the floor-ladder test coupons |
| `holds.csv` | Every hold's spec, fitting and check results |
| `pictures/` | Every hold drawn at one scale, two views each, one sheet per type |
| `report/Z3-###.json` | Full check results per hold: geometry, hardware, every finite-element load case, any repairs |
| `generator/` | The code that made the set. Run `../run_all.sh` to rebuild. Change a number in `rules.py` and the set follows it. |
| `REVIEW.md` | Why Set 02 fell short and what Set 03 changes |
| `PILOT.md` | The pilot batch and the physical tests to run before printing the rest |

## Print groups and the washer pause

Print each group on its own plates. Every plate in group A or B needs one pause, at the same height for the whole plate.

| Group | Holds | Floor under the washer | Pause |
| --- | --- | --- | --- |
| A | feet, smear pads, crimps, micro crimps (size XS/S) | 10 mm | at **12.8 mm**: drop a DIN 9021 M10 washer into every 32 mm pocket, flat, then resume |
| B | mini jugs, edges, rails, finger edges, pinches, small slopers (size M) | 12 mm | at **14.8 mm** |
| C | jugs, big slopers (size L) | 15 mm | none: open 32 mm counterbore, the washer goes in when you mount the hold |

To add the pause in Bambu Studio, open the layer slider in the preview, right-click the layer that ends at the pause height, and choose "Add pause". The pocket top is at that height and the next layer prints over the washer.

## Hardware (per hold, see `holds.csv`)

- **Bolt:** M10 button head, ISO 7380, grade 8.8 or 10.9. It is 35 mm long for floors of 10 and 12 mm, and 40 mm for 15 mm floors. The tip runs 2–8 mm past the back of 18 mm plywood, so the whole T-nut thread is used. Keep 10 mm clear behind every T-nut. Use a 6 mm hex bit.
- **Washer:** DIN 9021 M10, 30 × 2.5 mm, captive in groups A and B. Don't use the small 20 mm DIN 125 washer.
- **Torque:** 8 Nm for XS/S, 10 Nm for M/L. Never use an impact driver. Re-torque every hold after the first hot week, then monthly through the summer.
- **Anti-spin screws:** 2–4 per hold. They are 5 mm countersunk wood screws, 25–40 mm long as listed per hold, and each goes 15 mm into the plywood.
  1. Bolt the hold on first.
  2. Drill a 3 mm pilot hole through each screw hole into the ply.
  3. Drive the screw until its head is flush with the seat.
- **Bolt recess:** in groups A and B the head sits in a 20 mm bore above the captive washer. In group C it sits in a 32 mm counterbore. The head is always at least 1 mm below the surface.

## Print settings (Bambu Lab X1C or P1S)

- **Material:** ASA, light colours only (white, sand, light grey). A black hold in Doha sun can pass ASA's 86 °C heat-deflection point. Dry the filament 2–3 h at 80 °C.
- **Printer setup:** enclosure closed, part cooling 0–30 %, auxiliary fan off.
- **Orientation:** back flat on the bed, exactly as in the file. All the strength checks assume it.
- **Nozzle and layers:** 0.4 mm hardened nozzle, 0.20 mm layers. Adaptive layer height down to 0.12 mm on the lips is optional.
- **Walls and shells:** 3 mm top and bottom shells.
  - Group A: 6 walls, 100 % infill.
  - Groups B and C: 8 walls, 35 % gyroid infill, plus a 100 % modifier cylinder 50 mm across round the bolt, through the full height.
- **Supports: none.** No hold has more than 100 mm² of surface overhanging steeper than 60°. The pocket roof prints onto the washer.
- **Grip texture:** fuzzy skin, Contour only (not "Contour and hole"), thickness 0.4 mm, point distance 0.5 mm. The pilot tests two other settings. After printing, scuff the grip faces lightly with 80–120 grit.

Printed as above, the set is about 30 kg of ASA and roughly 1150 printer-hours. That estimate uses 27 g per hour, from a hold maker's published strength-setting presets.

## Checks every hold passed before its file was written

| Check | Rule |
| --- | --- |
| Solid file | One closed, watertight body with consistent normals after reloading the file the way a slicer does. The through-holes equal the fixings. |
| Grip depth | Inside the type's range, measured on the finished shape. The measured depth and incut set the grade. |
| Lip and contact radius | The elliptical lip's smallest radius is designed at 1.8 mm or more. Where a finger or palm loads, the measured radius is at least 1.5 mm (10 % allowed for measurement; lowest in the set 1.35 mm). Everywhere else it is at least 0.5 mm. |
| No creases in the file | Checked on the exported STL: where fingers go, neighbouring triangles differ by at most 20° (largest in the set 20°) |
| Finger traps | No gap 8–25 mm wide and deeper than 15 mm, with the bolt head in place (EN 12572-3) |
| Points | No spike under 15 mm across sticking out over 40 mm (EN 12572-3) |
| Envelope | Footprint within 55 mm (dense) or 85 mm (mainline) of the bolt; height within the type cap |
| Insert force | At 1.5 kN in the worst direction, the bolt needs less than 5 kN (EN 3:1 lever rule; highest in the set 3.3 kN) |
| Rotation | The anti-spin screws alone carry twice the EN rotation torque (1.5 kN at the most eccentric grip point), at 15 MPa bearing in the ASA. Friction is not counted. |
| Strength at 2.4 kN | A finite-element model of solid ASA, with 2.4 kN on each grip area: down and 20° outward, and both sidepulls (pinches: sideways). Across the layers ≤ 7 MPa (99.9th percentile; highest in the set 7.0) and ≤ 10 MPa largest nodal-averaged value (6.2). Von Mises ≤ 12 MPa (10.1). |
| Creep | Under bolt preload alone, tension ≤ 4 MPa anywhere (3.8) |
| Breaking load | Estimated at 7.2 kN or more (3 × 2.4 kN; lowest in the set 8.8 kN, median 14.6 kN) |
| Printing | No support needed |

How the stress model works:
- **Mesh:** the solver works on the export mesh itself, simplified by curvature, so fillets and lips keep small triangles. It uses quadratic tetrahedra.
- **Supports:** the washer is clamped. The whole base is held while the bolt force the load needs stays under 70 % of the preload; beyond that, the hold pivots on one base edge.
- **Load patch:** the main load sits on the front 20 mm of the ledge, across up to 80 mm of hand width.
- **Patch skin:** von Mises is read 3 mm or more below the loaded skin, where the patch pressure itself doesn't decide it.
- **Mesh check, after the build:** on three of the most stressed holds, a mesh 1.6–2 times finer read the across-layer stress at the back corner of the ledge 10–25 % higher:

  | Hold | Build mesh | Finer mesh | Breaking load, finer mesh |
  | --- | --- | --- | --- |
  | Z3-081 crimp (2.4 mm back corner) | 6.8 MPa | 8.4 MPa | 8.8 kN |
  | Z3-090 micro crimp (2.3 mm) | 7.0 MPa | 8.1 MPa | 9.2 kN |
  | Z3-017 mini jug (11 mm) | 6.9 MPa | 7.6 MPa | 9.7 kN |

  So the most stressed small edges probably sit at 8–9 MPa across the layers at 2.4 kN, not 7. That is still under ASA's 11 MPa layer adhesion, and the estimated breaking load stays above 7.2 kN. The pilot's break test (`PILOT.md`, test 9) is the real check.

**When a hold failed a check, the generator changed the failing part and rebuilt it.** The fixes were:
- a fuller lip
- a rounder back corner (within the 60 % flat-ledge rule)
- more body past the ledge ends
- a wider root
- a smaller side round
- a new outline for the screws

Every fix is listed in the hold's report.

## Grades

Each hand hold was built to a target tier at 0°:
- **easy:** V0–V1
- **intermediate:** V2
- **advanced:** V3
- **hard:** V4–V5

The grade model is in `generator/grading.py`:
- **Edges:** log-linear in depth below 15 mm, and each 5° of incut is about half a grade.
- **Slopers:** by face angle.
- **Pinches:** by width and thumb catch.
- **Angle:** 0° to 40° adds about 3–5 grades.

The estimated tier of every hold is in `holds.csv`: 36 easy, 42 V2, 38 V3, 25 V4–V5. These are estimates. Set 20–30 benchmark problems, log ascents in the app, and refit the hold difficulties after about 200 logged ascents.

## Care

- **Torque:** re-torque after the first hot week, then monthly in summer.
- **Sun:** shade the board when it isn't in use. In summer, climb after sunset.
- **Cleaning:** brush the holds, and wash them monthly.
- **Damage:** replace any hold with a crack, a white stress mark, or a bolt head sunk into its seat.
