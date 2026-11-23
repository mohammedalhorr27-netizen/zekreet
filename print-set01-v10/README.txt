ZEKREETBOARD · Set 01 ASA v10 · print files

WHAT THIS IS
  A kit of 25 shapes. You print each shape several times: 228 holds in all (164 hand holds,
  14 in the foot band, 50 foot chips). The file name says how many: J2_Jug_x16.3mf = print 16.
  Every copy of a shape is the same, so it climbs the same wherever it sits. The shape's code (J2, E19 ...)
  is sunk into the back of the hold; the app shows which shape goes on which T-nut and how it is turned.

FILES
  3mf/<colour>/   one 3MF per shape, in millimetres, flat back on the bed. Load, clone to the count, arrange.
  shapes.csv      per shape: copies, colour, size, grip, grade at 0 / 20 / 40 degrees, fixing, grams, copies per plate.
  board.csv       per hold: its T-nut, shape and turn (the app's Install mode shows the same, one hold at a time).
  DO NOT RESCALE. Do not mirror (every shape is symmetric).

PRINT: ONE PROFILE FOR EVERYTHING (Bambu X1C / P1S, enclosure closed, ASA)
  0.4 mm nozzle, 0.20 mm layers
  6 walls, 5 top and 5 bottom layers, 30 % gyroid infill
  no supports (the steepest overhang is the 25 degree incut in the jugs); no brim needed
  fuzzy skin: contour, 0.2 mm thick, 0.4 mm point distance. Use it on the slopers (S1-S4) and pinches (P1-P3),
  where grip is friction; it is optional on the rest. Keep it off "all walls", so the bores stay smooth.
  About 13 kg of ASA in all (v9: about 30 kg) on about 47 plates:
    Sand          3.8 kg
    Army green    3.2 kg
    Olive brown   2.2 kg
    Stone gray    1.6 kg
    Maroon        1.2 kg
    Black         0.8 kg
  The colour is the grade with the board upright: sand V0, army green V1, olive brown V2, stone gray V3, maroon V4,
  black for the foot chips. One colour for everything also works; the app shows the grades.

HARDWARE: TWO FASTENERS FOR THE WHOLE SET
  92 x M10x35 socket-head cap screw (ISO 4762, 8.8) + 92 x M10 washer DIN 9021 (30 mm outside)
  450 x 5x30 mm countersunk wood screw (90 degree head)
  Bolt-on holds (jugs, mini-jugs, pinches, pockets): the washer sits in a 32 mm counterbore 15 mm above the back, so
    the bolt goes 18 mm into the wall: through 18 mm ply into the T-nut. One 5x30 screw in the small hole stops the
    hold turning. Tighten the bolt with a hex key to about 4 Nm, never with an impact driver, and check it again
    after the first two sessions (printed plastic creeps).
  Screw-on holds (edges, crimps, slopers: 3 screws; foot chips: 2): the screw heads sit 13 mm above the back, so
    every screw bites 17 mm into the ply. They need no T-nut: centre the hold on its T-nut position and drive the
    screws. Only the 92 bolt-on positions need a T-nut for this set.

BOARD LIGHTS
  Every LED goes 85 mm straight below its T-nut position, main grid and offset grid alike. Every shape stays within
  70 mm of its fixing, so no hold at any turn covers an LED, and holds can be moved later without drilling again.

TEST BEFORE CLIMBING
  1. Print one of each kind first: J1, M2, E19, E10, P1, S2, K2, F2. Fit them with their hardware.
  2. Proof-load each: hang your body weight from it, bounce gently, pull sideways and outwards.
  3. Look for white stress marks or cracks round the bores and at the lip. If one shows them, stop and say so before
     printing the rest; if they pass, print the set.
  4. The grades come from each shape's dimensions (shapes.csv, "grip"). Slopers and pinches depend on friction, so
     they are the least certain. Log what the problems feel like in the app: grade votes pull its grades to yours.

CHECKED (automatically, on each written file, after re-loading it as a slicer does)
  one closed watertight solid · consistent normals · the right number of fixing holes · no zero-area faces ·
  flat back at z = 0 · within 70 mm of the fixing · every bore with solid plastic round it.
