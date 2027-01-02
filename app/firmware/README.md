# Zekreet board LED controller

Firmware for the ESP32-S3 that sits in the box on the back of the board. It lights the LEDs the Zekreet app asks for
over Bluetooth. The full hardware plan (parts, wiring, power, drill map) is in the owner's Claude doc
"Zekreet board LED lights: the full integration plan".

| Version | What changed |
| --- | --- |
| 1.0 | The lights (`zekreet-leds-1.0-full.bin` in this folder). |
| 1.1 | Updates over Bluetooth from the app (Board lights > **Update the controller**). The info reply also gives the third version number and says the controller takes updates. |

**Firmware 1.0 can't update itself over Bluetooth.** Put 1.1 on it over USB once (below); every version after that
can come from the app.

## Put the firmware on the ESP32 over USB (no tools to install)

1. Plug the ESP32-S3-DevKitC-1 into your PC with a USB-C data cable, using the port marked **UART** (or **COM**).
2. Open https://espressif.github.io/esptool-js/ in Chrome or Edge (not Safari).
3. Press **Connect** and pick the board's port. If it won't connect, hold the board's **BOOT** button, tap **RESET**,
   let go of BOOT, and try again.
4. Under Program, set **Flash Address** to `0x0`, choose the **full** file (`zekreet-leds-1.1.0-full.bin`, or
   `zekreet-leds-1.0-full.bin` for the old version), and press **Program**.
5. When it finishes, tap **RESET**. With the LEDs wired, a green sweep runs from LED 1 to the last one.

A `-full.bin` is bootloader, partition table and program merged for an ESP32-S3 with 8 MB of flash (the DevKitC-1-N8).
USB always works, whatever happened before, so it is also the way back if an update ever goes wrong.

## Build 1.1 on the PC (PlatformIO)

PlatformIO turns `src/` into the firmware files. It is free; with VS Code it is about 400 MB, and the first build
downloads the ESP32 tools (about 600 MB, 2 GB once unpacked; 5 to 15 minutes). Builds after that take under a minute.

1. Install **VS Code** (https://code.visualstudio.com), open it, click the Extensions icon on the left (four squares),
   search for **PlatformIO IDE** and press **Install**. Wait until it says PlatformIO is ready, then restart VS Code.
2. **File > Open Folder…** and pick this `firmware` folder (the one with `platformio.ini` in it).
3. Click the tick **✓** (PlatformIO: Build) in the blue bar at the bottom. The first time it downloads the tools.
4. It ends with `[SUCCESS]` and the line `Firmware 1.1.0: zekreet-leds-1.1.0.bin (for the app) and
   zekreet-leds-1.1.0-full.bin (for USB)`. Both files are now in this `firmware` folder (`make_bins.py` names them).

The first time, put **`zekreet-leds-1.1.0-full.bin`** on the controller over USB (the steps above). Or, with the
board plugged in, click the arrow **→** (PlatformIO: Upload) in the bottom bar: it builds and flashes in one go.
Then open the app, connect the board lights and open the Board lights sheet: it should say **Firmware 1.1.0** and
show **Update the controller**. If it still offers no update, turn the phone's Bluetooth off and on and connect again.

## Updates from the app (firmware 1.1 and newer)

Make a new version: raise `FW_PATCH` (small fix) or `FW_MINOR` in `src/main.cpp`, then build (step 3 above). You get
`zekreet-leds-<version>.bin` (the program only). Two ways to get it to the controller:

- **With the app.** Copy `zekreet-leds-<version>.bin` into the app's `src/firmware/` folder (make the folder the first
  time), then `npm run sync` and build the app as usual. The Board lights sheet > **Update the controller** then offers
  **Use firmware <version>**. If there are several files there, the app takes the newest version.
- **Without rebuilding the app.** Send the `.bin` to the phone (Drive, email, a USB cable) and use **Choose a firmware
  file (.bin)** in the same place. On a computer this works in Chrome or Edge too.

What happens: the app checks the file, asks you to confirm, then sends it (about 1 to 2 minutes). The board shows a dim
blue bar that grows from left to right, and the phone screen stays on. At the end the controller checks the whole
image, the board flashes dim green, the controller restarts (green sweep) and the app reconnects and shows the new
version. Keep the phone near the board and the app open until it says Done.

If anything goes wrong (the connection drops, the app is closed, 15 s with no data, a damaged piece, a wrong MD5),
**nothing changes**: the controller throws the new image away and keeps running the firmware it had. A new image only
becomes the one that starts after every byte has arrived and its MD5 and the image check pass. Even then it starts on
trial: if it crashes or hangs in its first 5 seconds, the next start goes back to the old firmware.

The app refuses a file before sending anything if it isn't a program for the ESP32-S3, is damaged or cut short, is
too big, or isn't this firmware (it looks for the text `ZKLEDFW:` and the version, which 1.0 doesn't have). A
`-full.bin` works too: the app sends only the program inside it.

## What it does

- Shows up over Bluetooth as **Zekreet LEDs** with its own service ID; one phone at a time.
- Lights exactly the LED numbers and colours the app sends. The hole-to-LED map lives in the app, so a new hold
  layout never needs new firmware.
- Caps total power at 7 A at 12 V (84 W), inside the 102 W supply, even if every LED is asked for full white.
- Turns the lights off after the idle time (30 minutes unless the app changes it) and remembers brightness.
- Restarts itself if it ever hangs for 8 seconds.
- Takes firmware updates over Bluetooth (1.1).

