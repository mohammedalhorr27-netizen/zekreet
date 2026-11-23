# Zekreet board app 2.3

App 2.3 brings in the new hold set, **Set 01 ASA v9**. It builds on 2.2 (see CHANGES-2.2.md).

## What changed

### Set 01 ASA v9 holds
- **Same wall, same holes:**
  - Every hold sits on the same T-nut as in v8, turned the same way.
  - Every bolt-on keeps its bolt in the same place.
  - The LED drill map is unchanged, so no new LED holes are needed.
- **Graded at 0°.** A hold's grade is now its grade with the board upright. v8 rated holds at 20°, so at 0° most of
  the set was V0 (72 holds) and nothing was V4.
  - From V1 up, each hold has the grip of the next grade:
    - shallower jug buckets;
    - smaller edges, crimps and pockets;
    - less flare on pinches;
    - rounder sloper shoulders.
  - At 0° the hand holds now run V0 to V4, with 35 to 37 holds per grade. At 40° they run about V1 to V8.
  - Five holds could only take part of the change, because their bolt needed the room. Three of them keep their v8
    grade. The hold card and holds.csv say which.
- **Foot chips H181–H226.** There are 46 small footholds on the offset T-nuts in rows 1.5–4.5, in mirrored pairs (34
  round, 12 bar).
  - The auto-setter uses them only as feet. The hold card says "a foothold only".
  - They stay 22 mm from every hold and leave every LED hole uncovered.
- **Bigger washers.** Bolt-ons with room for one take a 30 mm DIN 9021 washer, which spreads the bolt load over 2.7
  times the area of the old 20 mm DIN 125 washer. The others keep DIN 125. The hold card, the install sheet and the
  CSV exports name the washer for each hold.
- Lips are rounded to at least 3 mm everywhere.

### Problems
- **500 new built-in problems**, set on the v9 holds: 100 at each of 0°, 10°, 20°, 30° and 40°, one benchmark per
  grade per angle. 160 of the 162 hand holds and all 46 foot chips are used. The two left out, H164 and H168, are
  crimp underclings 3 m up; no good problem could be set on them.

### A better grade model, and the problems set again with it
The old grade model read a problem as one chain of holds from bottom to top. That missed four things:
- **Skipped holds.** You may skip a hold. In 259 of the 500 first-draft problems, the easiest way up skipped a marked
  hand hold, often the hardest one.
- **Hold direction.** It treated every hold as a downpull. About a third of the hand holds are sidepulls, gastons or
  underclings, and they are only good with your body on the right side of them.
- **Hand holds as footholds.** With "Marked holds only", the hand holds count as footholds too. The old model didn't
  use them.
- **Shorter climbers.** 139 of the first-draft problems came out a grade or more harder for a 1.60 m climber.

The model now climbs each problem with two hands, the easiest way:
- each move, one hand goes to a new hold while the other hangs on;
- you may skip holds, match and cross;
- your body sits wherever a hold works best, as long as you can reach;
- your feet go on the best foothold within leg range.

Under the new model, 82 of the first-draft problems (16 %) were a grade off.

Then every problem was set again. Each one now has to:
- **match its grade:** its estimate within 0.3 of the grade's centre (485 of 500; the rest within 0.5);
- **use every marked hand hold:** the easiest way up uses all of them;
- **avoid fighting the holds:** no moves without a foot below V5, and an awkward pull (a hold used against its
  direction) in only 23 problems, where it is counted in the grade;
- **suit easy grades:** no jumps below V3;
- **move well:** a real rhythm of moves, not shuffles or a straight ladder, and something to think about from V2 (a
  sidepull or undercling used the right way, a cross, or a long move);
- **finish well:** a clear crux without one move far harder than the rest, and a good hold at the top;
- **work for shorter climbers:** at most one grade harder for a 1.60 m climber;
- **climb differently from the rest:** less than half its moves shared with any other problem at that angle, mirror
  images included.

`tools/holds/review.cjs` checks all of this:

| | First draft | Now |
|---|---|---|
| Grade agrees with the new model | 84 % | 100 % |
| Within 0.3 of the grade's centre | 67 % | 97 % |
| Same grade for a 1.60 m climber | 72 % | 91 % |
| Nothing dull or awkward found | 17 % | 88 % |

- There are fewer V0s at 10° and 20° (6 and 7), because only a few jug lines climb differently from each other. Those
  slots went to V1.
- **New hold pictures:** every hold card shows the v9 hold, foot chips included.
- The 500 v8 built-in problems are hidden. Sends you logged on them stay linked to their problem, which now shows as
  "{name} (v8 holds)".
- **Your own problems stay.** The layout is the same, so problems you set on v8 still show on v9. Share codes made on
  v8 still import.
- Grades are the app's estimates from the new holds until you climb them and vote.

### Smaller changes
- The hold card, the board specification and the CSV exports say "set grade at 0°".
- The **What's new** sheet for 2.3 is translated into all 11 languages.
- The version is 2.3 (Android versionCode 23, iOS 2.3 build 23).

## How to put it on your PC
1. Close Android Studio.
2. Unzip `zekreet-app-2.3-changes.zip` and copy everything inside it over your app folder. Choose **Replace** when
   Windows asks.
3. In a terminal in the folder, run `npm run sync`, then build as usual: `npm run android`, then **Run** in Android
   Studio.

Nothing new to install.

## The print files
The v9 print files are separate from the app: one zip per grade (V0 to V4) and one for the foot chips. Each zip has
3MF and STL files, holds.csv and README.txt. README.txt covers:
- print settings;
- the hardware for each hold;
- a short test to do before climbing on the new holds.

Before printing the whole set, print one hold of each kind and proof-load it.

## Tested here
- `npm run check`: all checks pass. The sync checks were skipped, because the Firebase emulators aren't installed here.
- **Every hold:** each of the 226 print files was re-loaded the way a slicer reads it and checked:
  - it is one closed, watertight solid;
  - it has the right number of fixing holes;
  - it has no flat triangles;
  - its back is flat on the bed.
- **LED map:** the drill map was compared with v8's and is unchanged.

## Not tested
- The v9 holds have not been printed or climbed yet, so their grades are estimates. Log your sends and grade votes,
  and the app's grades will move toward what you feel.
