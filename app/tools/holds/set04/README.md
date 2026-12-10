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
