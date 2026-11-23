# Zekreet board app 2.1

## What changed

### The Set 01 ASA v8 holds
- All 180 holds keep their numbers (H001–H180), grades, grip classes and footprints.
- The 3-D solids are new:
  - jug buckets are incut 25°, mini-jug buckets 15°;
  - M10 bolt-on holds have a seat for a washer under the bolt head;
  - every bolt-on hold has an anti-spin screw where one fits.
- 138 holds are bolt-on and 42 are screw-on. Eight holds that were bolt-on in v6 are now under 25 mm thick at the fixing, so they became screw-on.
- The app shows the new sizes, incuts, fixings and screw lengths on each hold card.
- `tools/holds/v8.py` brings this data in. The v6 data is kept in `tools/holds/gen/holds-v6.json`.

### A new layout for 0°, 10°, 20°, 30° and 40°
- The holds have new places on the main grid. The layout stays mirrored about column G, with the foot band in rows 1–3 and finish jugs on top.
- The layout now also checks every 600 mm patch of the board at each of the five angles. Each patch should have an easy, a medium and a hard hold.
- Underclings above the start zone went from 28 to 14, because they are very hard at 30–40°.
- The hold set id is now `S01v8`:
  - problems set on the old v6 layout are hidden and kept in backups;
  - the app says how many once;
  - QR and share codes from the old layout are refused, as they would light the wrong holds.
- The auto-setter hits every grade exactly at every angle, and uses every hold. The grade range per angle is:

  | Angle | Grades |
  |---|---|
  | 0° | V0–V5 |
  | 10° | V0–V6 |
  | 20° | V0–V7 |
  | 30° | V1–V8 |
  | 40° | V1–V8 |

  At 30–40° no hold rates below V0.5, so the easiest problems there are V1.
- The LED drill map (`tools/holds/led-drill-map.csv`) is regenerated for the new layout.

### 30 new starter problems
- There are six built-in problems at each of 0°, 10°, 20°, 30° and 40° (ids `z8-01`…`z8-30`).
- The old `z6-*` starters were on the old layout. Sends logged on them stay in your history.

### Arabic fonts
- Headlines and the wordmark زكريت بورد now use Cairo. Reading text uses IBM Plex Sans Arabic, which is also used for Urdu.
- Both fonts are bundled for offline use and use the SIL Open Font License.
- Reem Kufi and Noto Sans Arabic are removed.

### Also
- A "What's new" sheet for 2.1 is translated into all 11 languages.
- Version 2.1 (Android versionCode 21, iOS 2.1 build 21).
- `npm run check`: all 16 checks pass.

## How to put it on your PC
1. Close Android Studio.
2. Unzip `zekreet-app-2.1-changes.zip` and copy everything inside it over your `zekreet-board-mobile-2.0` folder. Choose **Replace** when Windows asks.
3. Delete the old Arabic font files. They are no longer used, and deleting them keeps the app smaller. In PowerShell, inside the folder:
   ```powershell
   Remove-Item src\fonts\reem-kufi-*.woff2, src\fonts\noto-sans-arabic-*.woff2, www\fonts\reem-kufi-*.woff2, www\fonts\noto-sans-arabic-*.woff2, assets\font-licenses\reem-kufi-OFL.txt, assets\font-licenses\noto-sans-arabic-OFL.txt
   ```
4. In a terminal in the folder, run `npm run sync`.
5. Build as usual: `npm run android`, then **Run** in Android Studio, or build the release bundle as in STORE.md.

Before uploading to the store, run `npm run check` and `npm run shots` on the PC. The screenshots in this zip were already regenerated with the new fonts.
