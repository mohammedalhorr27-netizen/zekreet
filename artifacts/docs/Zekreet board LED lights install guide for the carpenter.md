# Zekreet board LED lights: install guide for the carpenter

Sep 30, 2026 · @Mohammed Alhorr

## Read this first

The job is one LED behind every T-nut position on the Zekreet board: 463 LEDs in 10 strings, plus a small controller box on the back. The phone app then lights each problem on the wall over Bluetooth. Everything on the board runs on 12 V. Mains power stays inside a closed, certified adapter.

| Job | Who |
| --- | --- |
| Order the LED strings (made to order, online) | Mohammed |
| Buy everything else on the shopping list | Carpenter |
| Drill and seal the LED holes, fit the LEDs, clip the wires, run the power wires, mount the box | Carpenter |
| Wire the inside of the controller box and load its software | Mohammed, or an electronics technician, using section 6 |
| First switch-on and tests | Carpenter and Mohammed together |
| Put the holds on | Only after the tests pass |

**Order of work**

1. Order the LED strings first. They are made to order with 30 cm of wire between LEDs.
2. Test one LED in an offcut of the board's 18 mm plywood.
3. Mark and drill the 463 LED holes from the front, then seal them. No hold may be on the board yet.
4. Fit the strings from the back, string 1 first, in the order on the map.
5. Run the power wires and mount the controller box.
6. Switch on and test with Mohammed.
7. Put the holds on.

**Golden rules**

- **Only 12 V on the board.** Never open the adapter or wire mains. Plug it into a socket protected by an RCD (earth-leakage breaker).
- **Unplug the adapter** before touching any wire.
- **No wire behind a T-nut.** Hold bolts come through the back of the board. Keep every wire at least 25 mm to the side of each T-nut centre.
- **No screw through the back, and no staple through a wire.** A screw point or a staple can cut a wire.
- **Keep the order.** LED 1 is at hole A1, LED 463 at M19. The strings plug together 1 to 10 and are never swapped.
- **Front and back.** All positions are measured in mm from the bottom-left corner of the board, seen from the front. From behind, column A is on your right.

## Shopping list

The whole kit comes to about QAR 2,000–2,800. Most prices are estimates; the linked ones come from the shop pages. Show the "What to ask for" column to the shop, word for word.

