# 3D Printing Plan — Spray Wall Holds

Sep 21, 2026 · @Mohammed Alhorr

Print climbing holds in ASA, solid, with a steel washer under every bolt head, and load-test each one before it goes on the wall. The first batch is 121 pieces (about 15 kg of filament, 400 to 450 printer hours at 0.2 mm layers; the designer's own Tension profile runs 0.12 mm and would roughly double that); a second batch follows only after a month of climbing shows what the wall is missing. This plan works the same whether a print shop does it or the owner prints at home on an enclosed printer such as a Bambu Lab P1S, which the Tension set ships a profile for. The holds go on an outdoor board in Doha in full sun, so material choice is not negotiable: ASA only, light colours only.

## Files

The owner supplies all files. Do not source them elsewhere; the Tension set is licensed for personal use only. The tables below are the full target of about 190 holds. The Deliveries section at the end says which of them are in batch 1.

| Set | Source | What it contains |
| --- | --- | --- |
| [Tension Board 1 Hold Set - Unofficial](https://makerworld.com/en/models/1891908-tension-board-1-hold-set-unofficial) by Jeremy Till | MakerWorld 1891908 | 31 named files, all screw-on. Ships with the designer's ASA fuzzy-skin profile, which is the starting point |
| [The Full Send Set](https://www.printables.com/model/701175-the-full-send-set-100-climbing-holds) by Tijmen Spier | Printables 701175 | 108 files in 12 folders. Some bolt-on with a prepared M10 washer pocket, some screw-on |
| [Simple Crimp Rock Climbing Hold](https://www.printables.com/model/652477-simple-crimp-rock-climbing-hold) by BMO\_FUSE | Printables 652477 | One bolt-on crimp |

Mirrored means the model is flipped in the slicer before printing, so a left-hand and a right-hand version exist. Screw sizes are the designer's: #8 is a 4 mm wood screw, #10 is 5 mm.

## Tension Board 1 set, 76 pieces

| File | Screw | Print | Of which mirrored |
| --- | --- | --- | --- |
| 30S | #8 | 3 | 0 |
| 30M | #8 | 3 | 0 |
| 30L | #8 | 2 | 0 |
| FLTS | #8 | 3 | 0 |
| FLTM | #8 | 2 | 0 |
| IF | #8 | 3 | 0 |
| SF | #8 | 3 | 0 |
| LCS | #8 | 3 | 0 |
| LCM | #8 | 3 | 0 |
| LCD | #8 | 2 | 0 |
| RES | #8 | 3 | 0 |
| REM | #8 | 3 | 0 |
| REL | #8 | 2 | 0 |
| SCC | #8 | 3 | 0 |
| SCV | #8 | 3 | 0 |
| SHPW | #8 | 2 | 1 |
| SHPN | #8 | 2 | 1 |
| SHPE | #8 | 2 | 1 |
| STP | #8 | 2 | 0 |
| 4 | #10 | 3 | 0 |
| 5 | #10 | 3 | 0 |
| 5I | #10 | 2 | 0 |
| 5J | #10 | 2 | 0 |
| 6 | #10 | 2 | 0 |
| TPMI | #10 | 2 | 0 |
| BPS | #10 | 2 | 1 |
| BPL | #10 | 2 | 1 |
| FBS | #10 | 3 | 0 |
| FBM | #10 | 3 | 0 |
| FBL | #10 | 2 | 0 |
| FBXL | #10 | 1 | 0 |

The finger buckets (FBS to FBXL) need a light sanding of the grip surface after printing.

## Full Send Set and extras, 114 pieces plus 12 shims

Counts are per folder. Spread each folder's count across its files as evenly as possible, favouring the smaller and less positive shapes in each folder.

| Source | Folder or file | Files in folder | Print | Of which mirrored |
| --- | --- | --- | --- | --- |
| Full Send | Feetisch | 11 | 40 | 12 |
| Full Send | Textbook textures | 14 | 16 | 0 |
| Full Send | Fingerjugs | 13 | 12 | 3 |
| Full Send | Simple pinch | 13 | 10 | 5 |
| Full Send | 4-plus moons | 8 | 8 | 0 |
| Full Send | Oval pinch | 5 | 6 | 3 |
| Full Send | Saturnus | 5 | 6 | 0, but tilt each copy 10 to 30 deg in the slicer so no two are the same |
| Full Send | Assorted extras | 14 | 6 | 0 |
| Full Send | Lobsterclaws, Axeheads, Balls on the wall | 21 | 8 total | 0 |
| Full Send | Shims | 4 | 12 | 0 |
| BMO\_FUSE | Simple Crimp | 1 | 10 | 0 |

Spares: 8 extra Tension edges (any of 30S, LCS, RES, SCC) and 7 extra Feetisch. Total delivery: 205 pieces.

## Material and slicer settings

ASA, not PLA and not PETG. A hold on this wall reaches 60 to 70 deg C in summer sun; PLA softens from about 55 deg C and PETG from about 75 deg C. ASA stays rigid past 95 deg C and does not fade in UV.

| Setting | Value |
| --- | --- |
| Material | ASA. Colours: white for feet, yellow for edges and crimps, light blue for slopers and textures, orange for pinches, jugs and moons. No black, no dark grey |
| Nozzle | 0.4 mm; 0.6 mm allowed for jugs and feet |
| Layer height | 0.2 mm |
| Walls | 6 (2.4 mm at 0.4 mm nozzle) |
| Top and bottom layers | 6 |
| Infill | 40% gyroid for hand holds, 30% for feet, 50% for any hold with a lip thinner than 15 mm |
| Orientation | Flat back on the bed, exactly as supplied. Never reorient to save supports |
| Supports | None on the grip surface. Tree supports only where a hold cannot stand otherwise |
| Fuzzy skin | On the grip surface for Tension holds, textures, pinches and jugs: thickness 0.3 mm, density 6 per mm. Off for feet and crimps |
| Enclosure | Required. Bed 100 deg C, nozzle 250 to 260 deg C, chamber closed |
| Filament drying | Dry every spool before use; wet ASA prints weak and stringy |

Bolt holes: Full Send files with a prepared bolt hole expect a pause at the layer where the washer pocket closes, so an M10 washer is dropped in and printed over. Do that on every one. For bolt-on files without a pocket, drill an 11 mm hole and counterbore 30 mm wide by 8 mm deep for a washer.

Screw-on holds: two screw holes on every foothold, three on anything a hand will use. If a file has only one, drill a second at 4.5 mm.

## Hardware to deliver with the holds

| Item | Spec | Qty |
| --- | --- | --- |
| Bolts | M10 x 50 mm socket cap, stainless A2 | 40 |
| Bolts | M10 x 60 mm socket cap, stainless A2 | 30 |
| Bolts | M10 x 70 mm socket cap, stainless A2 | 10 |
| Washers | M10, 30 mm outside diameter, stainless | 80 |
| Wood screws, #8 | 4 x 40 mm, stainless A2, countersunk, pozidriv | 250 |
| Wood screws, #10 | 5 x 45 mm, stainless A2, countersunk, pozidriv | 200 |
| Wood screws, #10 long | 5 x 60 mm, stainless A2, for holds thicker than 25 mm at the screw hole (finger buckets, big pinches) | 60 |
| Hex key | 8 mm, T-handle | 2 |
| Driver bits | PZ2 and PZ3, impact rated | 4 |

Screw length rule: the hold's thickness at the screw hole plus at least 15 mm into the 18 mm plywood, and never long enough to come out the back.

## Testing before delivery

Every hold is load-tested at the print shop. Untested holds are not accepted.

1. Fix the hold to a scrap of 18 mm plywood clamped to a bench, using the real bolt and washer, or the real screws for screw-on holds.
2. Hang 100 kg from a hand hold for 30 seconds: a bar with plates, or a loaded bag. Press 60 kg on the top edge of a foothold.
3. Inspect for cracks, especially around the bolt or screw holes and on any thin lip. Any crack, creak or visible bending: discard and reprint that file with 8 walls.
4. Mark each tested hold with a small paint dot on the back.

## Deliveries

| Batch | Pieces | When | Content |
| --- | --- | --- | --- |
| 1 | 121 | Week 5 | Tension: 2 of every file except FBXL (60). Full Send: 30 Feetisch (8 mirrored), 8 Textbook textures, 6 Fingerjugs (2 mirrored), 5 jugs from the Lobsterclaws, Axeheads or Balls folders, and all 12 Shims. |
| 2 | To be decided | After a month of climbing | The owner sends a short list drawn from the remaining counts in the tables above, typically 40 to 70 pieces plus spares, based on which holds the wall is short of. |

Pack each batch by file name in labelled bags, hardware separate, with a printed count sheet. If printing at home, keep the same bag-and-count discipline; placement day goes much faster.
