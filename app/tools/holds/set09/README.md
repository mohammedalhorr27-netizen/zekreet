# Set 09 (R1) in the app

Set 09 itself is in `holds-set09/`. It is an unrated design prototype: not for mounting or climbing until it has been tested.

1. `python3 build09.py` writes `src/data.js` (add `--pics` for the pictures in `src/holds/`; needs numpy and pillow). The hand
   grades are estimates from Set 09's measurements (depth, incut, width, pinch span, sloper angle) with Set 04's grade model and its
   angle offsets.
2. `./run.sh` sets the problems in `quota.json` (number per angle and grade) with `problems09.cjs`, all angles at once.
3. `node merge09.cjs` joins them, re-checks each one with the app's own code, and writes `problems1000.json` and `src/starters.js`. `node export09.cjs` then writes the readable list, `problems1000.md`.

To change a hold's grade, change the model in `build09.py` and run all three steps: the problems depend on the grades.
