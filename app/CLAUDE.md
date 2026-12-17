# Zekreet board: iOS and Android app

## Who you're working with
The owner is an engineer who is new to coding. Explain each step in plain words, say exactly what to click
in Xcode or Android Studio, do one step at a time, and check that it worked before moving on. Ask before
installing large tools (Xcode, Android Studio, CocoaPods, Homebrew) and say roughly how big they are.

## What this is
A Kilter-style training-board app for the owner's home board: 2.44 m wide x 3.66 m, no kickboard, 0–40 degrees,
T-nuts on a 200 mm grid (11 x 18 main + 10 x 17 offset = 368 holes, and 368 LEDs). The grid keeps Set 04's column
letters and hole ids, so it runs from column B to L (column B 220 mm from the side edges) and rows 1–18 (row 1 145 mm
from the bottom, row 18 115 mm from the top); hole positions in the app are the board's real millimetres
(`BOARD.x0`, `BOARD.y0`). It carries the owner's own 3D-printed hold set "Set 04 (v13b)" (set id `S04v13b`):
224 of the set's 264 holds, every one a unique print (the 2.80 x 3.95 m layout, `S04v13`, is holds-v13/layout-280x395.*;
its 40 left-out holds are spares). 164 bolt-ons sit on main T-nuts, 12 screw-on micro crimps on offset holes, and 48
screw-on feet (36 chips, 12 smears) at free positions between rows 0.75 and 2.05 that have no hole of their own (`hole.free`, ids from 2000, labelled like `K1.25`, or `FG0.6` between two columns, to the nearest half column so no two share a name; the lights
use the nearest empty hole). Mirrored about column G. Hold ids Z4-001…Z4-264 (`hold.kind`, `hold.theme` and a proper
`hold.name` from the set). Bolt-ons take an M10 button head with a pressed-in DIN 9021 washer, a torque and anti-spin
pins (`fix[5]`, `fix[6]`, `fix[7]`). Families: sand (easy), olive brown (V2), stone gray (V3), maroon (V4–V5), black feet.
Source: the set's holds.csv/layout.csv (tools/holds/set04/build04.py, build_app04.py). Grade curves have five points
(0/10/20/30/40°) recalibrated against Kilter and MoonBoard angle data (tools/holds/set04/README.md); `null` = unusable
at that angle. Problems from Set 04 on the 2.80 m board (`S04v13`), Set 01 v10 (`S01v10`) and earlier are hidden, kept in backups.
It is a plain HTML/JS app wrapped with Capacitor 8. The same source also builds the web version
published on claude.ai.

Features: problem list with filters, lists (circuits) and per-climber projects, hold search (problems
that use all picked holds, optionally mirrored), Surprise me, problem view with coloured rings (start,
hand, finish, foot) and mirror, wall view (full-screen board with one-tap Fell/Sent logging),
Train tab (Warm-up, Limit, Grip school, 4x4, Pyramid, Steeper repeats, Test day and Free sessions
that pick or auto-set problems around the climber's level, with a rest timer that vibrates and beeps; a 4-week plan
to the next grade, a grade check and route ladders per hold style, app 1.7; a planner on training days with today's
session, this week and a finger-load guard, plus a Finger load chart in Progress, app 1.8; technique drills for
footwork and body position (Big-toe edging, Smearing, Outside edge, Silent feet, Downclimbing, Flagging, Heel and toe
hooks, Hover hands) that move up a grade after two clean ratings, app 1.9), Progress tab (hardest send by month,
tries and sends by week, sends by angle, grade pyramid, sessions, history), several climbers on one
phone (own logbook, projects, sessions, height), tap-to-set editor, auto-setter, board/hold explorer
with install data (CSV exports), automatic backups on the phone with a restore sheet (app 1.9), six brand palettes (Maroon default, Army green, Olive brown, Stone gray,
Black, White) with light and dark modes, and eleven languages (Arabic first, right-to-left; English, French,
Spanish, Urdu, Hindi, Turkish, Norwegian, German, Italian, Portuguese). The language follows the phone unless
the owner picks one in Settings.

App 2.0 (the store release) adds: a Today card on the Train tab with folding sections; finger-strength hangs on mirrored
hold pairs (repeaters, max hangs, a strength test) with a hang timer that lights the two holds, and a 5-minute warm-up
routine; hold-care reports; QR codes to share a problem and a camera scanner; "Share my problems" files; training-day
reminder notifications; Install mode and LED check for the board lights; a first-run tour and What's new; an error log
with "Copy a report"; automatic checks (`npm run check`) and store screenshots (`npm run shots`); release signing, an
iOS project and everything for the stores in `store/` (see STORE.md).

Tabs: Climb, Train, Set, Progress (data-tab "log"), Board. Settings is the gear in the top bar; the
round initials button next to it switches climber.

