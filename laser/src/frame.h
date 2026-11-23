// Zekreet Laser: turns "these holes, in these roles" into a list of beam points.
// Pure C++ (no Arduino); the host tests and the renderer use the same code.
#pragma once
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "geom.h"

namespace zk {

// What a hold is in the problem. The shape tells the climber the role with a one-colour laser.
enum Role : uint8_t { R_NONE = 0, R_START = 1, R_HAND = 2, R_FINISH = 3, R_FOOT = 4, R_MARK = 5 };
//  start  = two rings        hand = one ring
//  finish = square           foot = small triangle       mark = ring (tools: install, checks)

struct Item {
  uint16_t hole;
  uint8_t role;
  uint8_t dim;    // 1 = dashed (the app dims the board during rests)
};

struct BeamPt {
  uint16_t u, v;  // DAC 0..4095 (X, Y)
  uint8_t on;     // laser on
};

// Tuning, stored on the controller. Defaults suit a 20 kpps galvo set; the build guide says how
// to adjust them by eye (lines between holds, gaps in rings).
struct Tune {
  uint16_t pps = 20000;       // points per second
  uint16_t radius = 80;       // ring radius in mm (holds stay within 70 mm of their T-nut)
  uint16_t spacing = 22;      // mm between points along a shape
  uint16_t jumpStep = 180;    // largest DAC step per point while jumping with the laser off
  uint16_t settle = 6;        // laser-off points at the end of a jump, so the mirrors settle
  uint16_t corner = 3;        // repeated points at a square's or triangle's corner
  uint16_t shift = 1;         // laser timing: switch on/off this many points late (TTL lag)
  uint16_t maxPoints = 1100;  // frame budget: above it shapes get fewer points (flicker limit)
};

static const int MAX_FRAME = 2400;   // hard cap of points in one frame
static const int MAX_ITEMS = 120;    // holds per frame; more are drawn page by page
static const int MIN_SEG = 10;       // fewest points on a ring

class FrameBuilder {
 public:
  BeamPt pts[MAX_FRAME];
  int n = 0;
  int dropped = 0;  // shape points not drawn because the frame was full

  // Build a frame. `start` is where the beam is now (DAC), so the first jump is short.
  // Returns the number of points; 0 means nothing to draw (laser stays off).
  int build(const BoardMap& map, const Item* items, int count, const Tune& t, Pt start) {
    n = 0; dropped = 0;
    if (!map.ok || count <= 0) return 0;
    if (count > MAX_ITEMS) count = MAX_ITEMS;

    // Centres in board mm and in DAC, dropping unknown holes.
    struct C { Pt b, d; Item it; bool used; };
    static C cs[MAX_ITEMS];
    int m = 0;
    for (int i = 0; i < count; i++) {
      Pt b, d;
      if (!holeXY(items[i].hole, b) || !map.map(b, d)) continue;
      cs[m++] = C{ b, d, items[i], false };
    }
    if (!m) return 0;

    // Points per ring: as many as `spacing` asks, fewer if the whole frame would go over budget.
    float r = t.radius;
    int ring = (int)(2 * M_PI * r / (t.spacing ? t.spacing : 22));
    if (ring < MIN_SEG) ring = MIN_SEG;
    int perShape = ring * 2 + t.settle + 8;  // rough upper bound per hold incl. the jump
    if (perShape * m > t.maxPoints) {
      ring = (int)((float)t.maxPoints / m - t.settle - 8) / 2;
      if (ring < MIN_SEG) ring = MIN_SEG;
    }

    // Order: nearest neighbour from where the beam is, in DAC space (short jumps = less flicker).
    Pt at = start;
    for (int k = 0; k < m; k++) {
      int best = -1; float bd = 1e30f;
      for (int i = 0; i < m; i++) {
        if (cs[i].used) continue;
        float dx = cs[i].d.x - at.x, dy = cs[i].d.y - at.y, dd = dx * dx + dy * dy;
        if (dd < bd) { bd = dd; best = i; }
      }
      cs[best].used = true;
      Pt first;
      shapeStart(cs[best].b, cs[best].it.role, r, first);
      Pt fd;
      if (map.map(first, fd)) jump(at, fd, t);
      drawShape(map, cs[best].b, cs[best].it, r, ring, t);
      if (n) at = Pt{ (float)pts[n - 1].u, (float)pts[n - 1].v };
    }
    // Close the loop: the frame repeats, so jump back towards the first shape.
    if (n) {
      int firstOn = 0;
      while (firstOn < n && !pts[firstOn].on) firstOn++;
      if (firstOn < n) jump(at, Pt{ (float)pts[firstOn].u, (float)pts[firstOn].v }, t, false);
    }
    applyShift(t.shift);
    return n;
  }

