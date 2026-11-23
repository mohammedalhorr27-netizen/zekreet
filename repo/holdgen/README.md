# holdgen — Zekreetboard Set 01 v8 hold generator

Builds the 180 Set 01 holds as true 3-D solids and writes print-ready, verified
STL and 3MF files. It replaces the v7 browser generator
(`project/Zekreetboard Holds v7 STL Generator.html`). v7 lifted a 2-D outline
into a height map, which cannot represent undercuts and printed as blobby,
stepped shapes with gaps.

## Pipeline

1. `outline.py`: the footprint of each hold (exact port of v7 `polyShape`, so
   footprints match the app and the shop drawings).
2. `holds.py`: the recipe for each hold as a signed-distance field.
   - **Mass:** a tilted plateau with rounded shoulders.
   - **Grip carved from the mass:** an incut shelf with an exact circular lip
     radius, cheeks on jugs, stadium pockets and flared pinch walls.
   - **Theme detail:** grooves, facets, eroded stone, dual texture or a neon
     channel, all kept off the grip.
   - **Hardware placement:** the ASA thickness rule, clearance from the grip,
     an incut step-down for jugs, and screw-on conversion for thin holds.
3. `mesher.py`: narrow-band sampling at 0.4 mm, then marching cubes, Newton
   projection onto the exact surface and quadric decimation. manifold3d then
   cuts the exact flat back and the true-cylinder bores, and a sliver cleanup
   pass runs last.
4. `build.py`: builds the holds and checks each one.
   - **Checks:** watertight, a single body, consistent normals, genus equal to
     the number of fixings, and a flat back. The written STL is then reloaded
     the way a slicer reads it and checked again.
   - **Outputs:** `print/stl`, `print/3mf`, `print/renders` and `print/report-*.json`.
5. `package.py`: writes `print/holds.csv`, the README and one zip per grade in
   `print/zip`.
6. `catalogue.py`: writes `print/index.html`, a review page with renders,
   specs, checks and the board placement.
7. `app_export.py` writes the holds in the Zekreet app's format (outline radii around the fixing point, grip side,
   size, volume, fixings, incut). The app's `tools/holds/v8.py` reads it, and the app's own `place.py` makes the layout
   (app 2.1, main 13 × 19 grid, tuned for 0/10/20/30/40°). `plot_board_app.py` draws that layout into
   `project/board/set01-v8-placement.png`. `placement.py` / `plot_board.py` were a first, offset-grid draft and are
   superseded by the app's layout.
8. `app_pics.py` renders the app's hold pictures (`src/holds/H###.webp` in the app folder) from the final STLs: two
   views per hold, face-on centred on the T-nut and three-quarters from above the grip, in the family colours.

## Run

```
pip install numpy scipy scikit-image manifold3d trimesh fast-simplification numba matplotlib pillow
cd holdgen
for i in 0 1 2 3; do python build.py --out ../print --renders --shard $i/4 & done; wait
python package.py && python catalogue.py
python app_export.py && python app_pics.py <app folder>
```

Builds are resumable: holds that are already built and verified are skipped
unless you pass `--force`. A single hold builds with `--ids H042`.