## Layout
- `src/` is the only place to edit app code.
  - `i18n.js` (loaded first): the language system. `t('English text')` returns the text in the current language,
    `tp('{n} try|{n} tries', n)` handles plurals, `N('text')` marks text in a table that is translated where it is
    shown, `tnum()` translates text with numbers in it. Also date and number formatting (always 0–9 digits) and
    `applyLang()`, which sets `lang`, `dir` (rtl for Arabic and Urdu) and `data-script` on the page.
  - `lang/<code>.json`: one file per language, `{ "English text": "translation" }`. `lang/_extra.json` lists the
    texts that come from data (hold families and notes, place names) and can't be found by scanning the code.
    `scripts/i18n.mjs` (`npm run i18n`) lists anything missing or with wrong placeholders or plural forms.
  - `data.js` holds the 264 holds of Set 04 (outline, grip class (`chip`/`smear` feet are `foot`), grade curve at
    0/10/20/30/40° (or 0/20/40° in older sets), fixing `[bolt, screws, screw length, anti-spin, washer mm, torque Nm,
    pins, pin length]`, print figures, `kind`, `theme` and `name`), the five families (face and base colour) and the
    board placement (column and row may be fractional for free feet). Generated by `tools/holds/set04/build_app04.py`
    (`--pics` also renders `src/holds/Z4-###.webp`). Never hand-edit it; regenerate only when the owner asks.
  - `starters.js` holds 1000 built-in problems on Set 04 (`ZK_STARTERS`, ids `z13-0001`…`z13-1000`, app 2.6), 200 at
    each angle, V0–V5 where the holds allow it fairly (floors: V0 at 0°, V1 at 10–20°, V2 at 30–40°), made by
    `tools/holds/set04/problems04.cjs` (per angle, `quota1000.json`) and `merge1000.cjs`. Every problem: estimate within
    0.35 of its grade's centre, a 1.60 m climber at most +1.0, 1.90 m at most −0.6, mirror within 0.5, "any hold as a
    foot" at most 0.5 easier, low `fun()` penalty, little overlap (mirrors included), one benchmark (`bench`) per grade
    per angle. `tools/holds/review.cjs` reviews a library. `ZK_RETIRED` carries the v8, v9 and v10 libraries (`z8-…`,
    `z9-…`, `z10-…`; v10 also in `tools/holds/starters-v10.json`), which `getProblem()` still finds so logged sends keep
    their problem, but `allProblems()` never lists. Names are places from `ZK.PLACES`; a repeat gets a number.
  - `core.js`: board geometry, grade model, estimator, auto-setter, mirroring. No DOM. A hold's hand grade at any
    angle comes from its grade curve in the hold file (interpolated between 0°, 20° and 40°, or every 10° for a 5-point curve, app 2.6). Holds in rows 1–3
    (`hold.low`) are the foot band: the auto-setter uses them as feet and never as hand holds. Foot chips (`hold.foot`)
    are feet only: no hand grade (`handGrade` 99), a foot grade from their 11 or 16 mm toe ledge. A grade curve may
    go below 0 (the big jugs): easier than the easiest grade, shown as V0.
    App 2.3: `estimate()` climbs a problem with two hands (DP over left/right hand positions; holds may be skipped,
    hands may match or cross) and returns the easiest way up as `beta` plus `used` (the hand holds it uses). A move costs
    0.35 × the hanging hold's grade + 0.65 × the target's, the reach beyond a third of the climber's height, crossing,
    the cost of pulling a hold against its direction (`dirPen`: a hold's lip direction is its `rot`, clockwise from up;
    the body may sit anywhere within arm's reach, `bodies()`), and the feet within leg range of that body position
    (marked holds, hand holds included, or any hold). The grade is the hardest move plus up to half a grade when others
    are close. `fun()` scores what makes a problem dull or awkward; `generate()` prunes hand holds the beta skips and
    unneeded feet, and ranks candidates by grade fit + fun (+ `opt.prefer`).
  - `app1.js`–`app5.js`: storage and sync (plus climbers, lists, projects, sessions), SVG board renderer
    (pan, pinch, tap), views, sheets, actions and init. `app5.js` starts the app, so it stays last.
  - `train.js`: session types, problem picking for a session (`autoSetOne()` sets one problem for a grade, hold style
    and feet rule), Train tab, wall view, rest timer.
  - `plan.js` (app 1.7): progression. `TRAIN_W` (strong grip-class weights so a problem is mostly one hold style;
    the auto-setter takes them as `opt.weights`), `weakStyles()` (trainable styles at this angle, weakest first, from
    the style profile), `steeperPicks()` (sends set 5–10° below the board, re-graded for the board's angle), the
    4-week plan per climber (`makePlan`, `planTick` when a plan session ends with something logged), the grade check
    (a grade is solid with 3 sends at it, the crux on 2 hold styles from V2 up, and 3 flashes at the grade below; the crux
    is the hand hold with the highest hand grade), and route ladders (crimp, pinch and sloper, pocket, big moves: three
    problems per grade at the board angle, set with fixed seeds and saved the first time a rung is climbed, tagged
    `ladder` with `{ k, g, n }`; climbed in wall view with source 'ladder'). App 1.8 adds the planner: `planDays()`
    (the plan's training days, JS weekdays 0 = Sunday), `planSchedule()` (puts the sessions still to do on training days from
    today in plan order, one a day; a hard session (`HARD`: limit, test, steeper, 4x4) never goes the day after another
    hard one: a lighter one from the same week goes first, or that day is rest), the week strip, and the finger-load
    guard (`loadWeeks()`: tries per Monday-start week on problems a grade below the climber's level or harder, against
    the four weeks before; `loadNow()` says ok, up (over 1.25x) or high (over 1.5x) once two of those weeks have logs).
    `chartLoad()` draws it on the Progress tab. App 1.9: the plan's footwork slots are technique drills (`planDrills()`
    in tech.js: drills that suit the board angle, least practised first) instead of always Silent feet.
  - `tech.js` (app 1.9): technique drills. `DRILLS` (group feet or body, grade offset `off` below the climber's level,
    problem count, rest, the rule, 3–4 cues, and what the problems need in `x`: marked feet, small footholds, or longer
    moves). A drill is a session of type 'tech' with the drill key as `style`; Silent feet keeps type 'feet' (key
    'silent'). `drillOf()`/`drillKey()` map a session to its drill. The start sheet and wall view show the rule and the
    cues (`drillHow()`, `wallRule()`); Smearing (`noFeet`) leaves the footholds off the board and the lights
    (`wallFrames()`, used by app3.js and lights.js). Wall view only asks for a grade vote when the rule doesn't change
    the difficulty (`vote`: Big-toe edging, Silent feet). When a drill ends the climber rates it Sloppy/OK/Clean
    (`feel` 1–3 on the session); `drillStep()` replays the ratings: two clean in a row move the drill up a grade (at
    most to the climber's level), a sloppy one down (at most two below its start). Big-toe edging prefers problems
    whose marked feet are small (`smallFeetPenalty()`, passed to `autoSetOne()` as `prefer`).
  - `backup.js` (app 1.9): automatic backups. On the phone, `autoBackupSoon()` runs after every save (saveLocal,
    saveExtras, saveSettings in app1.js) and writes 6 s after things go quiet, when leaving the app (`onPause`) and 3 s
    after start: a version-3 backup (`backupData()`/`backupText()`, the same as Download backup) to
    `zekreet-auto-backup-YYYY-MM-DD.json` in Documents/Zekreet (Android 11+ needs no permission and the files stay after
    an uninstall; older phones fall back to the app's own folder). Skipped when nothing changed (hash in the `backup`
    key) or there's nothing to keep. A day's file is never overwritten by a backup holding fewer problems and logbook
    entries (that one gets a file with the time in its name), and tidying keeps the newest 10 plus the biggest. The
    Restore sheet lists this install's automatic backups and has a file picker (after a reinstall the old files can
    only be picked, not listed). Restoring merges; into a fresh install it also takes the backup's climbers and
    settings. The Progress tab asks for a copy off the phone (Download backup) every 14 days when something changed;
    a fresh install shows a "Used Zekreet before?" card on the Climb tab.
  - App 2.0 files (in build order after tech.js):
    - `strength.js`: hangs and the warm-up routine. `hangPairs(k)` (a hold and its mirror across column G, downpulls of one
      grip type: crimp/edge, pocket, pinch/sloper, jug; 400–1200 mm apart, 60–125% of the climber's height up the board),
      `hangLadder(style, k)` (per pair: feet on, then feet off, then more sets; max hangs: feet on 10 s, off 7 s, off
      10 s), per-climber positions in `S.hangs[cid] = { repeat: { k, lvl }, max: { k, lvl }, test: { a, b } }`. The hang
      timer is `V.hang` (wall layout; phases ready, hang, pause, rest, test), driven by `hangTick()` every 100 ms, with
      `hangTone()` beeps; board rings and lights show the two holds (dimmed when not hanging). Sessions are saved as
      `{ type: 'hang', style: 'repeat' | 'max' | 'test', hang: { a, b, g, k, feet, on, off, reps, sets, done, held }, feel }`;
      too easy/right/too hard moves the ladder +1/0/−1. The strength test is a count-up on a fixed pair; `chartStrength()`
      plots it. Hang sets count toward the finger-load guard (repeaters set = 2 hard tries, max hang or test = 1). The
      warm-up is `WARMUP` (8 timed steps) played by `V.routine` on the Train tab.
    - `care.js`: hold-care reports `S.care[holdId] = { st, note, at, by, fixed }` (open while fixed < at; imports keep the
      newest report and never undo a fix). `careWarn()` in problem view and wall view, `careCardHTML()` in the hold card,
      `careSection()` on the Board tab (outlined with class `flagged`, can light them red).
    - `share.js`: `qrSVG()` (qrcode-generator), the scanner (`sheetScan()`: getUserMedia + jsQR every 220 ms, stops on
      close via `SH.onClose`), `problemsFile()`/`shareProblems()` (kind 'problems': problems and lists only) and
      `shareText()` (share sheet). The two libraries come from node_modules and are minified into their own script by
      build.mjs; licences in `assets/THIRD-PARTY.txt`.
    - `remind.js`: reminders (`S.set.remind`, `remindAt`, `remindDays`): `remindList()` (the plan's schedule, or the
      chosen weekdays, 2 weeks ahead, ids 7000+), rescheduled 1.5 s after any save (`remindSoon()`). Tapping one opens Train.
    - `install.js`: Board tab tools. Install mode `V.inst` (INSTALL_ORDER = rows bottom-up, left to right; lights the hole
      in the hold's face colour; taps on the board jump) and LED check `V.ledck` (one LED at a time in wiring order, auto
      walk 1/2/5 per second, a whole string of 50 dim white, sweep and all-white tests). `toolsLights()`/`toolsBoard()` feed
      lights.js and boardState. Lights entries may carry their own `rgb`.
    - `start.js`: the first-run tour (`startFlow()` at init: a new install gets `sheetTour`, 5 steps, `S.set.onboarded`;
      an update gets `sheetNews()` once per `NEWS_VERSION`), and `diagReport()` for Settings > Help > Copy a report.
  - Sync between phones (app 2.2, owner's guide: SYNC.md). `cloud.js` (before app5.js): board groups in the owner's
    Google Firebase project (Cloud Firestore + anonymous sign-in). `CLOUD_CFG` is the Firebase web config build.mjs
    embeds from `cloud-config.json` (null without the file: no sync, Settings says it isn't set up; `groupsOn()`).
    The sync engine in app1.js (`flushPending`, `mergeProblems`, `mergeLogs`, the `S.pending` queue, `S.paths`) is
    shared with the claude.ai version; `fbAdapter()` makes Firestore look like the claude.ai db (collection().onSnapshot,
    doc().set): it adds `ts` (server time) to every write and listens only for documents with a newer `ts` than the
    phone last saw (`seen` per collection), writes logbooks as `{ pid, e: { entryId: entry JSON } }` merges, and waits
    for every collection's first server snapshot before sending (`db.ready`). `CLOUD_EXTRA` adds climbers, lists,
    projects, beta, sessions, plans, hangs, care and videos as `{ id, v: JSON, at }` documents (newest `at` wins):
    `saveExtras()` calls `cloudDiff()`, which compares each item's hash with `meta` and stamps and queues what changed
    (keys like `c:`, `s:`, `x:`). Starting or joining gives the climber "me" its own id (`rekeyMe`, `S.set.meId`;
    `impCid()` maps a backup's "me" onto it); a phone with nothing on it takes the group's climbers. Joining lets the
    group's copy win where both have one (`joining` until `groupReady`). The group code is 24 Crockford base-32
    characters (QR `zkg1:` + code; the scanner and Import open the join sheet). States in `S.cloud`: connecting,
    cloud, offline, error. Leaving keeps everything and clears the queue. `firestore.rules` (published by the owner in
    the console) allow signed-in users to get a group by id (no listing), read and write its known collections with
    `ts == request.time`, never delete, and never put back an older problem or item.
  - `firebase.mjs`: the parts of the Firebase SDK the app uses, as `window.ZK_FB`. build.mjs bundles it only with a
    `cloud-config.json`: `www/zk-firebase.js` for the phone, and inside the web page as `<script type="text/plain"
    id="zkFirebase">`; `loadCloudLib()` runs it only once the phone is in a group. Uses `initializeAuth` (not
    `getAuth`, which hangs in the iPhone web view).
  - Train tab (train.js, app 2.0): `todayCard()` on top (the plan's day via `planToday()`/`planHeadHTML()`, or
    `todayPick()`: technique after a hard day or a heavy week, else limit, grip school, 4x4, pyramid in turn; plus
    `hangsDue()`), then folding `sect()` sections whose open state is in localStorage `zk2.ui` (not backed up).
  - The error log (top of app1.js) keeps the last 20 errors in `zk2.errors` (not backed up).
  - `progress.js`: Progress tab and its SVG charts (tap a mark to read it; each chart has a table view).
  - `lists.js`: climbers sheet, lists, the problem More sheet, hold search (pick holds on the board).
  - `lights.js` (app 1.6): board lights over Bluetooth LE. Works out what the screen shows (problem view and mirror,
    wall view and sessions, dimmed to a quarter during a rest, the Set tab, hold search, a hold picked on the Board tab;
    other screens keep the last problem lit), turns it into LED numbers and colours (the role colours from the CSS,
    colour-blind set included) and sends it only when it changes. Protocol v1 encoder (same as `firmware/src/protocol.h`),
    the Bluetooth link (the phone bridge, or Web Bluetooth in Chrome), the bulb button in the top bar, the Board lights
    sheet (auto on or off, brightness, idle time, test, off, disconnect, the controller's firmware version and
    "Update the controller") and quiet reconnects at start and on resume. App 2.5: the laser (`isLaser()` from the
    info reply): shows go out as `laserShowBytes()` ('R', roles instead of colours), the board angle goes with
    `lightsSend(bytes, true)` (the `must` queue: commands that may not be replaced by a newer show), replies are
    collected across notifications (`lightsReply` → `lightsMsg`: 'i', 'k', 'q'), and the Board lights sheet has
    `laserSection()` and the Line up the laser sheet (`sheetLaserCal`, `LASER_ACTIONS`; replies repaint it in place).
    Connecting on its own (2.5): `ZK_NATIVE.ble.find(service)` scans a few seconds and returns the best controller (a
    name with "laser" first, then signal), so the bulb needs no list; `lightsAuto()` (called by `lightsUpdate()` while
    the link is down) reconnects when a route is on screen, every `LIGHTS_RETRY_MS` (20 s) at most, only once a
    controller has been saved (`S.set.ledDev`) and `S.set.ledAutoConnect` is on; after two failed tries it scans again.
    install.js shows a Laser check instead of the LED check when the laser is connected; ota.js takes a classic-ESP32
    image tagged `ZKLASER:` for the laser (`otaKind`, `otaBundledFw`). `lightsUpdate()` runs after every render; it
    and `lightsSend()` do nothing while a firmware update runs (`otaBusy()`). The info reply `i` from firmware 1.1 has
    two more bytes (patch number, features bit 0 = takes updates): `Lights.info = { fw: '1.1.0', count, ota }`.
  - `ota.js`: firmware updates for the LED controller over Bluetooth (controller firmware 1.1+; the messages are in
    `firmware/src/ota.h` and `firmware/README.md`). The top half has no DOM and is run by the tests: `otaMd5()`,
    `otaImage()`/`otaCheck()` (refuse anything that isn't an ESP32-S3 app image with the `ZKLEDFW:<version>` tag:
    magic 0xE9, chip id 9, segments, checksum, SHA-256 via Web Crypto, at most 0x330000 bytes; a merged `-full.bin`
    gives its app part from 0x10000) and `otaSend(link, app)` (BEGIN, windowed pieces with ACK/RESEND and go-back after
    6 s, END with the MD5, OK). Below "the update screen": `sheetOta()` (choose: the firmware bundled with the phone
    app, `FW_BUNDLED`, or a picked .bin; confirm; progress with time left; done or failed in plain words),
    `otaStart()` (pauses the lights, keeps the screen on, ABORT on any failure), `otaRestart()` (waits for the
    controller to drop the link, reconnects with `lightsConnect({ again: true })` and reads the new version);
    `OTA_WAIT` holds the restart timings (check.mjs shortens them). `LB.otaOpen/otaCtl/otaData/otaMax/otaFast` in
    lights.js carry it over the phone bridge or Web Bluetooth (which needs `optionalServices: [OTA_SVC]`).
  - `smart.js` (Phase 2): grade votes (`gradeOf(p)` = the setter's grade pulled toward climbers' latest
    felt grades; use it wherever a grade is shown or compared), the per-climber grade model (felt grade
    minus model estimate, shrunk toward 0, by hold style; adjusts estimates after 3 rated problems),
    hold styles and the style profile, the circuit builder, hold stats for the Board tab's "Yours"
    colouring, and beta notes and video links.
  - The build concatenates the files in the order listed in `build.mjs`.
  - `style.css`, `palettes.json` (theme colours), `fonts/` + `fonts.css` (brand fonts, bundled so the app
    works offline; licences in `assets/font-licenses/`), `logo.svg` (the mushroom-rock logo as an SVG
    symbol, shown with `<use href="#zk-logo">`; its circle and ground colours come from the palette).
  - `native.js`: the phone bridge. It sets `window.ZK_NATIVE` using Capacitor plugins. The app only
    calls `ZK_NATIVE.*` when `NATIVE` is true, so the web build keeps working without Capacitor.
    To test phone-only screens (backups) in a desktop browser, serve `www/index.html` with `native.js` swapped for a
    small fake `ZK_NATIVE` that keeps files in localStorage.
- `build.mjs` builds `www/index.html` + `www/native.js` (phone) and `dist/zekreet-board-web.html` (web), plus
  `www/zk-firebase.js` when `cloud-config.json` is there (SYNC.md). `ZK_CLOUD_CONFIG` and `ZK_WEB_OUT` are for the
  checks (another config with emulator addresses, and an output folder of their own). The hold pictures
  (`src/holds/<shape>.webp`, one per shape, from holdgen10 `app_pics10.py`) are copied to `www/holds/`; the web page carries them inline
  (`ZK_PICS`, see `holdpics.js`). If `src/firmware/zekreet-leds-<x.y.z>.bin` exists (the owner copies it there after
  building the firmware), the newest is copied to `www/firmware/` and the phone page gets
  `FW_BUNDLED = { file, version }`; the web page has `null` and only the file picker.
- `tools/holds/`: the hold-set pipeline (placement → holds → `src/data.js` and `src/starters.js`).
  App 2.4: every LED sits 85 mm below its T-nut (`LED_DROP` in core.js) and every shape stays within 70 mm of its
  fixing, so no hold at any turn covers an LED. `leds.py` checks that and writes the LED drill map.
  LED numbers follow the wiring order: main column c row r = 37c + r − 1; offset column c row j = 37c + 19 + 18 − j.
- `laser/` (app 2.5): the Zekreet Laser controller, which replaces the LED lights on the owner's board. Classic ESP32
  + MCP4922 + TL072 + galvo set + a ≤5 mW TTL laser. Same Bluetooth service and frames as the LED controller (it
  includes `../firmware/src/protocol.h` and `ota.h`), plus laser commands in `laser/src/laser.h`: `R` (holes with a
  role code: 1 start, 2 hand, 3 finish, 4 foot, 5 mark, +0x80 dashed), `A` (board angle), `K` (calibration: nine
  crosses on A1 G1 M1 / A10 G10 M10 / A19 G19 M19, stored per angle 0-40), `Q` (tuning). Its info reply sets
  features bit 1 and adds calMask and angle. `laser/README.md` has the files, safety rules and build; the owner's
  build guide (corrected wiring) is the Claude doc "Zekreet Laser: build guide". Host tests: `laser/test/run_test.sh`
  (a model of the projector and board, the app's bytes from `make_vectors.cjs`, the state rules). Firmware 2.0.0;
  `src/firmware/zekreet-laser-<v>.bin` is bundled as `FW_BUNDLED_LASER`. Not yet run on hardware.
- `firmware/`: the ESP32-S3 LED controller (PlatformIO; NimBLE + FastLED). See `firmware/README.md` for flashing
  from Chrome with no tools, building with PlatformIO and updating from the app. Firmware 1.1 (`FW_MAJOR/MINOR/PATCH`
  and the `FW_ID` tag in `src/main.cpp`) adds the update service: `src/ota.h` is the state machine (no Arduino code),
  main.cpp queues the Bluetooth writes and writes flash in `loop()` with the `Update` library, shows a dim blue
  progress bar, and confirms a new image only after 5 s of running (`verifyRollbackLater()`; the bootloader goes back
  to the old one otherwise). `make_bins.py` (extra_scripts) writes `zekreet-leds-<version>.bin` (for the app) and
  `-full.bin` (for USB) after every build. A controller on 1.0 has no update service: 1.1 goes on over USB once.
  `firmware/test/run_test.sh` checks the controller's parser against `src/lights.js`, the update state machine
  (`test_ota.cpp`), and the app's sender in `src/ota.js` against it (`ota_e2e.cjs`). Change a protocol in both places
  or not at all.
- `www/` is build output. Never edit it by hand.
- `android/`, `ios/` are the native projects (Capacitor 8; iOS uses Swift Package Manager, no CocoaPods).
- `assets/` holds the source icon and splash images. `npm run icons` regenerates every size.

## Commands
- `npm install`: once, after unzipping.
- `npm run build`: rebuild `www/` and `dist/` from `src/`.
- `npm run sync`: build and copy into both native projects. Run after every change to `src/`.
- `npm run android` / `npm run ios`: build, sync and open Android Studio / Xcode.
- `npm run check` (app 2.0): builds, checks translations and the board-lights encoder against the firmware's test
  vectors, then drives the web build in a headless Edge or Chrome (scripts/cdp.mjs, nothing to install) through every
  screen in every language, sessions, drills, hangs, the tour, sharing, backups, reminders, hold care, the board
  tools and a firmware update against a pretend controller (lost piece, bad ACK, MD5 error, dropped link, cancel). Run it before every APK or store upload; `--draft` lists missing translations without failing while building;
  a word after it runs only the checks whose name contains it. Add a check for every new feature.
  App 2.2: the `sync:` checks (scripts/sync-check.mjs) run two pages (the web page and the phone page) against the
  Firebase emulators with `firestore.rules`: start and join, problems, logbooks from two phones, the other kinds,
  offline and reopening, the rules, leaving and rejoining. They need Java 21+ and firebase-tools (`npm install
  --no-save firebase-tools`, about 300 MB, or the `FIREBASE_TOOLS` variable); without them they're skipped with a note.
- `npm run shots` (app 2.0): store screenshots (Play 1080 × 1920, iPhone 6.9-inch 1320 × 2868) and the Play feature
  graphic and icon, English and Arabic, from the phone build with a demo climber, into `store/`.
- Store builds: see STORE.md. Release signing reads `Documents/Zekreet signing/keystore.properties` (or
  `ZEKREET_SIGNING`); `gradlew bundleRelease` makes the AAB.
- Quick check in a desktop browser: open `www/index.html` directly (the phone bridge stays off there).

## Data (localStorage keys, prefix zk2., mirrored to Preferences on the phone)
Everything stays on the phone unless the phone is in a board group (app 2.2, only in a build with `cloud-config.json`):
then problems, logbooks, climbers, lists, projects, beta, videos, sessions, plans, hangs and care also go to the
owner's Firebase project under `boards/{group}/` (layout in SYNC.md and cloud.js). Settings, the running session,
backups meta, ui and errors never leave the phone.
settings (including `lang`: `auto` or a language code, `oldSetNoted` (Set 02 Stone) and `oldV6Noted` (app 2.1, Set 01 v6), the board lights: `ledAuto`, `ledBright` %,
`ledIdle` minutes, `ledDev` {id, name} of the last controller, and app 1.9's `autoBackup` (on by default) and
`restoreSeen`, and app 2.0's `remind`, `remindAt`, `remindDays`, `onboarded`, `seenNews`, and app 2.2's `meId`: the id the
first climber "me" got when the phone first started or joined a board group), cloud (app 2.2, not in backups: `{ group,
seen: { collection: server ms }, meta: { key: [hash, at] }, joining }`, the board group this phone is in), care and hangs (app 2.0,
in backups: hold-care reports and hang ladders, see strength.js and care.js), ui and errors (app 2.0, not in backups:
open Train sections and the install-mode position; the error log), backup (app 1.9, not itself backed up: `{ at, name, where, hash, err, shared, snooze }` = the last
automatic backup, the last copy off the phone and the reminder snooze), problems (each has `set`: the hold set id,
`S01`; problems without it were set on Set 02 Stone and are hidden but kept in storage and backups), logs, pending (cloud queue: `p:`/`l:` keys, plus a
board group's `c: s: j: b: x: n: h: k: v:` keys), climbers, lists, projects ({climberId: [pid]}),
sessions (a technique drill has `type: 'tech'`, the drill in `style` and the climber's rating in `feel`; a hang session
has `type: 'hang'` and `hang`), active
(the running session; `style` for grip school or the drill, `plan: { id, i }` when started from the plan),
 plans ({climberId: { id, created, level, angle, per, days: [weekday], sessions: [{ type, style, done }] }}), beta ({climberId: {pid: note}}), videos ({pid: [{url, label}]}).
Log entries carry `cid` (climber; missing = "me", the first climber), `sid` when logged during a
session, and `felt` (the climber's grade vote). Backups are version 3 and include all of these;
versions 1 and 2 still import.

## Phone bridge (window.ZK_NATIVE)
restore() copies Preferences into localStorage before the app starts (so data survives the OS
clearing web storage), persist(key, value) mirrors every save, saveFile(name, text) writes to cache and
opens the share sheet, copy(text), tap() light haptic in the setter, buzz() long vibration when a rest
ends, keepAwake(on) while a board or a session is on screen, theme(isDark, bg) status-bar style,
hideSplash(), onBack(fn) Android back button (the app closes sheets, wall view, problem view, then
minimises), minimize(), onResume(fn), onPause(fn) (app 1.9). Uses @capacitor/app for the back button.
`backup` (app 1.9, @capacitor/filesystem): write(name, text, alt) to `Zekreet/` in Documents, then the alt name there
(a file an earlier install wrote can't be overwritten), then the app's own Data folder; list() (this install's
`zekreet-auto-backup-*.json` files, newest first), read(name, where), remove(name, where). No new permissions: Android
11+ lets an app write its own files in Documents. On iOS, Documents is the app's own folder (removed with the app),
shown in the Files app (`UIFileSharingEnabled`, `LSSupportsOpeningDocumentsInPlace` in Info.plist).
App 2.0: `shareText(title, text)` (share sheet), `notify` (@capacitor/local-notifications: allowed(ask), set(list,
channelName) replaces ids 7000–7099 with `isExactNotification: false` so the plugin never opens Android's
"Alarms & reminders" screen, onTap(fn)); the manifest removes SCHEDULE_EXACT_ALARM and adds CAMERA (the QR scanner
uses getUserMedia in the web view; Capacitor asks for the permission). The small notification icon is
`res/drawable/ic_stat_zekreet.xml` (the logo's mushroom rock in white). `ble` (app 1.6, via
@capacitor-community/bluetooth-le 8): init, pick(service) shows the phone's device list, connect(id, onGone),
notify, write (in MTU-sized pieces, each confirmed), disconnect, and fast(on) (Android: a high-priority connection
while a firmware update sends). Android asks only for Nearby devices (the manifest marks
Bluetooth scanning neverForLocation); iOS needs `NSBluetoothAlwaysUsageDescription` in Info.plist when the iOS
project is set up.

## Already configured
- Debug signing (app 1.9): `android/app/zekreet-debug.keystore` (password `android`, alias `androiddebugkey`) is set
  as the debug signing key in `android/app/build.gradle`, so debug APKs built on any computer install over each other.
  Before 1.9 each computer used its own `~/.android/debug.keystore`, and Android refused to update a PC-built copy with
  a laptop-built one ("package conflicts with an existing package"). Keep this file in the project; a store release
  needs a separate private key that never goes in the zip.
- App id `qa.zekreet.board`, name "Zekreet". Change the id before store release if the owner
  wants their own domain; it can't change after the first store upload.
- Release signing (app 2.0): the Play upload key is `Documents/Zekreet signing/zekreet-upload.jks` with its passwords in
  `keystore.properties` next to it, outside the project and never in a zip. build.gradle signs release builds with it
  when the file is there. Play App Signing holds the real app key.
- iOS project (app 2.0, made with `npx cap add ios` on Windows): iPhone only (`TARGETED_DEVICE_FAMILY = 1`, so no iPad
  screenshots), portrait, version 2.0 (20), Info.plist has the Bluetooth and camera texts, Files-app sharing and
  `ITSAppUsesNonExemptEncryption = NO`; `App/PrivacyInfo.xcprivacy` declares no tracking or collection and the
  UserDefaults (CA92.1) and file-timestamp (C617.1) reasons. Signing team and building need a Mac with Xcode.
- Portrait only on phones (iPad keeps all orientations). Safe areas use `env(safe-area-inset-*)` with
  `viewport-fit=cover`; Android uses `SystemBars.insetsHandling: "native"`.
- Splash stays up until the app has loaded its data, then `hideSplash()` runs.

## Checklist to run through with the owner
1. `npm install`, `npm run sync`, then run on an Android emulator. If they're on a Mac, also run on
   the iOS Simulator.
2. Check on a notched iPhone and on Android 15+: nothing sits under the status bar, home indicator or
   gesture bar, and the bottom tabs are fully tappable.
3. Board: pinch-zoom and pan are smooth, a single tap hits the intended hold, and the fit button
   appears when zoomed.
4. Sheets and keyboard: the save and log forms stay usable with the keyboard open and inputs don't
   zoom the page.
5. Share sheet exports: install sheet CSV, drill map CSV, backup JSON. Import of a backup file and of a
   `zk1:` problem code.
6. Light and dark mode for every palette, with a readable status bar in each.
7. Haptics in the setter, screen stays awake on the board and sleeps normally on list screens.
8. Kill and relaunch the app: problems and logbook are still there.
   Automatic backups (app 1.9): log something, wait 10 s, and Settings says "Last automatic backup: just now"; the
   file is in Files > Documents > Zekreet. Uninstall, reinstall, then Restore a backup > Choose a backup file > that
   file brings everything back, climbers and settings included.
9. Install on the owner's own phone. Android: USB debugging or a debug APK. iPhone: Xcode with their
   Apple ID (with a free account the install expires after 7 days).
10. Controller firmware updates (firmware/README.md): build 1.1 with PlatformIO, put `zekreet-leds-1.1.0-full.bin` on
   over USB once, check Board lights says Firmware 1.1.0. Then raise `FW_PATCH`, build, and update from the phone with
   the USB cable at hand: the board shows a blue bar, restarts, and the sheet shows the new version.

## Store release (app 2.0, the owner said yes to Play Store and App Store)
STORE.md is the owner's step-by-step guide; `store/` has the listings (en, ar), privacy policy, Data safety and App
Privacy answers, screenshots and graphics. Still the owner's: the final app id (permanent after the first upload), their
name, contact email, support and privacy-policy web addresses, hosting the privacy policy, the store accounts and fees,
and a Mac for the iPhone build. For every update: raise versionCode/versionName (and the iOS MARKETING_VERSION and
CURRENT_PROJECT_VERSION in project.pbxproj), `npm run check`, `npm run shots` if screens changed, then build.
From app 2.2 a build includes sync between phones when `cloud-config.json` is in the project folder: decide before a
store build (SYNC.md, "Store builds"; the store privacy files have "with sync" answers, and a sync build needs the
collected data types in `PrivacyInfo.xcprivacy`).
Store fees and review rules change. Look up the current ones rather than quoting from memory.

## Roadmap
The plan lives in the owner's Claude doc "Zekreet board app: the plan to make it the best home-board
app". Phase 1 (training features, app 1.1), the brand theme (1.2) and Phase 2 (grade votes, grade
model, style profile, circuits, hold stats, beta, app 1.3), languages (app 1.4), the Set 01 ASA v6 holds and
layout (app 1.5), the board lights in the app and controller firmware (app 1.6) and progression training (4-week
plans, Grip school, Steeper repeats, Silent feet, Test day, grade check, route ladders; app 1.7), the planner with the
finger-load guard (app 1.8), automatic backups plus technique drills (app 1.9), and app 2.0 (hangs, warm-up, Today
card, hold care, QR sharing, reminders, install mode and LED check, tour, error log, checks, store release with the iOS
project) are built. App 2.1: the Set 01 ASA v8 holds with a new
layout tuned for 0°, 10°, 20°, 30° and 40°, 30 starters at those angles, and the Arabic fonts
Cairo and IBM Plex Sans Arabic. App 2.3: the Set 01 ASA v9 holds (graded V0–V4 at 0°, foot chips) and the two-hand grade model (`estimate()`, `fun()`).
App 2.4: Set 01 ASA v10, a kit of 25 shapes on a new mirrored layout (tools/holds/place10.py, v10.py), grades worked out
from each shape's dimensions, one LED rule, 500 new built-in problems (the v8 and v9 libraries are retired, see starters.js). App 2.2: 500 built-in problems (100 at each of 0°, 10°, 20°, 30° and 40°), hold
pictures, board angles in 10° steps only (the board's settings), sync between phones (board groups, SYNC.md), and
controller firmware 1.1 with `ota.js` for firmware updates over Bluetooth from the Board lights sheet. The LED hardware
plan is the owner's doc "Zekreet board LED lights: the full integration plan".

App 2.5: the Zekreet Laser (laser/, see above) in place of the LED lights, with Line up the laser per board angle.

App 2.6: the Set 04 (v13) holds and 1000 built-in problems with recalibrated angle grades (CHANGES-2.6.md).

## Not in this version (ask before building)
- Sync between devices is built (app 2.2, board groups through Firebase, SYNC.md), but it needs the owner's own
  Firebase project and `cloud-config.json`. Not built: removing one phone from a group (start a new group instead),
  per-person accounts, deleting a group from inside the app.
- The light protocol is unchanged since 1.6, so controllers on firmware 1.0 still work; `npm run check` confirms the
  app still sends the bytes the firmware tests expect. Firmware 1.1 adds updates over Bluetooth; it was compiled for
  the ESP32-S3 but not yet tried on the owner's controller.
- Arabic and other languages for the iOS permission prompts (InfoPlist.strings); they're English for now.

## Rules for changes
- Edit `src/`, then `npm run sync`. Keep the web build working: guard phone-only code with `NATIVE`.
- Don't change hold data, hole numbering or the frames format. Saved problems depend on them. If the owner changes
  the hold set, regenerate with `tools/holds/` and give it a new set id so older problems are hidden, not misread.
  Share codes (`zk1:`) carry the set id (`st`); codes from another set are refused on import, except sets listed in
  `ZK.SET.compat` (a later set with the same layout; v10 has none).
- Every piece of text the user can see goes through `t()` / `tp()` / `N()` with the English as the key. Never build a
  sentence from pieces (word order and grammar differ): write one key with `{placeholders}`. Escape user text with
  `esc()`, or `bdi()` inside HTML and `iso()` in toasts, so a Latin name can't scramble an Arabic sentence. Keep local
  variables from being called `t`. After changing text run `npm run i18n` and add the translation to every
  `lang/*.json`. Digits stay 0–9 in every language. To add a language: a new `lang/<code>.json`, a line in `LANGS` in
  `i18n.js` (with its plural categories and script), a font if the script needs one, then `npm run i18n`.
- Layout must work right-to-left: use logical CSS (`margin-inline-start`, `text-align: start`, `inset-inline-start`),
  give icons that point somewhere `class="flip"`, and keep the board, charts, numbers and codes left-to-right. Arabic
  and Hindi have no capitals, italics or letter-spacing: `style.css` switches those off under `data-script`.
- Keep the brand look from the owner's Zekreet Board deck ("Our colour palette" slide):
  - Colours: black #1A0D10, cream #F4ECDE, maroon #8A1538, sand #E8D5B0, army green #4B5320,
    olive brown #6B5A36, stone gray #8C8A85, white. Light mode = cream background, dark = brand black.
  - Type: Barlow Condensed Bold Italic, uppercase, for headlines, grade numerals and big numbers;
    Barlow for body text; JetBrains Mono, uppercase and letter-spaced, for eyebrows, labels and meta;
    Cairo ExtraBold for the Arabic wordmark (زكريت بورد) and Cairo Bold for Arabic headlines; IBM Plex Sans Arabic for
    Arabic and Urdu text (and Urdu headlines); Noto Sans Devanagari for Hindi (all bundled, SIL Open Font License).
    App 2.1 replaced Reem Kufi and Noto Sans Arabic with Cairo and IBM Plex Sans Arabic at the owner's request.
  - Details: a mono eyebrow above each page headline, 2 px maroon rules on top of stat columns,
    numbered maroon circles, the logo + "ZEKREET BOARD" wordmark in the top bar.
  - Keep the hold family colours on the board (face colour with the base colour as a rim) and the LED-style rings.
- App icon and splash come from `assets/` (logo on maroon; cream and black splash). `npm run icons`
  regenerates every size.
