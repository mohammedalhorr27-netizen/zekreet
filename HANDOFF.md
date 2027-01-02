# Zekreet Board: project handoff

> **ملخص بالعربي:** هذا الملف يجمع مشروع زكريت بورد كاملًا لنقله إلى حسابك الثاني في Claude: كود التطبيق 2.2 مع تاريخه، وملفات المسكات الـ180، والعروض الأربعة، والمستندات، وملفات جدار التسلق (PDF)، وسجلّ المحادثة. في الحساب الجديد افتح جلسة Claude Code وقل له: «اقرأ HANDOFF.md ثم history/conversation-log.md وكمّل من هناك». الـ Artifacts لا تنتقل ملكيتها بين الحسابات: إمّا تشاركها من الحساب القديم (زر Share) أو تطلب من Claude في الحساب الجديد يعيد إنشاءها من الملفات الموجودة هنا (الطريقة في القسم 5).
>
> **على GitHub:** كل المشروع في مستودع خاص واحد `mohammedalhorr27-netizen/zekreet`، والتطبيق 2.5 مع تاريخه في مجلد `app/`.
>
> **تحديث 23 نوفمبر 2026:** أضواء LED استُبدلت بجهاز ليزر (Zekreet Laser) يرسم المسار على المسكات. التطبيق 2.5 يتحكم فيه عبر البلوتوث، ودليل البناء بالأسلاك المصححة في مستند «Zekreet Laser: build guide». لم يُجرَّب على الجهاز الحقيقي بعد.

Exported 2026-11-03 from the Claude Code session that built everything below (owner: Mohammed). Start a new Claude
session with this folder and give it this file first, then `history/conversation-log.md`.

---

## 1. What Zekreet Board is

Zekreet Board is a standard home and gym climbing board, made in Qatar and named after the mushroom rocks of Zekreet.
The board is 2.80 × 3.95 m and tilts from 0° to 40°. It has three parts:
- **Holds in the app (2.7, 2 Jan 2027):** Set 09 (R1, `holds-set09/`), 224 holds on the 2.44 × 3.66 m board, with 1000 problems V0–V8. Unrated and untested: no mounting or climbing until it has passed strength tests. Pipeline: `app/tools/holds/set09/README.md`.
- **Holds:** Set 04 (v13, `holds-v13/`, 2 Dec 2026): 264 holds in one fixed, mirrored layout (96 mirrored pairs, 8 centre holds, 64 screw-on small holds and feet), designed in code and 3D printed in ASA.
  Earlier sets (Set 01 v8–v10, Set 02 v11) are described in section 3 and at the end of this file.
- **Route display:** since 2026-11-23 the **Zekreet Laser**, a galvo laser projector that draws each problem on the
  holds (two rings start, ring hand, square finish, triangle foot). It replaces the LED under every hold. The LED
  controller and its docs still exist (app and firmware support both).
- **App:** a phone app (Capacitor, Android and iPhone) with 500 built-in problems, an AI route setter, training plans
  and 11 languages including Arabic.

Brand: maroon `#8A1538` (primary), army green `#4B5320`, olive brown `#6B5A36`, stone grey `#8C8A85`, black
`#1A0D10`, cream `#F4ECDE`. Latin fonts are Barlow / Barlow Condensed; Arabic fonts are Cairo (headings) and IBM Plex
Sans Arabic (text). The logo is a limestone mushroom rock in a maroon circle (SVG inside the deck cover slides).

## 2. What's in this folder

