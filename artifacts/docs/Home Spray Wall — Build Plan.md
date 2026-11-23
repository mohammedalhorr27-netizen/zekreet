# Home Spray Wall — Build Plan

Sep 21, 2026 · @Mohammed Alhorr

## Overview

**Superseded.** This combined draft describes the original vertical design with sandbag ballast. The current plan is a 15 degree overhang with concrete-block ballast on a frame-mounted platform, split into three separate docs: خطة النجارة (carpenter, Arabic), 3D Printing Plan, and Spray Wall — Owner's Plan. Do not hand this one to anyone.

The courtyard is in full sun, so every material choice below is about heat and UV: marine plywood, exterior paint, stainless fasteners, ASA plastic for the holds.

| Person | Delivers | Section |
| --- | --- | --- |
| Carpenter | Frame, board, T-nut grid, ballast box, base beams, finishing, assembly on site | Carpenter plan |
| 3D printing shop | About 190 holds in ASA, tested, with bolts, screws and washers | 3D printing plan |
| You | Hold placement, BoulderBot setup, crash pads | Hold placement plan |

Build order: carpenter first (2 to 3 weeks), holds printed in parallel (6 to 8 weeks for the full set), then a placement day once the first 90 holds are ready.

## Carpenter plan

Build a rigid L-shaped frame (vertical studs plus base beams running forward), skin it with 18 mm marine plywood drilled for 168 M10 T-nuts, and build a ballast box behind it. Everything bolts together on site; no fixings into the house wall or floor.

### Shopping list

| Item | Spec | Qty |
| --- | --- | --- |
| Marine plywood | 18 mm, BS 1088, 2440 x 1220 mm | 3 sheets |
| Framing timber | 38 x 89 mm (2x4), pressure treated, straight | 16 lengths of 3.0 m |
| T-nuts | M10, 4-prong, zinc plated | 180 (168 used, spares) |
| Framing screws | 5 x 80 mm, stainless A2 or coated exterior | 150 |
| Sheet screws | 4.5 x 50 mm, stainless A2, countersunk | 200 |
| Steel angle brackets | 90 x 90 x 65 mm, galvanised, heavy gauge | 12 |
| Coach bolts | M10 x 120 mm, hot-dip galvanised, with nuts and washers | 12 |
| Rubber pads | 10 mm rubber sheet or anti-vibration mat | 1 m2 |
| Exterior wood glue | PU, waterproof (D4) | 1 bottle |
| Epoxy | Two-part, 5 minute | 2 tubes |
| Primer | Exterior wood primer | 2.5 L |
| Paint | Exterior acrylic, matt, light colour (white or sand) | 5 L |
| Sand | Dry sand in 25 kg bags | 12 bags (300 kg) |
| Heavy-duty bags | Woven PP sandbags | 15 |

### Cut list

| Part | From | Size (mm) | Qty |
| --- | --- | --- | --- |
| Board panel | Ply sheet 1, 2 | 2440 x 1220, uncut | 2 |
| Top band | Ply sheet 3 | 2440 x 400 | 1 |
| Ballast box front and back | Ply sheet 3 offcut | 2440 x 400 | 2 (one from offcut, one from a 4th sheet if short) |
| Gussets | Ply offcut | 400 x 400 triangles | 10 |
| Studs | 2x4 | 2840 | 5 |
| Top plate and bottom plate | 2x4 | 2440 | 2 |
| Mid noggings | 2x4 | 572 (fits between studs) | 8 |
| Base beams | 2x4, laid flat | 1400 | 3 |
| Knee braces | 2x4 | 600, ends cut at 45 deg | 3 |
| Wall bumper blocks | 2x4 | 300 | 3 |
| Ballast box ends and ribs | 2x4 | 300 | 8 |

The top band brings the board to 2840 mm. Its seam sits on a nogging at 2440 mm height.

### Frame layout

