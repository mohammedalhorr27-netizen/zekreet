# Set 04 problem book: 150 problems from 0° to 40°

Board viewer: https://claude.ai/artifact/5bEy5Q2zJySXv8cg3YUtE1 (tap a problem to light its holds on the board map).

- **Holds:** Set 04 (v13), 264 holds in their fixed places (`holds-v13/layout.csv`). Positions are T-nut grid labels (column A–M, row 1–19); foot chips and smear pads are given as column + row height, e.g. K1.25, or with the two columns they sit between, e.g. FG0.6 between F and G.
- **30 problems per angle**, graded with the app's grade model (`app/src/core.js`) after an angle recalibration (below). ★ = benchmark for that grade and angle.
- **Feet:** "any" means any hold on the board may be used as a foot (V0–V1). Otherwise use the lit feet and any marked hand hold.
- **Model grade** is shown for climbers of 1.60 / 1.75 / 1.90 m. Grades are provisional until 5 ascents by 3 climbers.

## Problems per angle

| Angle | V0 | V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|---|---|
| 0° | 3 | 7 | 5 | 5 | 5 | 5 |
| 10° | – | 8 | 7 | 5 | 5 | 5 |
| 20° | – | 8 | 7 | 5 | 5 | 5 |
| 30° | – | – | 10 | 10 | 5 | 5 |
| 40° | – | – | 6 | 14 | 5 | 5 |

A dash means no honest problem of that grade exists on Set 04 at that angle: the easiest a problem can be is V0 at 0°, V1 at 10–20°, V2 at 30–40°. Those slots went to the easiest grades the angle does have instead of calling a harder problem V0.

## Angle calibration (extra grades over the 0° grade)

| Hold type | 10° | 20° | 30° | 40° |
|---|---|---|---|---|
| Jugs, mini jugs, finish jugs | +0.3 | +0.6 | +0.9 | +1.7 |
| Edges, rails, underclings, pinches | +0.5 | +1.0 | +2.0 | +3.0 |
| Crimps, micro crimps, finger edges | +0.6 | +1.2 | +2.4 | +3.6 |
| Slopers | +0.8 | +1.6 | +3.0 | +4.4 |

Set 04's own curves (holds.csv grade_10…grade_40) add 3.2–5 grades in a straight line, which would make a 0° V0 jug problem about V3 at 40°. Kilter's per-angle community grades show easy jug climbs gaining about one grade over 0–40°, and small holds about 1–1.5 per 10° above 25°. See `Board grade calibration by angle.md`.

## Checks every problem passed

