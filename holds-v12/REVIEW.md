# Why Set 02 (v11) was not the final set, and what Set 03 changes

Set 03 applies the research report "Zekreet Board Set 03: Fixing the Negatives of Set 02 (v11) Without Losing What Works" (1 Dec 2026). This file lists every weak point of Set 02 in order of importance, what Set 03 does about it, and where Set 03 departs from the report and why.

## What Set 03 keeps from Set 02

- Every hold is unique, in four mixed themes: Calligraphy, Desert Rose, Doha Skyline and Zekreet Limestone.
- Every hold bolts to an M10 T-nut and has anti-spin screws.
- Grips are rounded, and the exported STL is checked for creases where fingers go.
- There are no pockets. Finger count is limited by open edges with side walls.
- No finger traps (8–25 mm gaps) and no points (EN 12572-3).
- Strength is checked with the EN 12572-3 insert-force and rotation tests and a finite-element model at 2.4 kN.
- Every hold prints without supports, base down.

## The weak points of Set 02, ranked

### 1. Rotation leaned on bolt friction
Set 02 needed bolt friction to pass the EN rotation test, and its margin was as low as 1.001×. Bolt preload relaxes as ASA creeps in the sun: at 12–15 Nm the washer pressed the plastic at about 10–12 MPa. That is the stress range where printed ABS-family plastics creep fast at 60 °C.

**Set 03:**
- The anti-spin screws alone carry twice the EN rotation torque (1.5 kN at the most eccentric grip point). Bolt friction is reported but not counted.
- Each screw is allowed 15 MPa of bearing in the ASA. That means 75 N per mm of plastic it passes through, up to 1.5 kN.
- Screws are 5 mm countersunk wood screws, 25–40 mm long, with 15 mm in the plywood. There are 2–4 per hold.
- The torque drops to 8 Nm (XS/S) or 10 Nm (M/L), so the washer presses about 6–8 MPa. Re-torque after the first hot week.

### 2. Strength limits too close to the plastic's real strength, and a stress model that read low
- **Limits too close:** Set 02 allowed 10 MPa across the print layers. Prusament ASA's published interlayer adhesion is 11 ± 1 MPa, which leaves a safety factor of about 1.1 before heat and UV.
- **Model read low (found while building Set 03):** Set 02's finite-element model meshed a coarse 2.2 mm re-sampling of each hold. That mesh blunts the concave corner at the back of the ledge, which is where a lip breaks. On the same mini jug, finer meshes read the across-layer stress there at 1.5–2.6 times the coarse value. Set 02's real margins were therefore smaller than its reports said.

**Set 03 limits:**

| Check at 2.4 kN | Set 02 | Set 03 |
| --- | --- | --- |
| Across the layers, 99.9th percentile | ≤ 10 MPa | **≤ 7 MPa** |
| Across the layers, largest value away from modelling singularities (nodal-averaged) | not checked | **≤ 10 MPa** |
| Von Mises, 99.9th percentile | ≤ 15 MPa | **≤ 12 MPa** |
| Tension under bolt preload alone (creep) | not checked | **≤ 4 MPa** |
| Estimated breaking load (2.4 kN × strength ÷ stress) | ≥ 5.9 kN | **≥ 7.2 kN** |

**Set 03 model:** the solver's surface is the export mesh itself, simplified by curvature. Fillets and lips keep small triangles and flat faces get big ones, so the back corner is meshed at its true shape.

**Checked after the build, and not fully converged.** A mesh 1.6–2 times finer, on three of the most stressed holds, read the across-layer stress at the back corner 10–25 % higher:
- crimp Z3-081 (2.4 mm back corner): 6.8 → 8.4 MPa
- micro crimp Z3-090 (2.3 mm): 7.0 → 8.1 MPa
- mini jug Z3-017 (11 mm): 6.9 → 7.6 MPa

