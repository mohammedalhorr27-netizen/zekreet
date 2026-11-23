# Zekreet board LED lights: the full integration plan

Sep 30, 2026 · @Mohammed Alhorr

**Status, 30 Sep 2026:** the software side is done. App 1.6 connects over Bluetooth and changes the lights on its own with whatever problem is on screen. The controller firmware (v1.0) is written, compiles for the ESP32-S3, and passes 206 tests against the app's messages. Both were checked against a simulated board, since the real one isn't wired yet. What's left is hardware: order the parts, drill the LED holes, wire the back.

Put one 12 V addressable RGB LED behind every T-nut position (463 in all), run by a small ESP32 controller that the Zekreet app talks to over Bluetooth. There is no Wi-Fi, no cloud and no outside app in the loop. Parts come to roughly US$450–600 (about QAR 1,650–2,200). The build takes two weekends on the board, plus about two weeks for me to write the controller firmware and app 1.6.

**Decide one thing before the holds go on: where each LED hole is drilled.** Your v6 holds are large. The usual spot, 60 mm below the T-nut as on the MoonBoard, would hide 82 of your 180 LEDs behind their holds. Instead, the app can give the carpenter a drill map that puts each LED 15 mm below its own hold (40–115 mm below the T-nut). I checked that against every hold's real outline: all 180 stay visible, and only 2 sit closer to a neighbour than to their own hold.

Owning the whole chain matters. The old Kilter app went offline in March 2026 after a dispute between Kilter and Aurora, the company that ran it. Owners lost their app and training history even though their boards still worked. With your own firmware and your own app, that can't happen to the Zekreet board.

## At a glance

&#91;embedded content: system at a glance · app, controller, strings, power\]

The phone does the thinking, and the controller only lights the LED numbers it's sent. That means the hold layout can change without touching the firmware.

## How the lights behave

The board lights whatever the phone is showing, in the same four colours as the rings in the app. Start is green, hands are cyan, finish is violet and feet are amber. With the app's colour-blind setting on, the board switches to the colour-blind set too.

| Where you are in the app | What the board shows |
| --- | --- |
| Problem view | The problem's holds in their role colours. Mirror switches to the mirrored holds. |
| Wall view and Train sessions | The current problem. Lights change with next and previous, dim during a rest and go off when the session ends. |
| Set tab | Each hold lights as you tap it, so you can set standing at the wall. |
| Hold search | The holds you picked. |
| Board tab, install mode | One hole at a time in white, while the phone shows which hold goes there and which way it turns. |
| Board tab, LED check | Steps through LED 1 to 463 in wiring order, to check each one sits in the right hole. |
| Nothing changes for 30 minutes | Off. The time is a setting. |

Brightness is a slider in Settings, starting at 40%. That's bright enough under a roof and keeps the current low. Addressable LEDs are hard to read in direct sun, so the board should stand in shade.

## Parts list

The whole kit comes to about US$440–600. Prices marked *est.* are my estimates; the others come from the linked shop pages, checked 30 Sep 2026.

