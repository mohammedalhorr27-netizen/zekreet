Message from the Zekreetboard design/hold session (cloud, 2026-10-09). The owner asked in that session for the app to be updated "from here" (this session): change the Arabic fonts, and redo the hold mapping and routing for the rebuilt Set 01 holds at board angles 0/10/20/30/40. The owner answered two questions there: fonts = Cairo + IBM Plex Sans Arabic; board = the app board 2.80 x 3.95 m with 463 T-nuts. Treat this as a work brief to confirm with the owner when they are back at the PC. Follow CLAUDE.md (regenerate data via tools/holds/, never hand-edit data.js; run npm run check).

# Zekreet app: Set 01 v8 update (fonts, placement for 0–40°, starters)

From the design/hold session on 2026-10-09. The owner asked for three changes:
- new Arabic fonts;
- a new hold placement built for the new holds;
- problems and placement that work at the board's angles of 0, 10, 20, 30 and 40°.

## 1. Arabic fonts (owner's choice: Cairo + IBM Plex Sans Arabic)

| Use | Before | Now |
|---|---|---|
| Arabic wordmark زكريت بورد and Arabic headlines | Reem Kufi Bold | **Cairo** ExtraBold (800); use Bold (700) for smaller headings |
| Arabic and Urdu body text and UI | Noto Sans Arabic | **IBM Plex Sans Arabic** 400 / 500 / 600 |

- Hindi stays on Noto Sans Devanagari, and Latin stays on Barlow, Barlow Condensed and JetBrains Mono.
- Both new fonts use the SIL Open Font License. Bundle the woff2 files in `fonts/`, update `fonts.css` and add the licences to `assets/font-licenses/`. Remove the Reem Kufi and Noto Sans Arabic files and licences.
- Keep the `data-script` switch: Arabic headlines use Cairo, Arabic body text uses IBM Plex Sans Arabic.
- Check that Urdu still shapes correctly, then rerun `npm run check` and `npm run shots`, which redoes the Arabic store screenshots.
- Update the brand/type section of CLAUDE.md.

## 2. Hold set: Set 01 v8

The 180 holds keep their IDs H001–H180, footprints, grip classes and grades. Only the 3-D models changed: they were rebuilt as true solids. Changes the app's hold data should pick up:

- **Fixing:** M10 socket-head screw plus an M10 washer (DIN 125). Counterbore 22 mm, clearance hole 11 mm. Bolt lengths are in `print/holds.csv` (summary below).
- **Incut as built:**
  - Jug buckets 25° and mini-jug buckets 15°, so they stay positive at 30–40°.
  - Edges and crimps unchanged (3–7°).
  - Three outlines left no room for the bolt at the full incut, so they were stepped down to 8°: H003, H007 (jugs) and H060 (mini-jug).
- **Screw-on:** 42 holds. Besides the 34 already screw-on in v6, eight more are now under 25 mm thick at every legal bolt spot and became screw-on under the owner's ASA rule: H085, H090, H112, H122, H127, H143, H149 and H166. Every screw-on has 2–3 countersunk 5 mm screws spread as far apart as possible.
- Per-hold fixing codes are in `set01-v8-fixings.txt` (`B45` = M10×45 + washer, `+A35` = one 5×35 anti-spin screw, `S3x30` = three 5×30 screws).
- **Grade curves (0/20/40):** unchanged. Interpolate them for 10° and 30°.

## 3. Placement for the 2.80 × 3.95 m board (463 T-nuts), one layout for every angle

The file is `set01-v8-placement.txt`, one record per hold: `id grid col row rot` (records below are packed six per line, separated by ` | `).

- `grid`: `m` = main 13×19 grid, `o` = offset 12×18 grid.
- `col` counts from 0 on the left. `row` counts from 1 at the bottom.
- `rot` is in degrees counter-clockwise, seen from the front: 0 = lip up, 90 = lip faces left, 180 = undercling, 270 = lip faces right.
- LED numbers follow the existing wiring formula: main = 37c + r − 1; offset = 37c + 19 + 18 − j.
- The full data is in `set01-v8-placement.json`. The image `set01-v8-placement.png` shows the board coloured by grade at each angle.