| Part | What to ask for | Qty | Where | QAR (est.) |
| --- | --- | --- | --- | --- |
| LED strings | 12 V WS2811 RGB pixel string, 12 mm bullet, IP68, 50 LEDs per string, **30 cm wire between LEDs**, 3-pin plug at both ends plus extra power wires at each end | 10 (500 LEDs, 37 spare) | [BTF-Lighting](https://www.btf-lighting.com/products/50pcs-ws2811-dc-5v-12v-12mm-led-module-wire-string-black-green-rwb-christmas-light-addressable-ip68-waterproof) makes other spacings on request. I found no Qatar shop that stocks them | 1,300–1,550 with shipping and 5% customs |
| Controller | ESP32-S3-DevKitC-1 with 8 MB flash (N8, N8R2 or N8R8) | 2 (1 spare) | Doha electronics shops: [smartqat](https://smartqat.com/products/esp32-wroom-development-board) (Gharrafa) sells ESP32 boards from QAR 38, so ask for the S3. Online: [Adafruit](https://www.adafruit.com/product/5312), US$15.95 | 120–200 |
| Level shifter chip | 74AHCT125, 14-pin DIP | 2 (1 spare) | Electronics shop | 10–20 |
| Power supply | Mean Well GST120A12-R7B: 12 V, 8.5 A, 102 W desktop adapter | 1 | [Square Electronics](https://squareqatar.com/product_list/90/64) stocks Mean Well (prices by WhatsApp), or [ubuy.qa](https://www.ubuy.qa/en/brand/mean-well). [Farnell](https://cpc.farnell.com/mean-well/gst120a12-r7b/adaptor-ac-dc-12v-8-5a/dp/PW05391) lists £50.54 | 200–300 |
| Mains cord | IEC C13 cord with a UK plug, 2 m | 1 | Electrical shop | 15–25 |
| 5 V converter | 12 V to 5 V buck module, **fixed** 5 V output, 3 A | 2 (1 spare) | Electronics shop | 15–30 |
| Fuse holders | Inline blade fuse holder with a 3 A blade fuse, plus 10 spare fuses | 10 | Car accessory shop | 40–70 |
| Capacitor and resistor | 1000 µF 25 V electrolytic capacitor; 330 Ω ¼ W resistor | 2 each | Electronics shop | 5 |
| Power feed cable | 2-core flexible round cable, 2 × 1.0 mm² (red and black, or brown and blue) | 30 m | Electrical shop | 80–120 |
| Supply lead | 2-core flexible round cable, 2 × 2.5 mm². Only needed if the adapter sits more than 1 m from the box | Up to 3 m | Electrical shop | 20–40 |
| Lever connectors | Wago 221 type: 5-way and 3-way | 4 and 12 | Electrical shop | 40–70 |
| Spare LED plugs | 3-pin plug pairs that match the strings | 5 pairs | Order with the LEDs | 15–25 |
| Controller box | IP65 box about 250 × 200 × 100 mm, with 12 × M16 cable glands | 1 | Electrical shop | 50–90 |
| Box wiring | Female jumper wires, a 12-way screw terminal strip, a small perfboard and a 14-pin chip socket | 1 pack each | Electronics shop | 20–30 |
| Drill bit | 13 mm brad-point wood bit | 2 | Hardware shop | 30–60 |
| Silicone | Clear **neutral-cure** outdoor silicone and a gun. Not the vinegar-smelling kind, which corrodes contacts | 3 tubes | Hardware shop | 40–60 |
| Wire fixings | Screw-in cable tie mounts and UV-resistant black cable ties | 500 each | Hardware shop | 70–110 |
| Spiral wrap | 15–20 mm spiral cable wrap, for the cable at the hinge | 2 m | Car or electrical shop | 10–20 |
| Labels | Waterproof cable tags | 1 pack | Hardware shop | 10–20 |

The controller's software is ready. Mohammed loads it from a PC, so the ESP32 doesn't need to be programmed in the shop. Qatar charges 5% customs on orders over QAR 1,000 ([comGateway](https://www.comgateway.com/blogs/don-t-ship-from-the-usa-to-qatar-until-you-understand-these-customs-rules/)).

## Tools

Normal carpentry tools, plus a multimeter for the tests.

- Drill-driver with the 13 mm brad-point bit
- Steel tape, a 1 m steel rule and a square, to keep each mark straight below its T-nut
- Pencil, and an awl or centre punch
- A marking stick for the 60 mm holes (section 4 says how to make it)
- An offcut of the board's 18 mm plywood, for the test hole
- Sandpaper (120 grit), a vacuum, and a small brush with the board's primer
- Silicone gun, screwdriver bits for the tie mounts, wire strippers, side cutters
- Multimeter that reads DC volts and beeps for continuity
- Work light for the back of the board
- The drill map in section 4, printed, and the drill map spreadsheet (Zekreet-LED-drill-map.csv, from Mohammed)
- For loading the controller software: Mohammed's laptop with Chrome, and a USB data cable that fits the ESP32

## Mark and drill the LED holes

Every LED hole is 13 mm wide and sits straight below a T-nut hole. Under the 180 T-nuts that carry a hold, the gap is 40–115 mm, set per hold so the hold never covers its LED (table below). Every other position gets 60 mm: that's the 67 empty main holes and all 216 offset holes.

&#91;image: LED drill map and wiring order\]

The map is seen from the front. Grey dots are T-nuts and coloured dots are LED holes. The lines show which way each string runs, and the numbered triangles mark where power goes in.

**Before you drill**

1. Drill after the board is painted and before any hold goes on. Ideally the board is still flat, face up.
2. Drill one 13 mm hole in an offcut of the same 18 mm plywood and push an LED in from the back. The lens should end flush with the front face and stay put. If it's tight, sand the hole a little. Don't change the bit size without asking Mohammed.
3. On the front, mark where the frame timber runs behind the plywood. An LED hole that would land on timber moves 20–30 mm to the left or right. Write each move on the printed map.

**Mark**

1. Make a marking stick for the 60 mm holes. Use a strip of wood with a peg at one end that fits the T-nut hole (or an M10 bolt if the T-nuts are already in), and a notch 60 mm below the peg's centre.
2. For each T-nut, mark the LED hole straight down, towards the bottom edge and parallel to the side edges, by the distance in the table. Offset holes are always 60 mm.
3. If the T-nut holes aren't drilled yet, use the spreadsheet: it gives every LED hole as x and y in mm from the bottom-left corner. Main T-nuts are at 200, 400 … 2,600 mm across and 200, 400 … 3,800 mm up. Offset T-nuts sit halfway between them.
4. Tick off each column on the printed table as you go.

**Drill**

1. Drill from the front, square to the face, with the 13 mm brad-point bit. Slow down as the point breaks through the back.
2. Sand both edges lightly with 120 grit, then vacuum out the dust.
3. Brush a thin coat of primer onto the bare wood inside each hole and let it dry. The board lives outdoors, and bare plywood soaks up damp.
4. Count the holes: 247 main plus 216 offset makes 463.

**How far below each main T-nut, in mm.** This is the view from the front, with row 19 at the top. Offset holes are all 60 mm.

| Row | A | B | C | D | E | F | G | H | I | J | K | L | M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 19 | 70 | 60 | 60 | 60 | 80 | 45 | 100 | 50 | 75 | 60 | 55 | 60 | 115 |
| 18 | 60 | 90 | 75 | 95 | 60 | 55 | 105 | 55 | 60 | 95 | 60 | 80 | 60 |
| 17 | 95 | 60 | 60 | 55 | 60 | 60 | 100 | 60 | 60 | 50 | 60 | 60 | 95 |
| 16 | 90 | 70 | 60 | 60 | 70 | 60 | 65 | 60 | 75 | 70 | 60 | 80 | 70 |
| 15 | 60 | 45 | 70 | 60 | 85 | 65 | 65 | 70 | 80 | 55 | 70 | 55 | 60 |
| 14 | 55 | 65 | 50 | 60 | 60 | 60 | 55 | 90 | 60 | 50 | 55 | 60 | 50 |
| 13 | 55 | 95 | 45 | 75 | 80 | 75 | 75 | 100 | 85 | 65 | 45 | 95 | 55 |
| 12 | 80 | 70 | 65 | 90 | 65 | 45 | 105 | 45 | 70 | 105 | 60 | 70 | 90 |
| 11 | 55 | 65 | 55 | 70 | 60 | 45 | 80 | 40 | 60 | 75 | 50 | 70 | 50 |
| 10 | 70 | 40 | 95 | 70 | 80 | 60 | 95 | 60 | 80 | 65 | 95 | 45 | 65 |
| 9 | 100 | 85 | 90 | 60 | 75 | 65 | 75 | 65 | 70 | 60 | 90 | 75 | 90 |
| 8 | 45 | 90 | 90 | 65 | 60 | 50 | 80 | 50 | 60 | 65 | 85 | 80 | 40 |
| 7 | 55 | 60 | 70 | 60 | 45 | 45 | 100 | 40 | 50 | 60 | 70 | 60 | 55 |
| 6 | 60 | 55 | 60 | 60 | 70 | 60 | 100 | 60 | 75 | 55 | 60 | 60 | 70 |
| 5 | 75 | 60 | 85 | 60 | 85 | 75 | 85 | 100 | 85 | 60 | 90 | 60 | 80 |
| 4 | 60 | 75 | 90 | 55 | 60 | 95 | 90 | 65 | 60 | 65 | 90 | 60 | 60 |
| 3 | 60 | 55 | 60 | 60 | 45 | 60 | 65 | 60 | 40 | 60 | 60 | 40 | 60 |
| 2 | 60 | 40 | 60 | 40 | 60 | 65 | 60 | 45 | 60 | 45 | 60 | 40 | 60 |
| 1 | 40 | 60 | 40 | 60 | 40 | 60 | 40 | 60 | 40 | 60 | 40 | 60 | 40 |

## Fit the LEDs

Fit the strings from the back, in order, once the primer in the holes is dry. The 463 LEDs form one chain that zig-zags across the board. It goes up main column A, down the offset column between A and B, up column B, and so on to column M. From behind, you start at the bottom right (hole A1) and finish at the top left (M19).

**Get the strings ready**

1. Find each string's input end. The seller's label or the arrows on the LEDs show which way the signal runs. If you're not sure, stop and ask Mohammed to check with the seller: a string fitted backwards stays dark.
2. Tie a waterproof tag with the string number (1 to 10) to its input end.

| String | LEDs | First LED (input end) | Last LED |
| --- | --- | --- | --- |
| 1 | 1–50 | A1 | B13 |
| 2 | 51–100 | B14 | Offset C–D, rows 12–13 |
| 3 | 101–150 | Offset C–D, rows 11–12 | E2 |
| 4 | 151–200 | E3 | F15 |
| 5 | 201–250 | F16 | Offset G–H, rows 10–11 |
| 6 | 251–300 | Offset G–H, rows 9–10 | I4 |
| 7 | 301–350 | I5 | J17 |
| 8 | 351–400 | J18 | Offset K–L, rows 8–9 |
| 9 | 401–450 | Offset K–L, rows 7–8 | M6 |
| 10 | 451–463 (13 used) | M7 | M19 |

"Offset C–D, rows 12–13" means the offset hole between columns C and D, halfway between rows 12 and 13.

**Fit**

1. Working from the back with the map, push each LED into its hole until the lens is flush with the front face. Check from the front every few LEDs.
2. Fix each LED with a small bead of neutral-cure silicone round its body at the back. Keep silicone off the lens. Don't use hot glue: it softens in the summer heat.
3. Run the wire between LEDs at least 25 mm to the side of each T-nut. Fix it with a tie mount and a cable tie about every 150 mm. Fold spare wire into a flat loop and tie it down, never pulled tight and never hanging.
4. At the top and bottom of each column the string crosses to the next column. Tie the crossing down so it can't catch on the frame.
5. Where one string ends, plug the next string's input into it. Push the plugs fully home and tie the joint to a mount so it can't pull apart. Leave the extra power wires at each joint free, with their ends taped: section 6 connects them.
6. String 10 uses only 13 of its 50 LEDs. Coil the 37 spare LEDs at the top of column M and tie them down. They get no signal, stay off, and are spares for repairs.
7. Keep every wire clear of the hinge and of anything that moves when the angle changes.

## Power and data wiring

Power comes to the board in one 12 V lead. It goes into the controller box and leaves as 10 fused feeds, one to the input end of each string. One more cable carries the signal from the controller to LED 1 at A1. Keep the adapter unplugged until section 7.

&#91;embedded content: power and signal path · adapter, controller box, 10 strings\]

The adapter turns mains into 12 V. The controller box splits that into 10 fused feeds, one per string, and sends the signal down a single cable to LED 1.

**Where things go**

- **Controller box:** on the back of the board, in the middle of the width, 300–400 mm up from the bottom edge. Mount it with the cable glands pointing down. It tilts with the board, so check it clears the frame and supports at every angle from 0° to 40°.
- **Adapter:** out of the sun and rain, either indoors or in a shaded, vented box. Plug it into an outdoor socket protected by an RCD.
- **The hinge:** only the 12 V lead from the adapter moves when the angle changes. Give it a loose loop across the hinge, cover it with spiral wrap, and clamp it at both ends so a pull never reaches the connections.

**The 10 power feeds.** Positions are seen from the front, in mm from the bottom-left corner. The feeds come to about 24 m of cable in all.

| Feed | Goes to (first LED of the string) | Position x, y (mm) | Cable from the box (about) |
| --- | --- | --- | --- |
| 1 | A1 | 200, 160 | 1.5 m |
| 2 | B14 | 400, 2735 | 3.5 m |
| 3 | Offset C–D, rows 11–12 | 700, 2240 | 2.8 m |
| 4 | E3 | 1000, 555 | 0.8 m |
| 5 | F16 | 1200, 3140 | 3.2 m |
| 6 | Offset G–H, rows 9–10 | 1500, 1840 | 1.8 m |
| 7 | I5 | 1800, 915 | 1.2 m |
| 8 | J18 | 2000, 3505 | 4.0 m |
| 9 | Offset K–L, rows 7–8 | 2300, 1440 | 2.2 m |
| 10 | M7 | 2600, 1345 | 2.4 m |

**Run the feeds**

1. Run one 2-core cable from the box to each feed point along the frame. Tie it every 300 mm and keep it 25 mm clear of T-nuts.
2. Check the seller's label for which of the string's extra power wires is +12 V and which is 0 V (ground). Colours differ between makers.
3. At the string, join the red (or brown) core to its +12 V wire and the black (or blue) core to its 0 V wire, with lever connectors. Tie each joint to a mount.
4. Label both ends of every feed cable with its number.
5. **Signal cable:** plug a spare 3-pin plug into string 1's input. Run its signal wire and its 0 V wire to the box with a length of the same 2-core cable, and label it DATA. The signal needs that 0 V wire alongside it to work. Tape off the plug's third (+12 V) wire unused, because feed 1 already powers string 1.
6. **12 V lead:** cut the 4-pin plug off the adapter's 12 V cord (the low-voltage side, never the mains cord). Bring the cord into the box through a gland, then check with the multimeter which core is + before connecting it. If the adapter sits further than its cord reaches, extend it with the 2 × 2.5 mm² lead, up to 3 m, with the joint inside a small junction box.

**Inside the controller box** (for Mohammed or an electronics technician). Use the screw terminal strip as a +12 V bar and a 0 V bar. Solder the 74AHCT125 socket on the perfboard. Pin 1 of the chip is next to the notch.

| From | To |
| --- | --- |
| Adapter + / − | +12 V bar / 0 V bar |
| +12 V bar | Each feed's + core through its own 3 A fuse holder |
| 0 V bar | Each feed's − core, and the DATA cable's 0 V core |
| +12 V bar and 0 V bar | 5 V converter input + and − |
| 5 V converter output + | ESP32 pin 5V, and chip pin 14 |
| 5 V converter output − | 0 V bar, ESP32 pin G, and chip pin 7 |
| ESP32 pin 16 | Chip pin 2 |
| Chip pin 3 | 330 Ω resistor, then the DATA cable's signal core |
| Chip pin 1 | 0 V (switches the channel on) |
| Chip pins 4, 10, 13 | 5 V (switches the unused channels off) |
| Chip pins 5, 9, 12 | 0 V |
| 1000 µF capacitor | Across the +12 V and 0 V bars. The striped leg goes to 0 V |

Leave the ESP32's USB port reachable for software updates. Unplug the adapter before connecting a USB cable.

## Switch on and test

Test with Mohammed, before any hold goes on. Every time the controller starts, the LEDs light green one after another, from LED 1 at A1 to LED 463 at M19. That sweep is the main check.

1. **Check for shorts.** With the adapter unplugged, set the multimeter to continuity and touch + and − at the box's bars. A short beep while the capacitor charges is normal. A steady beep means a short: find it before going on.
2. **Load the software (Mohammed).** Best done on the bench, before the ESP32 goes into the box. Plug it into the laptop with the USB cable and follow the steps in the controller's README. They load the Zekreet firmware file from the Espressif web page in Chrome. Never connect the USB cable while the adapter is plugged in.
3. **Power on.** Fit all 10 fuses and plug in the adapter. Watch the green sweep from the front: it should follow the map, up column A, down the offset column and on to M19.
4. **Measure.** At each string's input, the multimeter should read 11.5–12.5 V DC.
5. **Connect the app.** In the Zekreet app, Mohammed taps the bulb button in the top bar and picks "Zekreet LEDs". When a problem is opened, its holds light green for start, cyan for hands, violet for finish and amber for feet.
6. **Spot-check positions.** On the app's Board tab, tap a hole: its LED alone lights white. Check the four corners (A1, A19, M1, M19), the first LED of every string, and a few holes in each column. Look from the front, and each time make sure the LED that lights is the one under that hole.
7. **Full-power check.** All 463 LEDs white at the power cap for 10 minutes. The last LED of each string must still read at least 11 V, and no wire, fuse or joint may feel warm. The controller can already do this, but the app still needs a button for it.

## Handover checklist and common problems

The job is done when every box below is ticked.

- [ ] 463 LED holes drilled, sanded and primed
- [ ] Every LED flush with the front face and fixed with silicone
- [ ] No wire within 25 mm of a T-nut centre, no staples, every wire tied down
- [ ] All 9 string joints pushed fully home and tied
- [ ] 10 feeds labelled at both ends, each through its own 3 A fuse
- [ ] Controller box closed, glands tight and pointing down, USB port reachable
- [ ] 12 V lead looped across the hinge, in spiral wrap, clamped at both ends
- [ ] Board moved through 0° to 40° with nothing pulling or rubbing
- [ ] Adapter in the shade, plugged into an RCD-protected socket
- [ ] Green sweep runs from A1 to M19 in map order
- [ ] Spot-checks pass: corners, string starts, a few holes per column
- [ ] Full-power check passed (once the app has its button)
- [ ] Holds fitted, then the back checked: no screw point touches a wire. The 34 screw-on holds use 35–40 mm screws, which can come through 18 mm plywood
- [ ] Spare LEDs, fuses, the second ESP32 and leftover cable handed to Mohammed

| What you see | Likely cause | What to do |
| --- | --- | --- |
| Nothing lights | No 12 V, or no signal reaching LED 1 | Check the adapter's light and the 12 V at the box. Check the DATA cable's two cores and the 330 Ω resistor |
| The sweep stops at one LED | That LED, or the joint just after it | Reseat the plug. A bad LED is cut out and replaced with a spare (a soldering job) |
| LEDs light in the wrong holes | A string crossed to the wrong column | Compare with the map and refit that stretch |
| Wrong colours (red shows as green) | The LEDs' colour order | Mohammed changes one setting in the controller software |
| Random colours or flicker | Signal problem | Check the DATA cable's 0 V core and the chip wiring. Keep the DATA cable short |
| LEDs at the end of a string look dim or orange at full power | Voltage drop | Check that string's feed joints and fuse |
| A fuse blows | A short on that feed | Unplug. Look for a pinched or cut wire, behind T-nuts and screws first |
| The app can't find the board | Controller has no power, or the phone's Bluetooth is off | Check power at the box and turn Bluetooth on. Only one phone can connect at a time |

## Sources

- [Zekreet board LED lights: the full integration plan](https://claude.ai/artifact/H9X1hhR5MiE7DDFR3XUU3t): the parts, LED positions, wiring order and power limits this guide follows.
- [MoonBoard LED installation guide V4](https://moonclimbing.com/media/moonboard-pdf/MB_LED_Installation_V4_100_LED_Nov_2024_updated.pdf): 13 mm LED holes, with LEDs pushed in from the back until flush with the climbing face.
- [BTF-Lighting 12 mm WS2811 pixels](https://www.btf-lighting.com/products/50pcs-ws2811-dc-5v-12v-12mm-led-module-wire-string-black-green-rwb-christmas-light-addressable-ip68-waterproof): 12 V version, 60 mA per LED, US$21.99 per 50 at the standard 9.5 cm spacing.
- [Mean Well GST120A12-R7B at Farnell](https://cpc.farnell.com/mean-well/gst120a12-r7b/adaptor-ac-dc-12v-8-5a/dp/PW05391): 4-pin DIN output plug, IEC C14 inlet, −30 to +70 °C working range.
- [ESP32-S3-DevKitC-1-N8 at Adafruit](https://www.adafruit.com/product/5312): 8 MB flash, powered through its 5V and G pins.
- [Qatar customs on imports (comGateway)](https://www.comgateway.com/blogs/don-t-ship-from-the-usa-to-qatar-until-you-understand-these-customs-rules/): 5% above QAR 1,000.
