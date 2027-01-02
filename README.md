# Zekreet Board (زكريت بورد)

The whole project in one place. The app (version 2.5, with the laser) is in `app/` with its full history; read `app/CLAUDE.md` before changing it.

Start with `HANDOFF.md`: what exists, what was decided and what is still open.

| Folder | What's in it |
| --- | --- |
| `app/` | The Zekreet Board app (Capacitor 8): source, Android and iOS projects, laser firmware source in `app/laser/`, LED firmware in `app/firmware/` |
| `HANDOFF.md` | Project state, decisions, links to every deck and doc (updated 23 Nov 2026, app 2.5 with the laser) |
| `app-2.5/` | `Zekreet-Board-2.5.apk` (debug build) and `zekreet-app-2.5-laser.zip` (changes and patches on top of 2.4) |
| `laser/docs/` | LZRvision build guide and quick start (PDFs), the corrected wiring diagram (`wiring.png`, `diagram.html`) |
| `laser/firmware/` | Zekreet Laser firmware 2.0.0: `-full.bin` for the first USB flash, the other for updates from the app. Source is in `app/laser/` |
| `firmware-builds/` | LED controller firmware 1.1.0 (the LED system the laser replaces) |
| `holds-set09/` | **Set 09 (R1), the set in the app (2.7):** 224 holds on the 2.44 × 3.66 m board and 40 spares. An unrated, untested design prototype: don't mount or climb on it until it has passed strength tests. |
| `holds-v13/` | **Set 04 (v13), the set before Set 09:** 264 different holds in one fixed, mirrored layout, after the MoonBoard/Kilter/Tension research report. There are 96 mirrored pairs and 8 centre holds bolted to T-nuts with one or two 6 mm pins, plus 64 screw-on micro crimps, foot chips and smear pads. Lips are at least 3.2 mm round, there are no print pauses (press-in washers), and every base is engraved with the hold's number. Graded 52 easy / 60 V2 / 66 V3 / 34 V4–V5 plus 52 feet. STL, 3MF, `holds.csv`, `layout.csv` (T-nut and turn for every hold), pictures, the generator, `REVIEW.md` and `PILOT.md` (print and test these 13 holds first) |
| `holds-v12/` | **Set 03 (v12), replaced by Set 04:** 180 different holds rebuilt from the Set 03 research report: button-head bolts with captive washers, screws alone stop spinning, envelopes clear of neighbouring T-nuts, graded 36 easy / 42 V2 / 38 V3 / 25 V4–V5. STL, 3MF, `holds.csv`, pictures, the generator, `REVIEW.md` (what changed and what is still unproven) and `PILOT.md` (print and test these 13 holds first) |
| `holds-v11/` | **Set 02 (v11), replaced by Set 03:** 180 different holds, all bolted to T-nuts, every one checked (EN 12572-3 lever and rotation tests, finite-element stress at 2.4 kN, finger traps, edge radii). STL, 3MF, `holds.csv`, pictures, the generator, and `REVIEW.md` on why the earlier sets fell short |
| `print-set01-v10/` | Current hold set: Set 01 v10 3MF files by colour and grade, `board.csv`, `shapes.csv`, README with print settings |
| `repo/` | The hold generator (`holdgen/`), Set 01 v8 STL/3MF and catalogue (`print/`), design handoff (`project/`), older app builds (`app-update/`) |
| `cad/` | Frame Rev 3 parametric CAD generator (`zekreet_frame_rev3.py`, writes STEP, STL and plywood DXFs) and its README. It imports `design.py` from `spray-wall/generator/` |
| `docs/` | Short notes: frame Rev 3 proposal, frame Rev 4 timber angle mechanism, and summaries of hold Sets 02, 03 and 04 |
| `spray-wall/` | Arabic owner's guide and carpenter drawings (PDF) for the 2.80 × 3.95 m wall, plus the generator that draws them |
| `artifacts/` | Copies of the decks (investor and hackathon, Arabic and English), the Docs as Markdown, and the web pages |
| `history/` | Conversation log, the first design brief, and `design-handoff-repo.bundle` (the old git history of `repo/`; restore with `git clone design-handoff-repo.bundle`) |
| `your-uploads/` | Files Mohammed uploaded: the 2.0 app zip, the 2.4 changes zip, the hackathon PPTX and the voice note |

Not in here: the release signing keystore (stays on the owner's PC).

Nothing in this repository has been tested on the real board, laser or phones unless HANDOFF.md says so.
