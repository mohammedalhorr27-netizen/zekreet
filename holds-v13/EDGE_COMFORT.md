# Set 04 edge comfort pass

A tester found some Set 04 holds, the jugs most of all, too sharp on the outside: the outer edge presses on the
tendons when the hand wraps round the hold. This change rounds those edges on every hold, with one rule per hold
type, without redesigning any hold. Each hold keeps its shape, footprint, fixings, grip depth and grade.

## The rule set

Every outside edge of a hold is rounded to at least a set radius. The radius depends on the hold type and on the part
of the hold:

- **Grip zone (contact):** where the fingertips pull. It stays as sharp as the type needs, because a crimp or an edge
  is graded by its lip, but no sharper.
- **Wrap zone:** the rest of the hold, where the palm, the outer fingers and the thumb wrap round it. This is where the
  tester felt the tendons, so it gets the bigger radius.
- **Next to the wall and on thin details:** a smaller 2.5 mm radius, so the footprint stays and the towers, crystal
  tips, dots and finger-edge walls keep their look. The pass never takes more than 2.5 mm off a thin detail.

| Type | Grip zone radius (mm) | Wrap zone radius (mm) |
|---|---|---|
| jug | 8.0 | 8.0 |
| finish | 7.0 | 7.0 |
| minijug | 6.5 | 6.0 |
| rail | 5.0 | 6.0 |
| edge, undercling | 4.5 | 5.0 |
| fingeredge | 4.0 | 5.0 |
| pinch | 4.0 | 5.0 |
| crimp | 3.5 | 4.0 |
| micro | 3.3 | 4.0 |
| sloper | 10.0 | 6.0 |
| chip (foot) | 2.2 | 3.0 |
| smear (foot) | 2.0 | 3.0 |

A radius is a floor: an edge that is already rounder than it stays exactly as it was. The final check now fails any
hold whose outside edge is under 2.0 mm (`checks.verdict`, "edge comfort").

The numbers are ours. No standard gives a radius per hold type. They follow these findings:

