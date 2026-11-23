# OpenSpray: Open-Source AI Route-Setting App + OpenBoard

Sep 26, 2026 · @Mohammed Alhorr

## Bottom line

An open-source app can beat BoulderBot by doing three things it does not: detect and classify holds automatically, model the wall in real metres with its angle, and set problems around the climber's body. Pair it with OpenBoard, a standard board built from open, parametric 3D-printed holds, so problems and grades are portable and the AI trains on exact hold geometry.

- **The gap is real.** BoulderBot needs every hold marked and rated by hand (5–10 min per wall), works only on flat walls, and its own FAQ says generated climbs "often require adjustments."
- **Detection-first competitors** (Stōkt, Crux, Sprai) mostly don't generate climbs. The only serious open-source player, Boardsesh (Apache-2.0), is building spray-wall detection but not personalised AI setting.
- **The recipe is within reach.** Four printed ArUco markers and one homography give every hold a position in mm; the phone's accelerometer gives the angle. Detection uses RF-DETR (Apache-2.0), with SAM 3 as an offline labelling assistant. Setting uses a body-model reachability search ranked by a grade model trained on board data mapped to hold features.
- **OpenBoard** adds a fixed, mirror-symmetric grid and layered hold sets (V0–V4, V4–V10, V10–V17), so the whole community generates comparable ascent data.
- **Build in phases with Claude:** MVP (\~8–12 weekends), v1 (\~3–4 months), then long-term features. One Claude Code session per small, tested task; the project's memory lives in CLAUDE.md and ADRs.
- **First test case:** your 2.8 × 3.95 m courtyard wall, adjustable 0–40°, with 3D-printed holds.

## BoulderBot and the competitive landscape

BoulderBot is liked but limited: its weak spots are manual setup, geometry from one uncalibrated photo, and generic generation.

### BoulderBot today

- **Who:** solo developer Luca Dellana (Trento, Italy); iOS and Android since March 2022. Uses "experimental Procedural Generation algorithms."
- **Setup:** photo of the wall, height and angle, then every hold marked and rated Easy/Medium/Hard/Foot by hand (\~5–10 min). No evidence of automatic hold detection.
- **Parameters:** Difficulty, Length, Span. Pro adds hold selection, drawn paths, rules, heat maps, an Advanced Wall Editor. "Advanced Models" arrived in v2.0.12 (Jan 2026).
- **Angle:** variable angle for DIY walls added to Pro in v2.1.2 (Apr 2026), plus sit starts and circuits. Consensus grading on all climbs since Apr 2026.
- **Price (UK):** Pro £29.99, 3-month pass £7.99, 1-year pass £17.99; passes don't auto-renew. Works fully offline.
- **Admitted limits:** flat walls only; climbs "often require adjustments"; climbs are "random in nature."
- **User complaints:** every climb starting on the same three holds; entering the wall at double its real size to get reachable spans (the developer blamed perspective reading); needing to forerun and adjust. Reviews are mostly positive but the sample is small (4.9★, 68 Google Play reviews).

Metric calibration fixes the scale bugs outright. Automatic detection removes the setup cost.

### Competitors

| App | What it does | Hold detection | AI setting | Price |
| --- | --- | --- | --- | --- |
| BoulderBot | Spray-wall generator + logbook | No (manual) | Yes, procedural | Free + Pro £29.99 |
| Stōkt | Spray walls, gym tools, LED kit | Yes, photo auto-mapping | No | $40–$300 per wall; Pro $20/mo |
| Crux | Spray + gym walls | Yes ("not particularly accurate") | No | Free home; $8/wall/mo |
| Sprai | Home-wall setting, beta video | Yes | No | Free + IAP; trains on uploads |
| SprAIwall | Segmented holds, suggestions | Yes | Claimed | — |
| Boulder Creator | Set/share, new AI generation | Partial | New | — |
| Kilter / Tension / MoonBoard / Grasshopper / Decoy | Fixed-layout LED boards | N/A | No | Free with board |
| Boardsesh | Open-source multi-board client, building spray walls | In progress | No | Free |
| CruxCoach | GPL-3.0 Android client for 7 boards, offline | N/A | No | Free |
| OwnClimb | Commercial hold-detection API | Yes | No | Paid |

