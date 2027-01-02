# Set 04 (v13) built-in problems

150 problems on the Set 04 holds, 30 at each of 0°, 10°, 20°, 30° and 40°, graded V0–V5 with the app's grade model.
Not wired into the app yet (`src/data.js` and `src/starters.js` still hold Set 01 v10).

1. `python3 build04.py` reads `holds-v13/holds.csv` and `layout.csv` and writes `data04.json`, with the angle
   recalibration (`CAL=0` keeps Set 04's own grade curves).
2. `node load04.cjs` is a loader: core.js with Set 04 patched in (free screw-on positions, 5-angle grade curves).
3. `node check04.cjs` shows the easiest and hardest grade the auto-setter can hit at each angle.
4. `node problems04.cjs` writes `problems04.json` (about 15 minutes); `FILL=1 node problems04.cjs` fills missed slots.
5. `node export04.cjs` writes `problems04.md` and `page04.json` (the board viewer in `page/`).

`set04-problem-book.md` is the readable book; `calibration-report.md` is the research behind the angle offsets.

## The 1000-problem library (app 2.6)

The library is for the 2.44 × 3.66 m board (set `S04v13b`, 224 holds, columns B–L, rows 1–18). The earlier `z13`
library was made for the 2.80 × 3.95 m layout; `merge1000.cjs` moves it to `ZK_RETIRED`, where any hold that is no
longer on the board is left out.
1. For each angle: `ANGLES=<a> QUOTA=quota1000.json OUT=run1000/a<a>.json node problems04.cjs`, then the same with
   `FILL=1` to fill the slots the first pass missed (a slot still empty moves one grade up). The five angles run in
   parallel in about an hour on four cores.
2. `node merge1000.cjs` joins them, numbers them `z14-0001…`, names them, marks one benchmark per grade per angle,
   re-estimates every problem with the app's own `src/core.js` + `src/data.js` (it stops if any grade or hole
   disagrees), writes `problems1000.json` and `src/starters.js`, and keeps the old v10 library in
   `../starters-v10.json` and in `ZK_RETIRED`.
3. `IN=problems1000.json node export04.cjs` writes `problems1000.md` and `page1000.json`; `page1000/index.html` is the
   viewer with that data.

Result: 0° V0 3, V1 37, V2–V5 40 each; 10° V1 40, V2 45, V3 40, V4 40, V5 35; 20° V1 19, V2 66, V3 40, V4 40, V5 35;
30° V2 55, V3 55, V4 50, V5 40; 40° V2 5, V3 75, V4 65, V5 55. Easy slots the holds can't fill fairly moved up a grade.
