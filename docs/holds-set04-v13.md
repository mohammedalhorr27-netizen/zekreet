# Zekreet Board hold Set 04 (v13), 2 Dec 2026

**Status:** this replaces Set 03 (v12) as the current hold set. It is in the app since app 2.6 (merged 13 Dec 2026), with 1000 built-in problems from 0 to 40°. When this note was written nothing had been printed yet. Print and test the 13-hold pilot in `PILOT.md` before the rest.

**Where the files are:** GitHub `mohammedalhorr27-netizen/zekreet`, folder `holds-v13/` (commit 3028368).
- **Print files:** STL and 3MF, one per hold. Right twins are already mirrored.
- **Data:**
  - `holds.csv`: grip, grade, size, weight, fixing, screws and check results for each hold.
  - `layout.csv`: T-nut or screw position and turn for every hold.
  - `report/Z4-###.json`: every check for each hold.
- **Pictures:** one sheet per type with twins side by side, plus `layout-board.png`.
- **`generator/`:** the code. `run_all.sh` rebuilds the set.
- **Docs:**
  - `README.md`: print groups, recipes, hardware, mounting and checks.
  - `REVIEW.md`: Set 03's weak points, the advantages kept, and 12 departures from the report.
  - `PILOT.md` and `pilot/`: the pilot holds, floor-ladder discs and material bars.

## Why a new set
Mohammed asked to study MoonBoard, Kilter and Tension, then build a set that fixes our disadvantages without losing our advantages. The rules come from the research report "Zekreet Board Set 04: Design Rules Learned from MoonBoard, Kilter and Tension" (2 Dec 2026).

**Learned from the commercial boards:**
- one frozen set, every hold in a fixed place and turn
- a mirrored layout
- density of about 25 holds per m²
- screw-on small holds and feet
- rounder lips (Tension's 1/8-inch rule)
- grades from climbers' votes, with benchmarks

**Kept from Set 03:**
- every file unique and themed
- rounded, crease-checked grips and no pockets
- EN trap and point checks
- the same stress limits
- no spinning, no supports
- ASA for outdoor heat
- envelopes clear of neighbouring T-nuts
- laser-friendly tops

## The set
- **264 holds**, in four themes: Calligraphy, Desert Rose, Doha Skyline, Zekreet Limestone.
  - **Bolt-on:** 96 mirrored pairs (same grip, different skin) and 8 symmetric centre holds on column G.
  - **Screw-on, no T-nut:** 12 micro crimps, 40 foot chips, 12 smear pads.
- **Types:** 14 jugs, 28 mini jugs, 8 finish jugs, 34 edges, 16 underclings, 10 rails, 34 crimps, 12 micro crimps, 8 finger edges, 30 pinches, 18 slopers, 40 foot chips, 12 smear pads.
- **Grades at 0°** (estimated from the shapes): 52 easy / 60 V2 / 66 V3 / 34 V4–V5, plus 52 feet.
- **Layout:**
  - 25 hand holds per m² on the 200 mm grid, mirrored about column G.
  - A foot zone in the bottom 0.45 m, and 8 matchable finish jugs on row 19.
  - No footprint clashes, and 244 T-nuts left free.

## What changed from Set 03
- **Fixing:**
  - Bolt-on holds use one or two 6 mm pins that carry the EN rotation torque alone: 117 holds have one pin, 83 have two.
  - The DIN 9021 washer presses into an open Ø31 counterbore with three crush ribs, so there are no print pauses.
  - Screw-on holds use two 5 mm screws, with at most 1.6 kN pull-out per screw at 2.4 kN.
  - 411 screws in all (Set 03: 532 for 180 holds).
- **Grips:**
  - Lips are at least 3.2 mm round, by type 3.3–6 mm (Set 03: 1.5 mm).
  - Back corners are at least max(3 mm, depth/4).
  - Depth is the *effective* depth, measured from where the lip's round starts.
- **Stress check:** the across-layer stress is multiplied by a mesh factor of 1.10–1.25 (by corner radius) before the 7 MPa limit, so Set 03's known under-read is covered.
- **Labels:** the hold number and an up arrow are engraved in every base.

## Checks every hold passed (all 264)
- **Strength at 2.4 kN, mesh factor applied:**
  - across the layers ≤ 7 MPa (worst 7.0)
  - nodal ≤ 10 MPa (worst 8.8)
  - von Mises ≤ 12 MPa (worst 11.8)
- **Preload alone:** tension ≤ 4 MPa (worst 4.0).
- **Estimated breaking load:** at least 7.2 kN (lowest 7.5, median 13.3).
- **EN insert force:** under 5 kN at 1.5 kN (worst 3.1).
- **Smoothness:** contact radius ≥ 3.2 mm with a 15 % measuring allowance (lowest 2.74). No crease over 20° where fingers go (worst 18°).
- **Also:** screw pull-out, rotation by pins alone, envelopes, traps and points, no supports.

## Trade-offs and open points
- **Weight:** 46 kg of ASA solid, about 1,700 printer-hours. Holds average 175 g (Set 03: 232 g), but there are 84 more of them. The light recipe (8 walls, 20 % gyroid, solid 40 mm core round the bolt) would be about 28 kg, but only if the pilot's light copies pass the break test. The report's gram targets for crimps and edges were not reached (122–155 g and 150–193 g): the M10 counterbore, pin reach and the stricter stress check need the body.
- **Foot chips** are checked with a foot's load (down along the wall and 30° to each side), not a hand's (down and 20° out). The pilot breaks one chip each way.
- **Twins:** every pair is in the same tier. Grades differ by at most 0.5 V at 40°. In 21 hand-hold pairs the right twin needed its own strength repair, and in three of those the grip itself changed slightly.
- **Grade drift:** 4 holds designed as V2 came out at V3.0–3.1 after their strength repairs.
- **Pinches** are all 66–70 mm wide; their difficulty comes from the faces (incut, thumb catch, lean-in up to 16°).
- **Floors:** the 10/12/15 mm floors under the washer need the floor-ladder coupon test. The fallback is 12/15/18 mm.
- **Rebuilding:** on an 8 GB machine a full build takes about 10–12 hours (two shards, then the L holds alone, then a retry pass).

## Next
1. Print and test the pilot (`PILOT.md`): 13 archetypes × 3 copies, floor-ladder discs, material bars.
2. ~~Put Set 04 into the app~~ Done in app 2.6 (13 Dec 2026): all 264 holds, 1000 built-in problems and 24 benchmarks. The app's copy of the set is in `app/tools/holds/set04/`.
