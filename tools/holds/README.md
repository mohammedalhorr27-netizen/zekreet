# Hold set pipeline

These scripts turn the owner's hold-design file into `src/data.js` (holds + board placement) and
`src/starters.js` (the 26 built-in problems). Run them only when the owner changes the hold set or
asks for a new layout. Saved problems depend on the placement, so a new layout needs a new set id
in `build_data.py` (the app then hides problems from the older set).

1. `python3 unpack.py "<path to the hold review .html>"` then `node gen/gen.mjs`
   Unpacks the Claude Design offline file, runs its own hold generator (three.js, no WebGL) and writes
   `gen/holds.json`: outline, grip, grade curve (0°, 20°, 40°), fixing and print data for every hold.
2. `python3 place.py`
   Places the holds on the 13 × 19 main grid. `tmpl.py` is the layout map, mirrored about column G:
   J jug, U undercling jug, M mini-jug, E edge, C crimp, S sloper, P pinch, K pocket, X the macro,
   f/d the foot band. `place.py` picks which hold goes in each cell (pairs of the same type and grade
   across the mirror line, symmetric holds on G), turns them (about 2/3 downpulls, 1/6 sidepulls,
   1/6 underclings) and checks that no two holds come within 22 mm. Writes `placement.json`.
3. `python3 build_data.py` writes `src/data.js`.
4. `node starters.cjs` writes `src/starters.js`; `node check.cjs` auto-sets problems at 0°, 20° and
   40° for V0–V8 and reports how often it hits the grade and whether every hold gets used.
5. `npm run i18n`: hold names, family names and grip notes are in `src/lang/_extra.json` and need
   translating in every language file.