| Part | Qty | Price | Why this one |
| --- | --- | --- | --- |
| 12 V WS2811 RGB pixel string, 12 mm bullet, IP68, 50 per string, **30 cm between pixels** | 10 strings (500 LEDs, 37 spare) | $22 per 50 at the standard 9.5 cm spacing ([BTF-Lighting](https://www.btf-lighting.com/products/50pcs-ws2811-dc-5v-12v-12mm-led-module-wire-string-black-green-rwb-christmas-light-addressable-ip68-waterproof)); longer spacing is made to order, *est.* $30–35 | The pixel MoonBoard and Kilter-style boards use. 0.3 W each, and 12 V loses less over a 3.95 m board than 5 V. The standard 9.5 cm gap is too short for your 200 mm grid. |
| ESP32-S3-DevKitC-1 | 2 (one spare) | £28.90 each ([The Pi Hut](https://thepihut.com/products/esp32-s3-devkitc-1-development-board)) | Bluetooth LE built in; flashed over USB. |
| 74AHCT125 level shifter | 1 | £1.30 ([The Pi Hut](https://thepihut.com/products/74ahct125-quad-level-shifter-3v-to-5v)) | Lifts the ESP32's 3.3 V data signal to the 5 V the pixels expect. |
| Mean Well GST120A12, 12 V, 102 W desktop adapter, plus an IEC C13 cord with a UK plug | 1 | *est.* $45–70 ([DigiKey listing](https://www.digikey.com/en/products/detail/mean-well-usa-inc/GST120A12-R7B/7703591)) | A closed, certified supply: nobody wires mains by hand. Qatar uses UK plugs. |
| 12 V to 5 V buck converter, 3 A | 1 | *est.* $5 | Powers the ESP32 and the level shifter. |
| Inline blade fuse holders with 3 A fuses | 10 | *est.* $15 | One per string, so a short can't burn a wire. |
| 1000 µF 25 V capacitor and 330 Ω resistor | 1 each | *est.* $2 | Standard protection at the first pixel. |
| 18 AWG red and black wire, 30 m each, plus lever connectors | 1 set | *est.* $40 | Feeds power to the start of every string. |
| IP65 box with cable glands | 1 | *est.* $15 | Keeps dust and humidity off the controller. |
| 13 mm brad-point drill bit | 1 | *est.* $10 | The MoonBoard guide drills its LED holes with a ½ in (13 mm) bit. |
| Hot glue, cable clips, numbered labels | 1 set | *est.* $15 | Holds each pixel flush and keeps the back tidy. |

## LED positions and wiring

**Where each LED goes.** Each LED sits in a 13 mm hole straight below its T-nut, 15 mm clear of the bottom edge of the hold at that spot. That works out at 40–115 mm below the T-nut. Empty main holes and all offset holes get the standard 60 mm. No two LED holes are closer than 110 mm, and none comes within 40 mm of a T-nut. Push each pixel in from the back until its lens is flush with the face, then fix it with a dab of hot glue. Before drilling, check the carpenter's frame drawing: a hole can't land on a stud or rail on the back, and any that would should move 20–30 mm sideways.

**Wiring order.** One chain of 463 LEDs zig-zags like the MoonBoard's. It runs up main column A, down the offset column between A and B, up column B, and so on to column M. The chain is 10 strings of 50, so the last string uses 13 pixels and keeps 37 spare. Power goes in at the start of every string. The longest straight run between two neighbouring LEDs is 245 mm, so order strings with **30 cm between pixels**: 25 cm would be too tight once the wire goes round the frame.

&#91;image: LED drill map and wiring order\]

The same map is a spreadsheet in the chat (Zekreet-LED-drill-map.csv): every LED's number, string, hole, x and y in mm from the bottom-left corner, and where power goes in. App 1.6 will also export it from the Board tab.

## Power and safety

A normal problem lights 10–20 LEDs, which is 3–6 W. The worst case is every LED at full white: 463 × 0.3 W = 139 W, more than the 102 W supply. So the firmware caps the total at 85 W (about 7 A at 12 V), and even "all on" stays inside the supply's rating.

- **Only 12 V on the board.** Mains stays inside the closed, certified adapter. Plug it into a socket protected by an RCD (earth-leakage breaker).
- **Power goes in at the start of every string of 50,** 10 feed points in all, each through its own 3 A fuse. The controller and every string share one ground.
- **One cable crosses the hinge.** The controller box is screwed to the back of the board, so it tilts with it. Only the 12 V lead from the adapter moves as the board goes from 0° to 40°; give it a loose loop and strain relief at both ends.
- **Heat and dust.** The pixels are sealed (IP68) and the controller sits in an IP65 box. The desktop adapter is an indoor part: keep it inside, or in a shaded, vented box, and check its datasheet's temperature limit against your courtyard's summer highs.
- **Test before climbing.** With every LED at the cap for 10 minutes, each string's last pixel should still read at least 11 V, and no wire, fuse or connector should feel warm.

## Controller firmware

The controller stays simple: it lights the LED numbers the app sends and knows nothing about holds. The map from hole to LED number lives in the app, as on Aurora boards, so a new hold layout never needs new firmware. I write the firmware with the Arduino tools, using NimBLE for Bluetooth and FastLED to drive the pixels (FastLED also enforces the 85 W cap). It lives in the project next to the app. The first install is one click: plug the ESP32 into your PC by USB, open a web page in Chrome and press Install.

**Bluetooth.** The controller shows up as "Zekreet LEDs" with its own service ID. The app writes commands to one channel and the controller reports its status on another. One phone is connected at a time, and the next one can connect when it leaves.

**Messages.** Each message is framed like Aurora's proven protocol: a start byte, the length, a checksum, the content and an end byte. A damaged message is dropped instead of lighting the wrong holds. Long messages go in parts.

| Command | Carries | Does |
| --- | --- | --- |
| Show | For each LED: its number (2 bytes) and colour (3 bytes) | Lights exactly those LEDs and turns the rest off |
| Clear | Nothing | Turns everything off |
| Brightness | 0–100% | Sets it and remembers it |
| Test | A pattern number | Sweep, all white at the cap, or one chosen LED |
| Info | Nothing | Replies with firmware version, LED count and power cap |

A 20-hold problem is about 100 bytes, which goes across in well under a second. At power-on the board sweeps a colour from LED 1 to 463, like the MoonBoard's start-up check, so a dead pixel shows at once. The firmware also turns the lights off after the idle time and restarts itself if it ever hangs.

## App changes

Built in app 1.6, except the two Board tab modes marked next. Every screen that shows holds sends them to the board when it's connected, and only when they change.

| Screen | What changes |
| --- | --- |
| Top bar | A lights button next to the sync dot: grey when off, amber while connecting, green when connected. Tapping it connects or disconnects. |
| Settings, Board lights | Connect to the board, brightness slider, idle time, Test lights, firmware version. |
| Problem view | Lights follow the problem on screen, and the Mirror button mirrors the lights too. |
| Wall view and Train | Lights follow next and previous, dim during the rest timer and go off when the session ends. |
| Set tab | Each tap lights that hold on the wall straight away. |
| Hold search | The picked holds light up. |
| Board tab | Next: two new modes. Install mode lights one hole at a time and shows the hold for it. LED check walks LED 1 to 463. The install sheet gains each hold's LED number and LED position. |
| Board tab, files | A new LED drill map (CSV) for the carpenter: the x and y of all 463 LED holes. |

Under the hood, the app uses the Capacitor Bluetooth LE plugin, whose 8.x release supports Capacitor 8 on Android and iPhone. On Android 12 and later it asks only for the Nearby devices permission, not location. The hole-to-LED map comes from the same `tools/holds` pipeline as the holds. The claude.ai web version keeps working without lights. About 40 new texts are translated into all 11 languages, Arabic first.

## Build plan

&#91;embedded content: build plan · 6 steps, 2 tracks\]

Steps 1, 2, 4 and 6 are hands-on work at the board; I do steps 3 and 5 while the parts ship. The LED holes have to be drilled before any hold goes on (step 2). The two tracks meet at step 4, where the app's LED check confirms every pixel sits in its hole.

## Decisions for you

1. **How many positions get an LED.** My pick is all 463: 216 more LEDs cost about $100, and adding them later means opening up the back of the board. The smaller option is the 247 main holes plus the 48 offset holes in rows 1–4, where foot chips would go.
2. **The LED hole rule.** My pick is the per-hold drill map (15 mm below each hold). The simpler option is one fixed spot, 100 mm below every T-nut: only 1 of 180 is hidden, but each LED then sits halfway between two rows. Either way, empty and offset holes get the standard 60 mm.
3. **When to drill.** Before the holds go on, and ideally while the carpenter still has the board flat. Tell me how far the build is and I'll send the drill map now.
4. **Where the power supply lives.** Indoors with a 12 V lead out to the board, or in a shaded, vented box at the board.
5. **Where to buy.** The long pixel spacing is made to order by factories that ship to Qatar (BTF-Lighting says it customises spacing on request). Everything else is common stock.
6. **Who wires it.** You, with me guiding step by step. Everything on the board is 12 V, so no electrician is needed unless you want one.

## Sources

- [MoonBoard LED installation guide V4, Nov 2024](https://moonclimbing.com/media/moonboard-pdf/MB_LED_Installation_V4_100_LED_Nov_2024_updated.pdf): 13 mm LED holes below each T-nut, strings of 50, zig-zag wiring, start-up colour check.
- [Gordon Lesti, drilling the LED holes for a home wall](https://gordonlesti.com/drilling-holes-for-the-led-system-of-my-home-climbing-wall/): LEDs 60 mm below the T-nuts, 12 V WS2811 strings, and holds covering some LEDs.
- [moonboard-esp32-ledble on GitHub](https://github.com/labs-tibox/moonboard-esp32-ledble): an ESP32 driving 200 WS2811 LEDs over Bluetooth, 60 W at full brightness, power fed every 50–100 LEDs, serpentine order.
- [Aurora Bluetooth protocol spec (Boardsesh)](https://github.com/Maxw3llGM/boardsesh_obsidian/blob/main/docs/AURORA_BLUETOOTH_PROTOCOL_SPEC.md): the message framing and the app-side hole-to-LED map this plan copies.
- [What happened to the old Kilter app (Vertige Media)](https://www.vertigemedia.fr/en/kilter-aurora-old-kilter-app-disappearance): the March 2026 shutdown.
- [BTF-Lighting 12 mm WS2811 pixels](https://www.btf-lighting.com/products/50pcs-ws2811-dc-5v-12v-12mm-led-module-wire-string-black-green-rwb-christmas-light-addressable-ip68-waterproof): 0.3 W per pixel, 9.5 cm standard spacing, custom spacing on request, $21.99 per 50.
- [Gilbert Engineering 12 V WS2811 bullet pixels](https://gilbertengineeringusa.com/products/pixels): 12 mm IP68 pixels in 4 in and 6 in spacing.
- [ESP32-S3-DevKitC-1 (The Pi Hut)](https://thepihut.com/products/esp32-s3-devkitc-1-development-board) and [74AHCT125 level shifter (The Pi Hut)](https://thepihut.com/products/74ahct125-quad-level-shifter-3v-to-5v).
- [Mean Well GST120A12-R7B (DigiKey)](https://www.digikey.com/en/products/detail/mean-well-usa-inc/GST120A12-R7B/7703591): 12 V, 102 W desktop adapter, cord sold separately.
- [Capacitor Bluetooth LE plugin](https://github.com/capacitor-community/bluetooth-le): 8.x supports Capacitor 8 on Android, iOS and web.
- LED visibility figures (82 of 180 hidden at 60 mm, 1 at 100 mm, 0 with the per-hold map) come from checking every v6 hold's outline and turn on the board, using the app's own hold data.