Training apps (Crimpd, Lattice, Griptonite) and gym logbooks (TopLogger, RouteIt) matter for integrations, not setting.

### The Kilter–Aurora split

On 19 March 2026 Kilter sent Aurora a cease-and-desist; Aurora took the original Kilter app and server down on 26 March, hiding years of logbooks. Kilter's replacement app now sits at 1.5★ on the US App Store. A US court dismissed Kilter's suit without prejudice on 30 March 2026; litigation continues in British Columbia. BoardLib's Kilter sync is dead since the split, and Kilter's REST API is permission-only.

Two lessons: users now value apps that own their data and work offline, and your training pipeline must not rely on scraping Kilter.

### Gaps to fill

1. Detection, hold-type classification and generation in one app.
2. Metric, angle-aware wall models, with angle as a property of each problem.
3. Personalisation by body (height, ape index) and style, not just grade.
4. Open hold dataset and model weights.
5. Digital twins of 3D-printed holds, and a standard open board (OpenBoard).
6. DIY LEDs through WLED, no proprietary kit.
7. Arabic/RTL and other languages; BoulderBot is English-only.

## Open-source code, datasets and research

There is enough public data to detect holds, not enough to classify hold types reliably; that gap is filled by your own labels, synthetic renders and OpenBoard's known geometry.

### Hold datasets (Roboflow Universe; check each licence)

| Dataset | Content | Use |
| --- | --- | --- |
| climbtag "hold" | \~1.87k images, instance segmentation | Base for masks |
| climbing Spraywall ID | \~4.3k images, segmentation | Closest to your domain |
| boulderingholdandrouteidentification | \~4.3k images + hold classification | Type labels |
| Blackcreed Climbing Holds and Volumes | Holds vs volumes, boxes | Volume class |
| yeewww / Loboflow type sets | edge, crimp, jug, pinch, pocket, sloper, undercling, volume, foothold | Only public type taxonomies; 58 to \~3.1k images |
| Climb AI Hold Detector | 47 images | Testing only |

### Models and licences

| Model | Licence | Role |
| --- | --- | --- |
| Ultralytics YOLO11/YOLO26 | AGPL-3.0, trained models too | Avoid: forces AGPL on the app |
| RF-DETR (standard sizes) | Apache-2.0 (XL/2XL use PML 1.0) | Shipped on-device detector |
| SAM 3 / 3.1 (Meta) | Custom SAM Licence | Offline labelling and zero-shot bootstrap only |
| Depth Anything V2 Small | Apache-2.0 (Base+ are non-commercial) | Relative hold depth |
| Prompt Depth Anything | — | Metric depth with iPhone LiDAR |
| Mask R-CNN / Detectron2 | Apache-2.0 | Reference: one project scaled walls by T-nut spacing |

### Route generation and grading research

