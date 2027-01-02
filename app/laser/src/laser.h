// Zekreet Laser: the controller's state and its commands. No Arduino code, so the host tests run it
// against bytes made by the app's own encoder (src/lights.js).
//
// Protocol v1, the same frames as the LED controller (protocol.h), plus laser commands:
//   'S' flags {lo hi r g b}...   show, as the LED controller. Every LED number is a hole; the laser draws a ring
//                                (dashed when dim, i.e. the brightest colour channel is under 100)
//   'R' flags {lo hi code}...    show with roles (laser only): code = role 1 start, 2 hand, 3 finish, 4 foot,
//                                5 mark, plus 0x80 when dim (dashed). flags as 'S': bit0 first part, bit1 last part
//   'C'                          all off
//   'B' level                    brightness: stored for the app, the laser itself is on or off
//   'O' minutes                  laser off after this many minutes with no command, 0 = never (saved)
//   'T' 0                        test: rings on the nine calibration holes for 10 s
//   'T' 1                        every hole, a page at a time, for 10 s
//   'T' 2 lo hi                  one hole
//   'A' degrees                  the board's angle now (0-40, saved); picks that angle's calibration
//   'K' sub ...                  calibration, below
//   'Q' id lo hi                 set a tuning value (saved); 'Q' 0xFF asks for all of them: reply 'q' 8 x u16
//   'I'                          info: 'i' fwMajor fwMinor countLo countHi brightness idle 0 fwPatch features
//                                calMask angle. features bit0 = updates over Bluetooth, bit1 = laser. calMask bit k
//                                = angle k*10 is calibrated.
// Calibration ('K'), for one board angle at a time. The nine reference holes are B1 G1 L1, B10 G10 L10, B18 G18 L18
// (index 0-8, bottom row first). The laser draws a cross on each, the selected one bigger.
//   'K' 0 angle         start lining up `angle` (stored points, else the nearest calibrated angle's, else a guess)
//   'K' 1 i ulo uhi vlo vhi   put point i at this DAC position and select it
//   'K' 2 i             select point i
//   'K' 3               work out the five middle points from the four corners (quick calibration)
//   'K' 4               save (refused if the points don't keep the grid's shape)
//   'K' 5               stop without saving
//   'K' 6 angle         forget that angle's calibration
//   'K' 7 i dx dy       move point i by dx, dy (signed bytes, DAC units) along the board: +dx right, +dy up
//   'K' 8 axis          the crosses are mirrored: swap left/right (0) or top/bottom (1)
//   reply 'k' result angle calMask sel {ulo uhi vlo vhi} x 9    result 0 ok, 1 saved, 2 refused, 3 stopped
#pragma once
#include <stdint.h>
#include <string.h>
#include "geom.h"
#include "frame.h"

namespace zk {

#define LASER_FW_MAJOR 2
#define LASER_FW_MINOR 0
#define LASER_FW_PATCH 0
static const uint8_t FW_MAJOR = LASER_FW_MAJOR, FW_MINOR = LASER_FW_MINOR, FW_PATCH = LASER_FW_PATCH;
static const int ANGLE_SLOTS = 5;   // 0, 10, 20, 30, 40 degrees
static const uint32_t TEST_MS = 10000;

enum Mode : uint8_t { M_SHOW = 0, M_CAL = 1, M_TEST = 2 };

struct Laser {
  // ---- saved ----
  uint8_t brightness = 102, idleMinutes = 15, angle = 20;
  uint8_t calMask = 0;
  Pt cal[ANGLE_SLOTS][CAL_N];
  Tune tune;

  // ---- live ----
  uint8_t staging[HOLES];   // role code per hole while a show arrives in parts (0 = off)
  Item items[HOLES];
  int count = 0;
  Mode mode = M_SHOW;
  uint32_t testUntil = 0;
  Item test[HOLES];
  int testCount = 0;
  Pt calPts[CAL_N];
  uint8_t calAngle = 0;
  int8_t calSel = 0;
  BoardMap map;          // the map for `angle` (ok = false when that angle isn't calibrated)

