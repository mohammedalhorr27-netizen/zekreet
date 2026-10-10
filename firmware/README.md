# Zekreet board LED controller

Firmware for the ESP32-S3 that sits in the box on the back of the board. It lights the LEDs the Zekreet app asks for
over Bluetooth. The full hardware plan (parts, wiring, power, drill map) is in the owner's Claude doc
"Zekreet board LED lights: the full integration plan".

## Put the firmware on the ESP32 (no tools to install)

1. Plug the ESP32-S3-DevKitC-1 into your PC with a USB-C data cable, using the port marked **UART** (or **COM**).
2. Open https://espressif.github.io/esptool-js/ in Chrome or Edge (not Safari).
3. Press **Connect** and pick the board's port. If it won't connect, hold the board's **BOOT** button, tap **RESET**,
   let go of BOOT, and try again.
4. Under Program, set **Flash Address** to `0x0`, choose `zekreet-leds-1.0-full.bin`, and press **Program**.
5. When it finishes, tap **RESET**. With the LEDs wired, a green sweep runs from LED 1 to the last one.

The file is bootloader, partition table and app merged for an ESP32-S3 with 8 MB of flash (the DevKitC-1-N8).

## What it does

- Shows up over Bluetooth as **Zekreet LEDs** with its own service ID; one phone at a time.
- Lights exactly the LED numbers and colours the app sends. The hole-to-LED map lives in the app, so a new hold
  layout never needs new firmware.
- Caps total power at 7 A at 12 V (84 W), inside the 102 W supply, even if every LED is asked for full white.
- Turns the lights off after the idle time (30 minutes unless the app changes it) and remembers brightness.
- Restarts itself if it ever hangs for 8 seconds.

## Settings in `src/main.cpp`

`NUM_LEDS` (463), `DATA_PIN` (GPIO 16, to the level shifter), `COLOR_ORDER` (RGB; if red shows green, use GRB),
`MAX_MA` (the power cap).

## Build it yourself

`pio run` builds with PlatformIO; `pio run -t upload` flashes over USB. `test/run_test.sh` checks the controller's
message parser (`src/protocol.h`) against the app's encoder (`src/lights.js`) with 206 cases, including damaged
messages and random noise. It needs node and g++.

## Protocol v1

Service `6b5a0001-2e1f-4c7a-9d3b-5a454b524545`; the app writes to `6b5a0002-…`, the controller notifies on `6b5a0003-…`.
Each message is `0x01, length, checksum, 0x02, payload, 0x03`, where checksum = ~(sum of payload bytes) & 0xFF.

| Payload | Meaning |
| --- | --- |
| `S` flags, then per LED: index low, index high, red, green, blue | Show. Flags: 1 = first part (start from all off), 2 = last part (light it). Up to 47 LEDs per part. |
| `C` | All off |
| `B` level | Brightness 0–255, saved |
| `O` minutes | Idle off time, 0 = never, saved |
| `T` pattern [index low, high] | Test: 0 sweep, 1 all white at the cap, 2 one LED |
| `I` | Info; the reply is `i` fwMajor fwMinor countLow countHigh brightness idle capAmpsTenths |

A damaged or cut-off message is dropped, and the controller re-reads the bytes after it, so the next good message
always gets through.
