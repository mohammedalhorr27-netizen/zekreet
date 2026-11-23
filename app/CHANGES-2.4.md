# Zekreet board app 2.4

App 2.4 brings in **Set 01 ASA v10**, a rethink of the hold set. It builds on 2.3 (see CHANGES-2.3.md).
Nothing was built or printed when v10 was designed, so it was free to change the layout and the LED positions.

## Set 01 v10: what it is

A kit of **25 shapes**, each printed several times: **228 holds** in all (164 hand holds, 14 in the foot band and 50
foot chips). v9 had 226 one-off holds.

- **Every copy of a shape is the same.** A 19 mm edge climbs the same wherever it sits. The shape's code (J1, E19,
  K2 ...) is sunk into the back of the hold, and the hold card shows it.
- **Less than half the plastic.** About 13 kg of ASA, against about 30 kg for v9. Both figures are estimates from each
  solid's volume and surface, not slicer output.
- **Why it is lighter:** the wall is the back of every edge, like a wooden rung, so no plastic stands a lip off the
  wall. Bodies taper below the grip.
- **Two fasteners for the whole set:** 92 M10 × 35 bolts on DIN 9021 washers, and 450 wood screws, all 5 × 30. v9
  needed three bolt lengths, two washers and four screw lengths.
- **Fewer T-nuts needed.** Edges, crimps, slopers and foot chips are screw-on, so only the 92 bolt-on holds need a
  T-nut.
- **One print profile:** 6 walls, 30 % infill, flat back on the bed, no supports. v9 had three infill levels.
- **Colour is grade.** Sand is V0 with the board upright, army green V1, olive brown V2, stone gray V3, maroon V4, and
  black is the foot chips.

## Grades from dimensions

In v9 each hold's grade was assigned by hand; the same 12 mm crimp was V6 on some holds and V7 on others at 40°.
In v10 a shape's grade is worked out from what you can measure:

- **Edges, jugs and pockets:** usable depth (lip depth minus 0.4 × lip radius). A 10 mm edge is V4 at 0°, 14 mm V3,
  19 mm V2, 26 mm V1, a jug V0. Pockets add for fewer fingers.
- **Tilt** adds up to 3 grades at 40°; an incut lip offsets it.
- **Pinches** by side flare, **slopers** by rim angle.

The formula is in `shapes10.py` in the hold generator. The app keeps each grade to one decimal, so a 17 mm edge (V2.3)
and a 19 mm edge (V2.0) differ in the estimates even though both show V2.

These are still estimates. Slopers and pinches depend on friction, so they are the least certain. Your grade votes
correct them.

## A new layout

- Mirrored about column G, as before.
- Each grade's holds are spread evenly over the whole board, the same shape is never next to itself, and jugs and
  mini-jugs line the top row to finish on.
- Every V0 or V1 hold has another within reach below it, so easy lines run from the bottom to the top.
- Twelve layouts were scored with the auto-setter; the best one is used.
- **Your own problems from the v8/v9 layout are hidden**, because their holes now carry different holds. They stay in
  your backups, and the app tells you once.

## One rule for the board lights

Every LED now sits **85 mm straight below its T-nut**, on the main grid and the offset grid. Every shape stays within
70 mm of its fixing, so no hold at any turn covers an LED.

- The carpenter drills with one jig instead of reading 463 positions from a table.
- Holds can be moved, or a new set fitted, without drilling again.
- `tools/holds/led-drill-map.csv` has the new map.

## Problems

- **500 new built-in problems** on the new layout (ids `z10-…`): 100 at each of 0°, 10°, 20°, 30° and 40°, set and
  checked the same way as in 2.3 (two-hand grade model, fun rules).
- `node review.cjs` on the new library:

| | v9 library (2.3) | v10 library (2.4) |
|---|---|---|
| Grade agrees with the model | 100 % | 100 % |
| Within 0.3 of the grade's centre | 97 % | 95 % |
| Same grade for a 1.60 m climber | 91 % | 89 % |
| Same grade when mirrored | 96 % | 100 % |
| Nothing dull or awkward found | 88 % | 93 % |

- Mirrored problems now grade exactly the same, because the two halves of the board carry the same shapes.
- All but 2 of the 164 hand holds are used as hand holds (a 10 mm and a 12 mm crimp in rows 4 and 5, too hard to
  start on), and 46 of the 50 foot chips are used.
- The libraries of 2.2 and 2.3 are hidden. Sends logged on them stay in the logbook, shown as "{name} (earlier holds)".

## Smaller changes

- The hold card has a **Shape** row and shows the shape's picture. There are 25 pictures instead of 226, so the app is
  about 2 MB smaller.
- The board specification, the What's new sheet and all the new texts are translated into the 11 languages.
- The hold pipeline in `tools/holds` is shorter: `place10.py`, `v10.py`, `build_data.py`, `leds.py`, `problems.cjs`.
- The version is 2.4 (Android versionCode 24, iOS 2.4 build 24).

## What v10 gives up

- **Looks:** the eight themed families and 180 unique bodies are gone. The shapes are plain.
- **Edges touch the wall:** your fingertips rest against the plywood behind an edge, as on a wooden board.
- **Slopers are low domes** (14 to 24 mm high). Print them with fuzzy skin.
- **The easiest built-in problems at 40° are V2**, and there are only a few V0s at 10° and 20° (5 and 2) and V1s at
  30° (7). The jugs are V1 at 40°, and a problem is harder than its holds. Those slots went to the next grade up.

## How to put it on your PC

1. Close Android Studio.
2. Unzip `zekreet-app-2.4-changes.zip` and copy everything inside it over your app folder. Choose **Replace** when
   Windows asks.
3. In a terminal in the folder, run `npm run sync`, then build as usual.

Nothing new to install. The old hold pictures (`src/holds/H001.webp` and so on) are no longer used; you can delete
them or leave them.

## Tested here

- `npm run check`: all 19 checks pass. The 10 sync checks were skipped, because the Firebase emulators aren't
  installed here.
- **Every shape:** each of the 25 print files was re-loaded the way a slicer reads it and checked: one closed solid,
  the right number of fixing holes, no flat triangles, a flat back, solid plastic round every bore, and within 70 mm of
  its fixing.
- **Lights:** all 463 LED positions were checked against all 228 holds; the closest hold edge is 18 mm from an LED.

## Not tested

- Nothing has been printed, loaded or climbed. Print one of each kind first (J1, M2, E19, E10, P1, S2, K2, F2) and
  hang your weight on it before printing the rest.
- The plastic figure is not from a slicer.