  // Calibration view: a crosshair on each of the nine reference points (the selected one bigger,
  // and flashing when `blink`), plus the outline of the hole grid through the stored points.
  int buildCal(const Pt* dac, int sel, bool blink, const Tune& t, Pt start) {
    n = 0; dropped = 0;
    Pt at = start;
    // Outline through the 8 edge points, laser on, straight lines in DAC space.
    static const int ring8[9] = { 0, 1, 2, 5, 8, 7, 6, 3, 0 };
    jump(at, dac[0], t);
    for (int k = 1; k < 9; k++) {
      Pt a = dac[ring8[k - 1]], b = dac[ring8[k]];
      // two crosses on top of each other: move across dark, or the safety check would blank the whole view
      if (hypotf(b.x - a.x, b.y - a.y) < 60) jump(a, b, t, false); else line(a, b, true, 40);
    }
    at = dac[0];
    for (int i = 0; i < CAL_N; i++) {
      float arm = (i == sel) ? 90.0f : 45.0f;
      if (i == sel && blink) continue;
      Pt c = dac[i];
      Pt a{ c.x - arm, c.y }, b{ c.x + arm, c.y }, d{ c.x, c.y - arm }, e{ c.x, c.y + arm };
      jump(at, a, t);
      line(a, b, true, 18); line(b, c, true, 9);
      line(c, d, true, 9); line(d, e, true, 18);
      at = e;
    }
    jump(at, dac[0], t, false);
    applyShift(t.shift);
    return n;
  }

 private:
  void add(float u, float v, bool on) {
    if (n >= MAX_FRAME) { dropped++; return; }
    if (u < 0) u = 0, on = false;
    if (v < 0) v = 0, on = false;
    if (u > 4095) u = 4095, on = false;
    if (v > 4095) v = 4095, on = false;
    pts[n++] = BeamPt{ (uint16_t)lrintf(u), (uint16_t)lrintf(v), (uint8_t)(on ? 1 : 0) };
  }

  // Laser-off move with a limited step, then `settle` points at the target.
  void jump(Pt a, Pt b, const Tune& t, bool settle = true) {
    float dx = b.x - a.x, dy = b.y - a.y, d = sqrtf(dx * dx + dy * dy);
    int steps = (int)ceilf(d / (t.jumpStep ? t.jumpStep : 180));
    for (int i = 1; i <= steps; i++) add(a.x + dx * i / steps, a.y + dy * i / steps, false);
    if (settle) for (int i = 0; i < t.settle; i++) add(b.x, b.y, false);
  }

  void line(Pt a, Pt b, bool on, int k) {
    for (int i = 1; i <= k; i++) add(a.x + (b.x - a.x) * i / k, a.y + (b.y - a.y) * i / k, on);
  }

  // Where each shape starts (its first lit point), in board mm.
  static void shapeStart(Pt c, uint8_t role, float r, Pt& p) {
    if (role == R_FINISH) p = Pt{ c.x - r * 0.85f, c.y - r * 0.85f };
    else if (role == R_FOOT) p = Pt{ c.x, c.y + r * 0.75f };
    else p = Pt{ c.x + r, c.y };
  }

  // Board-mm point -> beam point. Off the board (clip area) the laser stays off.
  void put(const BoardMap& map, Pt b, bool on) {
    Pt d;
    if (!map.map(b, d)) return;
    add(d.x, d.y, on && onBoard(b));
  }

  void ringPts(const BoardMap& map, Pt c, float r, int k, bool dim) {
    for (int i = 0; i <= k; i++) {
      float a = 2 * (float)M_PI * i / k;
      bool on = !dim || ((i / 3) % 2 == 0);
      put(map, Pt{ c.x + r * cosf(a), c.y + r * sinf(a) }, on);
    }
  }

