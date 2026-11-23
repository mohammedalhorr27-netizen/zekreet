ZEKREETBOARD · Set 01 · all grades · v8 print files (code-CAD rebuild)

WHAT CHANGED FROM v6/v7
  v6/v7 lifted a 2-D outline into a height map (a "2.5-D" relief), which cannot
  represent undercuts and printed as blobby, stepped shapes with gaps. v8 is
  modelled as true 3-D solids (signed-distance modelling): real incut shelves
  and pocket cavities, exact lip radii, exact-cylinder bolt bores, and a
  perfectly flat back. Every file is checked automatically (see VERIFIED).

FILES
  stl/   one binary STL per hold, millimetres, Z-up, back flat on the bed.
  3mf/   the same solids as 3MF (carries units; ~5x smaller). Use either.
  holds.csv  per-hold size, grip, fixing hardware and print notes.
  DO NOT RESCALE. Orientation: grip lip toward +Y (wall up).

PRINT (ASA; PETG-CF also fine, plain PLA is not)
  0.4 mm nozzle, 0.16-0.20 mm layers.
  6-8 walls (Arachne), 3 mm top / bottom shells.
  Infill 30-35 % gyroid; 45 % for jugs taller than 60 mm and for all pinches.
  No supports needed: steepest overhang is the 25 deg incut inside jug buckets.
  Brim 5 mm and an enclosure for ASA. Optional fuzzy skin 0.3 mm / 0.5 mm point
  distance, painted on grip faces only - never inside the bolt or screw holes.

HARDWARE (per hold in holds.csv)
  Bolt-on: M10 socket-head cap screw ISO 4762 8.8 + M10 washer DIN 125 (20 mm OD)
    under the head. Counterbore 22 mm, clearance hole 11 mm, floor >= 8 mm.
    Tighten firmly with a short hex key, about 4 Nm max: more crushes the
    infill under the washer. The anti-spin screw, not bolt torque, stops the
    hold turning. Printed plastic creeps: re-check after the first two
    sessions. Never use an impact driver.
  Anti-spin / screw-on: 5 mm countersunk (90 deg) wood screws, length per
    holds.csv (each bites ~12-17 mm into the 18 mm ply). On tall jugs the
    anti-spin screw sits at the bottom of a 10 mm bore: use a long PZ2 bit.
  Screw-on holds are holds thinner than 25 mm at the fixing (owner's ASA rule).

BEFORE CLIMBING
  Proof-load every hold (hang body weight, bounce gently) and look for white
  stress marks or cracks around the bore. Retire any hold that shows them.

VERIFIED (automatically, on the written file)
  closed watertight solid · one body · consistent normals · genus = number of
  fixing holes · no zero-area faces · flat back at z = 0 · millimetres.