Studs at 610 mm centres: 5 studs, at 0, 610, 1220, 1830 and 2440 mm measured to the outer face of the end studs. Each 1220 mm sheet edge lands on a stud centre. Noggings between studs at 1200 mm and 2440 mm height. Top plate at 2840 mm, bottom plate on the floor.

```mermaid
flowchart LR
    A[Wall] -->|300 mm gap, ballast box| B[Studs x5, 2840 tall]
    B -->|18 mm ply screwed at 150 mm spacing| C[Climbing face]
    B -->|steel angles + gussets| D[Base beams x3, 1400 forward]
    D -->|rubber pads| E[Tile floor]
    B -->|knee brace at 600 mm| D
```

Base beams bolt to the bottom of studs 1, 3 and 5 (the two ends and the middle). This joint carries the whole tipping load, so it must be a moment connection: two 18 mm plywood gussets glued and screwed on both faces, plus a steel angle bracket on each side, plus a knee brace from 600 mm up the stud down to the base beam behind the board. Base beams run 1400 mm forward from the face of the board and lie flat on 10 mm rubber pads. They sit under the crash pads.

Wall bumper blocks: three 300 mm 2x4 offcuts screwed to the back of the top plate, ends faced with 10 mm rubber. These press on the wall and are the only contact with the house.

### T-nut grid

168 holes on a straight 200 mm grid, 12 columns x 14 rows. Drill from the front through the finished, painted sheet, before mounting.

| Setting | Value |
| --- | --- |
| Hole diameter | 12 mm |
| Columns (x from left edge) | 100, 300, 500, 700, 900, 1100, 1300, 1500, 1700, 1900, 2100, 2300 mm |
| Rows (y from bottom edge) | 150, 350, 550, 750, 950, 1150, 1350, 1550, 1750, 1950, 2150, 2350, 2550, 2750 mm |
| Stud clearance | Every column is at least 60 mm from any stud face |
| Front chamfer | 2 mm, so bolts find the thread |

T-nuts go in from the back with a hammer, a drop of 5 minute epoxy under each flange. Then run an M10 bolt through every one to confirm it threads. Any that spin get replaced before the sheet goes up.

Sheet screws must not fall on a T-nut: screw lines run down the stud centrelines, which are never closer than 60 mm to a hole column.

### Ballast box

A plywood trough 2440 long x 300 deep x 400 high, in the gap between the studs and the wall. Frame it with 2x4 ends and ribs every 610 mm, ply front and back, no lid needed. It is screwed to the studs, so it also acts as a horizontal spine. Fill with 12 sandbags after the frame is standing and plumb.

### Finishing

Order matters: sand, prime, paint, then drill, then T-nuts, then mount.

1. Sand faces and edges to 120 grit. Round the top edge of the board with a router or sandpaper.
2. Primer on both faces and all four edges. Edges get a second primer coat.
3. Two coats exterior acrylic, matt, light colour. Dark paint makes the board too hot to touch by mid-morning.
4. Drill the grid through the paint, chamfer, clean the dust, then fit T-nuts.
5. All timber: two coats of the same paint or exterior wood stain, including cut ends.

### Assembly on site

1. Clear the area: AC units, play frame and bench moved. Check the floor is level across 2.5 m; shim under base beams with rubber if not.
2. Build the stud frame flat on the ground with plates and noggings. Fit gussets, angles and base beams while flat.
3. Stand the frame 300 mm off the wall, bumpers touching. Check plumb with a level.
4. Build and fill the ballast box. Only now is the frame safe to lean on.
5. Screw sheets to studs, bottom sheet edge 20 mm above the floor. Screws every 150 mm on every stud and nogging.
6. Fit the top band, then paint over screw heads.
7. Load test: with no holds, pull outward on the top plate with a rope as hard as two people can. Nothing should lift or slide.

## 3D printing plan

Print about 190 holds in ASA, solid (not shell-and-resin), with a steel washer under every bolt head, and load-test each one before it goes on the wall. Budget roughly 25 kg of filament and 600 printer hours. Two sets do most of the work: the Tension Board 1 recreation for edges, crimps, pinches and buckets, and the Full Send Set for slopers, feet, jugs and shims.