  void poly(const BoardMap& map, const Pt* v, int nv, int perSide, const Tune& t, bool dim) {
    for (int s = 0; s < nv; s++) {
      Pt a = v[s], b = v[(s + 1) % nv];
      for (int i = 0; i < t.corner; i++) put(map, a, !dim);
      for (int i = 1; i <= perSide; i++) {
        bool on = !dim || ((i / 3) % 2 == 0);
        put(map, Pt{ a.x + (b.x - a.x) * i / perSide, a.y + (b.y - a.y) * i / perSide }, on);
      }
    }
    for (int i = 0; i < t.corner; i++) put(map, v[0], !dim);
  }

  void drawShape(const BoardMap& map, Pt c, const Item& it, float r, int ring, const Tune& t) {
    bool dim = it.dim != 0;
    switch (it.role) {
      case R_START: {
        ringPts(map, c, r, ring, dim);
        // move in to the inner ring with the laser off (short), then draw it
        Pt a, b;
        if (map.map(Pt{ c.x + r, c.y }, a) && map.map(Pt{ c.x + r * 0.55f, c.y }, b)) jump(a, b, t, false);
        ringPts(map, c, r * 0.55f, ring * 2 / 3 < MIN_SEG ? MIN_SEG : ring * 2 / 3, dim);
        break;
      }
      case R_FINISH: {
        float h = r * 0.85f;
        Pt v[4] = { { c.x - h, c.y - h }, { c.x + h, c.y - h }, { c.x + h, c.y + h }, { c.x - h, c.y + h } };
        int side = ring / 4 < 3 ? 3 : ring / 4;
        poly(map, v, 4, side, t, dim);
        break;
      }
      case R_FOOT: {
        float h = r * 0.75f;
        Pt v[3] = { { c.x, c.y + h }, { c.x + h * 0.866f, c.y - h * 0.5f }, { c.x - h * 0.866f, c.y - h * 0.5f } };
        int side = ring / 4 < 3 ? 3 : ring / 4;
        poly(map, v, 3, side, t, dim);
        break;
      }
      default:
        ringPts(map, c, r, ring, dim);
    }
  }

  // The laser switches late (TTL and module lag): move every on/off state `s` points earlier.
  void applyShift(int s) {
    if (s <= 0 || n <= s) return;
    for (int i = 0; i < n - s; i++) pts[i].on = pts[i + s].on;
    for (int i = n - s; i < n; i++) pts[i].on = 0;
  }
};

// The beam must never rest on one spot with the laser on. True if every lit point moves on to a
// different position within `maxStill` points (corners repeat a few points on purpose).
inline bool frameMoves(const BeamPt* p, int n, int maxStill) {
  int still = 0;
  for (int i = 1; i < n; i++) {
    if (p[i].on && p[i].u == p[i - 1].u && p[i].v == p[i - 1].v) {
      if (++still > maxStill) return false;
    } else still = 0;
  }
  return true;
}

// A calibration is usable when the nine points keep the grid's shape: every quarter is a convex
// quadrilateral with the same turning direction and a sensible size.
inline bool calSane(const Pt* d) {
  int sign = 0;
  for (int r = 0; r < 2; r++)
    for (int c = 0; c < 2; c++) {
      int idx[4] = { r * 3 + c, r * 3 + c + 1, (r + 1) * 3 + c + 1, (r + 1) * 3 + c };
      for (int k = 0; k < 4; k++) {
        Pt a = d[idx[k]], b = d[idx[(k + 1) % 4]], e = d[idx[(k + 2) % 4]];
        float cr = (b.x - a.x) * (e.y - b.y) - (b.y - a.y) * (e.x - b.x);
        int s = cr > 0 ? 1 : (cr < 0 ? -1 : 0);
        if (!s) return false;
        if (!sign) sign = s; else if (s != sign) return false;
        float dx = b.x - a.x, dy = b.y - a.y;
        if (dx * dx + dy * dy < 80.0f * 80.0f) return false;  // quarter edges at least 80 DAC units
      }
    }
  return true;
}

}  // namespace zk
