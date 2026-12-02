# Set 04 (v13): what changed from Set 03, what stayed, and where it departs from the report

Set 04 applies the research report "Zekreet Board Set 04: Design Rules Learned from MoonBoard, Kilter and Tension" (2 Dec 2026). The report compared the three commercial boards with Set 03 and asked for this:
- a frozen, mirrored, dense set;
- screw-on small holds;
- one pin per bolt-on hold;
- press-in washers;
- rounder lips;
- physical tests in place of more calculation.

This file goes through Set 03's weak points in the report's order.

## Set 03's advantages, kept

| Advantage | How Set 04 keeps it |
| --- | --- |
| Every hold unique and themed | **Twins:** each pair shares one grip and wears two different theme skins. Every file is different. **Centre holds:** symmetric Doha Skyline and Zekreet Limestone pieces |
| Rounded, crease-free grips | Lips raised from 1.5 to at least 3.2 mm. The crease check on the STL is kept (worst {CREASE_MAX}°) |
| No pockets | Unchanged. Finger edges keep their open, flared side walls |
| No finger traps or points | Unchanged EN checks, with the installed bolt head modelled |
| Strength verified | **Same limits, stricter model:** the stress at small back corners is multiplied by 1.10–1.25 first. **The pilot now breaks holds on purpose** |
| No spinning | **Bolt-on:** the pins alone carry the full EN rotation torque. **Screw-on:** two screws can't spin |
| No supports | Unchanged; the base label bridges |
| 0–40° with a grade spread | **52 easy holds** for 0° beginners. **Start zone** kept mostly easy and V2. **Hard holds** stay hard at 40° |
| Outdoor heat and UV | ASA in light colours, unchanged. EN's −30/+70 °C conditioning is in the pilot |
| Footprints don't block neighbouring T-nuts | 55/85 mm envelopes kept. Small holds no longer use T-nuts at all |
| Works with the laser | Fixed positions and turns in `layout.csv`; hold tops left smooth |

## Set 03's weak points, and the fixes

### 1. Heavy and bulky
**Set 04:**
- **Smaller holds:** {SIZE_MIN}–{SIZE_MAX} mm across, average {MEAN_G} g solid (Set 03: 232 g). Lower height caps (jug 45, mini jug 38, edge 34, crimp 28 mm).
- **Pins instead of rings of screws:** the body no longer has to reach out for 2–4 screws.
- **Screw-on small holds:** no T-nut or bolt boss.

**Result:**
- The set is {MASS_SOLID} kg printed solid, about the same as Set 03, because it has 84 more holds.
- With the light recipe in `README.md` it would be about {MASS_LIGHT} kg. That is close to the report's 20 kg target, but only if the pilot's light copies pass the break test.
- The report's per-type gram targets (crimps 35–60 g, edges 50–80 g) were not reached. These holds measure {CRIMP_G} g (crimps) and {EDGE_G} g (edges) solid. Three things keep them bigger:
  - the M10 bolt and its 31 mm counterbore must sit below the ledge;
  - the pins need about 40 mm of reach;
  - the stricter stress check (point 2).

### 2. Uncertain strength on small edges
**The finding from Set 03:** a finer mesh read the back-corner stress 10–25 % higher.

**Set 04:**
- **Mesh factor:** every hold's across-layer stress is multiplied by a factor before the 7 MPa limit applies:
  - 1.25 at a 2.5 mm corner, falling to 1.10 at a 10 mm corner (`rules.mesh_k`);
  - the breaking-load estimate is reduced the same way.
- **Back corners** are at least 3 mm round, or a quarter of the ledge depth, whichever is larger.
- **Body behind the ledge:** each type keeps a minimum.

**Result:**
- Worst across-layer stress {SZZ_MAX} MPa after the factor.
- Lowest estimated breaking load {ULT_MIN} kN (median {ULT_MED}).

**Proof comes from the pilot:**
- material bars for the real layer strength;
- 3 copies of 13 archetypes, broken on purpose.

### 3. Labour: 532 screws and print pauses
**Set 04:**
- **Screws:** {SCREWS_TOTAL} for {N_HOLDS} holds. That is {SCREWS_PER} per hold, against 2.96 in Set 03.
- **Pauses:** none. Washers press into the counterbore after printing; the three crush ribs hold them in place.

### 4. No standard set, no benchmarks
**Set 04:**
- **A frozen set:** fixed T-nuts and turns, versioned in `layout.csv`.
- **Reprints:** a broken hold is reprinted from the same file, and its number is on its base.
- **Mirrored:** about column G, so every problem has an exact mirror.
- **Grades:** the app rules for median-vote grades and about 70 benchmarks are in `README.md`.

