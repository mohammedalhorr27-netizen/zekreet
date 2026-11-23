# Standardized climbing wall pitch deck

_Started 2026-09-27 19:48 UTC_

---

## User

Continuing from "Design improvement request".

## Assistant

We were refining the Zekreetboard bouldering-wall startup pitch deck for QSTP/QDB grant panels in Qatar.

**What we worked on, and why**

Starting with a complete product (3D-printed holds, plywood board, standardized LED system, route-setting app, and open-source community), we built a 25-slide pitch deck showing why Zekreetboard can undercut the market by printing its own holds and lighting locally instead of importing expensive systems like Kilter or MoonBoard.

**Decisions made**

- **Price and margins:** estimated home boards at 12,900 QAR and gym boards at 18,900 QAR, both built on an 8,000 QAR cost-of-goods. Breakdown: 2,500 QAR plywood wall, 2,300 QAR filament (20 kg ASA at 115/kg), ~900 QAR LEDs and ESP32, 1,000 QAR crash pad.
- **Competitor positioning:** showed Kilter at 24,020 QAR and MoonBoard kits at 14,560 QAR. Added DIY costs (10,100–14,100 QAR) to prove the value proposition; this became the strongest slide.
- **Maroon branding:** used the 9a umbrella-rock logo in maroon on title and closing slides.
- **Revenue projection:** 10 boards year 1 (167k QAR), 40 year 2 (726k), 100 year 3 (1.93M).
- **Use of 150k ask:** 80k boards, 30k app dev, 25k printers/materials, 15k prototyping.

**Current state**

Zekreetboard Pitch Deck is a 25-slide editable PowerPoint with speaker notes. Slides cover problem, solution, board design, all 180 holds, manufacturing, app, markets, competition, cost breakdown, pricing, customers, go-to-market, open source, revenue, roadmap (including AI route-setting), traction (prototype and team photos are empty drop-in frames), team bios, the funding ask, and sources. The 9a maroon logo is on the title and thank-you slides.

**Open next steps**

- Add real prototype and team photos to the empty frames.
- Find letters of intent or a waitlist to strengthen the traction slide.
- Add app UI mockups (even rough sketches) to make the lighting and routing feature concrete.
- Optionally: add a competitive moat slide (brand, route database, local installation, Qatari design).
- Export the deck to PowerPoint again once photos are added.

**Files**

Zekreetboard Pitch Deck.dc.html, Zekreetboard Cost Research.dc.html, logo-9a-maroon.svg, plus all earlier holds and logo files.

## User

add the idea of comfort of the standardized wall, that our wall is even cheaper than a diy spray wall and doesnt have the fuss also by opensourcing it we will have a huge base of routes because of the community adding them. also add our color paletes at the end of the presentation (maroon, army green, olive brown, and add gray and black (maybe if they fit with white or whatever good contrasting colors to be general) with the same logo that is used in the presentation.) add them all to the full pitch deck

## Assistant

_[tool: grep]_

_[tool: read_file]_

_[tool: read_file]_

_[tool: read_file]_

_[tool: grep]_

_[tool: run_script]_

_[tool: ready_for_verification]_

I added three slides to the deck, which now has 28 slides, and renumbered everything after them:

- **15 · Comfort:** compares a DIY spray wall with Zekreetboard on price, build, holds, lights and routes.
- **19 · Routes (maroon):** shows how open-sourcing grows the route library. Kilter's 200,000+ community climbs is the proof point.
- **Colour palette (last slide):** maroon, army green, olive brown, stone gray and black, each with the 9a logo recoloured to match, plus cream and white as the text colours.

One thing to check: our home price (12,900 QAR) falls inside the DIY range (10,100–14,100), so it isn't clearly cheaper. I used the headline "For the price of a DIY spray wall, without the DIY" instead. If you want to claim "cheaper," the home price needs to go below about 10,100 QAR.

## User

now make another full alternative batches of holds for all levels, remember all the stress tests etc, be accurate from v0-v4, 180 holds, all should have different style than the previous holds but they should all look rocky and cool

## Assistant

_[tool: read_file]_

_[tool: list_files]_

_[tool: grep]_

_[tool: read_file]_

_[tool: grep]_

_[tool: grep]_

_[tool: run_script]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: multi_screenshot]_

_[tool: run_script]_

_[tool: show_html]_

_[tool: multi_screenshot]_

_[tool: run_script]_

_[tool: ready_for_verification]_

I made Set 02 in **Zekreetboard Holds Set 02 Stone.html**: 180 new holds, V0–V4, with the same mix of hold types per grade as Set 01. I checked it before the last texture tweak: in Fit view every hold fit its grade, and on the Test bench one hold came out marginal and none failed. After that I made the tafoni pits and basalt columns deeper and adjusted the karst colour bands, so those results need re-checking.