| Folder | What it holds |
|---|---|
| `app-source/zekreet-board-app/` | The app as exported on 2026-11-03 (version 2.2, 13 commits). **Newer versions:** 2.3/2.4 are on the owner's GitHub; 2.5 (the laser) was delivered on 2026-11-23 as `zekreet-app-2.5-laser.zip` (changed files over 2.4 plus two git patches; see section 3). |
| `repo/` | The original workspace: the Claude Design handoff (`README.md`, `chats/`, `project/`), the hold generator (`holdgen/`), the print files (`print/`) and the delivered app builds (`app-update/`). |
| `artifacts/decks/` | The 4 slide decks: investor EN/AR and hackathon EN/AR. Each has `project/` (deck.json + one HTML file per slide, with speaker notes in `<aside>`), `assets/` (the images), `preview.html` (offline view with notes) and a PDF. |
| `artifacts/docs/` | The 8 Claude Docs as Markdown. Images and charts inside the docs became text placeholders. |
| `artifacts/pages/` | The 6 HTML pages (Zekreet board app preview, the Set 01 v8 hold catalogue, the OpenBoard hold page, the Batch 1 print checklist, and two Claude Design "Bouldering Holds" bundles). |
| `spray-wall/` | The two Arabic PDFs for the 2.80 × 3.95 m tilting wall (owner's guide, 9 pages; carpenter and welder drawings, 14 sheets) and the Python generator that drew them (`generator/`). |
| `firmware-builds/` | LED controller firmware 1.1.0 (`zekreet-leds-1.1.0.bin` for updates, `-full.bin` for a first flash over USB). The firmware source is in the app's `firmware/` folder. |
| `history/` | `conversation-log.md`: every owner message, Claude's replies and the 4 context summaries (tool output left out). `handoff-brief-2026-10-09.md`: the brief from the earlier design session. |
| `your-uploads/` | Files the owner uploaded: the 2.0 app zip, the hackathon PPTX and the voice note. |

Left out on purpose:
- **Raw STL folder and the combined print zips** (`repo/print/stl`, `repo/print/zip`, 636 MB). They are byte-for-byte
  copies of what's kept: every STL is inside `repo/print/zip-stl/` (checked by CRC), and the 3MF files are in
  `repo/print/3mf/`.
- **`node_modules`** and native build output. Rebuild them with `npm ci && npm run build && npx cap sync`.
- **Access tokens and scratch files** from the old container.

## 3. Status of each part

### Zekreet Laser (route display, app 2.5, firmware 2.0.0): designed 2026-11-23, not built yet
The owner ordered the parts from two LZRvision DIY guides (AI-written PDFs) and decided to use a laser projector
instead of the LEDs. Those guides had three wiring mistakes and an unsafe laser; all are fixed in the build guide.
- **Hardware:** classic ESP32 (NodeMCU), MCP4922 DAC on **3.3 V** (VDD, VREFA/B and SHDN pin 9 to 3.3 V), TL072 level
  shifter with **three 20 kΩ per axis** (to +5 V, to GND, feedback: out = 3·in − 5 V), 20 kpps galvo set with its ±15 V
  supply, LM2596 to 5.00 V, and a **≤5 mW** TTL laser (5 mW 520 nm diode module, or the 30 mW 532MD-30 behind an ND
  OD 0.8 + IR-cut filter until it arrives; never the RGB-500).
- **Hardware cut-off:** GPIO25 toggles once per beam point and feeds a charge pump (100 nF, 2× 1N4148, 470 nF ∥ 47 kΩ)
  → Q2 → Q1 (BC547), which holds laser TTL low unless the pump runs. Simulated: off about 12 ms after the beam loop
  stops. GPIO4 → 330 Ω → TTL+, 10 kΩ pull-down.
- **Mount:** fixed (not a tripod), about 2.4 m up and 5.5–6 m in front of the hinge line for a ±20–23° galvo (table in
  the guide), aimed about 0.9 m out and 2.2 m up.
- **Firmware:** the app's `laser/` folder. Same Bluetooth service and frames as the LED controller, plus `R` (holes
  with roles), `A` (board angle), `K` (calibration: nine crosses A1 G1 M1 / A10 G10 M10 / A19 G19 M19 per angle 0–40,
  fitted through a two-mirror bend model plus a correction) and `Q` (tuning). Safety: laser off at start, frames must
  keep moving, nothing lit off the board or at an uncalibrated angle, idle off, beam paused for flash writes and
  updates, watchdog. Compiles for the ESP32 (Arduino-ESP32 2.0.17, NimBLE 1.4.3); host tests 2,745 pass (projector
  model: a few mm with nine points; app's bytes; state rules). **Not run on hardware.**
- **App 2.5:** the board lights know the laser (info features bit 1): shows go as `R` with shape per role, the angle
  button also sets the laser's angle, Board lights has "Line up the laser for {a}°" (arrows, small/big steps, fill the
  middle from the corners, swap left/right or top/bottom, fine tuning: ring size, lines between holds, laser timing),
  the Board tab has a Laser check, and firmware updates take `ZKLASER:` images (2.0.0 bundled). 41 new texts in all 10
  languages. `npm run check`: 20 passed (new: "board lights: laser"), sync skipped. Built on the 2.4 files the owner
  uploaded (2.2 source + `zekreet-app-2.4-changes.zip`); the patches apply cleanly to that 2.4.
  **Connects on its own:** the bulb finds the nearest Zekreet Laser with no list (`ZK_NATIVE.ble.find`), then the app
  reconnects at start, on resume and whenever a route is on screen (`lightsAuto()`, every 20 s at most; switch
  "Connect on its own" in Board lights). Laser firmware splits replies longer than one Bluetooth packet.
  `npm run check`: 21 passed. **APK:** `Zekreet-Board-2.5.apk` (debug, versionCode 25, project debug key, laser
  firmware 2.0.0 inside) built here on 2026-11-23 with Android SDK 36 (Maven Central gave 429s, so the build used
  Google's mirror of it via a local Gradle init script; nothing in the project changed for that). **Still to do:** put
  it on the GitHub repo (`git am patches/*.patch`, five patches).
  **Bug hunt (2026-11-23):** lint over the whole app, a random tap test (`monkey.mjs` in the session: about 16,000
  taps in all 11 languages, 150 different buttons, hit-tested like real fingers), a deleted-problem scenario, broken
  imports, the data of all 500 problems, and the 10 sync checks (first run since the export; firebase-tools
  installed with `npm install --no-save firebase-tools`). Fixed: a closing sheet could be tapped, so a double tap on
  Save logged a second, empty entry; the log toast always said "Send logged"; wall view closed on a deleted problem
  (now skips it); a session with only deleted sends showed V-Infinity; problems saved without a name said "by You" in
  English in every language; two old-layout notices at once. Laser: crosses stuck after a dropped phone, the
  not-lined-up note after every reconnect, settings saved on every connect. `npm run check`: 32 passed (sync
  included); laser host tests 2,749. New check "fixed: double tap on Save, log toast, deleted problems, setter name".
- **Docs:** "Zekreet Laser: build guide" (Claude doc, link below; parts, corrected wiring with a diagram, first
  power-on tests including the cut-off test, mount table, lining up, fine tuning). Firmware notes:
  `laser/README.md` (also in this Project as `zekreet/laser/README.md`).
- **What it changes elsewhere:** the carpenter no longer needs the 463 LED holes (the rev 3 drawings still show them),
  and the two LED docs and the decks still describe LEDs.

### Holds (Set 01, v8): done
- **How they're made:** true 3D signed-distance modelling, then meshing and exact boolean cuts for the bolt and screw
  holes. Every file is checked to be watertight, one body, with a flat back.
- **Files:** generator `repo/holdgen/`; print files `repo/print/` (`README.txt` has the print settings and hardware);
  catalogue page `repo/print/index.html`.
- **Grades:** V0 jugs to V4 crimps, in hold families including Zekreet Limestone.
- **Hardware:**
  - Bolt-on holds: M10 ISO 4762 bolt with a DIN 125 washer, about 4 Nm maximum.
  - Anti-spin and screw-on holds: 5 mm countersunk wood screws.
  - Holds thinner than 25 mm at the fixing are screw-on.
- **Print:** ASA, 6 walls.

### Holds (Set 01 ASA v10, app 2.4): designed 2026-11-10, not printed yet
v10 replaces v9. It was designed after the owner confirmed nothing was built or printed, so it changes the layout and
the LED positions.
- **A kit of 25 shapes, printed 228 times:** 164 hand holds, 14 in the foot band, 50 foot chips. v9 had 226 one-off
  holds. Every copy of a shape is the same; the shape's code (J1, E19, K2 ...) is sunk into its back.
- **Plastic:** about 13 kg of ASA against about 30 kg for v9 (24.4 L against 52.5 L solid). Both are estimates from
  volume and surface, not slicer output. The wall is the back of every edge, as on a wooden board.
- **Hardware:** 92 M10 × 35 bolts on DIN 9021 washers and 450 wood screws, all 5 × 30. Only the 92 bolt-on holds need
  a T-nut.
- **Print:** one profile for everything (6 walls, 30 % gyroid, flat back down, no supports), Bambu X1C / P1S.
- **Grades:** worked out from each shape's dimensions (`repo/holdgen10/shapes10.py`): lip depth, radius and incut,
  pinch flare, sloper rim angle. Colour is the grade at 0°: sand V0, army green V1, olive brown V2, stone gray V3,
  maroon V4, black for the foot chips.
- **Layout:** mirrored about column G, each grade spread evenly, finishes on rows 18–19
  (`tools/holds/place10.py` in the app, seed 13).
- **Lights:** every LED is 85 mm below its T-nut, main and offset grid; every shape stays within 70 mm of its fixing.
  The two LED docs and the carpenter drawings (rev 3) say so. The rev 2 PDFs are in `spray-wall/rev2/`. (With the
  laser the 70 mm rule still matters: the laser's rings, 80 mm radius by default, go round the hold.)
- **Files:**
  - Generator: `repo/holdgen10/` (`shapes10.py`, `holds10.py`, `build10.py`, `package10.py`, `catalogue10.py`,
    `app_pics10.py`). It reuses the mesher in `repo/holdgen9/`.
  - Print files: `repo/set01-v10/` (`3mf/`, `stl/`, `report/`, `shapes.csv`, `board.csv`, `README.txt`, `zip/`).
- **Checks:** all 25 files re-loaded as a slicer reads them: watertight, right number of fixing holes, no zero-area
  faces, flat back, solid plastic round every bore. All 463 LEDs clear of all 228 holds (closest edge 18 mm) and of the
  frame timber.
- **App 2.4** (commit `bb21cbf`): set id `S01v10`, 500 new built-in problems (`z10-…`; 95 % within 0.3 of their grade,
  93 % with nothing dull or awkward, all 500 grade the same mirrored), one picture per shape, 11 languages.
  `npm run check`: 19 passed, sync skipped. `CHANGES-2.4.md` is the owner's guide.
- **What v10 gives up:** the themed look of v9; the easiest built-in problems at 40° are V2.
- **Next:** print J1, M2, E19, E10, P1, S2, K2 and F2, proof-load them, then print the rest.

### Holds (Set 01 ASA v9, app 2.3): superseded by v10
- **What changed from v8:** the same 180 holds sit on the same T-nuts, with every bolt in the same place. The layout,
  the problems you set and the LED drill map don't change (all 463 LED positions were checked against v8's).
  - **Grades at 0°.** Each hold's label grade is now its grade at 0°. From V1 up, each hold takes the next tier's
    grip. At 0° the hand holds run V0–V4, 35–37 per grade.
  - **Holds that got only part of the change:** H060, H126, H129, H159 and H161. Of these, H060, H129 and H161 keep
    their v8 grade. The `v9_note` column in holds.csv says why.
  - **Washers:** 80 of the 184 bolt-ons take a DIN 9021 30 mm washer in a 32 mm counterbore; the other 104 keep
    DIN 125.
  - **Foot chips:** 46 foot chips, H181–H226 (34 round, 12 bar), on the offset holes in rows 1.5–4.5.
- **Files:**
  - Generator: `repo/holdgen9/` (`spec9.py` → `build9.py` → `package9.py`, `catalogue9.py`, `app_export9.py`,
    `app_pics9.py`).
  - Print files: `repo/set01-v9/` (`3mf/`, `stl/`, `report/`, `holds.csv`, `README.txt`).
  - Zips: `repo/set01-v9/zip/`, one per grade plus FOOT. They carry 3MF only; the STLs are 1.1 GB.
- **Checks:** all 226 files were re-loaded as a slicer reads them and pass every check (watertight, one body, genus
  equal to the number of fixing holes, no zero-area faces, flat back facing down).
  - The mesher puts z = 0 half-way between grid planes. This fixed seven holds that had a doubled skin at the bed.
- **App 2.3:**
  - Set id `S01v9`, compatible with `S01v8`.
  - 500 new built-in problems (`z9-…`), set again on 2026-11-06 with a two-hand grade model. The model allows
    skipped holds, matches and crosses, knows each hold's pull direction and uses hand holds as feet.
  - The problems were picked for grade fit and fun: 97 % sit within 0.3 of their grade's centre, and 88 % have nothing
    dull or awkward flagged. The first draft scored 67 % and 17 % on the same measures.
  - `tools/holds/review.cjs` reviews the library. 196 problems use foot chips, as feet only.
  - The v8 library is retired; logged sends on it stay linked.
  - New hold pictures, What's new, 11 languages.
  - `npm run check`: 19 passed, sync skipped.
  - Committed in the app repo (`2895de7`, problems `a9f9fb2`); `CHANGES-2.3.md` is the owner's guide.
- **Next:** print one hold of each kind, proof-load it, then print the rest. Climb at 0° and vote on grades.

### App 2.2: done and tested
- **Location:** `app-source/zekreet-board-app/` (see its `README.md`, `CLAUDE.md` and `CHANGES-2.1.md`/`CHANGES-2.2.md`).
- **Features:**
  - 500 built-in problems, 100 per angle at 0/10/20/30/40°. Each grade at each angle has a benchmark. The grades are
    estimates until people climb and vote.
  - The same hold placement at every angle (the board is standard; only the difficulty changes with the angle).
  - Hold pictures and a gallery.
  - Arabic fonts Cairo + IBM Plex Sans Arabic.
  - Controller firmware updates over Bluetooth (firmware 1.1).
  - Sync between phones through Firebase board groups.
- **Checks:** `npm run check` has 29 checks. On 2026-11-03, for this export, 19 passed; the 10 sync checks were
  skipped because they need firebase-tools (see the top of `scripts/sync-check.mjs`).
  - The browser checks need Chrome. On Linux, set `CHROME` to a script that runs chrome with `--no-sandbox`.
- **Rule from CLAUDE.md:** hold and problem data are generated by `tools/holds/` and are never hand-edited in
  `data.js`.
- **Builds delivered** (`repo/app-update/`):
  - `Zekreet-Board-2.2.apk`: a debug build signed with the project's own debug key (`android/app/zekreet-debug.keystore`,
    in git), so later debug builds install over it.
  - `Zekreet-Board-2.2-iOS-Xcode.zip`: a ready Xcode project; `BUILD-ON-MAC.md` explains it.
