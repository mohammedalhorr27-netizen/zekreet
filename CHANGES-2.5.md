# Zekreet board app 2.5: the laser

The board lights can now be the **Zekreet Laser**, a projector that draws the problem on the holds, in place of the
463 LEDs. The app drives it over Bluetooth the same way it drove the LEDs.

## What you see on the board
- Two rings for a start, one ring for a hand hold, a square for the finish, a small triangle for a foot.
- Dashed shapes while you rest; plain rings in install mode, the laser check and for a hold picked on the Board tab.
- Everything that lit the LEDs drives the laser: problem view (mirrored too), wall view, sessions, hangs, the Set tab,
  hold search.

## In the app
- **Connects on its own:** tap the bulb once and the app finds the nearest Zekreet Laser by itself (no list to pick
  from). After that it reconnects when the app opens, when it comes back to the front, and whenever a route is on
  screen, so opening a problem is enough to light the board. "Connect on its own" in Board lights turns it off;
  Disconnect pauses it for 10 minutes.
- **Board lights** knows when it's talking to the laser. It shows the laser firmware, which angles are lined up, and
  a warning when the board's angle isn't. The brightness slider is gone (the laser is on or off).
- **Line up the laser for {angle}:** nine crosses (A1 G1 M1, A10 G10 M10, A19 G19 M19), arrows with small and big
  steps, "Fill in the middle crosses from the corners", swap left/right or top/bottom, Fine tuning (ring size, lines
  between holds, laser timing), Save. Do it once for each angle: 0°, 10°, 20°, 30°, 40°.
- **The angle button** in the top bar now also tells the laser which angle's calibration to use. Change it every
  time you move the board.
- **Board tab:** "Laser check" rings each hole in turn, and "Every hole" draws all of them page by page.
- **Update the controller** takes laser firmware (`zekreet-laser-…bin`) when the laser is connected. Laser firmware
  2.0.0 comes with the app.
- Still works with the LED controller exactly as before.

## Before you use it
Build the projector from the Claude doc "Zekreet Laser: build guide". The LZRvision guides have three wiring
mistakes and a 30 mW (Class 3B) laser. Put `zekreet-laser-2.0.0-full.bin` on the ESP32 over USB once.

## Checks
`npm run check`: 20 checks pass (new: "board lights: laser", against a pretend laser controller), sync skipped.
`laser/test/run_test.sh`: 2,744 checks pass. The firmware compiles for the ESP32 but hasn't run on hardware yet.
