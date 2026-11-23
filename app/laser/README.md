# Zekreet Laser controller firmware

The laser projector that replaces the board's LED lights (app 2.5). A classic ESP32 (NodeMCU-32S / ESP32 DevKit V1)
drives two galvo mirrors through an MCP4922 DAC and a TL072, and switches a ≤5 mW green TTL laser. It speaks the LED
controller's Bluetooth protocol (`../firmware/src/protocol.h`, `../firmware/src/ota.h`), so the app drives it like the
board lights, plus the laser commands in `src/laser.h`: holes with their roles (`R`), the board angle (`A`),
calibration (`K`) and tuning (`Q`).

The owner's build guide, with the corrected wiring and the safety rules, is the Claude doc
"Zekreet Laser: build guide". **The wiring in the LZRvision guides has three mistakes; use the build guide.**

| Version | What changed |
|---|---|
| 2.0.0 | First laser firmware (app 2.5). Version 2 so it never looks older than the LED controller's 1.x. |

## Files

| File | What it does |
|---|---|
| `src/geom.h` | The hole grid (LED number → board mm, the app's numbering), the map from the board to the DAC: a homography through the galvo's two-mirror bend (scan angle and mirror order found from the nine calibration points), plus a small correction that makes the nine points exact. |
| `src/frame.h` | Turns holes and roles into beam points: shapes (start two rings, hand ring, finish square, foot triangle, mark ring; dashed when dim), nearest-neighbour order, laser-off jumps with settling, a point budget against flicker, clipping to the board, the laser timing shift. `frameMoves()` and `calSane()` are safety checks. |
| `src/laser.h` | The controller's state and commands (protocol table at the top). No Arduino code. |
| `src/main.cpp` | ESP32 glue: Bluetooth (NimBLE), the beam loop on core 1, the command loop on core 0, flash storage, firmware updates, watchdog. |
| `test/host_test.cpp` | Host tests: a model of the real projector (two-mirror galvo, tilting board, rolled/mirrored mounts), frames, the app's bytes, the state rules. |
| `test/make_vectors.cjs` | Writes `test/vectors.txt` with the app's own encoder (`src/lights.js`). |
| `test/render.py` | Draws the test frames to `/tmp/zk_frames.png`. |

## Safety in the firmware

- Laser off from the first line of `setup()`; nothing is drawn until the app sends something.
- Every frame is checked before it goes out: no lit point may stay on one spot for more than 4 points.
- Points outside the hole grid plus 150 mm are dark, so no calibration can send light past the board.
- Nothing is drawn at an angle that isn't calibrated.
- Off after the idle time (the app's "Turn off after"; 15 min until the app sets it).
- Before every flash write, and for a whole firmware update, the beam stops with the laser off.
- Both loops are on the task watchdog (8 s).
- GPIO25 toggles once per point, only in the beam loop. It feeds the hardware cut-off (charge pump → Q2 → Q1 holding laser TTL low), so if the loop stops for any reason the laser is off within about 15 ms (simulated, see the build guide).

## Put it on the ESP32 over USB

1. Build (below) or take `zekreet-laser-2.0.0-full.bin`.
2. Open https://espressif.github.io/esptool-js/ in Chrome or Edge, press **Connect** and pick the board's port (hold
   **BOOT**, tap **EN**, let go of BOOT if it won't connect).
3. Flash Address `0x0`, the **full** file, **Program**. Tap **EN**.

After that, updates can come from the app: Board lights > Update the controller (the app carries
`src/firmware/zekreet-laser-<version>.bin`; ota.js only accepts a classic-ESP32 image tagged `ZKLASER:` for a laser).

## Build and test

```bash
cd laser
pio run                    # writes zekreet-laser-<version>.bin (app) and -full.bin (USB) here
sh test/run_test.sh        # host tests: needs node and g++; python3 + Pillow for the pictures
```

Raise `LASER_FW_PATCH` (or MINOR) in `src/laser.h` for a new version; `make_bins.py` names the files from it. Copy the
new `.bin` into `../src/firmware/` and run `npm run sync` so the app carries it.

Change the protocol in both places or not at all: `src/laser.h` here and `src/lights.js` in the app. `npm run check`
(the "board lights: laser" check) and `test/run_test.sh` (the app's bytes through this parser) both cover it.

## Calibration in short

For each board angle (0, 10, 20, 30, 40) the owner lines up a cross on nine holes (A1 G1 M1, A10 G10 M10, A19 G19
M19) from the app. The firmware stores the nine DAC positions per angle in flash (`Preferences`, namespace `zklaser`)
and fits the map from them. In the test model a real two-mirror galvo at 6 m maps every hole within a few mm when
the nine crosses are within 4 DAC units; four corners alone leave up to about 20 mm when the galvo's scan angle
isn't the assumed 20°.

## Not tested on hardware

It compiles for the ESP32 (Arduino-ESP32 2.0.17, NimBLE-Arduino 1.4.3) and passes the host tests, but hasn't run on
a real ESP32, galvo set or laser. First power-on steps are in the build guide.
