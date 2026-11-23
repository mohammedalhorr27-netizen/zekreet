# Hold set pipeline (Set 01 v10, app 2.4)

These scripts turn the hold kit into `src/data.js` (holds and board placement), `src/starters.js` (the 500 built-in
problems) and the LED drill map. Run them only when the owner changes the holds or asks for a new layout. Saved
problems depend on the placement, so a new layout needs a new set id in `build_data.py` (the app then hides problems
from the older set).

Set 01 v10 is a kit of 25 shapes, each printed several times. The shapes live outside the app, in the owner's hold
generator (`repo/holdgen10/` in the project folder, or wherever `ZK_HOLDGEN` points to the folder that holds it):
`shapes10.py` is the table of shapes, their counts and the grade formula; `build10.py` writes the print files and one
report per shape (`set01-v10/report/<code>.json`: volume, outline, hardware, checks).

1. `python3 place10.py [seed]` lays the shapes out and writes `placement.json` (`{id, shape, c, r, rot}` per hold;
   half-integer `c` and `r` are offset T-nuts). Mirrored about column G; each grade's holds spread evenly; the same shape
   never next to itself; finishes on rows 18–19; every V0 or V1 hold has another within reach below it. Every shape
   stays within 70 mm of its fixing and every LED is 85 mm below its T-nut, so there are no clearance rules.
   `node layout_eval.cjs` scores a layout by how often the auto-setter hits each grade at each angle with nothing dull
   or awkward (after steps 2 and 3). Seed 13 scored best of twelve (95 %) and is the default.
2. `python3 v10.py` writes `gen/holds.json`: one entry per hold with its shape's outline (48 radii from the fixing),
   grip, grade curve (0°, 20°, 40°, one decimal), fixing, volume and estimated print weight.
3. `python3 build_data.py` writes `src/data.js` (set id `S01v10`; the family is the hold's colour, one per grade at 0°).
   `python3 leds.py` checks every LED against every hold and writes `led-drill-map.csv` for the carpenter.
4. `node problems.cjs` writes `src/starters.js` (about 35 minutes): 500 problems, ids `z10-001`…, and `ZK_RETIRED`, the
   libraries of apps 2.2 and 2.3 (`starters-v8.json`, `starters-v9.json`), kept only so sends logged on them still show.
   The comment at the top of problems.cjs says how each problem is chosen.
   `node check.cjs` auto-sets problems at the five angles for V0–V8 and reports how often it hits the grade.
   `node review.cjs` reviews the library in `src/starters.js` (or a file you name): whether the grade model agrees with
   each grade and how close to its centre, for 1.60 m and 1.90 m climbers and mirrored, what `fun()` finds dull or
   awkward, move statistics, hold use per angle and the worst problems.
5. Pictures: `python3 <holdgen10>/app_pics10.py <app folder>` renders one picture per shape into `src/holds/<code>.webp`.

Then `npm run build` (or `npm run sync`) and `npm run check`.