  // what main.cpp should do after handle(): rebuild the frame, save to flash
  bool dirty = true, saveCal = false, saveTune = false, saveSettings = false;

  Laser() {
    memset(staging, 0, sizeof staging);
    for (int a = 0; a < ANGLE_SLOTS; a++) defaultCal(cal[a]);
  }

  static int slot(int deg) { int s = (deg + 5) / 10; return s < 0 ? 0 : s > 4 ? 4 : s; }

  // A first guess before any calibration: the grid filling most of the scan, +u right, +v up.
  static void defaultCal(Pt* p) {
    for (int i = 0; i < CAL_N; i++) p[i] = Pt{ 2048.0f + (i % 3 - 1) * 1300.0f, 2048.0f + (i / 3 - 1) * 1500.0f };
  }

  void loadMap() {
    int s = slot(angle);
    map = BoardMap();
    if (calMask & (1 << s)) map.build(cal[s]);
    dirty = true;
  }

  int nearestCalibrated(int s) const {
    for (int d = 0; d < ANGLE_SLOTS; d++) {
      if (s - d >= 0 && (calMask & (1 << (s - d)))) return s - d;
      if (s + d < ANGLE_SLOTS && (calMask & (1 << (s + d)))) return s + d;
    }
    return -1;
  }

  // The list the beam draws now (the frame builder caps it at MAX_ITEMS per page).
  const Item* current(int& n, uint32_t now) {
    if (mode == M_TEST) {
      if ((int32_t)(now - testUntil) >= 0) { mode = M_SHOW; dirty = true; }
      else { n = testCount; return test; }
    }
    n = count;
    return items;
  }

  template <typename Reply>
  void info(Reply reply) {
    uint8_t p[] = { 'i', FW_MAJOR, FW_MINOR, (uint8_t)(HOLES & 0xFF), (uint8_t)(HOLES >> 8), brightness, idleMinutes,
                    0, FW_PATCH, 3 /* bit0 updates over Bluetooth, bit1 laser */, calMask, angle };
    reply(p, (uint8_t)sizeof p);
  }

  template <typename Reply>
  void calReply(uint8_t result, Reply reply) {
    uint8_t out[5 + 4 * CAL_N];
    out[0] = 'k'; out[1] = result; out[2] = calAngle; out[3] = calMask; out[4] = (uint8_t)calSel;
    for (int i = 0; i < CAL_N; i++) {
      uint16_t u = (uint16_t)lrintf(calPts[i].x), v = (uint16_t)lrintf(calPts[i].y);
      out[5 + i * 4] = u & 255; out[6 + i * 4] = u >> 8; out[7 + i * 4] = v & 255; out[8 + i * 4] = v >> 8;
    }
    reply(out, (uint8_t)sizeof out);
  }

  static float clampDac(float v) { return v < 0 ? 0 : v > 4095 ? 4095 : v; }

  void setShow(uint8_t code, int hole) { if (hole >= 0 && hole < HOLES) staging[hole] = code; }
  void commitShow() {
    count = 0;
    for (int i = 0; i < HOLES; i++)
      if (staging[i]) items[count++] = Item{ (uint16_t)i, (uint8_t)(staging[i] & 0x7F), (uint8_t)(staging[i] & 0x80 ? 1 : 0) };
    // a show only comes when the app isn't lining up (or the app was closed half-way): leave the crosses
    if (mode == M_TEST || mode == M_CAL) mode = M_SHOW;
    dirty = true;
  }

  // The phone went away. Half-way through lining up, go back to the problem: the crosses must not stay on the
  // board with nobody to finish them (main.cpp calls this on disconnect).
  void disconnected() { if (mode == M_CAL) { mode = M_SHOW; dirty = true; } }