### Files to buy and download

| Set | Where | Cost | What it gives you |
| --- | --- | --- | --- |
| [Tension Board 1 Hold Set - Unofficial](https://makerworld.com/en/models/1891908-tension-board-1-hold-set-unofficial) by Jeremy Till | MakerWorld, model 1891908 | Free | 31 named files: edges, crimps, shallow pinches, finger buckets, big pinches. All screw-on with 4 mm or 5 mm wood screws. Ships with an ASA fuzzy-skin print profile. Main set for hands |
| [The Full Send Set](https://www.printables.com/model/701175-the-full-send-set-100-climbing-holds) by Tijmen Spier | Printables, model 701175 | 10 USD | 108 files in 12 folders. Use it for feet, slopers, moons, jugs and the shims. Designed for a 55 deg overhang, so skip most of its jug folders |
| [Simple Crimp Rock Climbing Hold](https://www.printables.com/model/652477-simple-crimp-rock-climbing-hold) by BMO\_FUSE | Printables, model 652477 | Free | One bolt-on crimp designed for vertical walls |

The Tension set is licensed for personal use only: download it under your own MakerWorld account and hand the files to the print shop, rather than having the shop source it. Its designer notes that the shallow pinches (SHPW, SHPN, SHPE) are more incut than the originals and that the finger buckets may need a light sanding after printing.

### Print counts

The Tension set is listed file by file. The Full Send counts are per folder because Printables hides the filenames until purchase; once bought, they get refined file by file. Mirrored means a copy printed with the model flipped in the slicer, so left-hand and right-hand versions exist. Screw sizes are the designer's: #8 means a 4 mm wood screw, #10 means 5 mm.

### Tension Board 1 set, 76 pieces

| File | Screw | Print | Mirrored | Notes |
| --- | --- | --- | --- | --- |
| 30S | #8 | 3 | 0 | Small edge |
| 30M | #8 | 3 | 0 | Medium edge |
| 30L | #8 | 2 | 0 | Large edge |
| FLTS | #8 | 3 | 0 | Flat edge, small |
| FLTM | #8 | 2 | 0 | Flat edge, medium |
| IF | #8 | 3 | 0 | Incut finger edge |
| SF | #8 | 3 | 0 | Sloping finger edge |
| LCS | #8 | 3 | 0 | Low-profile crimp, small |
| LCM | #8 | 3 | 0 | Low-profile crimp, medium |
| LCD | #8 | 2 | 0 | Low-profile crimp, deep |
| RES | #8 | 3 | 0 | Round edge, small |
| REM | #8 | 3 | 0 | Round edge, medium |
| REL | #8 | 2 | 0 | Round edge, large |
| SCC | #8 | 3 | 0 | Sloping crimp |
| SCV | #8 | 3 | 0 | Sloping crimp, variant |
| SHPW | #8 | 2 | 1 of 2 | Shallow pinch, wide |
| SHPN | #8 | 2 | 1 of 2 | Shallow pinch, narrow |
| SHPE | #8 | 2 | 1 of 2 | Shallow pinch |
| STP | #8 | 2 | 0 | Small hold, check shape on download |
| 4 | #10 | 3 | 0 | Numbered edge series, smallest |
| 5 | #10 | 3 | 0 | Numbered edge series |
| 5I | #10 | 2 | 0 | Incut variant of 5 |
| 5J | #10 | 2 | 0 | Jug variant of 5 |
| 6 | #10 | 2 | 0 | Numbered edge series, largest |
| TPMI | #10 | 2 | 0 | Pinch, medium incut |
| BPS | #10 | 2 | 1 of 2 | Big pinch, small |
| BPL | #10 | 2 | 1 of 2 | Big pinch, large |
| FBS | #10 | 3 | 0 | Finger bucket, small |
| FBM | #10 | 3 | 0 | Finger bucket, medium |
| FBL | #10 | 2 | 0 | Finger bucket, large |
| FBXL | #10 | 1 | 0 | Finger bucket, extra large |

The descriptions are read from the file codes; confirm each against the photos on the model page when downloading.

### Full Send Set and extras, 114 pieces plus 12 shims

| Source | Folder or file | Files | Print | Mirrored copies | Role on a vertical wall |
| --- | --- | --- | --- | --- | --- |
| Full Send | Feetisch | 11 | 40 | 12 of the 40 | Footholds, screw-on |
| Full Send | Textbook textures | 14 | 16 | 0 | Slopers and textured edges |
| Full Send | Fingerjugs | 13 | 12 | 3 | Moderate hand holds, start holds |
| Full Send | Simple pinch | 13 | 10 | 5 | Pinches, mounted as sidepulls too |
| Full Send | 4-plus moons | 8 | 8 | 0 | Crescent edges, rotate for direction |
| Full Send | Oval pinch | 5 | 6 | 3 | Pinches |
| Full Send | Saturnus | 5 | 6 | 0 | Full models, tilt each 10 to 30 deg in the slicer for different difficulties |
| Full Send | Assorted extras | 14 | 6 | 0 | Variety |
| Full Send | Lobsterclaws, Axeheads, Balls on the wall | 21 | 8 total | 0 | Jugs for warm-up and starts, no more than 8 |
| Full Send | Shims | 4 | 12 | 0 | Wedges under holds to tilt them downward and make them harder |
| BMO\_FUSE | Simple Crimp | 1 | 10 | 0 | Bolt-on crimps |
|  | Total both sets |  | 202 |  | 190 holds plus 12 shims |

Add 15 spares on top: 8 Tension edges (any of 30S, LCS, RES, SCC) and 7 Feetisch, which are the holds that wear out first.

### Material and slicer settings

ASA, not PLA. The board is in direct Doha sun; a hold surface reaches 60 to 70 deg C in summer, and PLA softens from about 55 deg C. ASA stays rigid past 95 deg C and does not fade in UV.

| Setting | Value |
| --- | --- |
| Material | ASA, light colours (white, yellow, light blue, orange). No black or dark grey |
| Nozzle | 0.4 mm, or 0.6 mm for jugs and feet to save time |
| Layer height | 0.2 mm |
| Walls | 6 (2.4 mm) |
| Top and bottom layers | 6 |
| Infill | 40% gyroid for hand holds, 30% for feet, 50% for anything with a thin lip |
| Orientation | Flat back on the bed, exactly as the files are supplied |
| Supports | None on the grip surface; tree supports only if a hold cannot stand without them |
| Texture | Fuzzy skin on the grip surface: thickness 0.3 mm, density 6 per mm. Off for feet and crimps |
| Enclosure | Required for ASA. Bed 100 deg C, nozzle 250 to 260 deg C |
| Drying | Dry the filament before printing; ASA absorbs moisture and prints weak when wet |

Bolt holes: the Full Send files with a prepared bolt hole expect a pause at the end of the hole so an M10 washer can be dropped in and printed over. Do that. For files without a bolt hole, drill an 11 mm hole and counterbore 30 mm wide by 8 mm deep for a washer.

Screw-on holds (all of Feetisch and some extras) get 2 screw holes, 3 for anything a hand will use.

### Hardware for the holds

| Item | Spec | Qty |
| --- | --- | --- |
| Bolts | M10 x 50 mm socket cap, stainless A2 | 40 |
| Bolts | M10 x 60 mm socket cap, stainless A2 | 30 |
| Bolts | M10 x 70 mm socket cap, stainless A2 | 10 |
| Washers | M10, 30 mm outside diameter, stainless | 80 |
| Wood screws, #8 | 4 x 40 mm, stainless A2, countersunk | 250 |
| Wood screws, #10 | 5 x 45 mm, stainless A2, countersunk | 250 |
| Hex key | 8 mm, T-handle | 2 |
| Driver bits | PZ2 and PZ3, impact rated | 4 |

### Testing before the wall

Every hold gets tested by the printing shop, not by the climber on the wall.

1. Bolt the hold to a scrap of 18 mm plywood clamped to a bench, using the real bolt and washer.
2. Hang a 100 kg load from it for 30 seconds: a bar with plates, or a loaded bag. Feet get 60 kg pressed on the top edge.
3. Inspect for cracks, especially around the bolt boss and on any thin lip. Any crack, creak or visible deflection: discard and reprint with 8 walls.
4. Mark tested holds with a small paint dot on the back.

### Phases

| Phase | Holds | Weeks | Content |
| --- | --- | --- | --- |
| 1 | 100 | 1 to 5 | Tension: 2 of every file except FBXL (60). Full Send: 25 feet, 6 textures, 4 fingerjugs, 5 jugs, 12 shims. |
| 2 | 90 plus spares | 6 to 10 | Remaining Tension copies, remaining feet, textures, pinches, moons, Saturnus, extras, BMO crimps. |

## Hold placement plan

A dense, even spray with no pre-set routes, so BoulderBot can generate problems anywhere on the board. Holds are placed once and never moved; the app is told each hold's position and difficulty from a single straight-on photo.

### Grid coordinates

Columns A to L from the left (A = 100 mm, L = 2300 mm). Rows 1 to 14 from the bottom (1 = 150 mm, 14 = 2750 mm). A hold at G8 sits at x 1300 mm, y 1550 mm. Screw-on feet go anywhere between grid points and are recorded by the nearest grid point plus an offset, for example G8 + 100 mm right.

### Zones

| Zone | Rows | Height | Hands | Feet | Mix |
| --- | --- | --- | --- | --- | --- |
| Finish row | 13 to 14 | 2.35 to 2.84 m | 12 | 0 | Fingerjugs, moons, 3 jugs. A good hold at least every 40 cm |
| Crux zone | 7 to 12 | 1.25 to 2.35 m | 70 | 25 | Crimps, textures, pinches, Saturnus, 2 jugs. A third of the hand holds shimmed |
| Start zone | 3 to 6 | 0.45 to 1.25 m | 22 | 0 | Fingerjugs, 5 jugs, textures, pinches |
| Feet strip | 1 to 2 | 0 to 0.45 m | 0 | 25 | Small feet only, dense |

That is 104 hand holds and 50 feet, plus 12 spare grid points left empty in the crux zone for later additions.

### Rules

- Hand holds no closer than 12 cm edge to edge; feet no closer than 8 cm.
- Rotate every hold to a random angle before bolting. Aim for one third sidepulls, one sixth underclings, the rest down-pulling. On a vertical wall direction is what creates movement.
- No symmetry and no repeating patterns across the board.
- Shim 1 in 3 of the crux-zone hand holds so the same file becomes a harder hold.
- Jugs scattered, never clustered: 10 across the whole board gives a V2 warm-up from anywhere.
- Use the wood screw hole on every bolt-on hold as well, so nothing spins.

### Colour code

Colour means type, not difficulty. It makes the wall readable and gives BoulderBot's photo clean separation between holds.

| Colour | Type |
| --- | --- |
| White | Feet |
| Yellow | Crimps and edges |
| Light blue | Slopers and textures |
| Orange | Pinches, jugs and moons |

### BoulderBot setup

1. Photograph the board straight on, at mid-height, in flat morning light with no shadows. The app needs one flat wall in one image.
2. Enter height 2.84 m and angle 0 deg (vertical).
3. Tap every hold and rate its difficulty in the app. Rate honestly on this wall, not on how the hold would feel on an overhang.
4. Generate 10 problems at V3, climb them, and adjust any hold ratings that felt wrong. Repeat at V5. After two sessions the generator is calibrated to your wall.

### Crash pads

Two bouldering pads of at least 10 cm thickness, ideally 15 cm, laid with no gap, covering 2.5 m wide by 2 m deep from the base of the board. A third pad or a gym mat over the base beams so their edges are never exposed.