- Fingertip pressure rises as the edge gets narrower (Bourne et al. 2011, J Appl Biomech 27(1):40-46,
  [doi:10.1123/jab.27.1.40](https://doi.org/10.1123/jab.27.1.40)). A rounder lip spreads the same load over more skin.
- In the crimp grip the A2 pulley carries about three times the fingertip force (Schweizer 2001, J Biomech 34:217-223,
  [doi:10.1016/s0021-9290(00)00184-6](https://doi.org/10.1016/s0021-9290(00)00184-6)), and up to 36 times more than in
  an open (slope) grip (Vigouroux et al. 2006, J Biomech 39(14):2583-2592,
  [doi:10.1016/j.jbiomech.2005.08.027](https://doi.org/10.1016/j.jbiomech.2005.08.027)). A hold whose shape forces a
  crimp where an open hand should do is a pulley risk.
- Maximum force rises with hold depth and depends on grip technique (Amca et al. 2012, J Sports Sci 30(7):669-677,
  [doi:10.1080/02640414.2012.658845](https://doi.org/10.1080/02640414.2012.658845)), so the pass keeps every grip
  depth.
- Lumbrical tears come from one-finger pockets (Schweizer 2003, J Hand Surg Br 28(2):187-189,
  [doi:10.1016/s0266-7681(02)00250-4](https://doi.org/10.1016/s0266-7681(02)00250-4)).
- Lattice Training built a rounded edge radius into their training edge for skin and tendon comfort
  ([MXedge, part 2](https://www.latticetraining.com/blog/how-lattice-training-developed-the-mxedge-part-2)).
- EN 12572-3 covers hold strength and fixing, not hand comfort.

## Checklist of common hand mistakes, and what Set 04 has

Checked on all 264 hold reports.

| Mistake | Set 04 | Action |
|---|---|---|
| Sharp outside edges where the hand wraps | 87 holds under 2.5 mm, worst 1.6 mm; limestone holds most (48 of 67), chips 39 of 40 | Fixed by this pass |
| Sharp grip lips that cut skin | Grip lips are 3.2 mm or rounder on hand holds, except some crimps (down to 2.8 mm), pinches (2.7) and underclings (3.0); foot chips 2.0 to 3.2. Creases at most 20 degrees | Floor added per type (crimp 3.5, pinch 4.0, undercling 4.5, chip 2.2) |
| Spikes or pointed parts | None found | None needed |
| Gaps that trap a finger (EN 12572-3) | None found | None needed |
| One-finger pockets (lumbrical risk) | No pockets in the set | None needed |
| Finger-edge slots that wedge or pinch fingers | 2 or 3 fingers, 40 to 42 or 56 to 58 mm (about 19 to 21 mm a finger), walls flared 30 degrees, wall edge radius 4 mm or more | None needed |
| Lip depth too shallow for the grade, forcing a crimp | Depths fit each type: jug 25 to 30.5 mm, minijug 18.5 to 26.3, finish 17.2 to 25.8, edge 13 to 20.4, crimp 11.3 to 16.8, micro 10.2 to 12 | Kept. Z4-095 and Z4-096 underclings are graded intermediate at 14.4 mm: worth a hand test |
| Awkward pinch widths | 66 to 70 mm. No source gives a comfortable range | Left for the hand test |
| Screw and bolt recess rims | Recesses keep their own rounded rims; the pass runs before they are cut | None needed |
| Rough texture on edges | Fuzzy skin 0.3 to 0.35 mm, sanded with 120 grit (README). Unsanded fuzzy skin on an edge can feel sharp | Sand the edges as the README says |

## What changed per hold

All 264 holds go through the pass, but a hold whose edges are already round enough barely changes (Z4-001 moved less
than 1 mm anywhere). The 87 holds with an outside edge under 2.5 mm change most. The jug-family holds the tester's
comment hits hardest:

| Hold | Type | Theme | Outside edge before (mm) |
|---|---|---|---|
| Z4-029 Bir Zekreet Mini Jug | minijug | limestone | 1.78 |
| Z4-048 Zekreet Finish | finish | limestone | 1.99 |
| Z4-044 Bluff Finish | finish | limestone | 2.11 |
| Z4-046 Plate Finish | finish | desertrose | 2.11 |
| Z4-045 Scarp Finish | finish | limestone | 2.18 |
| Z4-040 Bench Mini Jug | minijug | limestone | 2.22 |
| Z4-009 Jebel Jug | jug | limestone | 2.25 |
| Z4-005 Halo Jug | jug | desertrose | 2.29 |
| Z4-021 Basin Mini Jug | minijug | limestone | 2.31 |
| Z4-037 Shelf Mini Jug | minijug | limestone | 2.41 |
| Z4-006 Oolite Jug | jug | limestone | 2.47 |
| Z4-002 Mesa Jug (pilot) | jug | limestone | 2.49 |

### Before and after, measured

Rebuilt from each hold's stored spec and fixings, with and without the pass (`generator/edge_comfort_report.py`).
Radii are the 0.2 percentile of the surface, in mm.

| Hold | Outside edge | Grip edge | Footprint (cm²) | Grip depth (mm) | Grade | Fixings moved | Most removed (mm) |
|---|---|---|---|---|---|---|---|
| Z4-001 jug, skyline | 4.06 → 4.03 | 4.03 → 3.57 | 140.9 → 140.97 | 28.8 → 28.6 | easy → easy | no | 0.93 |
| Z4-002 Mesa Jug (pilot), limestone | 2.88 → 3.38 | 3.52 → 3.24 | 141.43 → 141.41 | 27.0 → 27.0 | easy → easy | no | 1.19 |
| Z4-009 Jebel Jug, limestone | 2.75 → 3.55 | 4.23 → 3.64 | 134.99 → 134.93 | 28.5 → 28.5 | easy → easy | no | 1.01 |
| Z4-029 Bir Zekreet Mini Jug, limestone | 2.13 → 4.37 | 3.95 → 5.3 | 74.13 → 74.43 | 24.3 → 24.3 | easy → easy | no | 1.55 |
| Z4-048 Zekreet Finish, limestone | 2.25 → 2.98 | 3.21 → 2.92 | 138.24 → 138.58 | 18.7 → 18.5 | easy → easy | no | 0.47 |
| Z4-158 finger edge (pilot), desertrose | 3.57 → 4.72 | 3.56 → 4.1 | 117.33 → 117.67 | 12.5 → 12.5 | adv → adv | no | 0.15 |

These radii are measured on a finer grid than the `report/` files, so the before values differ a little from
`r_min_shell_mm` there. Grip depth changed by 0.2 mm at most, no grade tier changed, and no fixing moved.

Two things to know:

- On limestone holds the bedding ridges count as thin details, so they get the 2.5 mm radius, not the full type
  radius. The outer edges are rounder, but the tightest measured point (often a ridge) improves less: Z4-048 goes from
  2.25 to 2.98 mm, Z4-002 from 2.88 to 3.38 mm.
- On four of the six jug-family holds the tightest grip-zone reading went down by 0.3 to 0.6 mm (Z4-001, Z4-002,
  Z4-009, Z4-048), probably where the grip zone meets a ridge or a tower that only gets the 2.5 mm radius. This is not
  understood yet. Check it on the rebuilt meshes and in the hand test before the full set is printed.

Pictures: `set04-edge-comfort/<id>_before_after.png` in the project files.

## How it works

`generator/comfort.py` rolls a ball of the type's radius along the inside of the hold (a morphological opening).
Material the ball cannot reach, an edge sharper than the ball, comes off and is replaced by a round of that radius.
Everything the ball can reach stays where it is. The radius changes smoothly by position between the grip zone, the
wrap zone, the wall band and thin details, so the pass makes no new creases. The pass runs after the fixings are
placed and before their recesses are cut, and the face on the wall never changes.

Settings: `rules.COMFORT` and the `COMFORT_*` values in `generator/rules.py`. `COMFORT_ON = False` turns the pass off.

## Not checked yet

- **STL files and stress checks were not rebuilt.** The mesh step needs `manifold3d` and `fast_simplification`, which
  are not installed here. The measurements above come from the same field the STL is made from, so they should hold,
  but `run_all.sh` has to be run before printing.
- **No one has held the new shapes.** Reprint the pilot holds first and have the tester try them, above all the jugs
  and Z4-095 and Z4-096, before printing the rest of the set.
- The tightest grip-zone reading went down on four of six holds measured (above).