### 5. Friction and texture
**Set 04:**
- **Fuzzy skin** on walls, peaks knocked down with 120 grit. Sloper faces are steep enough in print (45–65° from horizontal) for fuzzy skin to reach them.
- **Smear pads** are flat top surfaces, so they get a patterned top skin and 80 grit.
- **The pilot** compares three texture settings with timed hangs at about 25 °C and 60 °C.

### 6. Layout and set make-up
**Set 04:**
- **Density:** 25 hand holds per m² on the 200 mm grid, like the MoonBoard; Set 03 was 16.
- **Make-up:** 20 % feet, the same as Tension Board 2.
- **Zones:** a foot zone, a start zone and a finish row of 8 matchable jugs.
- **Turns:** 55 % upright, 25 % sidepulls (mostly leaning away from the centre), 12 % underclings and gastons, 8 % diagonal.
- **Clashes:** the footprint check found {CLASHES}. {FREE_NUTS} T-nuts stay free for later holds.

## Where Set 04 departs from the report, and why

1. **Pins are 6 mm, not 5 mm, and many holds still need two.** The rule "pins alone carry the EN rotation torque" is kept. One 5 mm pin could not carry it on most holds; one 6 mm pin can on taller holds. Low holds (crimps, many edges) take two, because the plastic around a short pin can only bear so much. Set 03 asked for twice the EN torque; Set 04 asks for the EN torque from the pins alone, with bolt friction as extra margin. No centred hold goes without a pin, because Set 03 never counts on bolt friction.
2. **The light recipe is not the default.** The stress model checks solid holds. Thick walls over sparse infill (the report's recipe) is the likely final way to print, but the pilot's light copies have to pass the break test first.
3. **The ledge-root buttress and "on end" printing are not used.** The bigger back fillet, a minimum body behind the ledge and the mesh factor cover the same weak spot. On-end printing needs its own tests (report: test before adopting).
4. **Edges, underclings, rails and crimps are 2 mm taller than the report's estimates** (34/34/32/28 mm). The stricter stress check needs the body.
5. **Screw-on holds have a longer "tail" below their screws.** That moves the tipping edge away from the screws, so no screw pulls more than 1.6 kN at 2.4 kN.
6. **The tier mix was designed to the report's numbers (52/64/62/34), but four rails are easy holds.** The report's own type list could not reach 52 easy holds without them. As built it is 52/60/66/34. Two pairs designed as V2 (underclings Z4-089/090, crimps Z4-141/142) came out at V3.0–3.1 after their strength repairs, right on the boundary, and are counted as V3.
7. **Every pair's twins share a grip but not a footprint.** The theme skin can change the outline away from the grip, so a twin's footprint differs a little from its mirror; `layout.csv` checks the real footprints.
8. **Fuzzy skin covers the whole contour, not only the grip.** Grip-only would need a slicer modifier per hold.
9. **Hold labels are on the base, not a side flank.** A flank label would break the 0.5 mm edge rule and the smooth theme surfaces; the base is flat and hidden on the wall.
10. **Foot chips are checked with a foot's load, not a hand's.** They take 2.4 kN down along the wall and 30° to each side. Hand holds take it down and 20° out. A foot pushes onto a chip; it doesn't pull it off the wall. With the hand-hold load, two chips could not pass the 7 MPa rule without growing past the report's chip size. The pilot break-tests 3 chips with the hand-hold direction anyway, to show the margin.
11. **Twins share a grip, but a right twin can be a little stronger.** Each right twin starts from its left twin's final shape. In 21 hand-hold pairs the right twin then needed its own repair, because its theme skin differs. Usually that meant a rounder back corner, a little more height, more body past the ledge ends, or a wider base. In three pairs the repair touched the grip itself: two easy jugs (Z4-038, Z4-050) have a ledge 1.6–2 mm shallower, and one micro crimp (Z4-154) is 4 mm wider. Grades within a pair differ by at most 0.5 V at 40°, and every pair is in the same tier. In 5 foot-chip pairs the right chip is 1–4 mm wider or a little shallower.
12. **Every pinch is 66–70 mm wide.** In the grade model, only a wide span makes a pinch V2 or harder. Narrower pinches would grade V0–V1, and the make-up gives that tier to jugs. So pinch difficulty comes from the faces: incut faces or a thumb catch on the easier ones, faces leaning in up to 16° on the hardest. If climbers want narrow pinches, some V2 pinches can be swapped for narrow easy ones later.

## Bugs found while building Set 04 (also in Set 03's generator)

- **Envelope circle shrunk for curved lips.** The circle round the bolt was shrunk by the lip's curve, measured far beyond the ledge. On holds with a strongly curved lip it cut the body behind the ledge short. Set 03's holds that had this still passed every check; their bodies were just smaller than intended.
- **Tetgen could hang.** On a rare bad surface the mesher never finished. It now gives up after 3 minutes and tries the next surface.
