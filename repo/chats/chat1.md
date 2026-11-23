# Zekreetboard climbing holds

_Started 2026-09-26 20:27 UTC_

---

## User

Model a 3D object: List of bouldering holds (180 holds) for project Zekreetboard (my new company) that are from V0 - V4 . each hold should be suitable to use with standardized bolts and t nuts

## Assistant

_[tool: copy_starter_component]_

_[tool: grep]_

_[tool: read_file]_

_[tool: write_file]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: run_script]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: str_replace_edit]_

_[tool: ready_for_verification]_

I've built **Zekreetboard Holds.html**, a 3D viewer for the full set of 180 holds, 36 per grade from V0 to V4. Each grade has its own color: green, blue, yellow, red and black. You can open any single hold or the whole set and download it as OBJ + MTL or GLB (the two formats the viewer exports).

- **Mix:** 30 jugs, 26 edges, 22 crimps, 22 slopers, 26 pinches, 22 pockets (one-, two- and three-finger) and 32 footholds. Holds get less positive as the grade goes up: shallower grip depth, less incut, smaller pockets.
- **Bolt fit:** every hold has a flat back, a Ø10.5 mm through hole and a Ø19 mm counterbore, so an M10 socket cap bolt head (16 × 10 mm) sits fully recessed.
- **Bolt lengths:** each hold's page gives a recommended M10 bolt length for 18 mm plywood with 4-prong T-nuts. The set needs lengths from M10×25 to M10×45; the full-set summary counts how many of each.
- **Specs per hold:** each hold's page shows its size, grip depth, incut, volume and estimated weight in PU resin. The IDs run ZK-001 to ZK-180.

The shapes are generated from rules, so they're good for sizing, layout and early prototypes. They are not finished sculpts ready for mold-making. The holds also have no set-screw hole to stop them spinning; I can add one to the larger holds if you want.

## User

no, these look too similar, make them all different looking, make them cool, a mix of streetstyle with Zekreet (deserty place in qatar) like give it an identity that is cool

## User

Found issues — fixing…

## User

Found issues — fixing…

## Assistant

_[tool: str_replace_edit]_

_[tool: ready_for_verification]_

I fixed the hold list, which was squeezed out of view on short screens. The list now always keeps at least 260px of height, and the whole left panel scrolls. I haven't re-checked it at the 540px preview height where the problem showed up.

## User

the list and app look amazing, but the holds im not sure they are suitable for rock climbing, styling idea is great but make sure they are good for bouldering from v0-v4 (currently they look so bad for bouldering, but i like the bravery, and make sure they will look good on the plywood wall)

## Assistant

Redesigning the geometry: each hold keeps its Zekreet/street look, but every one gets a real, grade-appropriate grip (radiused lips, positive incut, feathered edges to the wall). I'm also adding a plywood board view on a 200 mm T-nut grid with an angle option.

_[tool: read_file]_

Keeping the previous version as a backup, then replacing the module script.

_[tool: copy_files]_

_[tool: run_script]_

_[tool: show_html]_

_[tool: get_webview_logs]_

_[tool: multi_screenshot]_

Fixing the raised boss around the bolt on low-profile holds (it should blend smoothly into the surface):

_[tool: str_replace_edit]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: ready_for_verification]_

I've rebuilt every hold around a real, climbable grip. The Zekreet and street look now sits on the parts you don't hold. I've only checked them visually, not with any grip or strength analysis, so treat the sizes as targets for a physical prototype.

**What changed on every hold**
- One clean grip on the top edge, rounded at the lip (3–7 mm) and angled slightly back toward the wall (positive incut).
- The other edges taper down to 5–7 mm where they meet the plywood, so nothing sharp or tall catches hands or feet.
- The grain lines, brick lines and ripples are kept off the grip.

