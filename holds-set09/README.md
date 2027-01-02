# Zekreet Board • Set 09 R1

**Unrated CAD prototypes for design review only. Do not mount, climb on or load these parts.** No manufactured sample has been evaluated for this revision. No working load, grade, surface treatment, printer profile or connection has been qualified. Independent engineering and laboratory validation of the manufactured system is required before any use.

Start with **Zekreet_Set09_Fieldbook.pdf**. It shows the two members of each pair in four views, the measured change in the surface and a question for an unloaded comparison. Colors distinguish the four themes. Each image has its own scale. Z8 identifies the 246 carried-over bodies. Z9 identifies the 18 new bodies. The last three digits connect old and new designs.

The Update archive contains the 18 new bodies in STL and 3MF. The Full archive contains 264 bodies in both formats. Both include the complete layout and record set. Keep each edition and archive in its own directory. The Update table references 246 meshes available in the Full archive or the original Set 08 package. All dimensions are in mm unless otherwise specified.

## Shape decisions

| Pair | Intended difference | Unresolved question |
| --- | --- | --- |
| Z9-145 / 146 | Nearly level lip with a slight crown | Does either shoulder catch on release? |
| Z9-149 / 150 | One continuous shallow saddle replaces a second precision edge | Do wider hands feel pressure at either end? |
| Z9-151 / 152 | Taper with a 5.16 mm drop across the sampled span | Is the direction clear by touch alone? |
| Z9-155 / 156 | Center rises about 2 mm relative to the ends | Does one fingertip take too much contact? |
| Z9-253 / 254 | Broad apron with about 0.2 mm transverse variation | Does an empty shoe touch a recess first? |
| Z9-255 / 256 | Centered trough about 1.3 mm below the sampled sides | Do wider shoes bridge the trough? |
| Z9-257 / 258 | Mirrored 4.02 mm crossfall and slanted outline | Is the low side identifiable by contact? |
| Z9-259 / 260 | Rounded dune about 1.21 mm proud in the middle | Is it distinct from the apron with different shoe widths? |
| Z9-263 / 264 | Oblique channel and unequal shoulders | Can the shoe edge catch at the upper exit? |

All eight micro crimps retain or increase their calculated straight center span. The range changes from 6.03–7.12 to 6.31–7.18 mm. The sampled contact radius range changes from 4.39–4.42 to 4.93–5.08 mm. The lowest sampled outside radius across the micro crimps rises from 3.38 to 3.72 mm. Across the ten pads it rises from 2.74 to 5.81 mm. All 18 improve on both radius measures. Increased rounding can still change purchase. Grip quality, skin response, shoe friction, wear and difficulty at every angle remain open.

## How to check the changes

- **comparison.csv** pairs Set 08 and Set 09 measurements. The bed is the calculated straight run at the center. Hook is the rise toward the lip. Contact uses the 0.2nd percentile of sampled design radii. Outer uses the smallest sampled radius outside that region. These are differential estimates on the smooth design field. They exclude the first 2.5 mm next to the panel and areas near hardware. They cannot detect burrs, seam defects or pressure on a hand.
- **sections.csv** records actual STL sections before layout rotation. For each micro crimp, 41 points follow lip height Y across the middle 80% of nominal width. For a pad, 49 points follow face projection Z at Y = 12 over X = −24 to +24. Opposite sides mirror within 0.02 mm at the sampled locations. The plots subtract the center height to show curvature.
- **holds.csv**, **reports/** and **screw-audit.csv** record the geometry and model assumptions. Each revised mesh reopened as one closed solid with two through holes. The two formats agreed on triangle coordinates. Recess coordinates and nominal seat geometry are retained. All unchanged STL and 3MF hashes match the previous edition.
- **layout.csv**, **layout.json** and **wall-review.csv** retain the 224 Set 08 centers, turns, target numbers and all 40 spares. On the 2,440 × 3,660 mm panel the closest projected body gap is 44.36 mm and the smallest panel-edge gap is 54.16 mm. These are drawn clearances only. The five angle estimates describe local tangents. Hand and shoe clearance are unresolved.
- **app-target-crosswalk.csv** and **app-audit.json** track legacy Set 04 targets. **problem-review.csv** lists 1,000 legacy records. **problems-affected.csv** isolates 42 with direct references to a changed body. Open foot choices could affect more. **review-circuits.csv** and its JSON companion contain 40 digital comparison briefs. The ten additions cross the centerline and collectively include all 18 revisions. All remain pending. The live app, controller and GitHub repository are unchanged.
- **generator/ninth.py** defines the profiles and outlines. **shapes.py** builds the surfaces. **comfort.py**, **measures.py** and **profiles.py** describe the measurements. **rules.py** retains the Set 08 modeling assumptions. This archive contains source for inspection. Regenerating historical comparisons requires the original Set 08 inputs, dependencies and analysis caches.

## Filament budget

| Scope | Set 08 | Set 09 |
| --- | ---: | ---: |
| 8 micro crimps | 833.7 g | 845.5 g |
| 10 smear pads | 627.4 g | 560.7 g |
| 224 wall bodies | 27.655 kg | 27.600 kg |
| Wall with an illustrative 5% extra | 29.038 kg | 28.980 kg |
| Separate 40 spares | 5.106 kg | 5.106 kg |
| All 264 before losses | 32.761 kg | 32.706 kg |

The net change is about 55 g saved. The wall estimate sits 2.40 kg below 30 kg and 2.60 kg above the 25 kg goal. Hardware, samples, supports, brims, purges, rejects, reprints and other waste are excluded. Actual consumption can vary. The 5% example is a budgeting scenario.

**filament.csv** and **filament-summary.json** use CuraEngine via cura-wasm 1.5.2 on individual bodies with generic definitions, 0.20 mm layers and assumed ASA density of 1.07 g/cm³. All 18 new meshes were estimated again with the dense comparison retained. Repeating the calculation on the nine left 3MF files with the same engine reproduced their STL estimates to the recorded precision. The 246 identical meshes carry forward their previous estimates. Of 224 wall bodies, 58 have dense estimates and 166 have region-based estimates. The latter depend on numerical modifiers in the study. **The meshes do not contain the material settings.** The solid mass column and slicer estimate answer different questions.

## Limits of the calculations

The nine new unmarked left designs have 17 new finite-element cases. Right results use reflection. The full ledger includes inherited reference results and the previous 192 reduced-core comparisons. No revised body had its infill reduced. The solid reference values are in holds.csv and the selected study values are in filament.csv. The internal comparison thresholds are screening tools only.

**Prioritize Z9-257 / 258 for review.** Their modeled preload stress metric rises from 2.60 to 3.62 MPa against the project's 4 MPa filter. Other increases appear in comparison.csv. The carried-over Z8-067 / 068 selected Z result of 6.997 MPa is very close to the 7 MPa filter. None of these comparisons establishes a physical margin. The simplified elastic analysis cannot qualify layer adhesion, local defects, repeated loading, creep, heat, surface aging, actual screw interfaces or the panel. No EN 12572-3 compliance is claimed.

The separate Tabletop archive contains nine previous and nine revised loose, hole-free reference shapes with blinded codes and a review log. Their selected digital sections agree with the corresponding full designs within 0.004 mm. This measures CAD agreement only. These forms omit the recesses. Keep them loose and unloaded.

## Archive verification

Run `python verify.py` using Python 3 from the clean extracted Set09 directory. It checks the SHA-256 manifest, mesh hashes, reports, numerical ledger, target mappings, paired profiles and comparison coverage. It requires no external packages. It cannot repeat laboratory testing or validate physical suitability.
