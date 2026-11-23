# Zekreet board: phone app

This folder is the Zekreet board app set up as a real iPhone and Android app.
Everything from the claude.ai version is here: problems, the auto-setter, the logbook, the hold map,
the colour themes and the install files. Version 1.1 adds training: a wall view you can read from the mat,
Warm-up, Limit, 4×4 and Pyramid sessions with a rest timer, lists and projects, search by holds,
a Progress tab with charts, and several climbers on one phone.
Version 1.7 adds training to move up a grade: a 4-week plan built around your weakest hold style, Grip school,
Steeper repeats, Silent feet and Test day sessions, a grade check that shows what is left before a grade is yours,
and route ladders (three fixed problems per grade for crimps, pinches and slopers, pockets and big moves).
Version 1.8 puts the plan on your training days: today's session, this week at a glance, missed sessions moved to
your next training day, no two hard days in a row, and a finger-load warning when a week jumps well above your usual.
Version 1.9 backs up by itself: a few seconds after every change the phone app saves a backup file in
Documents/Zekreet (one a day, the last 10 kept), which stays on the phone even if you uninstall the app. Settings,
then Restore a backup, brings one back. It also adds technique drills on the Train tab: Big-toe edging, Smearing,
Outside edge, Silent feet, Downclimbing, Flagging, Heel and toe hooks and Hover hands, each with its rule and how to do
it, and each moving up a grade after two clean ones.
Version 2.0 is the store release. The Train tab opens on a Today card. There are finger-strength hangs on two matching
holds of your board (with a strength test and a 5-minute warm-up), hold-care reports, QR codes to share a problem and
a scanner, training-day reminders, Install mode and an LED check for the board lights, a first-run tour, and a
report to copy from Settings if something goes wrong. Everything for Google Play and the App Store is ready:
see STORE.md and the `store/` folder. `npm run check` tests the whole app before every build.
Version 2.1 carries the Set 01 ASA v8 holds: the same 180 holds (numbers, grades and footprints) rebuilt as true 3-D
solids with deeper jug buckets, an M10 washer seat and an anti-spin screw on every bolt-on hold. They sit on a new layout
tuned so 0°, 10°, 20°, 30° and 40° each have easy, medium and hard holds all over the board, with 30 new starter
problems (six per angle). Problems set on the v6 layout are hidden and kept in backups. Arabic now uses Cairo for
headlines and IBM Plex Sans Arabic for reading.
Version 2.2 has 500 built-in problems (100 at each of 0°, 10°, 20°, 30° and 40°, V0 to V8, with a benchmark for every
grade), a picture of every hold on its hold card and in a gallery on the Board tab, board angles in 10° steps (the
board's settings), sync between phones through board groups (needs a free Firebase project: SYNC.md), and firmware
updates for the board-light controller over Bluetooth (controller firmware 1.1: firmware/README.md).

No Mac? **TESTFLIGHT.md** builds the iPhone app on Codemagic's Macs and puts it on TestFlight, all from an iPhone.

## What you need
- Node.js (the free "LTS" version from nodejs.org).
- For Android: Android Studio (free, runs on Windows, Mac or Linux).
- For iPhone: a Mac with Xcode (free from the Mac App Store). Apple only lets iPhone apps be built on a Mac.
- Claude Code, to do the building with you.

## The easy way: let Claude Code do it
1. Unzip this folder somewhere easy to find, such as Documents.
2. Open Claude Code and point it at this folder.
3. Paste this as your first message:

> Read CLAUDE.md. I'm new to coding, so explain each step in plain words and tell me exactly what to
> click. Set this project up on my computer and run the Android version in an emulator (and the iPhone
> version in the Simulator if I'm on a Mac). Go through the checklist in CLAUDE.md, fix anything that
> doesn't work, then help me install it on my own phone.

## Doing it by hand
Open a terminal in this folder:

    npm install
    npm run android     (opens Android Studio; press the green Run button)
    npm run ios         (Mac only; opens Xcode; pick a Simulator and press Run)

After changing anything in `src/`, run `npm run sync` again.

## How it differs from the claude.ai version
- Your problems and logbook are saved on the phone, not in your Claude account.
- "Download" buttons open the phone's share sheet, so you can save the file to Files or Drive, or send it.
  Use Settings, then Download backup, now and then. From version 1.9 the app also keeps its own backup files in
  Documents/Zekreet on the phone; after reinstalling, Settings, then Restore a backup, then Choose a backup file.
- The screen stays on while a board is showing, and setting holds gives a small vibration.
- From version 2.2 phones on the same board can share problems and logbooks in a board group (Settings, Sync between
  phones). It needs a free Google Firebase project; SYNC.md walks you through it. Without it the app works as before.

## Putting it on your own phone
- Android: turn on USB debugging, plug the phone in and press Run in Android Studio. Or ask Claude Code
  for an APK file you can send to the phone.
- iPhone: plug it into the Mac, sign in with your Apple ID in Xcode and press Run. With a free Apple ID the
  app stops opening after 7 days and needs to be installed again. A paid Apple Developer account removes
  that limit and lets you share it through TestFlight or the App Store.

## Publishing to the App Store and Google Play
You need an Apple Developer account (yearly fee) and a Google Play developer account (one-time fee).
Check the current prices on their sites. Claude Code can prepare the store builds, screenshots and the
privacy details; see "Before store release" in CLAUDE.md.

Version 1.4 speaks eleven languages: Arabic (right-to-left, with Arabic fonts), English, French, Spanish, Urdu,
Hindi, Turkish, Norwegian, German, Italian and Portuguese. The app follows the phone's language; change it in
Settings, at the top. Numbers stay 0–9 in every language. Texts live in `src/lang/`; `npm run i18n` checks them.

Version 1.5 carries the Set 01 ASA v6 hold set (180 holds, H001–H180) on a new layout: mirrored about column G,
a foot band of low-profile holds in rows 1–3, starts in rows 4–7, the densest crimps, pinches and pockets in rows
8–15, a sparse row 17 and jugs you can match on rows 18–19, with an X of jugs corner to corner and a jug ladder up
column G. Each hold's grade at 0°, 20° and 40° comes from its design file. Problems set on the old Set 02 Stone
holds are hidden (they stay in backups). `tools/holds/README.md` explains how to regenerate the layout.

Version 1.6 connects to the board lights over Bluetooth. Tap the bulb in the top bar to connect; after that the board
lights whatever problem is on screen, including mirrored problems, wall view and sessions (dimmed while you rest),
the Set tab and hold search. The controller firmware and how to put it on the ESP32 from Chrome are in `firmware/`.