**Grip size by grade** (mm is how far the grip sticks out)
- **V0:** Mushroom jugs 36–40 mm with a 16 mm incut and a scoop behind the lip. Film City rails 29–34 mm.
- **V1:** Mushroom jugs about 31 mm, Film City rails about 27 mm, Strata double edges (24 mm plus a 10 mm edge lower down), three-finger pockets 20 mm deep.
- **V2:** Strata edges about 20 mm, Plate pinches 28 mm deep, Barchan slopers with a 14 mm lip, two- and three-finger pockets.
- **V3:** Strata crimps 15–17 mm, Plate pinches 24 mm, slopers with a 10 mm lip, two-finger pockets.
- **V4:** Strata crimps 12–14 mm, Plate pinches 20 mm, slopers with a 7 mm lip, one- and two-finger pockets.
- **Feet:** Cap (V0–V1) and Kerb (V2–V4), 10–19 mm.

**On board view**
- There's a new **On board** view with all 180 holds bolted to 18 mm plywood on a 200 mm T-nut grid, with the bolt heads showing. You can set the wall to 0°, 20° or 40°.
- Feet fill the bottom rows and the hand holds are mixed above them.
- A single hold opens on a small plywood tile. Switch to **Flat** if you want to download the hold without the plywood.

The first styled version is saved as `Zekreetboard Holds v1 (concept).html`.

## User

bro be accurate in the V ratings, study it online then come back with very accurate safe holds

## Assistant

_[tool: run_script]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: snip]_

That junk line didn't exist; rerunning without it.

_[tool: run_script]_

_[tool: show_html]_

_[tool: get_webview_logs]_

_[tool: multi_screenshot]_

_[tool: multi_screenshot]_

_[tool: str_replace_edit]_

_[tool: show_html]_

_[tool: save_screenshot]_

_[tool: run_script]_

_[tool: delete_file]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: ready_for_verification]_

I looked up how holds are graded and what the hardware guides say, then rebuilt the set around that. The biggest finding is that V grades rate whole problems, not single holds. No standard gives a hold its own V grade. So each hold is now tagged with the easiest grade it's typically used for on a 20° overhanging board. That's a common setter rule of thumb, not an official rating.

**Grades (at 20°)**
- **V0–V1:** jugs with 30–40 mm of grip and a deep undercut, plus deep three-finger pockets.
- **V1–V2:** edges of 24–30 mm.
- **V2–V3:** edges around 20 mm, the standard size used for finger-strength testing ([Climbing](https://www.climbing.com/skills/crimp-strength-training-safely/)).
- **V3–V4:** edges of 15–17 mm, and crimps of 12–14 mm at V4.
- **Pinches:** 28 mm deep at V2 down to 20 mm at V4.
- **Slopers:** a 14 mm lip at V2 down to 7 mm at V4.
- **Pockets:** I took out the one-finger pockets. They're a common way to injure fingers, so this V0–V4 set uses two fingers at most (V3–V4).

**Safety changes to the models**
- **Anti-spin screw hole:** larger holds now have a real Ø5.5 mm hole with a countersink for a 5 mm wood screw. It's placed away from the grip and the main bolt. [Euroholds](https://euroholds.com/en/content/12-user-guide) calls the anti-spin screw essential and says to use M10 bolts into 18–20 mm plywood. Small holds and feet are bolt-only.
- **Bolt length:** each bolt now reaches past the T-nut, not just flush with the back of the plywood. [Big Red](https://www.bigredclimbing.com.au/useful-info/) says the bolt must pass through the hold, the panel and the T-nut. The set now uses M10×35 to M10×55.
- **Bolt type:** the holes have a flat seat, so use flat-seat socket cap bolts, not tapered ones.
- **Material under the bolt head:** now at least 10 mm.
- **Torque:** each hold lists 30–35, 35–40 or 40–45 Nm by size, following [Core Climbing](https://coreclimbing.co.uk/technical/)'s guidance for 18 mm plywood.
- **Wall angle:** the set is meant for 0–40° overhang, not slab. Very positive holds are a fall hazard on slab.

These are safe-by-design shapes, but I haven't run any strength analysis. Before selling them, the moulded resin holds need to pass the EN 12572-3 load and fracture tests. The "Spec basis" section in the set card links every source.