  // One complete command. `now` = milliseconds. reply(payload, len) sends a notification frame.
  template <typename Reply>
  void handle(const uint8_t* p, uint8_t len, uint32_t now, Reply reply) {
    if (!len) return;
    switch (p[0]) {
      case 'S': case 'R': {
        if (len < 2) return;
        uint8_t flags = p[1];
        if (flags & 1) memset(staging, 0, sizeof staging);
        if (p[0] == 'S') {
          for (int i = 2; i + 5 <= len; i += 5) {
            int idx = p[i] | (p[i + 1] << 8);
            uint8_t mx = p[i + 2] > p[i + 3] ? p[i + 2] : p[i + 3]; if (p[i + 4] > mx) mx = p[i + 4];
            setShow(mx ? (uint8_t)(R_MARK | (mx < 100 ? 0x80 : 0)) : 0, idx);
          }
        } else {
          for (int i = 2; i + 3 <= len; i += 3) {
            int idx = p[i] | (p[i + 1] << 8);
            uint8_t r = p[i + 2] & 0x7F;
            setShow(r >= R_START && r <= R_MARK ? p[i + 2] : 0, idx);
          }
        }
        if (flags & 2) commitShow();
        break;
      }
      case 'C':
        memset(staging, 0, sizeof staging);
        count = 0;
        if (mode == M_TEST) mode = M_SHOW;
        dirty = true;
        break;
      case 'B':
        if (len >= 2 && brightness != p[1]) { brightness = p[1]; saveSettings = true; }
        break;
      case 'O':
        if (len >= 2 && idleMinutes != p[1]) { idleMinutes = p[1]; saveSettings = true; }
        break;
      case 'T':
        if (len < 2) return;
        if (mode == M_CAL) return;
        testCount = 0;
        if (p[1] == 0) {
          for (int i = 0; i < CAL_N; i++) {
            Pt r = calRef(i);
            int c = (int)lroundf(r.x / PITCH) + COLS_N / 2, row = (int)lroundf(r.y / PITCH);   // main hole: 35c + row
            test[testCount++] = Item{ (uint16_t)(PER_COL * c + row), R_MARK, 0 };
          }
          mode = M_TEST; testUntil = now + TEST_MS;
        } else if (p[1] == 1) {
          for (int i = 0; i < HOLES; i++) test[testCount++] = Item{ (uint16_t)i, R_MARK, 0 };
          mode = M_TEST; testUntil = now + TEST_MS;
        } else if (p[1] == 2 && len >= 4) {
          int idx = p[2] | (p[3] << 8);
          memset(staging, 0, sizeof staging);
          setShow(R_MARK, idx);
          commitShow();
        }
        dirty = true;
        break;
      case 'A':
        if (len < 2) return;
        if (p[1] > 90) return;
        if (angle != p[1]) { angle = p[1]; saveSettings = true; loadMap(); }
        break;
      case 'Q': {
        if (len >= 2 && p[1] == 0xFF) {
          uint16_t v[8] = { tune.pps, tune.radius, tune.spacing, tune.jumpStep, tune.settle, tune.corner, tune.shift, tune.maxPoints };
          uint8_t out[17]; out[0] = 'q';
          for (int i = 0; i < 8; i++) { out[1 + i * 2] = v[i] & 255; out[2 + i * 2] = v[i] >> 8; }
          reply(out, 17);
          return;
        }
        if (len < 4) return;
        if (setTune(p[1], (uint16_t)(p[2] | (p[3] << 8)))) { saveTune = true; dirty = true; }
        break;
      }
      case 'K':
        if (len < 2) return;
        calCommand(p + 1, len - 1, reply);
        break;
      case 'I':
        info(reply);
        break;
    }
  }

  // Limits keep a bad value from making the beam crawl or stand still.
  bool setTune(uint8_t id, uint16_t v) {
    switch (id) {
      case 0: if (v < 5000 || v > 40000) return false; tune.pps = v; return true;
      case 1: if (v < 40 || v > 140) return false; tune.radius = v; return true;
      case 2: if (v < 8 || v > 60) return false; tune.spacing = v; return true;
      case 3: if (v < 40 || v > 600) return false; tune.jumpStep = v; return true;
      case 4: if (v > 40) return false; tune.settle = v; return true;
      case 5: if (v > 4) return false; tune.corner = v; return true;   // more would rest the beam on a corner
      case 6: if (v > 12) return false; tune.shift = v; return true;
      case 7: if (v < 300 || v > MAX_FRAME - 200) return false; tune.maxPoints = v; return true;
    }
    return false;
  }