- **Play Store release:** must be signed with the owner's release keystore. It lives on the owner's PC, in
  `~/Documents/Zekreet signing/keystore.properties` or wherever `ZEKREET_SIGNING` points. It is **not** in this bundle.
- **iPhone:** two routes, neither tried yet.
  - **Codemagic:** `codemagic.yaml` + `TESTFLIGHT.md` build and upload to App Store Connect. It needs the app in a
    GitHub repo, an Apple Developer account and an App Store Connect API key.
  - **A friend's Mac:** build with Xcode from the iOS zip.
  - Bundle ID `qa.zekreet.board`, version 2.2 build 22.

### LED board lights: replaced by the Zekreet Laser on 2026-11-23
- Kept for reference: the app and the LED firmware still support an LED controller.
- **Firmware 1.1.0:** source in the app's `firmware/` (PlatformIO, ESP32-S3), builds in `firmware-builds/`.
- **First flash:** a controller on 1.0 needs `zekreet-leds-1.1.0-full.bin` flashed over USB once, with PlatformIO's
  Upload or from Chrome at address 0x0. After that it updates from the app (`CHANGES-2.2.md` and
  `firmware/README.md` have the steps).
- **Install and integration:** two of the docs cover it (carpenter install guide, full integration plan). Not needed
  for the laser.