The smaller the back corner, the bigger the gap. So on the real holds, the most stressed small edges probably sit at 8–9 MPa at 2.4 kN, above the 7 MPa limit and below ASA's 11 MPa layer adhesion. Their estimated breaking loads on the finer mesh are still 8.8–9.7 kN, above the 7.2 kN floor. A finer mesh for every hold needs about 6 GB and 8 minutes per hold, which this machine can't run two at a time, so the set was not rebuilt on it.

**Still to prove:** no hold has been printed and loaded yet. The pilot batch (`PILOT.md`) breaks the most stressed edge, micro crimp, crimp and pinch on purpose. If any breaks below 7.2 kN, that type's limit drops in proportion and the type is rebuilt.

### 3. Too big, too tall, too heavy
Set 02 was 91–212 mm across, about 51 kg of ASA printed solid, and about 1,550 printer-hours. Height came from three stacked parts: a 15–25 mm floor under the washer, a 2.5 mm washer, and a 10 mm socket-head bolt. Height is also the lever that loads the root of the hold.

**Set 03:**
- **Button-head bolts** (ISO 7380, 5.5 mm head) save 4.5 mm of height on every hold.
- **Thinner floors:** 10 mm (XS/S), 12 mm (M) and 15 mm (L). These must pass the floor-ladder test in `PILOT.md`. If they fail, 12/15/18 mm is the fallback, and the generator rebuilds with one changed line in `rules.py`.
- **Captive washer** for every XS, S and M hold. The washer sits in a 32 mm pocket under a 20 mm head bore, so solid plastic surrounds the head. The print pauses once per plate so you can drop the washers in.
- **Height caps per type:** jug 55, mini jug 40, edge/rail/finger edge 35, crimp 30, micro crimp 28, foot 26, smear pad 22, pinch 55, sloper 45 mm.
- **Envelopes round the bolt** (next point).

**Result:** holds are 76–151 mm across, against 91–212 mm. The set is about 42 kg printed solid, or 30 kg with 35 % infill on M/L holds. That is only about a fifth lighter than Set 02, not the two-thirds the report hoped for. Two other fixes need body: the screws alone must hold twice the EN rotation torque, and the stricter stress limits need more plastic behind each ledge.

### 4. Footprints blocked the neighbouring T-nuts
**Set 03:** each hold's footprint stays inside a circle round its bolt, so no hold blocks its neighbours' T-nuts.
- **Dense holds** (radius 55 mm, so 110 mm across) leave room for a hold on the next T-nut with a 30 mm gap, on a 141 mm diagonal grid. These are crimps, micro crimps, edges, mini jugs, 2-finger edges and feet.
- **Mainline holds** (radius 85 mm) take a 200 mm grid spot. These are jugs, rails, pinches, slopers, smear pads and 3-finger edges.

The 30 mm gap also keeps the space between neighbouring holds out of the 8–25 mm finger-trap band. `holds.csv` gives each hold's class and radius, so a layout tool can check two neighbours.

### 5. Small ledges lost their incut
Set 02 used round lips (at least R3) and back corners of 4–10 mm. Together they ate most of the flat ledge on 11–14 mm micro crimps, which measured −21° to +3° instead of the 5–10° incut that was designed.

**Set 03:**
- **Elliptical lip:** tight where the finger pad meets the ledge (2.1–3.4 mm along the ledge), full down the face (2.3–5.6 mm). The smallest radius is a²/b, designed at 1.8 mm or more, above the 1.5 mm skin limit. The smallest measured on any finished file is 1.35 mm, inside the 10 % measuring allowance.
- **Back corners:** 1.6–3.1 mm on micro crimps, 2.4–6.1 mm on crimps, growing to 11–13 mm on jugs. Corners above the design size come from the strength repairs.
- **Flat ledge:** at least 60 % of every ledge is flat. Incut is now measured on the flat middle of the ledge (30–70 % of the depth).
- **Mesh:** curved contact areas are never decimated, so the tight lip keeps its shape in the file.

Note that the lips are tighter than in the second Set 02 build. They are still above the skin limit and smooth in the file, like Beastmaker micro edges (about R2). Feel them in the pilot before printing everything.

### 6. The grades bunched at the easy end
Set 02's estimated grades at 0° were 59 % V0–V1 and 6 % V4–V5.