  template <typename Reply>
  void calCommand(const uint8_t* p, uint8_t len, Reply reply) {
    uint8_t sub = p[0];
    if (sub == 0) {                                   // start
      if (len < 2 || p[1] > 90) return;
      calAngle = p[1];
      int s = slot(calAngle), from = (calMask & (1 << s)) ? s : nearestCalibrated(s);
      if (from >= 0) memcpy(calPts, cal[from], sizeof calPts); else defaultCal(calPts);
      calSel = 0; mode = M_CAL; dirty = true;
      calReply(0, reply);
      return;
    }
    if (sub == 6) {                                   // forget an angle
      if (len < 2) return;
      int s = slot(p[1]);
      calMask &= (uint8_t)~(1 << s);
      defaultCal(cal[s]);
      saveCal = true;
      loadMap();
      calReply(0, reply);
      return;
    }
    if (mode != M_CAL) return;
    switch (sub) {
      case 1:
        if (len < 6 || p[1] >= CAL_N) return;
        calSel = p[1];
        calPts[calSel] = Pt{ clampDac((float)(p[2] | (p[3] << 8))), clampDac((float)(p[4] | (p[5] << 8))) };
        break;
      case 2:
        if (len < 2 || p[1] >= CAL_N) return;
        calSel = p[1];
        break;
      case 3: {
        Pt tmp[CAL_N]; memcpy(tmp, calPts, sizeof tmp);
        if (fillFromCorners(tmp)) memcpy(calPts, tmp, sizeof tmp);
        break;
      }
      case 4: {
        BoardMap m;
        if (!calSane(calPts) || !m.build(calPts)) { calReply(2, reply); return; }
        int s = slot(calAngle);
        memcpy(cal[s], calPts, sizeof calPts);
        calMask |= (uint8_t)(1 << s);
        saveCal = true;
        mode = M_SHOW;
        loadMap();
        calReply(1, reply);
        return;
      }
      case 5:
        mode = M_SHOW;
        dirty = true;
        calReply(3, reply);
        return;
      case 7: {
        if (len < 4 || p[1] >= CAL_N) return;
        calSel = p[1];
        float dx = (int8_t)p[2], dy = (int8_t)p[3];
        // the board's right and up, as the crosses lie now
        Pt r{ (calPts[2].x - calPts[0].x) + (calPts[8].x - calPts[6].x), (calPts[2].y - calPts[0].y) + (calPts[8].y - calPts[6].y) };
        Pt u{ (calPts[6].x - calPts[0].x) + (calPts[8].x - calPts[2].x), (calPts[6].y - calPts[0].y) + (calPts[8].y - calPts[2].y) };
        float rl = sqrtf(r.x * r.x + r.y * r.y), ul = sqrtf(u.x * u.x + u.y * u.y);
        if (rl < 1) r = Pt{ 1, 0 }, rl = 1;
        if (ul < 1) u = Pt{ 0, 1 }, ul = 1;
        Pt& q = calPts[calSel];
        q.x = clampDac(q.x + dx * r.x / rl + dy * u.x / ul);
        q.y = clampDac(q.y + dx * r.y / rl + dy * u.y / ul);
        break;
      }
      case 8: {
        if (len < 2) return;
        Pt t[CAL_N];
        for (int i = 0; i < CAL_N; i++) {
          int c = i % 3, r = i / 3;
          int j = p[1] == 0 ? r * 3 + (2 - c) : (2 - r) * 3 + c;
          t[i] = calPts[j];
        }
        memcpy(calPts, t, sizeof t);
        break;
      }
      default:
        return;
    }
    dirty = true;
    calReply(0, reply);
  }
};

}  // namespace zk
