# Hold set pipeline

These scripts turn the owner's hold-design file into `src/data.js` (holds + board placement) and
`src/starters.js` (the 30 built-in problems). Run them only when the owner changes the hold set or
asks for a new layout. Saved problems depend on the placement, so a new layout needs a new set id
in `build_data.py` (the app then hides problems from the older set).

1. `python3 unpack.py "<path to the hold review .html>"` then `node gen/gen.mjs`
   Unpacks the Claude Design offline file, runs its own hold generator (three.js, no WebGL) and writes
   `gen/holds.json`: outline, grip, grade curve (0°, 20°, 40°), fixing and print data for every hold.
1b. App 2.1: `python3 v8.py` brings in the Set 01 v8 rebuild (`v8/holds-v8.json`, exported by the owner's hold
   generator): outline radii around the fixing point, grip side, size, volume, fixings, incut and lip radius. The v6
   file is kept as `gen/holds-v6.json`; v8.py always starts from it, so it can be run again.
2. `python3 place.py`
   Places the holds on the 13 × 19 main grid. `tmpl.py` is the layout map, mirrored about column G:
   J jug, U undercling jug, M mini-jug, E edge, C crimp, S sloper, P pinch, K pocket, X the macro,
   f/d the foot band. `place.py` picks which hold goes in each cell (pairs of the same type and grade
   across the mirror line, symmetric holds on G), turns them (about 2/3 downpulls, 1/6 sidepulls,
   1/6 underclings) and checks that no two holds come within 22 mm. Writes `placement.json`.
   App 2.1: the board runs 0–40°, so the cost also checks every 600 mm patch of the hand zone at 0°, 10°, 20°, 30° and
   40° for an easy (≤ V1), a medium (V1–V3) and (up to 20°) a hard hold, using each hold's grade curve, and fewer
   underclings sit above the start zone.
3. `python3 build_data.py` writes `src/data.js`.
4. `node problems.cjs` writes `src/starters.js`: 500 built-in problems, 100 at each of 0°, 10°, 20°, 30° and 40° (app 2.2;
   see the comment at the top of problems.cjs for how each one is chosen). `starters.cjs` made the 30 of app 2.1, which
   problems.cjs keeps unchanged (`starters-2.1.json`).
   `node check.cjs` auto-sets problems at those five angles for V0–V8 and reports how often it hits the grade and whether every hold gets used.
5. `npm run i18n`: hold names, family names and grip notes are in `src/lang/_extra.json` and need
   translating in every language file.

## Hold pictures (app 2.2)
`src/holds/H###.webp` are rendered from the final print files by the owner's hold generator (holdgen `app_pics.py`):
two views side by side, face-on centred on the T-nut (the app turns it by the hold's rotation, so it matches the board
drawing) and three-quarters from above the grip, in the family's face colour over its base colour. Re-run it after a
hold changes; build.mjs copies them to `www/holds/` and puts them inline in the web page.