| Work | Method | Result |
| --- | --- | --- |
| [BetaMove / DeepRouteSet / GradeNet](https://github.com/jrchang612/MoonBoardRNN) (arXiv 2102.01788) | Hand-sequence preprocessing + LSTM generator and grader | Sequence matched an expert on 19/20 problems; 80% of generated problems rated high quality |
| [Board-to-Board](https://arxiv.org/abs/2311.12419) (arXiv 2311.12419) | Models across MoonBoard editions | 0.87 MAE grade; tests cross-board generalisation |
| [PointGrade](https://arxiv.org/abs/2609.17770) (arXiv 2609.17770, Sep 2026) | Point clouds from scanned hold meshes | Beats prior work using hold geometry; supports OpenBoard's exact-mesh approach |
| Set-encoder meta-learning (Machine Learning, 2026) | DeepSet / SetTransformer on MoonBoard 2024 | Treats a problem as an unordered set of holds |
| [kilterboardie](https://github.com/Pa-Sto/kilterboardie) | Grade-conditioned CVAE and diffusion | Encodes hold size and orientation |
| [GenClimb](https://huggingface.co/stfamod/genclimb-large-quantized) | Seq2seq transformer | Layout + difficulty conditioned |
| KilterBoard\_climb\_generator | GAN | Produces odd movement; cautionary baseline |
| Naderi et al. (SIGGRAPH 2017, 2018/2019) | Stance graph + physics humanoid; later RL | Plausible beta in under a minute |
| [WHR for climbing](https://github.com/p00ya/climbing_ratings) (arXiv 2001.05388) | Whole-History Rating | 85% prediction accuracy on 236k ascents |
| Bayesian grade scale (arXiv 2111.08140) | MCMC WHR | Each V-grade ≈ 3.17× harder |

Board tools: [BoardLib](https://github.com/lemeryfertitta/BoardLib) (Aurora/MoonBoard sync, Kilter broken), Climbdex, the Boardsesh public API and nightly snapshots, and the awesome-climbing-web directory.

### Strategic note on Boardsesh

Boardsesh is Apache-2.0 and already builds photo upload with four-corner homography, an on-device detector, a hold editor and versioned wall resets. Compete on intelligence, not plumbing: build standalone first, but keep `packages/setter` and `packages/wall-geometry` framework-free so you can contribute them upstream later.

## What "better than BoulderBot" means

Each target below is measurable on your own wall.

| Capability | BoulderBot today | OpenSpray v1 target |
| --- | --- | --- |
| Wall setup time | 5–10 min manual marking and rating | Under 2 min: photo, auto-detect, fix a few holds |
| Hold types | Easy/Medium/Hard/Foot, manual | Auto type, usable direction, size; user-correctable |
| Scale | From photo + height; users report span errors | Metric via markers or T-nut grid; error under 2 cm |
| Angle | Pro variable angle (Apr 2026) | Built in: IMU reading; stored per problem |
| Personalisation | Difficulty, Length, Span | Height, ape index, style likes/dislikes, weaknesses, injury guards |
| Output | Coloured start/hand/foot/finish | Plus beta sequence, crux marker, predicted grade with confidence |
| Grade | Consensus voting | Model prediction + WHR community grade + personal grade |
| Standard board | None | OpenBoard: portable problems on open holds |
| Openness | Closed | Open code, dataset, weights, hold designs; export/import |

## Architecture, wall geometry and hold detection

Run detection and setting on the phone with React Native/Expo; the backend is optional and self-hostable.

### System architecture

```
Phone (Expo / React Native, TypeScript)
 ├─ Capture: camera + ArUco detection + IMU angle + (iPhone) LiDAR depth
 ├─ On-device inference (react-native-executorch or onnxruntime-react-native)
 │    ├─ hold segmenter (RF-DETR-class, quantised)
 │    └─ hold type/orientation classifier (small CNN on mask crops)
 ├─ packages/wall-geometry  → homography, metric hold coordinates
 ├─ packages/setter         → body model, reachability graph, generator, scorer
 ├─ Local DB (SQLite) — offline-first
 └─ Wi-Fi/BLE → ESP32 running WLED (LEDs)
          │ optional sync
Backend (optional, self-hostable)
 ├─ Postgres (Supabase or plain) + object storage
 ├─ FastAPI (Python): SAM 3 labelling, big grade model, depth
 └─ Batch jobs: WHR grading, dataset export, training (PyTorch)
```

- **Why Expo/React Native:** react-native-executorch runs YOLO, RF-DETR and SAM on-device (needs Expo SDK 55+ dev builds, not Expo Go). TypeScript shares code with a web app and Boardsesh. Flutter works but leaves the JS climbing ecosystem; native means two codebases.
- **On-device by default:** offline, private, free to host. Server only for SAM 3 labelling, research-size models and sync. Detect once per wall version, not per frame.
- **No account required:** the app must work fully without sign-in.
- **Labelling:** starter data from Roboflow Universe, your wall labelled in CVAT with SAM 3 pre-annotations, published under CC-BY-4.0. Label Studio for type and orientation attributes.

### Wall geometry

1. **Scale and pose:** tape four printed ArUco/AprilTag markers (e.g. 150 mm) near the corners. One homography maps pixels to wall-plane millimetres.
2. **Marker-free fallback:** detect the T-nut grid (ask for the spacing; common grids are \~152 mm or \~203 mm), tap two points and enter a distance, or mark the four board corners of known size.
3. **Angle:** read the accelerometer with the phone flat on the board; re-read each session on your 0–40° wall.
4. **Angle invariance:** hold coordinates never change when the board tilts. Store `wall_version` (holds) separately from `angle`; a problem is (holds, roles, angle), as Kilter and Tension do.
5. **Depth:** Depth Anything V2 Small for relative incut; LiDAR + Prompt Depth Anything for metric depth; photogrammetry or Gaussian splats later for multi-panel walls.
6. **Courtyard light:** shoot at dusk or in even shade; harsh sun and single-colour printed holds hurt segmentation. The capture screen should warn about hard shadows.

### Hold detection pipeline

1. **Segmentation:** fine-tune RF-DETR on merged Roboflow sets plus 100–300 photos of your wall at different angles and light. Target mask mAP50 ≥ 0.85 on held-out photos of your wall.
2. **Attributes per hold:** type (jug, crimp, edge, sloper, pinch, pocket, sidepull, undercling, volume, foot chip), usable pull direction (0–360°, sin/cos head), size in mm², depth, hand vs foot suitability.
3. **Human in the loop:** confidence ring per hold, colour plus dash patterns for colour-blind users. Every correction becomes a training label.
4. **Synthetic data:** render thousands of walls in Blender from your STL files with perfect masks, types and orientations.
5. **OpenBoard shortcut:** on an OpenBoard, detection becomes a lookup of which known hold sits at which grid position and rotation.

## Route-setting AI and grading

Use a hybrid: propose with a body-model search, score with a learned grade model, explain with an optional LLM.

### Approaches compared

| Approach | Strengths | Weaknesses | Verdict |
| --- | --- | --- | --- |
| Rules + reachability graph | Works on any wall day one; explainable; respects body limits | Hand-tuned; rough grades | MVP core |
| Generative models on board data | Learns good-feeling patterns | Tied to fixed grids and hold IDs; odd moves | Scorer and prior, not generator |
| LLM-assisted | Great at intent, names, explanations | Bad at geometry | Interface only |
| RL with simulated climber | Most realistic; finds beta | Research-grade effort | Long-term |
| Diffusion/transformer on hold-feature sets | Transfers across walls | Needs lots of data | v1.5–v2 |

### Propose, simulate, score, explain

1. **Body model:** height, arm span (ape index), leg length, max reach up and sideways, max hand-foot spread. Defaults scale with height; users override.
2. **Stance graph** (after Naderi et al.): a node is (LH, RH, LF, RF); an edge moves one limb. Constraints: reach adjusted for angle, hold direction vs pull, feet following hands.
3. **Candidate generation:** start holds reachable from sit or stand, finish in the top band, then beam or A\* search. Edge cost combines hold difficulty, move distance as a fraction of span, body tension at this angle, and dynamic moves. Keep paths within ±½ grade of the target and enforce diversity so starts don't repeat.
4. **Learned scorer:** a set-transformer or GNN over hold feature vectors (x, y, type, size, direction, depth, role, angle). Train on MoonBoard/Tension/Boardsesh data mapped from hold IDs to physical features, then on OpenBoard and your own ascents. Output: grade distribution, quality, "weird move" probability.
5. **Transfer to spray walls:** never feed hold IDs; use physical features in metres and degrees, normalise reach by climber height, include angle. Expect ±1.5-grade error until you have your own ascent data.
6. **Beta output:** the lowest-cost path is the suggested sequence: L/R hand icons, foot markers, crux flagged.
7. **LLM layer (optional, cloud):** turn "pinchy V5, no heel hooks, 6–8 moves" into constraints, write names and explain the grade. It never places holds.

### Grade calibration

- **Ratings:** each climber and each problem has a rating; every send, flash or failed session is a game. Use Whole-History Rating or Glicko-2 for small data.
- **Mapping:** convert ratings to V-grades on a log scale (each V-grade ≈ 3.17× harder). Seed new problems from the model's prediction.
- **Per-angle grades:** store each ascent's angle and learn your wall's angle-difficulty curve.
- **Small community:** show confidence alongside every grade; a courtyard wall has 1–5 climbers.

## OpenBoard: a standard board with open-source holds (V0–V17)

OpenBoard is a fixed grid of open, parametric holds, so a problem set on one board climbs the same on every other. It does what MoonBoard and Kilter did for comparable data, without a proprietary hold set, and gives the grade model every hold's exact 3D geometry.

### Grid and layout

- **Position grid:** a fixed, staggered T-nut grid. Every position has an ID and a coordinate in mm, so a problem is a list of (position, hold, rotation, role).
- **Mirror symmetry:** as on Tension Board 2, every problem has a left/right mirror, doubling training data and removing handedness bias.
- **Modules:** built from 1.2 × 1.2 m plywood modules, scaling from small home setups to gym boards. The core layout fits inside your board with a spray-wall margin around it.
- **Kickboard:** one standard row of foot chips.
- **Angles:** standard settings in 5° steps. Your wall covers 0–40°; a dedicated rig could reach 60–70°. Grades are stored per angle.

### Hold sets

| Set | Grades | Holds |
| --- | --- | --- |
| Foundation | V0–V4 | Jugs, big edges, positive pinches, generous feet |
| Core | V4–V10 | Mid crimps, slopers, sidepulls, underclings, pockets |
| Pro | V10–V17 | Micro crimps, poor slopers, wide pinches, tiny feet |

A board can run any combination of sets; the app only generates from mounted ones. The top grades come from Pro holds combined with steep angles and big spans.

### Parametric design

- Every hold is generated from code (CadQuery or OpenSCAD) using edge depth, incut angle, lip radius, width, sloper curvature and pinch thickness.
- The AI then knows each hold's true features instead of guessing from a photo.
- Each hold has a versioned ID (e.g. `OB-C-crimp-018-v2`). Community designs arrive as pull requests and go through review.

### Printing and safety (Qatar conditions)

- **Material:** ASA or PETG, not PLA. PLA softens around 55–60 °C, which a sun-exposed courtyard wall can reach.
- **Hardware:** M10 bolt channels, countersunk washer seat, set-screw hole against spin.
- **Print profile:** standard wall count, infill and orientation, since layer direction decides where a hold breaks.
- **Testing:** a published pull-test protocol modelled on EN 12572-3 (the European climbing-hold standard) and a test log per design. Home prints can't be certified, so the app shows "community-tested" and never claims certification.
- **Texture:** a textured print surface or grit-in-epoxy coating, method documented.

### How it connects

- **Grade model:** exact meshes make OpenBoard the cleanest training data, applying PointGrade's idea to open data.
- **Setter benchmark:** if it sets believable V2s and V12s on OpenBoard, spray-wall results improve too.
- **LEDs:** one LED per grid position via WLED; mapping is trivial because positions are fixed.
- **Benchmarks:** curated problems per angle. Grades above V15 stay provisional until several strong climbers agree; V17 on a board is essentially unproven, so it is the design ceiling, not a promise.
- **Licensing:** hold designs under CERN-OHL-S, the layout spec under CC-BY-SA, and the "OpenBoard" name protected so nobody sells unsafe prints under it.

### Roadmap

- **v1:** grid spec; design Foundation and Core sets (40–60 holds each); print, pull-test and mount them on part of your wall.
- **v1.5:** Pro set, benchmark problems, mirror support in the setter.
- **v2:** design-submission pipeline, online "build my board" configurator, global problem database.

## LEDs, licensing and community

Use an ESP32 with WLED for lights, Apache-2.0 for code, and make contributing easy for non-coders.

### LEDs

- **DIY path:** ESP32 running WLED, WS2811/WS2812 pixels near each hold, controlled via WLED's JSON API. The open-source [WLED-Climbing-Wall](https://github.com/AaronPatterson/WLED-Climbing-Wall) app already handles sparse, irregular grids.
- **Spray wall calibration:** light LEDs one by one, let the camera find them, and auto-assign each hold to its nearest LED.
- **OpenBoard:** one LED per grid position, no calibration needed.
- **Aurora boards:** Kilter/Tension boxes use Aurora's BLE protocol, already driven by Boardsesh, CruxCoach and Grip Connect; only relevant if you add board support.
- **Heat:** IP65 enclosure, shade, a correctly fused 5 V/12 V supply, conformal coating.

### Licensing

| Asset | Licence | Why |
| --- | --- | --- |
| App code | Apache-2.0 | Permissive + patent grant; matches Boardsesh |
| Model weights | Apache-2.0 | From Apache-licensed RF-DETR sizes |
| Dataset | CC-BY-4.0 + datasheet | Training uploads are opt-in |
| OpenBoard hold designs | CERN-OHL-S | Modified holds must stay open |
| OpenBoard layout spec | CC-BY-SA | Shared standard |

- Never ship SAM 3 or Depth Anything Base+ weights in the app.
- Don't publish STLs copying commercial holds; your Tension- and Full Send-style prints stay private twins. OpenBoard uses original designs only.

### Community

- "Good first issue" labels, CONTRIBUTING.md, ADRs, public roadmap, a Discord or Matrix channel, monthly releases.
- A "label 20 holds" or "print and pull-test a hold" path for non-coders.
- i18next from day one, with Arabic RTL as a Gulf differentiator.

## Features and roadmap

Ship the MVP on your own wall first, then open it up; effort assumes \~10–15 hours a week with Claude writing most code under your review.

### Feature priorities

| Priority | Feature | Phase |
| --- | --- | --- |
| P0 | Auto hold segmentation + fast correction editor | MVP |
| P0 | Metric calibration (markers/T-nuts) + IMU angle | MVP |
| P0 | Body-aware generator for a target V-grade, with beta sequence | MVP |
| P0 | Offline-first logbook, no account needed | MVP |
| P1 | Hold type, direction and size classifier | v1 |
| P1 | Grade predictor + WHR personal/community grades, per angle | v1 |
| P1 | Multi-angle problems (same problem graded at 20°/30°/40°) | v1 |
| P1 | OpenBoard spec + Foundation and Core hold sets | v1 |
| P1 | Sharing (links, QR, JSON export), benchmarks | v1 |
| P1 | ESP32/WLED LEDs with camera calibration | v1 |
| P1 | Arabic + English + RTL; accessibility | v1 |
| P2 | OpenBoard Pro set, mirror problems, benchmarks | v1.5 |
| P2 | 3D-printed hold digital twins: match detected holds to known meshes | v1.5 |
| P2 | "What hold to print next" recommender from coverage gaps | v1.5 |
| P2 | Video beta: pose estimation, hold usage, auto-logged sends | v2 |
| P2 | Training mode: circuits, pyramids, weakness-targeted sessions | v2 |
| P2 | OpenBoard submissions, configurator, global problem database | v2 |
| P3 | AR overlay of problems on the live wall | v2 |
| P3 | Physics climber (MuJoCo/Brax RL) to validate problems and find beta | v3 |
| P3 | Gym mode: multi-setter, reset versioning, analytics, comps | v3 |
| P3 | Multi-panel and cave walls from a 3D scan | v3 |

### Phases

**Phase 0: Foundations (2–3 weeks).** Install Node, Python (uv), Git, Expo, VS Code and Claude Code; create the repo, licence, CLAUDE.md and ADR template. Milestone: an Expo app showing your wall photo, and a notebook running SAM 3 on it with the prompt "climbing hold."

**Phase 1: MVP (8–12 weeks).**

1. Capture: photo + ArUco corners → homography → rectified wall in mm, plus an IMU angle screen.
2. Detection v0: server-side SAM 3 or a pretrained Roboflow model, corrected in an editor.
3. Detection v1: RF-DETR trained on merged data + 150 photos of your wall, exported to ExecuTorch/ONNX, running on-device.
4. Setter v0: body model, stance graph, beam search, heuristic difficulty; roles and beta shown.
5. SQLite logbook: send, attempt, flash, quality rating, suggested grade.

Exit criteria: wall setup under 3 minutes; 7 of 10 generated problems at your grade climbable without edits; median scale error under 2 cm against a tape measure.

**Phase 2: v1 (3–4 months).** Hold-type classifier with Blender synthetic data; grade model (target ≤ 1.0 grade MAE on board data, vs 0.87 state of the art); WHR grading; Supabase sync, sharing, Arabic, accessibility; ESP32 LEDs; OpenBoard spec with Foundation and Core sets printed and pull-tested; public beta and dataset v1 with a model card.

**Phase 3: Long-term (6–18 months).** OpenBoard Pro set and configurator, hold twins and print recommender, video beta, AR, physics climber, gym mode, multi-panel scans, LLM coach, optional upstreaming to Boardsesh.

### Repo structure

```
openspray/
├─ apps/
│  ├─ mobile/            # Expo (React Native, TypeScript)
│  └─ web/               # optional viewer / share pages / board configurator
├─ packages/
│  ├─ wall-geometry/     # homography, units, wall frame (fully tested)
│  ├─ setter/            # body model, stance graph, generator, scorer runtime
│  ├─ grading/           # WHR/Glicko, V/Font scales, angle offsets
│  ├─ schema/            # zod types + JSON schema: Wall, Hold, Problem, Ascent, Board
│  └─ led/               # WLED client, LED-to-hold mapping
├─ openboard/
│  ├─ spec/              # grid, positions, angles, versioning (CC-BY-SA)
│  ├─ holds/             # CadQuery/OpenSCAD sources, generated STLs (CERN-OHL-S)
│  ├─ print-profiles/    # slicer settings per material
│  └─ testing/           # pull-test protocol and logs
├─ ml/
│  ├─ datasets/          # dataset cards, merge scripts, licences
│  ├─ detection/         # RF-DETR training, eval, export
│  ├─ classification/    # hold type/direction model
│  ├─ grade_model/       # board data → features → set-transformer
│  └─ synthetic/         # Blender wall renders from STLs
├─ services/api/         # FastAPI: labelling, heavy inference, sync jobs
├─ firmware/             # WLED presets, wiring docs
├─ fixtures/my-wall/     # your wall photos + ground-truth holds
├─ docs/adr/             # architecture decision records
├─ CLAUDE.md
└─ LICENSE (Apache-2.0)
```

### Data strategy

1. Bootstrap: licence-checked Roboflow sets + SAM 3 pre-labels.
2. Gold set: 150–300 photos of your wall across angles and light, labelled in CVAT.
3. Synthetic: Blender renders from STLs for types and orientation.
4. Board data: MoonBoard (e.g. MoonBoardRNN's data), Tension/Aurora via BoardLib where terms allow, Boardsesh's public API. No Kilter scraping.
5. OpenBoard ascents: exact geometry + portable problems = the cleanest long-term dataset.
6. Flywheel: every correction, send and failed attempt (opt-in) becomes training data.

## Building it with Claude

Keep each session to one small, tested task, and keep the project's memory in the repo.

1. **Repo memory:** CLAUDE.md holds the stack, commands (`pnpm test`, `uv run pytest`), rules ("never add AGPL dependencies") and folder map. Record big decisions as ADRs (e.g. "ADR-003: holds stored in wall-frame mm; angle per problem").
2. **Small tasks:** not "build the setter," but "in packages/wall-geometry, write `computeHomography(imagePts, wallPts)` with unit tests using these four points." Ask Claude to plan first, review, then implement.
3. **Tests first:** Vitest for `packages/*`, pytest for ML. Golden tests on `fixtures/my-wall` ("detector finds ≥ 95% of the ground-truth holds").
4. **Learn as you go:** end each task with "explain this diff to an engineer new to TypeScript; what three concepts should I learn?" Keep `docs/learning-log.md`.
5. **Git safety net:** a branch per task, frequent commits, a PR even when solo, reviewed against CLAUDE.md.
6. **Parallel sessions carefully:** `ml/`, `apps/mobile` and `openboard/` can run in parallel since they share only `packages/schema`; never two sessions in one package.
7. **Climb to check:** after every setter change, generate 10 problems, climb them, log the verdicts. That is your eval set.
8. **Hardest thing first:** get on-device model export (ExecuTorch/ONNX in an Expo dev build) working by week 3–4.

## Caveats

- **Competitor claims:** Sprai, SprAIwall and Boulder Creator AI claims are unverified. The Stōkt/Crux comparison came from OwnClimb, a company selling a detection API.
- **BoulderBot internals** are undocumented; "Advanced Models" and its generator are inferred from changelogs.
- **Data rights:** Kilter/Aurora litigation continues in British Columbia. Check each board's terms and dataset licence before training or redistributing.
- **Licences shift:** SAM 3, Depth Anything V2 Base+ and RF-DETR XL/2XL have restrictive or custom terms; re-check at build time.
- **Transfer is unproven:** no published work shows board-trained grade models generalising to spray walls. Plan for ±1.5-grade error until you have your own ascents.
- **V17 is a ceiling, not a claim:** extreme board grades need broad community consensus before they mean anything.
- **Printed-hold safety:** home prints can fail. Pull-test every design, keep printed holds off high-fall positions until tested, and keep the app's "not certified" warning.
- **Landings:** have the generator avoid finishes above unsafe landing zones you mark during setup.
- **Effort estimates are rough** and ML training needs GPU time (Colab or cloud).

## Sources

- [BoulderBot App Store listing](https://apps.apple.com/us/app/boulderbot/id1601111003) · [BoulderBot FAQ](https://www.boulderbot.io/faq.html) · [BoulderBot on Google Play](https://play.google.com/store/apps/details?id=com.boulderbot.app.android)
- [OwnClimb: board climbing apps compared](https://ownclimb.com/blog/board-climbing-apps-compared) · [Stōkt](https://www.getstokt.com/) · [Sprai privacy policy](https://getsprai.com/privacy)
- [Boardsesh](https://github.com/boardsesh/boardsesh) · [Boardsesh spray-wall reset PR](https://github.com/boardsesh/boardsesh/pull/5492) · [Boardhang Kilter notes](https://github.com/boardhang/boardhang-app/issues/143)
- [Ultralytics licence](https://www.ultralytics.com/license) · [Roboflow licensing](https://roboflow.com/licensing) · [SAM 3](https://github.com/facebookresearch/sam3) · [react-native-executorch](https://github.com/software-mansion/react-native-executorch)
- [MoonBoardRNN](https://github.com/jrchang612/MoonBoardRNN) · [Board-to-Board](https://arxiv.org/abs/2311.12419) · [PointGrade](https://arxiv.org/abs/2609.17770) · [kilterboardie](https://github.com/Pa-Sto/kilterboardie) · [GenClimb](https://huggingface.co/stfamod/genclimb-large-quantized)
- [climbing\_ratings (WHR)](https://github.com/p00ya/climbing_ratings) · [Bayesian grade scale](https://arxiv.org/abs/2111.08140) · [Grading bias review](https://pmc.ncbi.nlm.nih.gov/articles/PMC11881084/)
- [BoardLib](https://github.com/lemeryfertitta/BoardLib) · [WLED-Climbing-Wall](https://github.com/AaronPatterson/WLED-Climbing-Wall)