### Spray wall (2.80 × 3.95 m, tilts 0–40°): drawings done
- **Design:** freestanding, with no drilling into the house. A welder makes a steel base frame with telescopic struts;
  the carpenter makes a timber panel.
  - Panel: 6 marine-ply sheets, joists, a steel strongback.
  - Hinges: 6 at 310 mm height.
- **Key numbers:**

  | Item | Value |
  |---|---|
  | Panel | about 343 kg |
  | Steel | about 400 kg |
  | Footprint | 3200 × 3700 mm |
  | Top height | 4260 mm at 0°, 3441 mm at 40° |
  | Overhang at 40° | 2539 mm |
  | Strut lengths, pin to pin | 1620 / 1780 / 2025 / 2323 / 2649 mm for 0/10/20/30/40° |

- **Single source of truth:** `spray-wall/generator/design.py`. It reads the LED drill map from this bundle's
  `repo/` (or from `ZEKREET_REPO`). To regenerate, from `spray-wall/generator/`:

  ```bash
  python3 carpenter.py c.html && node pdf.js c.html carpenter.pdf
  python3 owner.py o.html && node pdf.js o.html owner.pdf
  ```

  This needs Python with Pillow, and Node with Playwright. The `render_test*.py` files are old experiments.
- **Advice:** have a local structural engineer or the welder confirm the steel sizes before building.
- **With the laser:** skip the LED drill sheet (463 holes of 13 mm). Leave room for the projector mount about
  5.5–6 m in front of the hinge line, 2.4 m up.

