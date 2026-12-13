# Zekreet Board tilting frame, Rev 3: CAD files

Parametric CAD model of the 2.80 × 3.95 m Zekreet Board on its freestanding steel base, tilting 0–40°.
Rev 3 uses lighter steel sections; every other part matches the Rev 2 drawings.

## Files

| File | What it is | Open with |
| --- | --- | --- |
| `out/zekreet-frame-rev3-00deg.step` … `40deg.step` | Full assembly at 0, 10, 20, 30 and 40°: 82 named, coloured parts (plywood sheets, joists, plates, strongback, hinges, rails, posts, diagonals, beams, braces, struts, pins, rubber pads) | Fusion 360, FreeCAD, SolidWorks, Onshape, Rhino, any CAD |
| `out/zekreet-frame-rev3-*.stl` | The same geometry as a mesh | Any 3D viewer, slicer, Blender |
| `out/dxf/ply-P1.dxf` … `P6.dxf` | Plywood cut sheets, 1:1 in mm, front face up, origin at the sheet's bottom-left corner. Layers: `OUTLINE`, `TNUT_12MM` (463 holes in all), `LED_13MM` (463 holes), `NOTES` | CNC router, LibreCAD, AutoCAD, Fusion |
| `zekreet_frame_rev3.py` | The generator: change a size, run it, get new files | Python 3, no extra packages |
| `../spray-wall/generator/design.py` | Geometry, angles and load cases (the wall's single source of truth). The LED positions come from the app's map, `app/tools/holds/led-drill-map.csv` (85 mm below every T-nut), when neither `ZEKREET_LED_MAP` nor `ZEKREET_REPO` is set. `ZEKREET_LED_MAP` picks a map by path; `ZEKREET_REPO` alone picks `project/board/set01-v8-led-drill-map.csv` in that folder | — |

## Making the files

The `out/` files are not stored in the repo. Make them from the repo's top folder with `python3 cad/zekreet_frame_rev3.py`. It takes under a second and needs no extra packages.

**LED holes:** with the default (app) map, these DXFs put every LED hole 85 mm below its T-nut, as the v10 LED install guide says. If you set `ZEKREET_LED_MAP` or `ZEKREET_REPO`, check the map you picked before drilling. The older spray-wall carpenter drawings (`spray-wall/generator/carpenter.py` and the `Zekreet-Board-Carpenter-Drawings-AR.pdf`) still show the v8 drops (40 to 115 mm). Don't mix the two: drill LED holes from these DXFs or the v10 guide.

## Axes and units

Units are millimetres.
- **X:** across the board. 0 is the panel's left edge seen from the front.
- **Y:** forward, toward the climber. 0 is the hinge axis.
- **Z:** up. 0 is the underside of the rails; the floor is at −10, under the rubber pads.

The hinge axis runs along X at Y = 0, Z = 310.

## Rev 3 sections

| Part | Section |
| --- | --- |
| Floor rails | RHS 150×100×4 |
| Rear posts, rear diagonals, rear cross beam | SHS 60×60×3 |
| Strut outer tube | SHS 50×50×3 |
| Strut inner tube | SHS 40×40×3 |
| Hinge beam | RHS 100×100×5 (unchanged) |
| Strongback | RHS 120×60×4 (unchanged) |

Steel in the model comes to about 330 kg. Bolts, angle cleats and the backup chains are not modelled, so the order is closer to 340 kg.

## Rev 3 details shown in the model

- **Struts:** each strut connects in single shear. A 10 mm tongue plate is welded to the tube, beside a 10 mm lug, with a 2 mm gap and an M16 grade 8.8 pin at each end. The lug is on the post at the bottom end and on the strongback end plate at the top end. A Ø16 drop pin with an R-clip goes through the angle hole.
- **Plywood:** the bottom sheets are notched 160 × 16 mm around each hinge knuckle.
- **Hinge clearance:** the fixed hinge leaves stop at Z = 300, which keeps 2 mm clear of the panel's leaves through the full 0–40° swing. This is checked in steps of 1°.

## Not modelled

- Holds, T-nuts, LEDs and wiring (the hole positions are in the DXFs)
- Fasteners and angle cleats
- Welds
- The backup chains and the chain block

## Before anything is cut

The steel sizes come from the wall's own load cases in `design.py`. The design overload is two 100 kg climbers falling from the top holds at 40°. A local structural engineer or the welder must confirm the sizes before fabrication. This is a planning model, not a certified design.