**Set 03:**
- **Target mix:** every hand hold is assigned a tier, 36 easy (V0–V1) / 42 intermediate (V2) / 39 advanced (V3) / 24 hard (V4–V5). This is close to Tension Board 2's spread.
- **Geometry from the grade:** each hold's depth (or sloper angle, or pinch width) is solved from a grade model anchored on the report. Edge grade is log-linear in depth below 15 mm, each 5° of incut is worth about half a grade, and so on.
- **Type mix:** 16 jugs, 20 mini jugs, 24 edges, 8 rails, 18 crimps, 6 micro crimps, 25 pinches, 14 slopers, 10 finger edges, 27 feet and 12 smear pads.
- **Result:** measured on the finished files, the estimate is 36 easy / 42 V2 / 38 V3 / 25 V4–V5. One 2-finger edge built for V3 measures V4.

### 7. Friction in heat and sweat
**Set 03:**
- Light-coloured ASA only. A black hold in Doha sun can pass ASA's 86 °C heat-deflection point.
- Fuzzy skin on outer walls.
- Light sanding of grip faces with 80–120 grit.
- No grit coatings.
- `PILOT.md` tests three fuzzy-skin settings on identical crimps.

### 8. Print time and cost
See `README.md` for the Set 03 totals.
- XS/S holds print solid.
- M/L holds use 8 walls, 35 % gyroid, and a solid 50 mm cylinder round the bolt.

### 9. Smaller points
- **Finger-edge walls:** now at most 8 mm above the ledge, with inner faces flared 30° and rounded R3, so a finger cannot wedge.
- **Feet:** 12–18 mm deep with 5–15° incut.
- **Smear pads:** low wedges with the face 10–25° off the wall.
- **Recess check:** the finger-trap check now models the installed bolt head, because the 20 mm head bore is open above it. Where that bore would be more than 14 mm deep above the head, it opens to 26 mm, out of the 8–25 mm trap band.

## Where Set 03 departs from the report, and why

1. **The single-finger strip load is not used.** It would put 2.4 kN on 20 × 12 mm of lip. That is about 10 MPa of skin pressure, 5–10 times what a finger can press, and the stress next to it is that pressure, not the lip bending. The report's aim was that fingers load the lip edge, not the whole ledge. The main load patch already does that: it covers the front 20 mm of the ledge across up to 80 mm of hand width.
2. **Pinches are 65–80 mm wide, none under 40 mm.** The bolt goes up through the blade, and the 32 mm washer pocket needs a 40 mm root. There are no easy pinches, and in the grade model a pinch gets harder as it widens past about 45 mm, so the V2–V5 pinches all come out wide.
3. **Some depths are trimmed to fit the height caps.** Jugs are 35–40 mm deep (not 35–50) under the 55 mm cap. Feet are 12–19 mm (not 12–25) under the 26 mm cap. Edges carry only intermediate and advanced grades, so they are 14–22 mm deep.
4. **Smear pads are 22 mm tall, not 18.** A 10 mm floor, the washer, the 5.5 mm head and 1 mm of cover already add up to 19 mm.
5. **The tier counts are 36/42/39/24, not 35/42/40/24.** All 36 jugs and mini jugs are easy by nature, and the report itself asks to keep them for warm-ups at 40°.
6. **Captive washers are used on M holds too, not only XS/S.** They make those holds narrower and stronger round the head, at the cost of a second pause height (14.8 mm next to 12.8 mm).
7. **Screws sit 26 mm or more from the bolt, not 45 mm.** A 110 mm dense hold cannot place screws 45 mm out. The rule that matters, twice the EN torque from screws alone, is kept, with up to 4 screws.
8. **No texture is modelled into slopers.** A 0.3 mm texture would break the 1.5 mm radius rule. Sloper and smear faces print as walls, not top skins, so fuzzy skin reaches them.
9. **Fuzzy skin goes on the whole outer contour, not only the grip.** Applying it grip-only needs a slicer modifier per hold, and the theme flanks gain grip from it anyway.