- **Rev 4 proposal (2026-11-11): timber angle mechanism.** A carpenter-built replacement for the steel rear frame,
  struts and chain block: two timber struts (a bar sliding in a sleeve) locked by two M16 bolts each, a low timber
  rear frame so the lock bolts stay below 1.9 m at every angle, and one hand winch with a load brake. No welding;
  about 0.56 m³ of timber. Strut pull in the overload case is 9.7 kN (Rev 3: 6.2 kN). First-pass Eurocode 5 checks
  pass (highest use 91 %). Not built, not engineer-checked, and the carpenter drawings still show the steel frame.
  See `docs/frame-rev4-timber-mechanism.md`; code in `spray-wall/rev4/`.

### Decks: done, two image slots left for the owner
- **Investor deck** (38 slides, EN + AR): for QSTP / QDB. It asks for 150,000 QAR. Prices in the deck:
  - build cost 8,000 QAR;
  - home board 12,900 QAR;
  - gym, school or centre board 18,900 QAR.
- **Hackathon deck** (13 slides, EN + AR, 7 minutes): for the Innovation Hackathon in Community Sport, track Tech for
  Community Sport, team "Zekreet Board 4". The speaker notes carry timings.
- **Out of date:** all four decks still say 180 holds and describe LED lights under the holds.
- **Still to do (the owner said they'd do these):**
  - the AI-generated board picture on the hackathon "solution" slide;
  - the Zekreet rock photo on the hackathon "zekreet" slide.

  Both are dashed frames.

## 4. Open items and next steps
1. Build the Zekreet Laser from the build guide: buy the added parts and a 5 mW laser, wire it, run the first
   power-on tests (the cut-off test before anything else), mount it, line it up at each angle.
2. Put app 2.5 on GitHub (`git am` the patches from `zekreet-app-2.5-laser.zip` onto 2.4). The 2.5 APK is built.
3. Print and test the Set 04 pilot (`holds-v13/PILOT.md`), then print Set 04 and mount it from `holds-v13/layout.csv`. (Set 01 v10 in `repo/set01-v10/zip/` is the older printable set.)
4. Build the wall from the spray-wall PDFs (skip the LED holes).
5. Set up Firebase for sync between phones (`SYNC.md` in the app; about 20 minutes).
6. Get the iPhone build onto TestFlight (Codemagic or a Mac).
7. Sign and publish the Android release with the release keystore from the PC.
8. Collect real grades from climbers to replace the estimated grades.
9. Add the two images to the hackathon decks; update the decks for v10 and the laser.

## 5. Moving to the new Claude account

Artifacts (decks, docs, pages) stay owned by the old account; there is no transfer button. Two options:
- **Share them:** in the old account, open each link below → **Share** → add the new account's email. This keeps the
  originals and their links.
- **Recreate them in the new account from this folder:** upload the files to a new Claude session and ask, for
  example:
  - Deck: *"Create a Slides deck from `artifacts/decks/investor-en/project/` (deck.json and slides/). Upload the images
    in `assets/` and point each `/_blob/<id>` in the slides at the uploaded copy of `assets/<id>.*`."*
  - Doc: *"Create a doc from `artifacts/docs/<name>.md`."*
  - Page: *"Publish `artifacts/pages/<name>.html` as an artifact."* For the Set 01 catalogue, publish
    `pages/set01-v8/index.html` with `board.webp` and `web/` as supporting files.

**Migrated 2026-11-04.** All 18 artifacts were recreated in the new account; the table below now holds the new links. (The image and diagram slots inside the docs did not survive the export and show as a short italic note.)

The links (new account):

| Kind | Title | Link |
|---|---|---|
| Deck | Zekreetboard Pitch Deck (EN, investor) | https://claude.ai/artifact/2858fNw2kJ9VJrbmi9pqZ4 |
| Deck | عرض زكريت بورد (AR, investor) | https://claude.ai/artifact/NS7Q2LhZ1tCKNAsVDTL4Mr |
| Deck | Zekreet Board Hackathon Pitch (EN) | https://claude.ai/artifact/Un6TndZgijiakxXKKLV4jt |
| Deck | عرض زكريت بورد للهاكاثون (AR) | https://claude.ai/artifact/2H3H4bAcYR2yWamURvF1hc |
| Doc | **Zekreet Laser: build guide (made 2026-11-23)** | https://claude.ai/artifact/XyLZZBDEhKVvvruQFPzrde |
| Doc | Zekreet board app: the plan to make it the best home-board app | https://claude.ai/artifact/GkZx2ukVnxKAayDANY2Wq4 |
| Doc | Zekreet board LED lights: install guide for the carpenter (replaced by the laser) | https://claude.ai/artifact/BmDbHnmZ4gow8sBmzTbCMb |
| Doc | Zekreet board LED lights: the full integration plan (replaced by the laser) | https://claude.ai/artifact/EFW1QW1XHncUcHBjttc89x |
| Doc | Spray Wall — Owner's Plan | https://claude.ai/artifact/VZo5418N6p7hCWhWDUQCns |
| Doc | خطة النجارة — جدار تسلق منزلي | https://claude.ai/artifact/UdEUbzYZD8nKQ1jcdMDfJP |
| Doc | Home Spray Wall — Build Plan | https://claude.ai/artifact/1x16evSTJMLg3XrvWrVp7f |
| Doc | 3D Printing Plan — Spray Wall Holds | https://claude.ai/artifact/9DBddWRcWTSJcEDgg1JHDw |
| Doc | OpenSpray: Open-Source AI Route-Setting App + OpenBoard | https://claude.ai/artifact/DKDhG8kCyXzFBgrs5gpy3b |
| Page | Zekreet board (app preview) | https://claude.ai/artifact/NJ1G4JWxzTkdHGEByMKNNo |
| Page | Set 01 v8 hold catalogue | https://claude.ai/artifact/EwC4A2pq3VrTgMGvYJAXHM |
| Page | Zekreet Set 01 v9 (hold catalogue, made 2026-11-05) | https://claude.ai/artifact/MwHj9DLRHqJGDnaonhPPyX |
| Page | Zekreet Set 01 v10 (hold catalogue, made 2026-11-10; replaces v9) | https://claude.ai/artifact/8PBP9c7iDYAV1GiPioWex1 |
| Page | Zekreet Frame Rev 4 (timber angle mechanism, proposal, made 2026-11-11) | https://claude.ai/artifact/H4wzMqAsQLj1rciy9ysK9Y |
| Page | Bouldering Holds (Claude Design bundle A) | https://claude.ai/artifact/3oqy53R6b2BouzPHfjmLCe |
| Page | Bouldering Holds (Claude Design bundle B) | https://claude.ai/artifact/Ptxa5hPQTv6ejPrRUQS7Tm |
| Page | OpenBoard holds | https://claude.ai/artifact/TmfssX2FbfW69tKFugMbcf |
| Page | Batch 1 holds (print checklist) | https://claude.ai/artifact/KBqqVhMxsMPNas8RrHBoeb |

**Code on GitHub (23 Nov 2026):** everything is in one private repo, `mohammedalhorr27-netizen/zekreet`. The app (2.5, full
history) is in `app/`; the rest is at the top level (see `README.md`). Folder names below that say `app-source/zekreet-board-app/`
now mean `app/`. Start a Claude Code session on the repo and say: *"Read HANDOFF.md and history/conversation-log.md, then continue."*
For Codemagic, point the build at the `app/` folder (set the working directory in `codemagic.yaml` or the workflow settings).

**Conversation history** can't be moved between accounts. `history/conversation-log.md` is the record of it.


## Set 04 (v13) holds, 2 Dec 2026

**Status:** replaces Set 03 as the current hold set. Nothing is printed yet. Print and test the 13-hold pilot in `holds-v13/PILOT.md` before the rest.

**Why:** the owner asked for a new set that learns from MoonBoard, Kilter and Tension, fixes Set 03's weak points and keeps its advantages. The rules come from the research report "Zekreet Board Set 04: Design Rules Learned from MoonBoard, Kilter and Tension" (2 Dec 2026). `holds-v13/REVIEW.md` goes through Set 03's weak points, the 11 advantages kept, and 12 places where Set 04 departs from the report.

**What changed from Set 03:**
- **A standard board:** every hold has a fixed T-nut (or screw position) and turn in `holds-v13/layout.csv`, mirrored about column G. That is 25 hand holds per m², a foot zone at the bottom 0.45 m and 8 matchable finish jugs on row 19. 244 T-nuts stay free.
- **Mix:** 264 holds.
  - Bolt-on: 96 mirrored pairs (same grip, different theme skin) and 8 symmetric centre holds.
  - Screw-on, no T-nut: 12 micro crimps, 40 foot chips, 12 smear pads.
- **Fixing:**
  - Bolt-on holds have one or two 6 mm pins, which carry the EN rotation torque alone.
  - The DIN 9021 washer presses into an open Ø31 counterbore with crush ribs, so no print pauses.
  - Screw-on holds use two 5 mm screws, with at most 1.6 kN pull-out per screw at 2.4 kN.
  - 411 screws in all (Set 03: 532 for 180 holds).
- **Grips:** lips at least 3.2 mm round (Tension's 1/8-inch rule; Set 03: 1.5 mm), and back corners at least max(3 mm, depth/4). Depth is now *effective* depth, measured from where the lip's round starts.
- **Stress check:** the across-layer stress is multiplied by a mesh factor of 1.10–1.25 (by corner radius) before the same limits apply.
- **Labels:** the hold number and an up arrow are engraved in every base.

**Results:**
- All 264 pass.
- Worst across-layer stress is 7.0 MPa (factor applied) and worst von Mises 11.8 MPa. Breaking load is at least 7.5 kN (median 13.3).
- Smallest contact radius is 2.74 mm (3.2 rule with a 15 % measuring allowance) and the worst crease is 18°.
- Holds are 55–162 mm across, averaging 175 g solid. The set is 46 kg of ASA solid, about 1,700 printer-hours. A light recipe (8 walls, 20 % gyroid, solid core round the bolt) would be about 28 kg if the pilot passes it.
- Grades at 0°: 52 easy / 60 V2 / 66 V3 / 34 V4–V5, plus 52 feet.

**Open:**
- **Foot chips** are checked with a foot's load (down along the wall and 30° to each side), not the hand-hold load (down and 20° out). The pilot breaks one chip each way.
- **Weight:** the report's gram targets for crimps and edges were not reached (crimps 122–155 g, edges 150–193 g). The M10 counterbore, pin reach and the stricter stress check need the body.
- **Pinches** are all 66–70 mm wide; their difficulty comes from the faces.
- **Floors:** the floor ladder (10/12/15 mm under the washer) still needs the coupon test in `PILOT.md`.
- **Generator:** `holds-v13/run_all.sh` rebuilds the set (two shards, then the L holds alone, then a retry pass with 5 repair rounds). On this 8 GB machine a full build takes about 10–12 hours.

**Next:**
1. Print and test the pilot (`holds-v13/PILOT.md`), including the material bars and the floor-ladder discs.
2. Then put Set 04 into the app: hold data from `holds.csv`, positions and turns from `layout.csv`, benchmarks per the README.

## Set 03 (v12) holds, 2 Dec 2026

**Status:** replaced by Set 04 (v13) on 2 Dec 2026. Before that it replaced Set 02 as the current hold set. Nothing was printed.

**Why:** the owner asked for a final set without Set 02's weak points. The rules come from the research report "Zekreet Board Set 03: Fixing the Negatives of Set 02 (v11)" (1 Dec 2026). `holds-v12/REVIEW.md` ranks the weak points, says what changed, and lists 9 places where Set 03 departs from the report.

**What changed from Set 02:**
- **Bolts:** ISO 7380 M10 button heads. XS/S/M holds have a captive DIN 9021 washer, so each plate pauses once (12.8 or 14.8 mm). Torque is 8 or 10 Nm.
- **Spinning:** 2–4 anti-spin screws per hold carry twice the EN rotation torque on their own; friction isn't counted.
- **Envelopes:** each hold stays within 55 mm (dense) or 85 mm (mainline) of its bolt, so neighbouring T-nuts stay usable.
- **Small edges:** elliptical lips, at least 60 % of every ledge flat, and incut measured on the finished file.
- **Grades:** each hand hold is built to a target tier. Result: 36 easy / 42 V2 / 38 V3 / 25 V4–V5, plus 39 feet and smear pads.
- **Strength:** limits of 7 MPa across the layers and 12 MPa von Mises at 2.4 kN, at most 4 MPa under preload alone, and a breaking load of at least 7.2 kN. The solver now meshes the export surface, simplified by curvature.

**Results:**
- All 180 pass.
- Worst across-layer stress is 7.0 MPa (p99.9) and worst von Mises 10.1 MPa. Breaking load is at least 8.8 kN (median 14.6).
- Smallest contact radius is 1.35 mm and the worst crease where fingers go is 20°.
- Holds are 76–151 mm across. The set is 42 kg of ASA solid, or 30 kg with infill, about 1,150 printer-hours.

**Open:**
- **Mesh check:** a finer mesh reads 10–25 % more stress at the back corner of small edges (crimp 6.8 → 8.4 MPa). On those, the 7 MPa limit is probably exceeded in reality; the breaking load stays above 7.2 kN. The pilot's break test decides it.
- **Floor ladder:** the 10/12/15 mm floors under the washer need the coupon test in `PILOT.md`. If they fail, the fallback is 12/15/18 mm, a one-line change in `rules.py`.
- **Generator:** `holds-v12/run_all.sh` rebuilds the set. Holds with a passing report are skipped. On this 8 GB machine it runs one finite-element solve at a time, and the L holds alone.

**Next:**
Superseded by Set 04's next steps.

## Set 02 (v11) holds, 30 Nov 2026 (rebuilt 1 Dec 2026)

**Status:** replaced by Set 03 (v12) on 2 Dec 2026. It replaced v10. Nothing has been printed or tested on the wall yet.

**Rebuilt on 1 Dec 2026** after the owner found some lips sharp and disliked the pockets:
- Rounder lips (0.2 × depth, 3–8 mm), a finer surface mesh, smoothed sloping sides, and a new crease check on the exported STL.
- The 10 pockets were replaced by open 2- and 3-finger edges with rounded side walls.

**Contents** (all in `holds-v11/`):
- 180 holds, every one different.
- Every hold bolts to an M10 T-nut:
  - the bolt sits on a DIN 9021 30 mm washer, on 15–25 mm of solid ASA;
  - each hold also gets 1–2 anti-spin screws (5×25).
- Four themes mixed through every type: Calligraphy, Desert Rose, Doha Skyline and Zekreet Limestone.

**Why a new set:**
- The rules come from the research report "Zekreet Board v11 Hold Set" (30 Nov 2026).
- `holds-v11/REVIEW.md` says why v6, v8 and v10 fell short, and why the first v11 files felt sharp.

**Checks every hold passed** (from the rules in `holds-v11/generator/rules.py`):
- Geometry: depth within the table, and contact radius at least 1.5 mm (10 % measurement allowance).
- Smoothness: no crease over 20° between neighbouring triangles where fingers go, checked on the STL file.
- Hazards: no finger traps (gaps 8–25 mm) and no points.
- EN insert force under 5 kN at 1.5 kN, and the EN rotation test met.
- FEA at 2.4 kN: at most 10 MPa across layers and 15 MPa von Mises.
- Printable with no supports.

**Results:**
- Worst von Mises 15.0 MPa, worst stress across layers 9.6 MPa, worst crease where fingers go 17°.
- Estimated breaking load at least 5.9 kN (median 12.9 kN), if printed solid.

**Grades at 0°:** 26 V0, 57 V1, 30 V2, 20 V3, 7 V4, 1 V5 (141 hand holds), plus 39 foot holds and smear pads. The micro crimps measure as rounded channels rather than incut (see `REVIEW.md`).

**Cost:** about 51 kg of ASA solid, or about 42 kg with 50 % infill on M/L holds; holds are 91–212 mm across.

**Next:**
1. Run the physical test in `holds-v11/README.md`.
2. Put Set 02 into the app: hold data, layout on the 463 T-nuts, problems.