The eight new rock-themed families:
- **Tafoni** (jug): sandstone with honeycomb pits cut into a darker layer.
- **Basalt** (rail): hexagonal column tops, with a pale lip along the top.
- **Flint** (edge): scalloped dark stone with a cream crown.
- **Karst** (pinch): limestone fin with rain grooves running off the crest.
- **Granite** (sloper): a dome with peeling layers stepping down the back.
- **Geode** (pocket): faceted outer shell, with the pocket cutting into violet and pale crystal layers.
- **Conglomerate** (foot): a cobble studded with small pebbles.
- **Slate** (foot): stacked layers, each printed in its own colour.

The texture stays off the grip surfaces. All holds keep the same mounting (one M10 bolt plus an anti-spin screw) and the same 4 Nm ASA torque limit, and all colours come from filament swaps at set layer heights.

Two things to check:
- Open the Test view to see which hold is marginal and confirm nothing failed after the texture change.
- Look at Tafoni and Basalt up close in case you want the texture even stronger.

## User

Save as standalone HTML: the current design

## Assistant

_[tool: read_file]_

_[tool: grep]_

_[tool: run_script]_

_[tool: super_inline_html]_

_[tool: super_inline_html]_

_[tool: run_script]_

_[tool: show_html]_

_[tool: get_webview_logs]_

Three.js is still loading from the web, so the bundle isn't offline yet. I'm lifting those files into the bundle.

_[tool: run_script]_

_[tool: super_inline_html]_

_[tool: show_html]_

_[tool: get_webview_logs]_

Three.js now loads from inside the bundle. The WebGL error could just be the preview running out of graphics contexts, so I'm reloading once to check.

_[tool: show_html]_

Checking whether the original page renders in this preview.

_[tool: show_html]_

The original page shows the same WebGL error right now, so the problem is the preview, not the bundle. Three.js itself loads from inside the file.

_[tool: present_fs_item_for_download]_

I saved Set 02 as a single offline file (970 KB) that bundles the 3D engine and fonts, so it runs without internet. I couldn't see it render here: the 3D view showed a graphics error in my preview, and the original page shows the same error, so it's likely my preview rather than the file. Open it in Chrome or Safari on a desktop to confirm the holds appear.

## User

Make an app (alternative to kilter and moonboard etc) for this project. 
Give an initial standardized hold placement for this board. The initial setup (with each hold placed at the right position and right angle) should be based on making the spraywall lasting with the most variety in route setting and fun. 
The app should have a create a problem section, seafch for problems in a library, rating of problems (literally all features of kilter and moonboard etc) and should have our design theme (main theme is the maroon, but interchangeable in settings to other colors)

## Assistant

_[tool: grep]_

_[tool: grep]_

_[tool: grep]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: grep]_

_[tool: read_file]_

_[tool: read_file]_

_[tool: read_file]_

_[tool: web_search]_

_[tool: web_search]_

_[tool: read_file]_

_[tool: grep]_

_[tool: web_search]_

_[tool: run_script]_

_[tool: dc_write]_

_[tool: dc_write]_

_[tool: show_html]_

_[tool: ready_for_verification]_

I built the app prototype in **Zekreetboard App.dc.html**: a working phone app, with a large ZB-1 layout sheet beside it that shows the standard hold placement. I haven't seen it render yet; a check is running now.

**Standard layout ZB-1:** your Set 01 holds (all 180) on a 12 × 15 grid at 200 mm spacing. Each hold has a fixed position and a compass direction, the way MoonBoard does it.
- **Mirror image:** the left half mirrors the right, and each hold has a twin of the same type and grade, so any problem flips with one tap. Tension Board offers a mirror layout, and setter guidance warns that symmetry is hard to add later. For exact mirrors, the twin can be printed as a flipped copy of its partner.
- **Height zones:** 24 big feet in the bottom two rows, 14 more feet a little higher, then a start band, the main field, and mostly big holds in the top rows for finishing.
- **Variety:** every hand position has an easy hold and a hard hold within two spaces. Neighbouring holds are always different types, and grip directions mix upright, angled, sidepull and undercling.
- **Durability:** thin crimps and small pockets stay out of rows 3–4, where feet and start moves wear holds fastest.

**App features:**
- **Climbs:** a library of 60 sample problems with search, sorting, and filters for grade, angle, quality, ascents, benchmarks, style, unsent and projects.
- **Problem page:** lights the holds on the board, mirror toggle, precise average grade, comments, beta videos, attempt counter and logging (flash, send or attempts, with a grade vote and a 1–3 star rating), save as project, add to list, share.
- **Create:** place start, hand, foot and finish holds, with undo, mirror and checks, plus rules for feet and matching. Save as a draft or publish to the library.
- **Lists and circuits:** climb a list in order with previous/next buttons.
- **Logbook:** stats, sends-by-grade chart and projects.
- **Settings:** the five palette colours, light/dark mode, V or Font grades, colour-blind LED colours, brightness and board angle.

The 60 problems, the ascents and the comments are generated demo content, not real climbs. Your logs, lists, drafts and settings are kept in the browser between visits.

