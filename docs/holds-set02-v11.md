# Zekreet Board hold Set 02 (v11), 30 Nov 2026, rebuilt 1 Dec 2026

**Status:** replaces v10 as the current hold set. Nothing has been printed or physically tested yet.

**Where the files are:** GitHub `mohammedalhorr27-netizen/zekreet`, folder `holds-v11/`:
- STL and 3MF files
- `holds.csv`
- pictures
- `report/Z###.json`, the checks for each hold
- `generator/`, the code that makes the holds
- `README.md`, with print settings, hardware and the physical test protocol
- `REVIEW.md`, on why v6, v8 and v10 fell short, and why the first v11 files felt sharp

## Rebuild on 1 Dec 2026
Mohammed found some lips sharp under the fingers and did not like the pocket-style holds. The fixes:
- **Why the first files felt sharp:** the export cut the triangle count, so a 2–4 mm lip became 2 or 3 flat faces with creases of up to 160°. The design was round; the files were not.
- **Rounder lips:** the lip radius is now 0.2 × depth, 3–8 mm (it was 0.12 × depth, 2–6 mm).
- **Mesh:** a 0.3 mm surface and curve-preserving triangle reduction. The sloping sides are smoothed too.
- **New crease check:** run on the exported STL. Where fingers go, neighbouring triangles may differ by at most 20°. The largest in the set is 17°.
- **No pockets:** they were replaced by 10 open finger edges, 4 two-finger (40–42 mm between the walls) and 6 three-finger (56–58 mm). A rounded wall at each end of the ledge limits the finger count. There is no roof and nothing to get stuck in.

## What it is
- **The set:** 180 holds, all different.
  - Types: 20 jugs, 30 mini jugs, 28 edges, 12 crimps, 5 micro crimps, 22 pinches, 14 slopers, 10 finger edges, 27 feet and 12 smear pads.
  - Themes: Calligraphy, Desert Rose, Doha Skyline and Zekreet Limestone, mixed through every type.
- **Fixing:** every hold bolts to an M10 T-nut.
  - Bolt: M10 ISO 4762 8.8, length per hold.
  - Washer: DIN 9021, 30 mm, in a 32 mm counterbore.
  - Floor under the washer: 15 mm (XS/S), 20 mm (M) or 25 mm (L) of solid plastic.
  - Torque: 12 Nm (XS/S) or 15 Nm (M/L), never more than 15.
  - Anti-spin: 1–2 countersunk wood screws, 5 × 25 mm.
- **Grades at 0° (estimated):** 26 V0, 57 V1, 30 V2, 20 V3, 7 V4 and 1 V5 among the 141 hand holds. The steeper angles add about 3–5 grades. Climbers' votes in the app should calibrate these.

## Checks every hold passed
The rules are in `generator/rules.py`, taken from the research report "Zekreet Board v11 Hold Set" (30 Nov 2026).

- **Grip shape:** depth from the report's tables, measured on the finished shape.
- **Roundness:** contact radius at least 1.5 mm where fingers load (10 % measurement allowance; lowest measured 1.48 mm, on Z109), and no crease over 20° in the STL.
- **No hazards:** no finger-trap gaps 8–25 mm wide, and no points.
- **Printing:** no overhang steeper than 60° over more than 100 mm², so no supports are needed.
- **Load tests:**
  - EN 12572-3 insert force under 5 kN at 1.5 kN. The worst hold needs 4.3 kN.
  - EN rotation test carried by friction plus screws.
- **Finite-element model:** solid ASA, 2.4 kN on each grip area in each pull direction, with the bolt preload clamping the base. On a finger edge, one finger's width of ledge takes the whole sidepull.
  - Worst von Mises stress: 15.0 MPa, against a limit of 15.
  - Worst stress across the print layers: 9.6 MPa, against a limit of 10.
  - Estimated breaking load: at least 5.9 kN, median 12.9 kN.

## Trade-offs to know
- **Weight:** about 51 kg of ASA printed solid, or about 42 kg with 50 % infill on the M/L holds.
- **Size:** holds are 91–212 mm across. The jugs and slopers are the biggest.
- **Incut on the smallest ledges:** with lips of at least R3 and a round back corner, the micro crimps measure as rounded channels (−21° to +3°) instead of the 5–10° incut designed. Some crimps and 2-finger edges measure a few degrees less incut than designed. If they feel too slopey, tighten the back corner; don't sharpen the lip.
- The 30 mm washer and the 15–25 mm floor are what make the bodies big. A smaller set would need a different bolt seat, such as a bonded steel washer, tested first.

## Next
1. **Physical test:** print one hold of each family and run the protocol in `README.md` (2.4 kN for 1 minute, torque and heat creep, rotation, friction).
2. **The app still uses Set 01.** Set 02 needs its hold data, a layout on the 463 T-nuts, and new problems.