How the layout was chosen:
- **Mirror symmetry:** holds go in left/right pairs of the same grip class and grade, with mirrored rotations. Mirrored problems keep their grade. A few singles sit on the centre column.
- **Every angle:**
  - At each of 0/10/20/30/40°, a hold's grade comes from its grade curve.
  - Every 600 × 600 mm patch of the hand zone holds an easy, a medium and a hard hold at every angle.
  - Jugs are spread evenly up the wall, so V0 still works at 40°.
- **Foot band:** rows 1–3 (main) and 1–2 (offset) carry the 30 smallest holds, screw-ons first (`hold.low`).
- **Finish row:** V0 jugs on the top row (c = 1, 3, 5 and 7, 9, 11).
- **Spacing:** no footprints overlap, with 8 mm clearance on the rotated footprint.
- **Rotations:** about 83 % upright. The rest are sidepull and gaston pairs (±90°), diagonals (±45°) and four underclings, which are jugs and mini-jugs kept away from the top four rows.

To do in the app:
- Regenerate `src/data.js` placement from this file through `tools/holds/`.
- Regenerate the LED drill map (`leds.py`) and the install-sheet CSV.
- Starter problems (`tools/holds/starters.cjs`): regenerate them for **0, 10, 20, 30 and 40°**, for example 30 problems (one V0–V4 ladder per angle plus a benchmark per angle) with ids `z8-01`…. Grade each problem at its angle with the interpolated grade curve.
- Make sure the board-angle picker and the "sends by angle" stats offer 0/10/20/30/40.
- Old `z6-*` starters reference old positions. Retire them, or keep them hidden only if a user has logged them.

