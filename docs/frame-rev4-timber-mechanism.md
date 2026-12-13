# Zekreet Board frame Rev 4: timber angle mechanism (2026-11-11)

Page: https://claude.ai/artifact/H4wzMqAsQLj1rciy9ysK9Y. Status: proposal with first-pass calculations; nothing built; the carpenter drawings still show the Rev 2/3 steel frame.

Asked for: a better, easier and cheaper way to change the wall angle that any woodworker can make.

## The idea
- Wall still tips on its bottom hinge (axis unchanged, 310 mm up). Angles 0/10/20/30/40°.
- Each side: a timber strut from a bracket on the wall's edge joist (3,500 mm up the face, mid-depth of the joist) to a low timber rear frame.
- Strut = **bar** (43 × 140, pivots on the frame) sliding in a **sleeve** (two 45 × 145 legs + tongue, pivots on the wall). Two M16 bolts through sleeve and bar fix the length.
- Low frame (hub at u = -800, v = 1,250 mm) keeps the lock bolts at 1.51–1.89 m at every angle. Rev 3's pin was up to about 3.5 m.
- At 0° the bar meets the tongue: a hard stop.
- One hand winch with a load brake at the back left corner; line runs along the top rail to a turning block, up to a block on the strongback centre, back to an anchor eye (2:1). About 175 kg on the line at 40°; about 12 m of 6 mm wire rope.
- Every joint is a bolt through three layers (45 mm timber or 18 mm plywood either side of a 45 mm piece). No welding.

## Geometry and numbers (from spray-wall/rev4)
| Angle | Strut length | Bar holes from hub pivot | Top lock bolt height | Pull, normal | Pull, overload |
|---|---|---|---|---|---|
| 0° | 2,657 | 270, 370 | 1.61 m | 0.3 kN | 1.2 kN |
| 10° | 2,847 | 460, 560 | 1.75 m | 1.2 kN | 2.6 kN |
| 20° | 3,053 | 666, 766 | 1.85 m | 2.4 kN | 5.1 kN |
| 30° | 3,267 | 880, 980 | 1.89 m | 3.5 kN | 7.4 kN |
| 40° | 3,482 | 1,095, 1,195 | 1.87 m | 4.7 kN | 9.7 kN |

- Sleeve legs 2,347 long; lock holes 130 and 230 from the mouth. Tongue 710. Bar 2,225 (pivot 140 from the end).
- Rear frame each side: rail 2 × 45 × 245 × 4,100 (900 behind the hinge, 3,200 in front); post and diagonal single 45 × 145 between the rail timbers; diagonal foot 1,500 in front of the hinge, with a 45 × 95 rib; hub = two 18 mm plywood plates.
- Across the back: top rail, rear sill, one brace. Strongback becomes 2 × 45 × 145 timber. Hinge beam 2 × 45 × 245 with bolted corner blocks; six bolt-on hinges (model not chosen).
- Bolts: M16 × 160 lock (4), M20 pivots (4), about 80 M12 for fixed joints.
- Timber about 0.56 m³ (about 250 kg) plus 0.9 m² of 18 mm plywood. Replaces about 340 kg of steel, the chain block and the backup chains.

## Checks (Eurocode 5, C24, kmod 0.7, γM 1.3; overload = Rev 3's LC2)
- Highest use: hub pivot 91 %, wall pivot 87 %, rail bending 74 % (ends-only support), hinge-beam ends 73 %, lock bolts 70 % (one M16 alone carries 8.9 kN).
- Overload at 40°: strut 9.7 kN (Rev 3: 6.2), post 9.0 kN tension, diagonal 9.2 kN compression, rail 8.6 kN·m.
- Trade-off: the low frame gives less leverage, so strut pull is about 1.6 × Rev 3 and the frame reaches 400 mm further back.

## Open items
- Engineer's check before cutting timber (pivots and hinge-beam ends first).
- Wind: not designed for storms (same for Rev 3). Rough estimate: a frontal gust of 55–60 km/h could tip the upright free-standing wall backwards; about 80 km/h at 40°. Needs ballast, longer rear rails or a tie-back.
- Timber grade: assumes C24; with ungraded white wood use 45 × 295 rails.
- No riyal cost yet: no current Doha timber price found; timber imports dearer and slower since spring 2026 (Hormuz disruption). Get a quote for the cut list.
- If approved: new Arabic carpenter drawings for this frame; update design.py (hub, strut pivot depth 90, timber sections).

## Files
- `spray-wall/rev4/model4.py` (geometry, statics, uses design.py loads), `checks4.py` (EC5 checks -> rev4.json), `draw4.py` (SVG drawings), `build4.py` + `page4.tmpl.html` (the page), `angle-mechanism.html`.