## Settings in `src/main.cpp`

`NUM_LEDS` (368 for the 2.44 x 3.66 m board; it was 463 for the 2.80 x 3.95 m design), `DATA_PIN` (GPIO 16, to the level shifter), `COLOR_ORDER` (RGB; if red shows green, use GRB),
`MAX_MA` (the power cap), `FW_MAJOR` / `FW_MINOR` / `FW_PATCH` (the version).

## Tests

`test/run_test.sh` (needs node, g++ and python3) checks:
- the light protocol: the controller's message parser (`src/protocol.h`) against the app's encoder (`src/lights.js`),
  206 cases including damaged messages and random noise;
- updates: the controller's update state machine (`src/ota.h`) in 20 cases (lost and repeated pieces, wrong MD5,
  timeout, disconnect, abort, a too-big image, piece numbers wrapping), then 9 end-to-end runs of the app's own sender
  (`src/ota.js`) against it, with lost pieces, a damaged piece, 20-byte packets, cancel, a link that goes quiet, and
  trying again straight after a failed try.

`npm run check` in the app also drives the update screen against a pretend controller.

Firmware 1.1 was compiled for the ESP32-S3 with the same platform and library versions as `platformio.ini`
(espressif32 6.9.0 with Arduino-ESP32 2.0.17, NimBLE-Arduino 1.4.3, FastLED 3.7.8): no errors, a 522,768-byte program.
It has not run on a real controller yet, so do the first update with the USB cable at hand.

## Protocol v1 (the lights)

Service `6b5a0001-2e1f-4c7a-9d3b-5a454b524545`; the app writes to `6b5a0002-…`, the controller notifies on `6b5a0003-…`.
Each message is `0x01, length, checksum, 0x02, payload, 0x03`, where checksum = ~(sum of payload bytes) & 0xFF.

| Payload | Meaning |
| --- | --- |
| `S` flags, then per LED: index low, index high, red, green, blue | Show. Flags: 1 = first part (start from all off), 2 = last part (light it). Up to 47 LEDs per part. |
| `C` | All off |
| `B` level | Brightness 0–255, saved |
| `O` minutes | Idle off time, 0 = never, saved |
| `T` pattern [index low, high] | Test: 0 sweep, 1 all white at the cap, 2 one LED |
| `I` | Info; the reply is `i` fwMajor fwMinor countLow countHigh brightness idle capAmpsTenths, and from 1.1 also fwPatch features (bit 0 = takes updates over Bluetooth). Older apps read only the first part. |

A damaged or cut-off message is dropped, and the controller re-reads the bytes after it, so the next good message
always gets through. While an update runs, the controller answers `I` but ignores light commands.

## Update protocol (firmware 1.1)

A second service, `6b5a0010-2e1f-4c7a-9d3b-5a454b524545`, with three characteristics:

| Characteristic | Use |
| --- | --- |
| `6b5a0011-…` control | The app writes commands; the controller answers with notifications. |
| `6b5a0012-…` data | The app writes the image in numbered pieces (write with response; without response works too). |
| `6b5a0013-…` version | Read-only text, `ZKLEDFW:1.1.0`. |

Numbers are little-endian. Every control message fits in 20 bytes, the smallest Bluetooth packet.

| Direction | Message | Meaning |
| --- | --- | --- |
| app → control | `01` size u32, chunk u16 | BEGIN: an image of `size` bytes follows, in pieces of up to `chunk` bytes |
| app → data | seq u16, then the piece | Piece number `seq` (0, 1, 2 … wrapping at 65536); every piece is exactly `chunk` bytes but the last |
| app → control | `03` md5 (16 bytes) | END: check the image against this MD5 and switch to it |
| app → control | `04` | ABORT: stop and keep the old firmware |
| controller → app | `81` chunk u16, window u8 | READY: use pieces of this size (it fits the connection) and never have more than `window` (16) unacknowledged |
| controller → app | `82` offset u32 | ACK: every byte before `offset` is written. Sent every 8 pieces, after the last one, and once when a piece arrives twice |
| controller → app | `84` offset u32 | RESEND: a piece went missing, send again from `offset` |
| controller → app | `83` | OK: complete, MD5 and image check pass, set to start; restarting in about 1.5 s |
| controller → app | `8F` code | ERROR, and the old firmware keeps running: 1 size, 2 flash not ready, 3 write failed (or not starting with 0xE9), 4 END too early, 5 MD5 mismatch, 6 not a valid program, 7 15 s with no data, 8 no BEGIN first, 9 bad message, 10 too many lost pieces, 11 aborted |

How it runs: the app reads the version with `I`, opens the control notifications and sends BEGIN with the biggest
piece one packet can carry. The controller picks the piece size (the connection's MTU − 5, at most 240; 18 if the phone
never raised the MTU) and answers READY. The app keeps at most 16 pieces in flight and moves on as ACKs arrive; if a
piece number is skipped the controller asks for a RESEND, and if no ACK comes for 6 s the app goes back to the last one
and sends again. The controller queues the Bluetooth writes and writes flash in its main loop with the Arduino `Update`
library (into the spare app slot, `app1` or `app0`). After the last ACK the app sends END with the MD5 of the whole
image; the controller checks the length, the MD5 (`Update.setMD5`, `Update.end()`) and the image, sets it to start,
answers OK, disconnects and restarts. The state machine lives in `src/ota.h`, with no Arduino code, so the host tests
run exactly the code the controller runs.
