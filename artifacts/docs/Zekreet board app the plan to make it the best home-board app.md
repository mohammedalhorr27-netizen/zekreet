# Zekreet board app: the plan to make it the best home-board app

Sep 28, 2026 · @Mohammed Alhorr

## Where the app started

Before this plan, the app already covered the core loop of finding, climbing, logging and setting problems. It also does three things the commercial board apps don't: it models every hold's difficulty at every angle, it adjusts grades for your height, and it auto-sets problems. What it lacked were the features that keep people coming back to Kilter and Tension: lists of problems to work through, a sense of progress over time, a training mode for sessions, and a way to find problems by the holds you want.

| Feature | Zekreet before 1.1 | Kilter, Tension, MoonBoard |
| --- | --- | --- |
| Problem list with filters | Grade, angle, search, not sent, auto-set on/off, one hold | Grade, angle, quality, ascents, setter; hold search mostly through third-party tools such as [Climbdex](https://github.com/lemeryfertitta/Climbdex/blob/main/README.md) |
| Problem view | Coloured rings, mirror, grade at 5 angles, grade estimate for your height | Lit holds, mirror, beta videos (Tension pulls from Instagram) |
| Setting | Tap-to-set editor, live grade estimate, auto-setter by grade, angle and style | Manual setting only |
| Logbook | Sent, flashed, tries, felt grade, 1–3 stars, notes, grade pyramid | Logbook, ratings, grade votes |
| Lists and circuits | None | Tension has circuits per angle and lists; Kilter has circuits |
| Progress over time | Totals and a pyramid only | Basic history |
| Training and sessions | None | None built in |
| Several climbers on one board | One climber per phone | Tension supports switching users |
| Board and hold data | Full hold explorer, install sheet, drill map | None |
| Works offline | Yes, everything on the phone | Needs an account and often a connection |
| LED lights | Problems already use the Kilter frame format, but no lights yet | Bluetooth LEDs, often reported as flaky |

Comparison from [OwnClimb's review of board apps](https://ownclimb.com/blog/board-climbing-apps-compared) and [Climbdex](https://github.com/lemeryfertitta/Climbdex/blob/main/README.md), checked 28 Sep 2026. The review describes the rebuilt Kilter app's reviews as poor, with frequent disconnects. A calm, reliable, offline app is itself an advantage.

## What "best" means for a home board

Best here means you open the app, know what to climb, and can see yourself getting stronger. A commercial app has to serve thousands of boards and gyms. Zekreet only has to serve one board and the few people who climb on it, and that lets it go much deeper on this board.

- **Fast at the wall.** The phone sits on a shelf or the mat, 2–3 m away. Problems need to be readable at that distance, buttons need to be big, and you should be able to go from opening the app to climbing in two taps.
- **Every session has a purpose.** Warm up, try hard, then do volume. The app suggests what fits today instead of leaving you scrolling a list.
- **Progress you can see.** Your hardest send, your volume and your projects over weeks and months, split by angle.
- **You never run out of problems.** 180 holds and 9 angles give endless lines. The auto-setter fills gaps at your grade and style.
- **Anyone can jump on.** Friends or family can each keep their own logbook on the same phone.
- **Nothing breaks and nothing is lost.** It keeps working offline, with backups. Saved problems, hole numbers and the Kilter-compatible frame format stay exactly as they are.
- **It keeps its look.** The Zekreet Board brand colours and type, big bold grades, stone hold colours and LED-style rings.

## The roadmap

There are four phases. Phases 1 and 2 are all software, and both are now built. Each later phase waits on a gate, a decision or a piece of hardware that only you can provide.

&#91;embedded content: roadmap · 4 phases, 3 gates\]

Phase 1 goes first because it changes how every session feels. Phase 2 uses the logbook data that Phase 1 starts collecting. The lights in Phase 3 need no changes to saved problems: every problem is already stored in the Kilter-style frame format that an LED controller reads.

## Phase 1: training features (built)

Phase 1 adds eight features. Each one gets tested on a phone-sized screen before it counts as done. Your saved problems, logbook and settings carry over unchanged. The tabs become Climb, Train, Set, Progress and Board, and Settings moves to a gear button in the top bar.

| Feature | What you get | How it's checked |
| --- | --- | --- |
| Wall view | The board fills the screen. Name and grade are readable from 3 m, with big Tried, Sent and Flash buttons and next and previous. Opens from any problem, session or list. | Open a problem, switch to wall view, log a send in one tap, and see it in the logbook |
| Train tab | Five session types: Warm-up, Limit, 4×4, Pyramid and Free climb. The app picks problems at today's angle around your level and auto-sets new ones when too few exist. | Start each session type and check the picked grades against your hardest send |
| Rest timer | A countdown between attempts and rounds (3 min for limit, 4 min for 4×4). The phone vibrates when time is up, and the screen stays on. | Timer counts down, vibrates on the phone and can be skipped |
| Session record | Every session saves its date, type, length, problems, sends and hardest grade | End a session and find it in Progress |
| Projects and lists | Star any problem as a project. Make your own lists, such as a warm-up circuit, and play a list in wall view. | Create a list, add three problems, and play it through in order |
| Hold search | Tap holds on the board to find every problem that uses all of them, with mirrored problems as an option. Plus Surprise me, which picks a random problem, and sorting by your rating. | Pick two holds and check that every result contains both |
| Progress tab | Hardest send by month, sends and tries by week, sends by angle, session history and the grade pyramid | Log a spread of test sends and check each chart against the numbers |
| Several climbers | Add climbers with their own name and height, and switch climber in the top bar. Each has their own logbook, projects and sessions, and the problems are shared. Your current logbook becomes yours. | Add a second climber, log as them, and switch back to see your own logbook untouched |

On claude.ai, the new lists, sessions and climbers stay in that browser. Syncing them between devices is part of Phase 4. Backups include all of them.

## Later phases: decisions only you can make

Phase 2 is built as well (see the progress log), and its grade votes and grade model get sharper the more you log. Phases 3 and 4 each start with one decision.

| Phase | Decision | Options | My suggestion |
| --- | --- | --- | --- |
| 3 · Light it up | Which LEDs and controller | An ESP32 board with addressable LED pixels behind each hole, either on all 463 holes or only the 247 main-grid holes the holds use. Or a ready-made Aurora-compatible kit. | All 463 positions, each LED 15 mm below its hold, run by an ESP32 you flash yourself. Full plan: Zekreet board LED lights: the full integration plan |
| 4 · Share it | How phones share problems and logbooks | Backups through the share sheet (works now), a Google Drive backup, or a small online database such as Supabase | Start with Drive backups. Move to a database only if friends climb on the board every week. |
| 4 · Share it | How to build the iPhone app | Borrow or buy a Mac, rent a cloud Mac by the hour, or build online with a paid Apple Developer account and install through TestFlight | Decide when you want it on an iPhone. Until then, the web version runs in Safari. |
| 4 · Share it | Whether to publish in the stores | Keep it private, or publish on Google Play (one-time fee) and the App Store (yearly fee) | Keep it private until Phase 1 and 2 have proven themselves. Check the current fees when you decide. |

The app ID `qa.zekreet.board` has to be final before the first store upload. If you want your own domain in it, change it before that.

## What the app still needs

After 1.5, the biggest gaps are lights on the wall and keeping your logbook safe. This is my ranking from the review on 30 Sep, most valuable first.

| # | What | Why | Size |
| --- | --- | --- | --- |
| 1 | LED lights (Phase 3) | Seeing the problem on the wall, and setting while standing at it, is the biggest change to how the board feels. The plan is ready. | Large: parts, two weekends, app 1.6 |
| 2 | Automatic backups | Your logbook lives only on the phone. Kilter owners lost their training history in March 2026 when their app went offline. A weekly backup to Google Drive with a reminder fixes this cheaply. | Small |
| 3 | Share by QR code | Friends climb your problems without copying codes: show a QR code on one phone and scan it with the other. Works offline. | Small |
| 4 | Benchmarks at 0°, 20° and 40° | Auto-set grades are estimates. 20–30 problems per angle, checked by climbing, give everyone a fixed scale and correct the grade model, including the 0° ratings. | Small in the app; needs your climbing |
| 5 | Hold care | 3D-printed holds loosen and wear. Report a spinning or cracked hold from its card, keep a fix list, get a bolt-check reminder, and see a warning on problems that use a flagged hold. | Small |
| 6 | Training load | A weekly chart of tries and hard moves by angle, with a warning when a week jumps well above the last month. Board training at 40° is hard on fingers. | Medium |
| 7 | First-run tour | Five short screens for new climbers: hold colours, grades and angles, logging, lights. Friends who try the board will need it. | Small |
| 8 | Tests in the project | The browser tests I run sit in my working space. Moving them into the project means every future change is checked the same way. | Small |
| 9 | Board models, if Zekreet Board is sold | The app is built for one board and one hold set. A product needs board sizes, hold sets and LED maps as data, plus accounts and store release (Phase 4). | Large |
| 10 | Update or retire the claude.ai web version | It predates the v6 holds and will confuse anyone who opens it. | Small |

## Progress log

Phases 1 and 2 are built and tested, the app wears the brand design from your pitch deck, and version 1.4 speaks eleven languages with Arabic first. It passes every test on a phone-sized screen in light and dark, at 360 px wide and on desktop. The next step is installing it on your phone.

| Date | What | Result |
| --- | --- | --- |
| 30 Sep 2026 | Board lights over Bluetooth (app 1.6, firmware 1.0) | Tap the bulb in the top bar to connect. From then on the board lights whatever is on screen: the problem you open or mirror, wall view and sessions (dimmed while you rest), the Set tab as you tap holds, and hold search. The Board lights sheet has brightness, idle time, test and off. The app reconnects on its own. The ESP32 firmware compiles and can be flashed from Chrome with one file. Its message decoding passed 206 tests against the app, including damaged messages and noise. The app passed 37 checks against a simulated board in English and Arabic, and all 11 languages are updated. Still to test on the real board once it's wired. |
| 29 Sep 2026 | Set 01 ASA v6 holds and layout (app 1.5) | Your 180 v6 holds (H001–H180) replace Set 02 Stone. The layout follows MoonBoard, Tension and Kilter practice: mirrored about column G, 18 low-profile holds in rows 1–3 as a foot band, an X of jugs corner to corner plus a jug ladder up G, the macro at G10, crimps and pockets densest in rows 8–15, row 17 kept sparse, and jugs to match on rows 18–19. 66% of holds pull down, 18% are sidepulls and 17% underclings, and no two holds are closer than 22 mm. Each hold's grade comes from its 0°/20°/40° curve. Tested: the auto-setter hits the asked grade for V0–V5 at 0°, V0–V7 at 20° and V1–V8 at 40°, and uses all 180 holds at every angle. 26 new built-in problems; problems set on the old holds are hidden and kept in backups. All 11 languages updated. |
| 28 Sep 2026 | Languages (app 1.4) | Eleven languages: Arabic (right-to-left, the priority), English, French, Spanish, Urdu, Hindi, Turkish, Norwegian, German, Italian and Portuguese. The app follows the phone's language and Settings has a picker at the top. Numbers stay 0–9. Arabic layout is mirrored, with Arabic fonts bundled and the Kufi brand style for headlines. Every screen was walked through in every language with no errors, no untranslated text and nothing running off the screen at 360 px. Arabic was written and checked by hand; the other ten were translated by helpers and should be read by a native speaker before you share the app. |
| 28 Sep 2026 | Android app 1.3 (APK) | Built with version 1.3, so it installs over the earlier ones and keeps your data. Sent to you in chat and saved in your project folder as Zekreet.apk. The project on your PC is updated and builds in Android Studio with the new back-button plugin. |
| 28 Sep 2026 | Grade votes | Tested: after a send in wall view, tap Soft, Right or Hard. The grade shown everywhere blends the setter's grade with each climber's latest vote, and the problem says how many votes agree. |
| 28 Sep 2026 | Your grade model | Tested: after 3 rated problems, estimates shift toward how grades feel to you, per hold style. Progress shows it as How grades fit you. |
| 28 Sep 2026 | Style profile and circuits | Tested: Progress shows sends by hold style (crimps, pinches and slopers, pockets, jugs), with one tap to train your weakest style. Make a circuit builds a list by grade range and style. Sessions can set all-new problems for the day's angle. |
| 28 Sep 2026 | Hold stats | Tested: the Board tab's Yours colouring shades each hold by how often it's in your sends, or shows the holds you haven't sent yet. Tapping a hold shows your numbers for it. |
| 28 Sep 2026 | Beta notes and videos | Tested: each climber keeps a private beta note per problem, and anyone can add video links. Both open from wall view and go into backups. |
| 28 Sep 2026 | Brand design theme (app 1.2) | Took the colours, fonts and logo from the Zekreet Board pitch deck. Six palettes use the exact brand hexes from its palette slide. Headlines and grades use Barlow Condensed Bold Italic, text uses Barlow, labels use JetBrains Mono, and the Arabic wordmark uses Reem Kufi, all bundled for offline use. The mushroom-rock logo, redrawn as a vector, is now in the top bar, on the app icon and on the splash screen. Every test still passes. |
| 28 Sep 2026 | Android app 1.1 (APK) | Built with version 1.1 so it installs as an update over the first APK and keeps your data. Sent to you in chat. |
| 28 Sep 2026 | Android back button | Added. Back now closes a sheet, then wall view, then the problem, then goes to Climb. At the top level it minimises the app instead of quitting. |
| 28 Sep 2026 | Existing data | Your current logbook, settings and problems move to the first climber unchanged. Old backups and `zk1:` codes still import. New backups also carry climbers, lists, projects and sessions. |
| 28 Sep 2026 | Several climbers | Tested: a second climber gets their own logbook and height, and switching back shows yours untouched |
| 28 Sep 2026 | Progress tab | Tested: three charts (tap a mark to read it, or open it as a table), grade pyramid, sessions and history |
| 28 Sep 2026 | Hold search | Tested: two holds picked, and every result contains both. Also added Surprise me and a Best rated sort. |
| 28 Sep 2026 | Projects and lists | Tested: star a project, build a list, play it in wall view. Unsaved tries are logged automatically when you move on. |
| 28 Sep 2026 | Train tab and rest timer | Tested all five session types at 20° and 30°. Picks match the plan, for example V2 to V5 for a V5 pyramid. Missing grades are auto-set in under half a second. 4×4 rounds rest between rounds, and the timer vibrates, beeps and can be skipped. |
| 28 Sep 2026 | Wall view | Tested: Fell and Sent log in one tap, a first-go send counts as a flash, and next and previous work in sessions and lists |

Still to do:

- [ ] Install Zekreet 1.5 on your phone and use it for real sessions. Tap Soft, Right or Hard after sends so the grades learn.
- [x] Copy the 1.3 project into C:\\zekreet-board-mobile and set up the back-button plugin in Android Studio
- [ ] Decide whether to update the claude.ai web version with the same features
- [ ] Have a native speaker look over the French, Spanish, Urdu, Hindi, Turkish, Norwegian, German, Italian and Portuguese texts, and tell me any wording to change
- [ ] Copy the 1.5 project into C:\\zekreet-board-mobile when your computer is linked again, then run the setup file so Android Studio picks up the new fonts and languages
- [x] Tell me which hold set you're launching with. Your deck shows different holds (Calligraffiti Sweep, Desert Rose, Doha Neon) from Set 02 Stone. If that's the launch set, send its hold design file.
- [ ] Reprint or thicken the 7 holds that fail the v6 strength check even at 100% infill (H124, H155, H159, H167, H177, H178, H179). They sit in the foot band for now, where the load is lowest
- [ ] Print 30–40 small foot chips for the offset grid in rows 1–4. The v6 set has no foot-only holds, and board makers put about a fifth of holds low as feet
- [ ] Once the board is up, climb a few problems at 0° and tell me how the grades feel. The 0° ratings in the hold file look 1–2 grades hard next to the grip model
- [ ] Pick the next phase: LED lights (Phase 3), or sharing, iPhone and the stores (Phase 4)