---
FILE set01-v8-placement.txt:
```
# id grid(m=main 13x19, o=offset 12x18) col(0-based from left) row(1-based from bottom) rot(deg counter-clockwise seen from the front: 0 lip up, 90 lip faces left, 180 undercling, 270 lip faces right)
H001 m 3 19 0 | H002 m 9 19 0 | H003 m 11 19 0 | H004 o 9 15 180 | H005 m 11 4 0 | H006 o 6 3 0
H007 o 9 11 0 | H008 m 5 17 0 | H009 o 2 15 180 | H010 o 9 13 0 | H011 o 10 7 315 | H012 o 1 7 45
H013 o 10 9 0 | H014 o 0 11 0 | H015 m 5 12 0 | H016 o 1 8 45 | H017 m 5 19 0 | H018 m 8 5 0
H019 o 10 8 315 | H020 m 1 19 0 | H021 m 11 14 0 | H022 m 1 4 0 | H023 m 4 5 0 | H024 m 7 19 0
H025 o 3 12 0 | H026 o 5 3 0 | H027 o 8 12 0 | H028 o 2 13 0 | H029 m 7 12 0 | H030 m 5 9 0
H031 o 11 11 0 | H032 m 7 17 0 | H033 m 7 9 0 | H034 o 2 11 0 | H035 o 1 9 0 | H036 m 1 14 0
H037 o 0 10 0 | H038 o 6 6 180 | H039 o 9 5 270 | H040 m 0 16 0 | H041 m 12 19 0 | H042 m 0 7 0
H043 m 12 7 0 | H044 o 11 10 0 | H045 o 8 14 0 | H046 o 3 10 0 | H047 o 10 6 0 | H048 m 0 8 0
H049 o 8 7 0 | H050 m 0 5 0 | H051 o 4 14 0 | H052 o 3 14 0 | H053 m 4 18 90 | H054 m 12 16 0
H055 o 2 7 90 | H056 o 8 10 0 | H057 m 0 19 0 | H058 m 8 18 270 | H059 o 5 6 180 | H060 o 9 7 270
H061 o 7 14 0 | H062 o 1 10 0 | H063 o 10 10 0 | H064 m 12 5 0 | H065 o 6 7 270 | H066 o 9 12 270
H067 m 12 8 0 | H068 o 1 6 0 | H069 o 2 5 90 | H070 o 5 7 90 | H071 o 3 7 0 | H072 o 2 12 90
H073 m 1 15 45 | H074 m 1 16 0 | H075 m 1 18 0 | H076 o 11 12 0 | H077 o 7 7 270 | H078 o 10 11 0
H079 o 1 11 0 | H080 o 3 11 90 | H081 m 0 18 0 | H082 m 11 15 315 | H083 o 11 9 0 | H084 o 0 9 0
H085 m 2 19 0 | H086 m 12 18 0 | H087 m 0 17 0 | H088 m 11 16 0 | H089 m 8 9 270 | H090 o 0 12 0
H091 o 4 10 0 | H092 o 8 6 0 | H093 o 3 6 0 | H094 m 12 17 0 | H095 o 7 10 0 | H096 m 10 19 0
H097 m 6 14 0 | H098 m 8 19 0 | H099 o 5 15 0 | H100 o 6 15 0 | H101 m 0 14 0 | H102 o 9 1 0
H103 o 8 11 270 | H104 m 4 19 0 | H105 m 4 9 90 | H106 o 4 7 90 | H107 m 12 14 0 | H108 m 11 18 0
H109 o 9 10 0 | H110 m 2 3 0 | H111 m 10 3 0 | H112 m 7 16 0 | H113 o 2 9 0 | H114 o 9 16 0
H115 m 6 5 0 | H116 m 9 3 0 | H117 o 9 9 0 | H118 o 1 5 0 | H119 m 0 13 0 | H120 m 0 3 0
H121 m 2 4 0 | H122 o 3 15 0 | H123 o 4 2 0 | H124 o 7 2 0 | H125 m 5 16 0 | H126 o 8 13 0
H127 o 7 3 0 | H128 m 0 6 0 | H129 o 2 10 0 | H130 o 2 16 0 | H131 m 12 15 0 | H132 o 8 15 0
H133 m 1 17 0 | H134 o 3 1 0 | H135 m 12 13 0 | H136 o 4 3 0 | H137 m 0 2 0 | H138 o 3 13 0
H139 m 11 17 0 | H140 m 10 4 0 | H141 m 0 15 0 | H142 o 8 2 0 | H143 m 12 6 0 | H144 o 10 5 0
H145 o 0 2 0 | H146 o 11 2 0 | H147 m 12 2 0 | H148 m 4 6 30 | H149 o 2 8 0 | H150 m 8 4 0
H151 m 0 4 0 | H152 o 6 10 0 | H153 m 3 17 45 | H154 o 3 2 0 | H155 o 0 1 0 | H156 m 0 1 0
H157 m 12 1 0 | H158 m 12 4 0 | H159 m 11 3 0 | H160 m 3 3 0 | H161 o 1 12 0 | H162 m 8 6 330
H163 o 11 1 0 | H164 m 1 3 0 | H165 o 4 13 0 | H166 m 9 17 315 | H167 m 4 4 0 | H168 o 2 2 0
H169 m 12 3 0 | H170 o 5 10 0 | H171 o 2 1 0 | H172 o 9 2 0 | H173 m 1 2 0 | H174 o 8 1 0
H175 o 9 8 0 | H176 o 7 13 0 | H177 o 5 1 0 | H178 o 6 1 0 | H179 m 11 2 0 | H180 o 10 12 0
```