- On grade: within ±0.35 of the grade for a 1.75 m climber (up to ±0.49 for an angle's easiest grade). Mean 0.09.
- Height: a 1.60 m climber at most one grade harder (mean +0.32, worst +0.65); a 1.90 m climber at most 0.6 easier (mean 0.10, worst 0.45).
- Mirror: the mirror image within 0.5 (mean 0.03).
- Hidden feet: with every hold allowed as a foot, at most 0.5 easier (mean 0.05).
- Fun: the app's fun() penalty low (mean 0.09; 91 of 150 have none).

## 0° (30 problems)

### V0 at 0° (3)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-001 ★ | Zekreet | mixed | G4 (#001 jug), J4 (#006 jug) | G7 (#015 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug) | G19 (#002 jug) | any | 0.7 / 0.5 / 0.3 |
| z13-002 | Ras Abrouq | mixed | B5 (#009 jug) | B7 (#011 jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug) | G19 (#002 jug) | any | 0.5 / 0.5 / 0.3 |
| z13-003 | Fuwairit | mixed | D4 (#005 jug), B5 (#009 jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug) | G19 (#002 jug) | any | 0.8 / 0.5 / 0.4 |

### V1 at 0° (7)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-004 ★ | Al Zubarah | crimps | L5 (#010 jug) | I8 (#014 jug), F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | H19 (#050 finish jug) | any | 1.3 / 1.0 / 0.8 |
| z13-005 | Umm Bab | big moves | A4 (#017 mini jug), D4 (#005 jug) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), B16 (#003 jug) | A18 (#021 mini jug) | any | 1.3 / 1.0 / 0.9 |
| z13-006 | Dukhan | pinches and slopers | G7 (#015 mini jug) | F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | any | 1.1 / 0.9 / 0.7 |
| z13-007 | Khor Al Adaid | mixed | M4 (#018 mini jug), J4 (#006 jug) | L7 (#012 jug), I8 (#014 jug), F11 (#033 mini jug), H15 (#008 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | any | 1.2 / 1.0 / 0.9 |
| z13-008 | Simaisma | mixed | C6 (#029 mini jug) | E8 (#013 jug), D12 (#025 mini jug), F15 (#007 jug) | F19 (#049 finish jug) | any | 1.4 / 1.1 / 0.9 |
| z13-009 | Al Jassasiya | crimps | D4 (#005 jug), A4 (#017 mini jug) | C6 (#029 mini jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | E19 (#047 finish jug) | any | 1.0 / 1.0 / 0.9 |
| z13-010 | Al Thakhira | big moves | G4 (#001 jug), D4 (#005 jug) | I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | any | 1.0 / 1.0 / 0.9 |

### V2 at 0° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-011 ★ | Ras Laffan | big moves | G7 (#015 mini jug) | D10 (#107 rail), D12 (#025 mini jug), B16 (#003 jug) | E19 (#047 finish jug) | E3 (#023 mini jug) | 2.4 / 2.0 / 1.8 |
| z13-012 | Al Ruwais | pinches and slopers | G7 (#015 mini jug) | G9 (#165 pinch), E11 (#197 sloper), F15 (#007 jug) | E19 (#047 finish jug) | H3 (#056 edge) | 2.1 / 1.9 / 1.9 |
| z13-013 | Bir Zekreet | mixed | B7 (#011 jug) | A11 (#061 edge), B13 (#027 mini jug), C16 (#189 pinch) | B19 (#043 finish jug) | E4 (#177 pinch) | 2.2 / 2.0 / 2.1 |
| z13-014 | Film City | mixed | M6 (#020 mini jug) | L7 (#012 jug), J10 (#108 rail), L12 (#184 pinch), L16 (#004 jug) | L19 (#044 finish jug) | K1.25 (#236 foot chip), I6 (#106 rail) | 2.3 / 2.0 / 2.0 |
| z13-015 | Sealine | crimps | E6 (#105 rail), G7 (#015 mini jug) | G11 (#051 edge), H15 (#008 jug), H17 (#042 mini jug) | E19 (#047 finish jug) | E4 (#177 pinch) | 2.3 / 2.0 / 2.5 |

### V3 at 0° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-016 ★ | Al Khor | pinches and slopers | E6 (#105 rail), C7 (#193 pinch) | A9 (#167 pinch), B12 (#183 pinch), C15 (#037 mini jug), C16 (#189 pinch) | C19 (#045 finish jug) | C3 (#063 edge) | 3.1 / 3.0 / 3.0 |
| z13-017 | Al Wakra | mixed | K6 (#030 mini jug), M7 (#210 sloper) | L11 (#032 mini jug), L12 (#184 pinch), J14 (#058 edge), M16 (#180 pinch) | L19 (#044 finish jug) | J3 (#130 crimp) | 3.0 / 3.0 / 2.8 |
| z13-018 | Mesaieed | mixed | D6 (#071 edge) | D10 (#107 rail), C13 (#109 rail), D17 (#035 mini jug) | A18 (#021 mini jug) | D3 (#129 crimp) | 3.3 / 3.0 / 2.9 |
| z13-019 | Umm Salal | crimps | I6 (#106 rail) | G9 (#165 pinch), J10 (#108 rail), J14 (#058 edge) | G19 (#002 jug) | K1.25 (#236 foot chip) | 3.3 / 3.0 / 2.8 |
| z13-020 | Al Shahaniya | big moves | J5 (#138 crimp) | I8 (#014 jug), K11 (#144 crimp), K15 (#038 mini jug) | I19 (#048 finish jug) | GH1.25 (#246 foot chip) | 3.1 / 3.0 / 3.0 |

### V4 at 0° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-021 ★ | Barzan | mixed | A6 (#019 mini jug) | B8 (#073 edge), C12 (#079 edge), F13 (#103 rail), E17 (#101 rail) | H19 (#050 finish jug) | AB1.9 (#227 foot chip) | 4.4 / 4.0 / 4.0 |
| z13-022 | Purple Island | mixed | H7 (#076 edge) | E9 (#081 edge), D11 (#157 finger edge), F14 (#141 crimp), E17 (#101 rail) | H18 (#192 pinch) | I1.9 (#242 foot chip), C8 (#163 finger edge) | 4.2 / 4.0 / 3.8 |
| z13-023 | Al Reem | crimps | F5 (#139 crimp) | E9 (#081 edge), F13 (#103 rail), I15 (#070 edge) | F18 (#191 pinch) | FG1.25 (#245 foot chip) | 4.3 / 4.0 / 3.7 |
| z13-024 | Inland Sea | big moves | F6 (#181 pinch) | I9 (#082 edge), G13 (#016 mini jug), F17 (#041 mini jug) | F19 (#049 finish jug) | H1.9 (#218 foot chip) | 4.3 / 4.0 / 3.8 |
| z13-025 | Al Ghariya | pinches and slopers | K7 (#194 pinch) | L10 (#208 sloper), L13 (#028 mini jug), K17 (#084 edge) | H18 (#192 pinch) | K4 (#196 sloper) | 4.2 / 4.0 / 3.7 |

### V5 at 0° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-026 ★ | Lusail | mixed | D6 (#071 edge) | BC9.5 (#145 micro crimp), F12 (#135 crimp), E15 (#069 edge), H16 (#200 sloper) | K19 (#046 finish jug) | AB1.9 (#227 foot chip) | 5.2 / 5.0 / 4.8 |
| z13-027 | Al Arish | crimps | M5 (#068 edge) | M8 (#162 finger edge), J11 (#158 finger edge), J14 (#058 edge) | I18 (#066 edge) | L1.25 (#238 foot chip) | 5.3 / 5.0 / 5.3 |
| z13-028 | Umm Tais | big moves | K5 (#086 undercling) | KL7.5 (#154 micro crimp), H9 (#134 crimp), I12 (#172 pinch), I15 (#070 edge), H17 (#042 mini jug) | L19 (#044 finish jug) | L1.25 (#238 foot chip) | 5.2 / 5.0 / 4.6 |
| z13-029 | Al Mafjar | pinches and slopers | B6 (#175 pinch), A7 (#209 sloper) | A9 (#167 pinch), B10 (#207 sloper), B14 (#201 sloper) | C18 (#187 pinch) | C4 (#195 sloper) | 5.3 / 5.0 / 4.9 |
| z13-030 | Zubara Fort | mixed | H6 (#182 pinch), J6 (#072 edge) | F9 (#133 crimp), GH12.5 (#156 micro crimp), DE13.5 (#151 micro crimp), E17 (#101 rail) | E19 (#047 finish jug) | J1.9 (#224 foot chip) | 5.3 / 5.0 / 5.1 |


## 10° (30 problems)

### V1 at 10° (8)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-031 ★ | Al Kharsaah | crimps | L5 (#010 jug), M6 (#020 mini jug) | L7 (#012 jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug) | G19 (#002 jug) | any | 1.1 / 0.9 / 0.8 |
| z13-032 | Umm Qarn | big moves | D4 (#005 jug), G4 (#001 jug) | C6 (#029 mini jug), E8 (#013 jug), F11 (#033 mini jug), H15 (#008 jug) | G19 (#002 jug) | any | 1.4 / 1.0 / 0.8 |
| z13-033 | Rawdat Rashed | pinches and slopers | C6 (#029 mini jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | any | 1.2 / 0.9 / 0.9 |
| z13-034 | Al Karaana | mixed | G4 (#001 jug), D4 (#005 jug) | G7 (#015 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | any | 1.2 / 0.9 / 0.9 |
| z13-035 | Abu Samra | mixed | J4 (#006 jug) | L7 (#012 jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), H17 (#042 mini jug) | H19 (#050 finish jug) | any | 1.1 / 0.9 / 0.9 |
| z13-036 | Sawda Natheel | crimps | G7 (#015 mini jug) | E8 (#013 jug), H11 (#034 mini jug), H15 (#008 jug) | G19 (#002 jug) | any | 1.6 / 1.3 / 1.0 |
| z13-037 | Al Utouriya | big moves | L7 (#012 jug), I8 (#014 jug) | H11 (#034 mini jug), F15 (#007 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | any | 1.4 / 1.0 / 0.7 |
| z13-038 | Al Ghuwairiya | mixed | D4 (#005 jug), B5 (#009 jug) | C6 (#029 mini jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug) | G19 (#002 jug) | any | 1.2 / 0.9 / 0.8 |

### V2 at 10° (7)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-039 ★ | Madinat Al Shamal | big moves | B7 (#011 jug) | D10 (#107 rail), B13 (#027 mini jug), B16 (#003 jug) | A18 (#021 mini jug) | C3 (#063 edge), C6 (#029 mini jug) | 2.2 / 2.0 / 1.8 |
| z13-040 | Al Kharrara | pinches and slopers | M6 (#020 mini jug), K6 (#030 mini jug) | L7 (#012 jug), L11 (#032 mini jug), J12 (#026 mini jug), K15 (#038 mini jug), H17 (#042 mini jug) | I19 (#048 finish jug) | J4 (#006 jug) | 2.2 / 2.0 / 2.1 |
| z13-041 | Salwa | mixed | I6 (#106 rail), K6 (#030 mini jug) | I8 (#014 jug), J12 (#026 mini jug), L13 (#028 mini jug), L16 (#004 jug) | L19 (#044 finish jug) | H1.9 (#218 foot chip), K5 (#086 undercling) | 2.1 / 2.0 / 2.0 |
| z13-042 | Al Wukair | mixed | E6 (#105 rail) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), C15 (#037 mini jug) | A18 (#021 mini jug) | D3 (#129 crimp) | 2.3 / 2.0 / 2.0 |
| z13-043 | Ras Abu Aboud | crimps | E6 (#105 rail), G7 (#015 mini jug) | H11 (#034 mini jug), G13 (#016 mini jug), H17 (#042 mini jug) | H19 (#050 finish jug) | F3 (#055 edge) | 2.4 / 2.0 / 2.0 |
| z13-044 | Al Thumama | big moves | L5 (#010 jug) | I8 (#014 jug), L11 (#032 mini jug), L13 (#028 mini jug), L16 (#004 jug) | I19 (#048 finish jug) | K1.25 (#236 foot chip) | 2.4 / 2.1 / 2.2 |
| z13-045 | Abu Hamour | pinches and slopers | A4 (#017 mini jug) | B7 (#011 jug), E8 (#013 jug), D12 (#025 mini jug), G13 (#016 mini jug), F17 (#041 mini jug) | G19 (#002 jug) | BC0.6 (#229 foot chip) | 2.4 / 2.0 / 1.8 |

### V3 at 10° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-046 ★ | Musheireb | pinches and slopers | C7 (#193 pinch) | B11 (#031 mini jug), A14 (#053 edge), C16 (#189 pinch) | B19 (#043 finish jug) | A3 (#185 pinch) | 3.4 / 3.1 / 3.1 |
| z13-047 | Souq Waqif | mixed | G7 (#015 mini jug) | D10 (#107 rail), B12 (#183 pinch), C15 (#037 mini jug) | C19 (#045 finish jug) | F4 (#091 undercling) | 3.5 / 3.0 / 3.4 |
| z13-048 | Katara | mixed | H5 (#140 crimp) | E8 (#013 jug), E11 (#197 sloper), G13 (#016 mini jug), D14 (#057 edge), D17 (#035 mini jug) | F19 (#049 finish jug) | I1.9 (#242 foot chip) | 3.2 / 3.0 / 3.1 |
| z13-049 | Al Bidda | crimps | K6 (#030 mini jug), I6 (#106 rail) | J10 (#108 rail), J12 (#026 mini jug), J14 (#058 edge), I17 (#102 rail) | H19 (#050 finish jug) | L3 (#040 mini jug) | 3.4 / 3.1 / 3.3 |
| z13-050 | Al Sadd | big moves | J4 (#006 jug) | G7 (#015 mini jug), I9 (#082 edge), G13 (#016 mini jug), I15 (#070 edge) | I19 (#048 finish jug) | KL0.6 (#230 foot chip) | 3.4 / 3.1 / 2.9 |

### V4 at 10° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-051 ★ | Al Rayyan | mixed | H7 (#076 edge) | E9 (#081 edge), D12 (#025 mini jug), B15 (#159 finger edge) | C19 (#045 finish jug) | I1.9 (#242 foot chip) | 4.4 / 4.0 / 3.8 |
| z13-052 | Al Wajbah | mixed | C5 (#085 undercling), F6 (#181 pinch) | G9 (#165 pinch), E11 (#197 sloper), H13 (#104 rail), G15 (#166 pinch), J17 (#036 mini jug) | H18 (#192 pinch) | DE1.9 (#249 foot chip) | 4.3 / 4.0 / 4.1 |
| z13-053 | Al Khuraib | crimps | F7 (#075 edge) | E9 (#081 edge), F13 (#103 rail), E17 (#101 rail) | B19 (#043 finish jug) | HI1.25 (#222 foot chip) | 4.3 / 4.0 / 3.8 |
| z13-054 | Ras Rakan | big moves | A6 (#019 mini jug) | B11 (#031 mini jug), C14 (#111 crimp), D17 (#035 mini jug) | D19 (#131 crimp) | AB1.9 (#227 foot chip) | 4.3 / 4.0 / 3.8 |
| z13-055 | Halul | pinches and slopers | H5 (#140 crimp), K6 (#030 mini jug) | M9 (#168 pinch), L12 (#184 pinch), M16 (#180 pinch) | M18 (#022 mini jug) | K1.25 (#236 foot chip) | 4.3 / 4.0 / 3.7 |

### V5 at 10° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-056 ★ | Al Aaliya | mixed | B4 (#127 crimp) | A7 (#209 sloper), A9 (#167 pinch), D11 (#157 finger edge), D14 (#057 edge), E15 (#069 edge) | E18 (#065 edge) | DE0.6 (#255 smear pad) | 5.3 / 5.0 / 5.0 |
| z13-057 | Umm Al Houl | crimps | C5 (#085 undercling) | BC7.5 (#153 micro crimp), C11 (#143 crimp), D14 (#057 edge), A17 (#123 crimp) | B18 (#121 crimp) | F1.9 (#217 foot chip) | 5.4 / 5.0 / 5.0 |
| z13-058 | Al Daayen | big moves | A7 (#209 sloper) | C10 (#077 edge), F13 (#103 rail), D17 (#035 mini jug) | E19 (#047 finish jug) | DE1.9 (#249 foot chip) | 5.2 / 5.0 / 4.7 |
| z13-059 | Jebel Dukhan | pinches and slopers | E4 (#177 pinch), C4 (#195 sloper) | D5 (#137 crimp), F8 (#203 sloper), C11 (#143 crimp), F12 (#135 crimp), G15 (#166 pinch) | F18 (#191 pinch) | F1.9 (#217 foot chip) | 5.3 / 5.0 / 5.0 |
| z13-060 | Al Jemail | mixed | L6 (#176 pinch) | M9 (#168 pinch), K12 (#080 edge), M14 (#054 edge), K17 (#084 edge) | J19 (#132 crimp) | K4 (#196 sloper) | 5.1 / 5.0 / 4.9 |


## 20° (30 problems)

### V1 at 20° (8)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-061 ★ | Al Mashaf | crimps | B5 (#009 jug) | B7 (#011 jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug) | G19 (#002 jug) | any | 1.5 / 1.1 / 1.0 |
| z13-062 | Al Hilal | big moves | G7 (#015 mini jug), I8 (#014 jug) | H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | G19 (#002 jug) | any | 1.5 / 1.1 / 0.9 |
| z13-063 | Fereej Bin Mahmoud | pinches and slopers | J4 (#006 jug) | L7 (#012 jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | any | 1.6 / 1.3 / 1.1 |
| z13-064 | Al Mansoura | mixed | G4 (#001 jug), D4 (#005 jug) | G7 (#015 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | any | 1.6 / 1.3 / 1.2 |
| z13-065 | Umm Lekhba | mixed | B7 (#011 jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | any | 1.5 / 1.2 / 1.1 |
| z13-066 | Al Gharafa | crimps | J4 (#006 jug) | K6 (#030 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug) | G19 (#002 jug) | any | 1.7 / 1.3 / 1.2 |
| z13-067 | Al Markhiya | mixed | G7 (#015 mini jug), E8 (#013 jug) | F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | G19 (#002 jug) | any | 1.4 / 1.1 / 0.9 |
| z13-068 | Duhail | mixed | B5 (#009 jug) | B7 (#011 jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | any | 1.6 / 1.2 / 1.1 |

### V2 at 20° (7)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-069 ★ | Al Luqta | big moves | K6 (#030 mini jug), L7 (#012 jug) | L11 (#032 mini jug), L13 (#028 mini jug), L16 (#004 jug) | M18 (#022 mini jug) | L3 (#040 mini jug) | 2.3 / 2.0 / 1.7 |
| z13-070 | Al Furousiya | pinches and slopers | B7 (#011 jug) | E8 (#013 jug), H11 (#034 mini jug), H15 (#008 jug), J17 (#036 mini jug) | I19 (#048 finish jug) | H3 (#056 edge) | 2.5 / 2.0 / 1.6 |
| z13-071 | Al Wabra | mixed | D4 (#005 jug) | E8 (#013 jug), D12 (#025 mini jug), B13 (#027 mini jug), B16 (#003 jug) | B19 (#043 finish jug) | D0.6 (#213 foot chip) | 2.5 / 2.1 / 1.9 |
| z13-072 | Rawdat Al Faras | mixed | M6 (#020 mini jug) | L7 (#012 jug), L11 (#032 mini jug), J12 (#026 mini jug), H15 (#008 jug) | I19 (#048 finish jug) | L3 (#040 mini jug) | 2.4 / 2.2 / 2.0 |
| z13-073 | Umm Al Maa | crimps | G7 (#015 mini jug), I8 (#014 jug) | H11 (#034 mini jug), J12 (#026 mini jug), K15 (#038 mini jug), L16 (#004 jug) | M18 (#022 mini jug) | J5 (#138 crimp) | 2.2 / 2.0 / 2.0 |
| z13-074 | Al Huwaila | big moves | J4 (#006 jug), M4 (#018 mini jug) | G7 (#015 mini jug), H11 (#034 mini jug), H15 (#008 jug) | H19 (#050 finish jug) | J0.6 (#214 foot chip) | 2.5 / 2.1 / 2.1 |
| z13-075 | Al Dafna | pinches and slopers | A4 (#017 mini jug), B5 (#009 jug) | B7 (#011 jug), B11 (#031 mini jug), D12 (#025 mini jug), C15 (#037 mini jug), B16 (#003 jug) | B19 (#043 finish jug) | D1.25 (#251 foot chip) | 2.4 / 2.1 / 2.3 |

### V3 at 20° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-076 ★ | Al Waab | pinches and slopers | C7 (#193 pinch) | E8 (#013 jug), B11 (#031 mini jug), B12 (#183 pinch), C15 (#037 mini jug) | B19 (#043 finish jug) | E3 (#023 mini jug) | 3.5 / 3.1 / 2.9 |
| z13-077 | Muaither | mixed | M4 (#018 mini jug) | L7 (#012 jug), M11 (#062 edge), L13 (#028 mini jug), K15 (#038 mini jug) | M18 (#022 mini jug) | J0.6 (#214 foot chip) | 3.3 / 2.9 / 3.1 |
| z13-078 | Al Sailiya | mixed | I6 (#106 rail), G7 (#015 mini jug) | I9 (#082 edge), J12 (#026 mini jug), G13 (#016 mini jug), H17 (#042 mini jug) | E19 (#047 finish jug) | H4 (#092 undercling) | 3.3 / 3.1 / 3.3 |
| z13-079 | Al Kheesa | crimps | B5 (#009 jug), E6 (#105 rail) | E8 (#013 jug), D10 (#107 rail), B13 (#027 mini jug), D14 (#057 edge), D17 (#035 mini jug) | E19 (#047 finish jug) | D1.9 (#223 foot chip) | 3.3 / 3.0 / 2.9 |
| z13-080 | Umm Ebairiya | big moves | G7 (#015 mini jug), H7 (#076 edge) | F11 (#033 mini jug), H15 (#008 jug), J17 (#036 mini jug) | M18 (#022 mini jug) | I3 (#024 mini jug), H8 (#204 sloper) | 3.5 / 3.1 / 3.0 |

### V4 at 20° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-081 ★ | Zekreet 2 | mixed | J6 (#072 edge) | K7 (#194 pinch), K10 (#078 edge), J12 (#026 mini jug), K16 (#190 pinch) | H19 (#050 finish jug) | K3 (#064 edge) | 4.4 / 4.0 / 4.0 |
| z13-082 | Ras Abrouq 2 | mixed | H7 (#076 edge) | G9 (#165 pinch), J10 (#108 rail), K13 (#110 rail), K15 (#038 mini jug), K16 (#190 pinch) | K19 (#046 finish jug) | H1.9 (#218 foot chip) | 4.2 / 4.0 / 4.0 |
| z13-083 | Fuwairit 2 | crimps | H7 (#076 edge), J8 (#114 crimp) | J10 (#108 rail), L12 (#184 pinch), J14 (#058 edge), I17 (#102 rail) | K19 (#046 finish jug) | I3 (#024 mini jug) | 4.2 / 4.0 / 4.0 |
| z13-084 | Al Zubarah 2 | big moves | A6 (#019 mini jug) | B11 (#031 mini jug), D14 (#057 edge), A16 (#179 pinch) | A18 (#021 mini jug) | C3 (#063 edge) | 4.5 / 4.1 / 3.8 |
| z13-085 | Umm Bab 2 | pinches and slopers | M4 (#018 mini jug) | K7 (#194 pinch), M9 (#168 pinch), L13 (#028 mini jug), M16 (#180 pinch) | L19 (#044 finish jug) | LM0.6 (#220 foot chip) | 4.2 / 4.0 / 4.0 |

### V5 at 20° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-086 ★ | Dukhan 2 | mixed | H5 (#140 crimp), F6 (#181 pinch) | F7 (#075 edge), F9 (#133 crimp), D12 (#025 mini jug), E15 (#069 edge) | F18 (#191 pinch) | DE1.9 (#249 foot chip) | 5.0 / 5.0 / 5.0 |
| z13-087 | Khor Al Adaid 2 | crimps | C5 (#085 undercling) | B8 (#073 edge), C11 (#143 crimp), D14 (#057 edge), A15 (#117 crimp) | B18 (#121 crimp) | AB1.25 (#247 foot chip) | 5.3 / 5.0 / 4.7 |
| z13-088 | Simaisma 2 | big moves | A5 (#067 edge) | C7 (#193 pinch), A11 (#061 edge), A15 (#117 crimp), D17 (#035 mini jug) | C19 (#045 finish jug) | BC1.9 (#225 foot chip) | 5.5 / 5.1 / 4.8 |
| z13-089 | Al Jassasiya 2 | pinches and slopers | H6 (#182 pinch) | I9 (#082 edge), I11 (#198 sloper), H12 (#136 crimp), G15 (#166 pinch) | F18 (#191 pinch) | IJ1.9 (#250 foot chip) | 5.2 / 5.0 / 4.7 |
| z13-090 | Al Thakhira 2 | mixed | J6 (#072 edge) | L8 (#074 edge), L12 (#184 pinch), K14 (#112 crimp) | M18 (#022 mini jug) | K4 (#196 sloper) | 5.2 / 5.0 / 4.7 |


## 30° (30 problems)

### V2 at 30° (10)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-091 ★ | Ras Laffan 2 | big moves | K6 (#030 mini jug) | I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug) | H19 (#050 finish jug) | H3 (#056 edge) | 2.5 / 2.0 / 1.9 |
| z13-092 | Al Ruwais 2 | pinches and slopers | G7 (#015 mini jug), E8 (#013 jug) | F11 (#033 mini jug), D12 (#025 mini jug), B13 (#027 mini jug), B16 (#003 jug) | B19 (#043 finish jug) | A3 (#185 pinch) | 2.4 / 2.1 / 2.0 |
| z13-093 | Bir Zekreet 2 | mixed | L5 (#010 jug) | L7 (#012 jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), H17 (#042 mini jug) | I19 (#048 finish jug) | LM1.25 (#248 foot chip) | 2.1 / 1.8 / 1.8 |
| z13-094 | Film City 2 | mixed | C6 (#029 mini jug), A6 (#019 mini jug) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), B16 (#003 jug) | A18 (#021 mini jug) | B3 (#039 mini jug) | 2.8 / 2.3 / 2.1 |
| z13-095 | Sealine 2 | crimps | G7 (#015 mini jug), E8 (#013 jug) | F11 (#033 mini jug), G13 (#016 mini jug), H15 (#008 jug) | H19 (#050 finish jug) | E3 (#023 mini jug) | 2.3 / 2.0 / 1.8 |
| z13-096 | Al Khor 2 | big moves | B7 (#011 jug), E8 (#013 jug) | F11 (#033 mini jug), H15 (#008 jug), H17 (#042 mini jug) | H19 (#050 finish jug) | A3 (#185 pinch) | 2.6 / 2.0 / 1.7 |
| z13-097 | Al Wakra 2 | pinches and slopers | G4 (#001 jug), J4 (#006 jug) | G7 (#015 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | G19 (#002 jug) | IJ1.9 (#250 foot chip) | 2.3 / 2.0 / 1.9 |
| z13-098 | Mesaieed 2 | mixed | K6 (#030 mini jug) | L7 (#012 jug), I8 (#014 jug), F11 (#033 mini jug), G13 (#016 mini jug), F15 (#007 jug), H17 (#042 mini jug) | H19 (#050 finish jug) | I3 (#024 mini jug) | 2.8 / 2.3 / 2.1 |
| z13-099 | Umm Salal 2 | mixed | B5 (#009 jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug) | G19 (#002 jug) | AB1.25 (#247 foot chip) | 2.7 / 2.2 / 2.1 |
| z13-100 | Al Shahaniya 2 | crimps | C6 (#029 mini jug), A6 (#019 mini jug) | B7 (#011 jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | I19 (#048 finish jug) | E3 (#023 mini jug) | 2.3 / 1.9 / 1.9 |

### V3 at 30° (10)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-101 ★ | Barzan 2 | pinches and slopers | L5 (#010 jug), M6 (#020 mini jug) | L7 (#012 jug), L11 (#032 mini jug), J12 (#026 mini jug), K15 (#038 mini jug), J17 (#036 mini jug) | H19 (#050 finish jug) | H3 (#056 edge) | 3.3 / 3.0 / 2.9 |
| z13-102 | Purple Island 2 | mixed | M4 (#018 mini jug), L5 (#010 jug) | K6 (#030 mini jug), I8 (#014 jug), J12 (#026 mini jug), K15 (#038 mini jug), J17 (#036 mini jug) | M18 (#022 mini jug) | LM1.25 (#248 foot chip) | 3.3 / 3.0 / 2.6 |
| z13-103 | Al Reem 2 | mixed | A4 (#017 mini jug) | B7 (#011 jug), B11 (#031 mini jug), D12 (#025 mini jug), G13 (#016 mini jug), F17 (#041 mini jug) | I19 (#048 finish jug) | D1.9 (#223 foot chip), G7 (#015 mini jug) | 3.5 / 3.0 / 2.8 |
| z13-104 | Inland Sea 2 | crimps | L5 (#010 jug) | I8 (#014 jug), J12 (#026 mini jug), G13 (#016 mini jug), F17 (#041 mini jug) | H19 (#050 finish jug) | LM1.25 (#248 foot chip) | 3.5 / 3.0 / 2.9 |
| z13-105 | Al Ghariya 2 | big moves | L5 (#010 jug) | I8 (#014 jug), L11 (#032 mini jug), L13 (#028 mini jug), L16 (#004 jug) | K19 (#046 finish jug) | LM1.25 (#248 foot chip) | 3.5 / 3.0 / 3.1 |
| z13-106 | Lusail 2 | pinches and slopers | A4 (#017 mini jug) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), C15 (#037 mini jug) | B19 (#043 finish jug) | A0.6 (#215 foot chip) | 3.6 / 3.1 / 2.9 |
| z13-107 | Al Arish 2 | mixed | A6 (#019 mini jug), C6 (#029 mini jug) | B7 (#011 jug), E8 (#013 jug), D12 (#025 mini jug), C15 (#037 mini jug), F17 (#041 mini jug) | G19 (#002 jug) | C3 (#063 edge) | 3.3 / 3.0 / 2.7 |
| z13-108 | Umm Tais 2 | mixed | D4 (#005 jug), A4 (#017 mini jug) | C6 (#029 mini jug), E8 (#013 jug), H11 (#034 mini jug), G13 (#016 mini jug), H17 (#042 mini jug) | E19 (#047 finish jug) | BC0.6 (#229 foot chip) | 3.5 / 3.0 / 2.6 |
| z13-109 | Al Mafjar 2 | crimps | M6 (#020 mini jug), K6 (#030 mini jug) | L7 (#012 jug), L11 (#032 mini jug), L13 (#028 mini jug), K15 (#038 mini jug), J17 (#036 mini jug) | K19 (#046 finish jug) | L3 (#040 mini jug) | 3.1 / 3.0 / 3.0 |
| z13-110 | Zubara Fort 2 | big moves | J4 (#006 jug) | I8 (#014 jug), J12 (#026 mini jug), L16 (#004 jug) | I19 (#048 finish jug) | I1.9 (#242 foot chip) | 3.5 / 3.0 / 2.8 |

### V4 at 30° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-111 ★ | Al Kharsaah 2 | mixed | M4 (#018 mini jug) | M6 (#020 mini jug), K7 (#194 pinch), L11 (#032 mini jug), L12 (#184 pinch), K15 (#038 mini jug) | M18 (#022 mini jug) | LM0.6 (#220 foot chip) | 4.5 / 4.1 / 3.9 |
| z13-112 | Umm Qarn 2 | mixed | D6 (#071 edge), G7 (#015 mini jug) | H11 (#034 mini jug), H13 (#104 rail), K15 (#038 mini jug) | K19 (#046 finish jug) | J0.6 (#214 foot chip) | 4.7 / 4.1 / 4.1 |
| z13-113 | Rawdat Rashed 2 | crimps | I6 (#106 rail), H7 (#076 edge) | H11 (#034 mini jug), J14 (#058 edge), J17 (#036 mini jug) | L19 (#044 finish jug) | DE1.9 (#249 foot chip) | 4.8 / 4.2 / 4.2 |
| z13-114 | Al Karaana 2 | big moves | G7 (#015 mini jug) | I9 (#082 edge), G11 (#051 edge), G13 (#016 mini jug), H17 (#042 mini jug) | G19 (#002 jug) | I3 (#024 mini jug) | 4.3 / 4.0 / 3.8 |
| z13-115 | Abu Samra 2 | pinches and slopers | D6 (#071 edge), C7 (#193 pinch) | E8 (#013 jug), D12 (#025 mini jug), B13 (#027 mini jug), C16 (#189 pinch) | A18 (#021 mini jug) | D3 (#129 crimp) | 4.2 / 4.1 / 4.0 |

### V5 at 30° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-116 ★ | Sawda Natheel 2 | mixed | F7 (#075 edge) | G9 (#165 pinch), D10 (#107 rail), C13 (#109 rail), C16 (#189 pinch) | C19 (#045 finish jug) | E1.9 (#241 foot chip) | 5.2 / 5.1 / 5.1 |
| z13-117 | Al Utouriya 2 | crimps | B4 (#127 crimp), A5 (#067 edge) | A6 (#019 mini jug), B8 (#073 edge), D12 (#025 mini jug), D14 (#057 edge), E17 (#101 rail) | E19 (#047 finish jug) | A0.6 (#215 foot chip) | 5.6 / 5.1 / 5.0 |
| z13-118 | Al Ghuwairiya 2 | big moves | M6 (#020 mini jug) | L8 (#074 edge), M11 (#062 edge), K15 (#038 mini jug) | I19 (#048 finish jug) | LM1.25 (#248 foot chip) | 5.3 / 5.0 / 4.7 |
| z13-119 | Madinat Al Shamal 2 | pinches and slopers | A6 (#019 mini jug) | A9 (#167 pinch), B12 (#183 pinch), A14 (#053 edge), C16 (#189 pinch) | B19 (#043 finish jug) | C1.25 (#235 foot chip) | 5.4 / 5.1 / 5.0 |
| z13-120 | Al Kharrara 2 | mixed | K7 (#194 pinch), L8 (#074 edge) | L11 (#032 mini jug), K13 (#110 rail), I15 (#070 edge), I17 (#102 rail) | F19 (#049 finish jug) | J3 (#130 crimp) | 5.3 / 5.0 / 5.2 |


## 40° (30 problems)

### V2 at 40° (6)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-121 ★ | Salwa 2 | mixed | B7 (#011 jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | G19 (#002 jug) | E3 (#023 mini jug) | 2.9 / 2.4 / 2.3 |
| z13-122 | Al Wukair 2 | mixed | G7 (#015 mini jug) | E8 (#013 jug), F11 (#033 mini jug), G13 (#016 mini jug), F15 (#007 jug) | G19 (#002 jug) | J4 (#006 jug) | 2.8 / 2.4 / 2.6 |
| z13-123 | Ras Abu Aboud 2 | mixed | G7 (#015 mini jug) | E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | G19 (#002 jug) | I3 (#024 mini jug) | 2.9 / 2.4 / 2.4 |
| z13-124 | Al Thumama 2 | mixed | G7 (#015 mini jug) | I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | G19 (#002 jug) | E4 (#177 pinch) | 2.9 / 2.4 / 2.6 |
| z13-125 | Abu Hamour 2 | mixed | L7 (#012 jug) | I8 (#014 jug), H11 (#034 mini jug), G13 (#016 mini jug), H15 (#008 jug) | G19 (#002 jug) | J4 (#006 jug) | 2.8 / 2.4 / 2.2 |
| z13-126 | Musheireb 2 | mixed | B5 (#009 jug) | B7 (#011 jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), F17 (#041 mini jug) | G19 (#002 jug) | C3 (#063 edge) | 2.9 / 2.4 / 2.3 |

### V3 at 40° (14)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-127 ★ | Souq Waqif 2 | pinches and slopers | L7 (#012 jug), I8 (#014 jug) | H11 (#034 mini jug), J12 (#026 mini jug), L13 (#028 mini jug), L16 (#004 jug) | L19 (#044 finish jug) | I3 (#024 mini jug) | 3.0 / 2.9 / 2.8 |
| z13-128 | Katara 2 | mixed | J4 (#006 jug), L5 (#010 jug) | K6 (#030 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug) | H19 (#050 finish jug) | J0.6 (#214 foot chip) | 3.5 / 3.0 / 2.8 |
| z13-129 | Al Bidda 2 | mixed | L7 (#012 jug), I8 (#014 jug) | H11 (#034 mini jug), G13 (#016 mini jug), F15 (#007 jug), D17 (#035 mini jug) | E19 (#047 finish jug) | L3 (#040 mini jug) | 3.1 / 2.9 / 2.9 |
| z13-130 | Al Sadd 2 | crimps | G7 (#015 mini jug), E8 (#013 jug) | F11 (#033 mini jug), D12 (#025 mini jug), C15 (#037 mini jug), B16 (#003 jug) | A18 (#021 mini jug) | H3 (#056 edge) | 3.3 / 3.1 / 2.9 |
| z13-131 | Al Rayyan 2 | big moves | G7 (#015 mini jug), I8 (#014 jug) | H11 (#034 mini jug), F15 (#007 jug), H17 (#042 mini jug) | H19 (#050 finish jug) | J3 (#130 crimp) | 3.6 / 3.0 / 2.8 |
| z13-132 | Al Wajbah 2 | pinches and slopers | B5 (#009 jug), C6 (#029 mini jug) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), B16 (#003 jug) | A18 (#021 mini jug) | B3 (#039 mini jug) | 3.8 / 3.3 / 3.0 |
| z13-133 | Al Khuraib 2 | mixed | G4 (#001 jug), J4 (#006 jug) | G7 (#015 mini jug), E8 (#013 jug), F11 (#033 mini jug), F15 (#007 jug), H17 (#042 mini jug) | F19 (#049 finish jug) | H1.9 (#218 foot chip) | 3.3 / 2.9 / 2.7 |
| z13-134 | Ras Rakan 2 | mixed | M4 (#018 mini jug), L5 (#010 jug) | K6 (#030 mini jug), I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), F17 (#041 mini jug) | F19 (#049 finish jug) | J0.6 (#214 foot chip) | 3.2 / 2.9 / 2.8 |
| z13-135 | Halul 2 | crimps | A6 (#019 mini jug) | B7 (#011 jug), B11 (#031 mini jug), D12 (#025 mini jug), F15 (#007 jug), F17 (#041 mini jug) | H19 (#050 finish jug) | B3 (#039 mini jug) | 3.8 / 3.3 / 3.1 |
| z13-136 | Al Aaliya 2 | big moves | G7 (#015 mini jug), E8 (#013 jug) | F11 (#033 mini jug), F15 (#007 jug), D17 (#035 mini jug) | E19 (#047 finish jug) | H1.9 (#218 foot chip) | 3.3 / 3.0 / 2.9 |
| z13-137 | Umm Al Houl 2 | pinches and slopers | G4 (#001 jug), D4 (#005 jug) | G7 (#015 mini jug), I8 (#014 jug), H11 (#034 mini jug), G13 (#016 mini jug), F15 (#007 jug) | F19 (#049 finish jug) | CD1.25 (#239 foot chip) | 3.3 / 3.0 / 2.9 |
| z13-138 | Al Daayen 2 | mixed | A4 (#017 mini jug) | B7 (#011 jug), B11 (#031 mini jug), D12 (#025 mini jug), F15 (#007 jug), D17 (#035 mini jug) | F19 (#049 finish jug) | AB1.25 (#247 foot chip) | 3.8 / 3.3 / 3.5 |
| z13-139 | Jebel Dukhan 2 | mixed | J4 (#006 jug), M4 (#018 mini jug) | L7 (#012 jug), L11 (#032 mini jug), L13 (#028 mini jug), L16 (#004 jug) | L19 (#044 finish jug) | J0.6 (#214 foot chip) | 3.8 / 3.3 / 3.6 |
| z13-140 | Al Jemail 2 | crimps | K6 (#030 mini jug), M6 (#020 mini jug) | I8 (#014 jug), H11 (#034 mini jug), H15 (#008 jug), H17 (#042 mini jug) | I19 (#048 finish jug) | J3 (#130 crimp) | 3.3 / 3.0 / 3.5 |

### V4 at 40° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-141 ★ | Al Mashaf 2 | mixed | A6 (#019 mini jug) | B7 (#011 jug), B11 (#031 mini jug), B13 (#027 mini jug), C15 (#037 mini jug), D17 (#035 mini jug) | B19 (#043 finish jug) | C1.25 (#235 foot chip) | 4.5 / 4.0 / 3.7 |
| z13-142 | Al Hilal 2 | mixed | L7 (#012 jug) | L11 (#032 mini jug), J12 (#026 mini jug), K15 (#038 mini jug) | M18 (#022 mini jug) | IJ1.9 (#250 foot chip) | 4.5 / 4.0 / 3.8 |
| z13-143 | Fereej Bin Mahmoud 2 | crimps | A4 (#017 mini jug), B5 (#009 jug) | C6 (#029 mini jug), E8 (#013 jug), D12 (#025 mini jug), C15 (#037 mini jug), D17 (#035 mini jug) | C19 (#045 finish jug) | AB1.25 (#247 foot chip) | 4.3 / 4.0 / 3.7 |
| z13-144 | Al Mansoura 2 | big moves | L5 (#010 jug) | I8 (#014 jug), J12 (#026 mini jug), L16 (#004 jug) | I19 (#048 finish jug) | M0.6 (#216 foot chip) | 4.6 / 4.0 / 4.4 |
| z13-145 | Umm Lekhba 2 | pinches and slopers | G4 (#001 jug), D4 (#005 jug) | G7 (#015 mini jug), I8 (#014 jug), L11 (#032 mini jug), L13 (#028 mini jug), L16 (#004 jug) | K19 (#046 finish jug) | GH0.6 (#244 foot chip) | 4.5 / 4.0 / 3.5 |

### V5 at 40° (5)

| # | Name | Style | Start | Hands | Finish | Feet | Model grade (1.60 / 1.75 / 1.90 m) |
|---|---|---|---|---|---|---|---|
| z13-146 ★ | Al Gharafa 2 | mixed | M6 (#020 mini jug) | I8 (#014 jug), J10 (#108 rail), L13 (#028 mini jug), K16 (#190 pinch) | L19 (#044 finish jug) | LM0.6 (#220 foot chip) | 5.4 / 5.0 / 4.8 |
| z13-147 | Al Markhiya 2 | crimps | I6 (#106 rail), K6 (#030 mini jug) | I8 (#014 jug), J10 (#108 rail), J12 (#026 mini jug), H13 (#104 rail), H17 (#042 mini jug) | F19 (#049 finish jug) | H1.9 (#218 foot chip) | 5.1 / 5.0 / 4.6 |
| z13-148 | Duhail 2 | big moves | A4 (#017 mini jug), B5 (#009 jug) | C7 (#193 pinch), B11 (#031 mini jug), C15 (#037 mini jug) | B19 (#043 finish jug) | CD1.25 (#239 foot chip) | 5.7 / 5.1 / 5.1 |
| z13-149 | Al Luqta 2 | pinches and slopers | I6 (#106 rail), K7 (#194 pinch) | I8 (#014 jug), G9 (#165 pinch), G13 (#016 mini jug), F17 (#041 mini jug) | E19 (#047 finish jug) | H1.9 (#218 foot chip) | 5.4 / 5.0 / 5.1 |
| z13-150 | Al Furousiya 2 | mixed | E6 (#105 rail), G7 (#015 mini jug) | F11 (#033 mini jug), H13 (#104 rail), J14 (#058 edge), J17 (#036 mini jug) | M18 (#022 mini jug) | D1.9 (#223 foot chip) | 5.4 / 5.1 / 5.1 |

