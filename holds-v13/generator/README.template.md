# Zekreet Board Set 04 (v13): 264 holds, one fixed and mirrored board set

Set 04 replaces Set 03. It applies the research report "Zekreet Board Set 04: Design Rules Learned from MoonBoard, Kilter and Tension" (2 Dec 2026). The idea behind it: copy what makes those boards work (one frozen set, every hold in a fixed place and turn, mirrored, dense, graded by climbers), but keep everything that was good about our printed holds. `REVIEW.md` lists what changed, what didn't, and where Set 04 departs from the report.

**Print and test the pilot in `PILOT.md` before printing the rest.**

## The set

{N_HOLDS} holds, every file different, in four themes: Calligraphy, Desert Rose, Doha Skyline and Zekreet Limestone.

**Bolt-on hand holds ({N_BOLT}):**
- **96 mirrored pairs.** The two holds of a pair share the same grip, mirrored, so any problem can be climbed left-handed or right-handed exactly. Each twin wears a different theme, so no two files are the same.
- **8 centre holds.** Mirror-symmetric, on the board's centre column G.

**Screw-on holds (no T-nut):**
- **12 micro crimps**, four fingers wide.
- **40 foot chips and 12 smear pads** for the foot zone.

**Difficulty at 0°** (estimated from the shapes; climbers' votes in the app set the real grades):
- **Hand holds:** {TIER_ACTUAL}.
- **The rest:** 52 feet.

The board serves V0 at 0° and stays hard at 40°.

{TYPE_TABLE}

Depth is the *effective* depth: from where the lip's round starts to the back of the ledge. A bigger lip round therefore never quietly makes a hold harder.

## What changed from Set 03

- **A standard board, not a pile of holds.**
  - Every hold has a fixed T-nut and turn (`layout.csv`, `pictures/layout-board.png`), mirrored about column G.
  - The layout is 25 holds per m², the same density as the MoonBoard, Kilter and Tension boards. Set 03 was 16 per m².
  - The bottom 0.45 m is a foot zone. The start zone (0.45–1.35 m) is kept mostly easy and V2. Row 19 has eight matchable finish jugs.
- **Labels.** The hold number and an "up" arrow are engraved into the base of every hold with room for them ({LABELS} of {N_HOLDS}).
- **Rounder grips.**
  - **Lips:** every lip a hand loads is at least 3.2 mm round, 3.3–6 mm by type and larger on incut holds (Set 03: 1.5 mm). This is Tension's 1/8-inch rule. Smallest measured in the set: {RC_MIN} mm.
  - **Back corners:** every back corner is at least 3 mm round, or a quarter of the ledge depth, whichever is larger.
- **No print pauses.** The DIN 9021 washer is pressed into the counterbore after printing.
- **Fewer screws for more holds:** {SCREWS_TOTAL} for {N_HOLDS} holds, against 532 for 180 in Set 03.
  - Bolt-on holds have one or two 6 mm pins: {PINS_1} holds have one pin, {PINS_2} have two, {PINS_3} have three. The pins alone carry the full EN rotation load; bolt friction is extra margin.
  - Small holds screw on with two 5 mm screws and need no T-nut.
- **Smaller holds:** {SIZE_MIN}–{SIZE_MAX} mm across (Set 03: 76–151), average {MEAN_G} g printed solid (Set 03: 232 g). The whole set is {MASS_SOLID} kg solid, because it has 84 more holds. With the light recipe below it would be about {MASS_LIGHT} kg, but that recipe must pass the pilot first.
- **A stricter stress check.** Set 03's own check found that the solver reads the stress at small back corners 10–25 % low. Set 04 multiplies that stress by a factor of 1.10–1.25 before applying the limits. The factor depends on the corner's radius.

## Files

| Path | What |
| --- | --- |
| `stl/`, `3mf/` | One file per hold, mm, base flat at z = 0. Print as they are. The right twin of each pair is already mirrored. |
| `zip/` | The files in three print groups (below), plus `zekreetboard_set04_PILOT_STL.zip` |
| `layout.csv`, `layout.json` | Every hold's T-nut (column A–M, row 1–19) or screw position, turn, twin, fixing and grade tier |
| `pictures/` | Every hold drawn at one scale, twins side by side, and the board layout |
| `holds.csv` | Every hold's grip, grade, size, weight, fixing, screws and check results |
| `report/Z4-###.json` | All check results per hold |
| `generator/` | The code. `../run_all.sh` rebuilds the set; `python3 layout.py ..` re-makes the layout |
| `PILOT.md`, `pilot/` | The pilot holds, test discs and bars, and the tests |
| `REVIEW.md` | What Set 04 fixes, keeps and departs from |

## Mounting

1. **Find the hold's place.** Look up its number in `layout.csv`:
   - **Bolt-on:** the T-nut (for example `D12`) and the turn in degrees, clockwise from upright.
   - **Screw-on:** the board position in mm. x is measured from the centre line, y from the bottom edge.
2. **Bolt-on holds:**
   1. Press the washer into the counterbore. A vice, or a bolt and nut through the hole with a large washer as a puller, does it.
   2. Bolt the hold on at the turn shown. The arrow on the base points to the grip's open side.
   3. Torque to {TORQUE} Nm. Never use an impact driver.
   4. Drill a 3.5 mm pilot through each pin hole into the ply, then drive the 6 mm pin flush.
   5. Re-torque after the first hot week, then monthly through the summer.
3. **Screw-on holds:**
   1. Drill 3 mm pilots.
   2. Drive the two 5 mm countersunk screws flush.

The length of every bolt, pin and screw is in `holds.csv`:
- **Bolts:** M10 ISO 7380 button heads, 35–40 mm. The tip runs 2–8 mm past the back of the 18 mm ply.
- **Pins:** 6 mm countersunk wood screws, {PIN_LENGTHS} mm. 15 mm of each goes into the ply.
- **Screw-on holds:** 5 mm countersunk wood screws, {SO_LENGTHS} mm. 15–16 mm of each goes into the ply.

## Printing (Bambu Lab X1C or P1S)

**Print groups.** No group needs a pause.
- **Group A:** screw-on holds.
- **Group B:** bolt-on holds of size S and M.
- **Group C:** jugs and big slopers.

**Every group:**
- **Material:** ASA in light colours only (white, sand, light grey). Dry it at 80 °C for 8 h.
- **Orientation:** base on the bed, exactly as in the file.
- **Nozzle and layers:** 0.4 mm hardened nozzle, 0.20 mm layers.
- **Printer:** enclosure closed, about 50 °C in the chamber if you can, part fan at 20 % or less after the first layers.
- **Plates:** at most 4 small holds per plate. Short layer times weaken layer adhesion.

**Solid (as checked; use this until the pilot passes):**
- 6 walls, 100 % infill, 7 top and 7 bottom layers.
- {MASS_SOLID} kg of ASA, about {HOURS_SOLID} printer-hours.

**Light (only if the pilot's light copies pass test 6):**
- 8 walls, 20 % gyroid, 7 top and 7 bottom layers.
- Add a 100 % infill modifier cylinder, 40 mm across, centred on the bolt hole, through the full height. It carries the washer.
- Holds under 60 g and screw-on holds stay solid.
- About {MASS_LIGHT} kg and {HOURS_LIGHT} printer-hours (estimate).

**Grip texture:**
- Fuzzy skin, Contour only, 0.3 mm thickness, 0.35 mm point distance. Then knock the peaks down with 120 grit.
- The pilot compares three settings: A 0.3/0.35, B 0.25/0.3, C 0.5/0.5.
- Fuzzy skin only reaches walls. The flat face of a smear pad prints as a top surface, so give smear pads the Hilbert-curve top pattern and sand them with 80 grit.

**Supports:** none. No hold has more than 100 mm² of surface overhanging steeper than 60°. The label in the base bridges.

## Checks every hold passed before its file was written

| Check | Rule (worst in the set) |
| --- | --- |
| Solid file | One closed, watertight body; the holes equal the fixings |
| Grip | Effective depth inside the type's range. The grade is measured on the finished file; 4 holds designed as V2 came out at V3.0–3.1 (`REVIEW.md`, point 6) |
| Skin | Every surface a hand loads rounder than 3.2 mm (feet 2 mm), 15 % allowed for the measurement (smallest {RC_MIN} mm). No crease over 20° where fingers go ({CREASE_MAX}°) |
| Traps and points | No gap 8–25 mm wide deeper than 15 mm, with the bolt head in place; no point under 15 mm across sticking out over 40 mm (EN 12572-3) |
| Envelope | Bolt-on footprints within 55 mm (dense) or 85 mm (mainline) of the bolt |
| Insert force | At 1.5 kN the bolt needs less than 5 kN ({INSERT_MAX} kN) |
| Rotation | The pins alone carry the EN rotation torque (1.5 kN at the most eccentric grip point), at 15 MPa bearing in the ASA |
| Screw-on pull-out | At 2.4 kN no screw pulls more than 1.6 kN, the EC5 design withdrawal of a 5 mm screw with 15 mm in birch ply ({PULL_MAX} kN) |
| Strength at 2.4 kN | Finite elements, solid ASA, 2.4 kN on each grip area: down and 20° out, and both sidepulls. Foot chips: down along the wall and 30° to each side, since a foot pushes rather than pulls out. All stresses below include the mesh factor. Across the layers ≤ 7 MPa ({SZZ_MAX}); largest nodal value ≤ 10 MPa ({REG_MAX}); von Mises ≤ 12 MPa ({VM_MAX}) |
| Creep | Under bolt or screw preload alone, tension ≤ 4 MPa ({SUS_MAX}) |
| Breaking load | Estimated at 7.2 kN or more after the mesh factor (lowest {ULT_MIN} kN, median {ULT_MED} kN) |
| Printing | No support needed |

These are calculations on solid holds. The pilot is the proof.

## Grades and benchmarks

The grade model is in `generator/grading.py`. It works from:
- **Edges:** effective depth, incut and width.
- **Pinches:** width, faces, thumb catch and how far the faces lean in.
- **Slopers:** slope.

Each hand hold was built to a tier at 0°: easy (V0–V1), V2, V3, V4–V5. Going from 0° to 40° adds about 3–5 grades.

In the app (report section 3.12):
- **A problem's grade** is the median of climbers' votes at that angle. The model grade shows as "provisional" until 5 ascents.
- **A benchmark** needs 5 ascents by 3 climbers, with the middle half of the votes within one V-grade.
- **Benchmarks per angle:** about 70 in all, three per grade: 0° V0–V3, 20° V1–V5, 30° V2–V6, 40° V3–V8.

## Care

- Re-torque after the first hot week, then monthly in summer.
- Shade the board when it isn't in use; in summer, climb after sunset.
- Brush the holds, and wash them monthly.
- Replace any hold with a crack, a white stress mark, or a loose washer, by reprinting the same file. The set is frozen.