FILE set01-v8-fixings.txt:
```
# id fixing incut_deg_as_built   B45 = M10x45 SHCS + washer; +A35 = plus one 5x35 anti-spin wood screw; S3x30 = screw-on, 3 countersunk 5x30 wood screws (shortest length if they differ)
H001 B45 inc25 | H002 B45 inc25 | H003 B45 inc8 | H004 B45 inc25 | H005 B45 inc25 | H006 B45+A75 inc25
H007 B40 inc8 | H008 B45 inc25 | H009 B45 inc25 | H010 B45 inc25 | H011 B45 inc25 | H012 B45 inc25
H013 B45 inc25 | H014 B45 inc25 | H015 B45 inc25 | H016 B45 inc25 | H017 B45 inc25 | H018 B45 inc25
H019 B45 inc25 | H020 B45+A65 inc25 | H021 B45 inc25 | H022 B45 inc25 | H023 B45 inc25 | H024 B45+A70 inc25
H025 B45 inc25 | H026 B45 inc25 | H027 B45 inc25 | H028 B45 inc25 | H029 B45 inc25 | H030 B45 inc25
H031 B45 inc25 | H032 B45 inc25 | H033 B45 inc25 | H034 B45 inc25 | H035 B45 inc25 | H036 B45 inc25
H037 B45 inc15 | H038 B45 inc15 | H039 B45 inc15 | H040 B45 inc15 | H041 B45 inc15 | H042 B45 inc15
H043 B40 inc15 | H044 B45 inc15 | H045 B45 inc15 | H046 B45 inc15 | H047 B45 inc15 | H048 B45 inc15
H049 B45 inc15 | H050 B45 inc0 | H051 B45 inc15 | H052 B45 inc15 | H053 B45 inc15 | H054 B45 inc15
H055 B45 inc15 | H056 B45 inc15 | H057 B45 inc15 | H058 B45 inc15 | H059 B45 inc15 | H060 B35 inc8
H061 B45 inc15 | H062 B45 inc15 | H063 B45 inc15 | H064 B45 inc15 | H065 B45 inc0 | H066 B45 inc15
H067 B45 inc15 | H068 B45 inc15 | H069 B45 inc15 | H070 B45 inc0 | H071 B45 inc15 | H072 B45 inc15
H073 B45 inc7 | H074 B45 inc0 | H075 B40 inc7 | H076 B40 inc7 | H077 B45 inc7 | H078 B40 inc0
H079 B40 inc0 | H080 B40 inc7 | H081 B45 inc7 | H082 B40 inc7 | H083 B45 inc8 | H084 B45 inc8
H085 S3x35 inc7 | H086 B45 inc7 | H087 B45 inc7 | H088 B45 inc0 | H089 B45 inc0 | H090 S3x30 inc7
H091 B45 inc7 | H092 B45 inc7 | H093 B45 inc8 | H094 B45 inc7 | H095 B45 inc7 | H096 B40 inc7
H097 B45 inc0 | H098 B40 inc7 | H099 B40 inc7 | H100 B40 inc7 | H101 B45 inc7 | H102 S3x30 inc7
H103 B40 inc7 | H104 B40 inc7 | H105 B45 inc0 | H106 B45 inc7 | H107 B45 inc7 | H108 B35 inc7
H109 B45 inc0 | H110 S3x30 inc4 | H111 S3x30 inc4 | H112 S3x30 inc7 | H113 B45 inc9 | H114 B40 inc8
H115 B45 inc0 | H116 S3x25 inc7 | H117 B45 inc9 | H118 B40 inc9 | H119 B40 inc8 | H120 S3x30 inc4
H121 B40 inc0 | H122 S3x30 inc7 | H123 S3x30 inc7 | H124 S3x35 inc7 | H125 B45 inc4 | H126 B40 inc0
H127 S3x25 inc7 | H128 S3x30 inc7 | H129 B35 inc0 | H130 B40 inc8 | H131 B40 inc0 | H132 S3x30 inc7
H133 B45 inc9 | H134 S3x25 inc7 | H135 B45 inc8 | H136 S3x30 inc7 | H137 S3x30 inc4 | H138 B45 inc0
H139 B45 inc9 | H140 B40 inc0 | H141 B45 inc0 | H142 S3x30 inc7 | H143 S3x30 inc7 | H144 B45 inc9
H145 S2x30 inc5 | H146 S2x30 inc5 | H147 S3x25 inc5 | H148 B40 inc9 | H149 S2x35 inc5 | H150 B45 inc9
H151 B40 inc8 | H152 B40 inc8 | H153 B45 inc0 | H154 S3x25 inc3 | H155 S2x25 inc5 | H156 S3x25 inc5
H157 S3x25 inc5 | H158 B40 inc8 | H159 S3x30 inc3 | H160 S3x25 inc5 | H161 B35 inc0 | H162 B45+A50 inc9
H163 S2x25 inc5 | H164 S3x25 inc5 | H165 B45 inc0 | H166 S3x25 inc0 | H167 B40 inc9 | H168 S3x25 inc3
H169 S3x25 inc5 | H170 B45 inc9 | H171 S3x25 inc5 | H172 S3x30 inc3 | H173 S3x30 inc3 | H174 S2x30 inc5
H175 S3x30 inc3 | H176 B45 inc0 | H177 S2x30 inc5 | H178 S2x30 inc5 | H179 S2x30 inc5 | H180 B45 inc3
```
