# Zekreet Board hold Set 03 (v12), 2 Dec 2026

**Status:** replaced by Set 04 (v13) on 2 Dec 2026 (see `zekreet/docs/holds-set04-v13.md`). Before that it replaced Set 02 (v11). Nothing was printed.

**Where the files are:** GitHub `mohammedalhorr27-netizen/zekreet`, folder `holds-v12/` (commit 4706218).
- **Print files:** STL and 3MF.
- **Data:** `holds.csv`, plus `report/Z3-###.json` with every check for each hold.
- **Pictures:** one sheet per type.
- **`generator/`:** the code. `run_all.sh` rebuilds the set.
- **`README.md`:** print groups, pause heights, hardware, print settings and checks.
- **`REVIEW.md`:** Set 02's weak points, what changed, and where Set 03 departs from the report.
- **`PILOT.md` and `pilot/`:** the pilot holds and floor-ladder coupons.

## Why a new set
Mohammed asked for a final set that fixes Set 02's negatives without losing its strengths. The rules come from the research report "Zekreet Board Set 03: Fixing the Negatives of Set 02 (v11)" (1 Dec 2026).

**Kept from Set 02:**
- every hold unique, in four themes
- M10 T-nut plus anti-spin screws
- rounded, crease-checked grips
- no pockets
- EN 12572-3 checks and FEA
- no supports

## What changed
- **Bolt seat:** ISO 7380 M10 button head.
  - XS, S and M holds have a captive DIN 9021 washer in a 32 mm pocket.
  - The print pauses once per plate:
    - group A: 12.8 mm (10 mm floor)
    - group B: 14.8 mm (12 mm floor)
    - group C (jugs, big slopers): no pause, an open 32 mm counterbore and a 15 mm floor
  - Torque: 8 Nm (XS/S) or 10 Nm (M/L).
- **Spinning:** 2–4 countersunk 5 mm wood screws per hold, 25–40 mm long with 15 mm in the ply. The screws alone carry twice the EN rotation torque; bolt friction isn't counted.
- **Envelopes:** each hold stays within 55 mm (dense types) or 85 mm (mainline types) of its bolt, so neighbouring T-nuts stay usable.
- **Small edges:** elliptical lips, tight along the ledge and full down the face, designed at 1.8 mm or more minimum radius. At least 60 % of every ledge is flat, and incut is measured on the finished file.
- **Grades:** each hand hold is built to a target tier. Estimated result at 0°: 36 easy / 42 V2 / 38 V3 / 25 V4–V5, plus 27 feet and 12 smear pads.
- **Types:**
  - hands: 16 jugs, 20 mini jugs, 24 edges, 8 rails, 18 crimps, 6 micro crimps, 10 finger edges, 25 pinches, 14 slopers
  - feet: 27 foot holds, 12 smear pads
- **Finger traps:** the trap check models the installed bolt head. A head bore more than 14 mm deep opens to 26 mm.

## Checks every hold passed (all 180)
- **Strength at 2.4 kN:**
  - across the layers ≤ 7 MPa (p99.9; worst 7.0)
  - nodal-averaged across the layers ≤ 10 MPa (worst 6.2)
  - von Mises ≤ 12 MPa (worst 10.1)
- **Preload alone:** tension ≤ 4 MPa (worst 3.8).
- **Estimated breaking load:** at least 7.2 kN (lowest 8.8, median 14.6).
- **EN insert force:** under 5 kN at 1.5 kN (worst 3.3).
- **Smoothness:** contact radius ≥ 1.5 mm with a 10 % measuring allowance (lowest 1.35). No crease over 20° where fingers go.
- **No supports needed.**

## Trade-offs and open points
- **The stress model isn't fully converged at small back corners.** After the build, a mesh 1.6–2 times finer read 10–25 % more stress at the back of the ledge:
  - crimp Z3-081: 6.8 → 8.4 MPa
  - micro crimp Z3-090: 7.0 → 8.1 MPa
  - mini jug Z3-017: 6.9 → 7.6 MPa

  The most stressed small edges probably exceed the 7 MPa limit in reality, but stay under ASA's 11 MPa layer adhesion. Their breaking load on the finer mesh is still 8.8–9.7 kN. The pilot breaks the worst edge, micro crimp, crimp and pinch to settle it. (Set 04 applies a mesh factor for this.)
- **Weight:** 42 kg of ASA solid, or 30 kg with the README infill. That is only about a fifth lighter than Set 02 (the report hoped for two-thirds). The screws-only rotation rule and the stricter stress limits both need body. Holds are 76–151 mm across (Set 02: 91–212). Printing takes about 1,150 printer-hours.
- **Floors:** the 10/12/15 mm floors under the washer must pass the floor-ladder coupon test. If they fail, the fallback is 12/15/18 mm, a one-line change in `rules.py` and a rebuild.
- **Rebuilding:** on an 8 GB machine the generator runs one FEA solve at a time, and the jugs and big slopers alone. A full rebuild takes about 12 hours.
