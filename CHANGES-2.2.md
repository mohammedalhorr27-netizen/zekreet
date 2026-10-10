# Zekreet board app 2.2

This zip carries everything since the 2.0 folder you uploaded, so it also contains all of 2.1 (the v8 holds, the new
layout and the Arabic fonts; see CHANGES-2.1.md). It works whether or not you already copied in the 2.1 zip.

## What changed

### 500 built-in problems
- There are 100 problems at each of 0°, 10°, 20°, 30° and 40°.
  - The grades follow what the holds allow at each angle: V0–V5 at 0°, V0–V6 at 10°, V0–V7 at 20°, and V1–V8 at
    30° and 40°.
  - Most of them are V0–V4.
- Every grade at every angle has one benchmark.
- They mix styles: mixed problems, big moves, crimps, pinches and slopers, and pockets.
- Each problem is 5 to 9 hand moves. No two problems at the same angle overlap much, and that includes each other's
  mirror image.
- All 162 hand holds are used, and the starts are spread over the left, centre and right of the board.
- The names are Qatari places (80 of them). After a name's first use it gets a number, such as "Dukhan 3".
- The 30 starter problems of 2.1 are kept, so sends you logged on them stay linked.
- The grades are the app's estimates until people climb them and vote, and the list says so ("auto-set, estimated
  grade").

### A picture of every hold
- Each hold card shows two pictures of the hold:
  - as it sits on the board, turned the way it is fixed;
  - from above the grip, which shows the incut.
- The pictures are drawn from the real print files, in the family colours.
- The Board tab has a **Hold pictures** gallery. It follows the family and grade filters, and tapping a picture
  opens that hold's card.
- The pictures add 1.5 MB to the app. The web page carries them inside it.

### Sync between phones
- Two or more phones that climb on the same board can join one **board group**. The problems, lists, climbers with
  their logbooks, sessions, plans, hang results, hold-care reports and beta notes then stay the same on all of them.
- Changes made offline go out when the phone is back online.
- It needs a free Firebase project of your own (about 20 minutes, once). **SYNC.md** walks through it step by step.
  Without it the app works exactly as before, and Settings says that sync isn't set up.

### Board-light controller updates over Bluetooth
- Controller firmware 1.1 adds updates from the app: Settings → Board lights → **Update the controller**.
- If the update is interrupted or the file arrives damaged, the controller keeps its old firmware.
- A new firmware that crashes or hangs in its first 5 seconds goes back to the old one on the next start.
- A controller on 1.0 needs firmware 1.1 put on over USB once (see below). After that, updates come from the phone.

### Smaller fixes
- **Board angles:** the angle picker offers 0°, 10°, 20°, 30° and 40°, the settings of your board.
  - Before, it also offered 5° steps, and at 25° the list of built-in problems was empty.
  - If the app was set to 5°, 15°, 25° or 35°, it moves to the flatter neighbour.
  - Problems saved at those angles keep their angle.
- **Arabic and Urdu:** angles inside a sentence showed as "°20". They now show as "20°".
- **Speed:** the problem list with all 500 problems showing draws about 7 times faster.
- **Hold card:** it now says DIN 125 washer (it said DIN 433) and 6 walls (it said 4), as in the print files.
- **Board specification:**
  - The layout notes now give the real mix of the hand holds: about 70% pull down, 20% are sidepulls or pinches, and
    10% are underclings.
  - The header said "Set 01 ASA v6"; it now says v8.
- **What's new** sheet for 2.2, in all 11 languages.
- Version 2.2 (Android versionCode 22, iOS 2.2 build 22).

## How to put it on your PC
1. Close Android Studio.
2. Unzip `zekreet-app-2.2-changes.zip` and copy everything inside it over your `zekreet-board-mobile-2.0` folder.
   Choose **Replace** when Windows asks.
3. If you didn't do it for 2.1, delete the old Arabic font files. In PowerShell, inside the folder:
   ```powershell
   Remove-Item src\fonts\reem-kufi-*.woff2, src\fonts\noto-sans-arabic-*.woff2, www\fonts\reem-kufi-*.woff2, www\fonts\noto-sans-arabic-*.woff2, assets\font-licenses\reem-kufi-OFL.txt, assets\font-licenses\noto-sans-arabic-OFL.txt -ErrorAction SilentlyContinue
   ```
4. In a terminal in the folder, run `npm install`. 2.2 adds the Firebase library for sync.
5. Run `npm run sync`, then build as usual: `npm run android`, then **Run** in Android Studio.

### To turn on sync (optional)
Follow **SYNC.md**. At the end you save `cloud-config.json` in the folder and run `npm run sync` again. The build then
says "with sync between phones".

Before a store release with sync turned on:
- **Free quota:** every store user would create groups in your Firebase project and use its free quota. SYNC.md
  explains this.
- **App Store privacy:** the App Store privacy file needs the data types that sync stores. The text to add is in
  `store/app-store-privacy.md`.

### To update the board-light controller (optional)
1. Install VS Code and its PlatformIO extension, open the `firmware` folder and click **Build**. The first build
   downloads the ESP32 tools.
2. **Once, over USB:** put `zekreet-leds-1.1.0-full.bin` on the controller. You can use PlatformIO's **Upload**, or
   flash it from Chrome at address 0x0.
3. **To send updates from the phone later:** copy `zekreet-leds-<version>.bin` into `src\firmware\` and run
   `npm run sync`. The app then carries that firmware. You can also pick a file on the phone.
4. If the phone doesn't offer the update after the USB flash, turn the phone's Bluetooth off and on.

`firmware/README.md` has the details.

## Tested here
- **App checks:** `npm run check` passes all 29 checks. These include:
  - every screen in every language;
  - the controller update against a simulated controller;
  - 10 sync checks between two pages through the local Firebase emulators.
- **Firmware:** the controller tests pass (20 cases for the controller's side of an update and 9 end-to-end runs).
  Firmware 1.1 compiles for the ESP32-S3 with no warnings.
- **Store screenshots:** `npm run shots` regenerated them (English and Arabic, Google Play and App Store).

## Not tested
- Firmware 1.1 has not run on your real controller yet.
- Sync has not run on real phones yet.
