// Zekreet Laser: board geometry and the mapping from the board to the galvo DAC.
// Pure C++ (no Arduino), so the host tests in test/ use the same code as the ESP32.
#pragma once
#include <math.h>
#include <stdint.h>

namespace zk {

// ---- The hole grid -------------------------------------------------------------------------
// The owner's 2.44 x 3.66 m board: main grid 11 columns (B..L) x 18 rows on 200 mm;
// offset grid: 10 x 17 holes in the middle of each square. Board coordinates are millimetres in
// the panel's plane: x across (column G = 0, the board's mirror line), y up the panel (main row 1
// = 0). So the main grid runs x -1000..1000, y 0..3400 whatever the board's angle or where its
// edges are.
//
// Hole numbers are the app's LED numbers (wiring order, 0-based):
//   main column c (0..10 = B..L), row r (1..18):  35c + r - 1
//   offset column c (0..9 = B-C..K-L), row j (1..17): 35c + 18 + 17 - j
static const int COLS_N = 11, ROWS_N = 18, PER_COL = 2 * ROWS_N - 1;   // 35 holes per column
static const int HOLES = COLS_N * ROWS_N + (COLS_N - 1) * (ROWS_N - 1);   // 368
static const float PITCH = 200.0f;
static const float HALF_W = (COLS_N - 1) / 2 * PITCH;   // 1000: column B and L
static const float TOP_Y = (ROWS_N - 1) * PITCH;        // 3400: row 18

struct Pt { float x, y; };

inline bool holeXY(int n, Pt& p) {
  if (n < 0 || n >= HOLES) return false;
  int c = n / PER_COL, k = n % PER_COL;
  if (k < ROWS_N) {                   // main hole, row k+1
    if (c > COLS_N - 1) return false;
    p.x = (c - COLS_N / 2) * PITCH;
    p.y = k * PITCH;
  } else {                            // offset hole, row j = 35 - k, between rows j and j+1
    if (c > COLS_N - 2) return false;
    int j = PER_COL - k;
    p.x = (c - COLS_N / 2 + 0.5f) * PITCH;
    p.y = (j - 1 + 0.5f) * PITCH;
  }
  return true;
}

// ---- Calibration ---------------------------------------------------------------------------
// Nine reference holes per board angle, a 3 x 3 grid: columns B, G, L by rows 1, 10, 18 (row 18 is
// the top row on this board, so the upper half is 1600 mm tall and the lower one 1800 mm).
// Index i = row*3 + col, row 0 = row 1 (bottom). For each one the owner lines a crosshair up on
// the T-nut and the DAC position is stored. The board is then mapped one quarter at a time
// (four homographies), which also takes out most of the galvo's pincushion bend.
static const int CAL_N = 9;
static const float REF_Y[3] = { 0.0f, 1800.0f, TOP_Y };
inline Pt calRef(int i) { return Pt{ (i % 3 - 1) * HALF_W, REF_Y[i / 3] }; }
// The four corners: 0 (B1), 2 (L1), 8 (L18), 6 (B18).
static const int CORNER[4] = { 0, 2, 8, 6 };

struct Hom { float h[9]; };

// Homography taking the 4 points src[] onto dst[] (solves the 8 x 8 system). False if degenerate.
inline bool homSolve(const Pt* src, const Pt* dst, Hom& H) {
  double A[8][9];
  for (int i = 0; i < 4; i++) {
    double x = src[i].x, y = src[i].y, u = dst[i].x, v = dst[i].y;
    double r0[9] = { x, y, 1, 0, 0, 0, -u * x, -u * y, u };
    double r1[9] = { 0, 0, 0, x, y, 1, -v * x, -v * y, v };
    for (int k = 0; k < 9; k++) { A[2 * i][k] = r0[k]; A[2 * i + 1][k] = r1[k]; }
  }
  for (int c = 0; c < 8; c++) {
    int p = c;
    for (int r = c + 1; r < 8; r++) if (fabs(A[r][c]) > fabs(A[p][c])) p = r;
    if (fabs(A[p][c]) < 1e-9) return false;
    if (p != c) for (int k = 0; k < 9; k++) { double t = A[c][k]; A[c][k] = A[p][k]; A[p][k] = t; }
    for (int r = 0; r < 8; r++) {
      if (r == c) continue;
      double f = A[r][c] / A[c][c];
      for (int k = c; k < 9; k++) A[r][k] -= f * A[c][k];
    }
  }
  for (int i = 0; i < 8; i++) H.h[i] = (float)(A[i][8] / A[i][i]);
  H.h[8] = 1.0f;
  return true;
}

inline bool homApply(const Hom& H, Pt p, Pt& o) {
  float w = H.h[6] * p.x + H.h[7] * p.y + H.h[8];
  if (fabsf(w) < 1e-6f) return false;
  o.x = (H.h[0] * p.x + H.h[1] * p.y + H.h[2]) / w;
  o.y = (H.h[3] * p.x + H.h[4] * p.y + H.h[5]) / w;
  return true;
}

// Least-squares homography from n >= 4 point pairs (h33 = 1).
inline bool homFit(const Pt* src, const Pt* dst, int n, Hom& H) {
  double M[8][9] = {};
  for (int i = 0; i < n; i++) {
    double x = src[i].x, y = src[i].y, u = dst[i].x, v = dst[i].y;
    double r[2][9] = { { x, y, 1, 0, 0, 0, -u * x, -u * y, u }, { 0, 0, 0, x, y, 1, -v * x, -v * y, v } };
    for (int k = 0; k < 2; k++)
      for (int a = 0; a < 8; a++)
        for (int b = 0; b < 9; b++) M[a][b] += r[k][a] * r[k][b];
  }
  for (int c = 0; c < 8; c++) {
    int p = c;
    for (int r = c + 1; r < 8; r++) if (fabs(M[r][c]) > fabs(M[p][c])) p = r;
    if (fabs(M[p][c]) < 1e-12) return false;
    if (p != c) for (int k = 0; k < 9; k++) { double t = M[c][k]; M[c][k] = M[p][k]; M[p][k] = t; }
    for (int r = 0; r < 8; r++) {
      if (r == c) continue;
      double f = M[r][c] / M[c][c];
      for (int k = c; k < 9; k++) M[r][k] -= f * M[c][k];
    }
  }
  for (int i = 0; i < 8; i++) H.h[i] = (float)(M[i][8] / M[i][i]);
  H.h[8] = 1.0f;
  return true;
}

// ---- The galvo's bend ------------------------------------------------------------------------
// Two mirrors one after the other bend straight lines (pincushion). In the galvo's own "flat"
// coordinates (p, q) a flat board is an exact homography, so the map is
//   board mm --H--> (p, q) --bend--> DAC,
// with the bend fixed by the scan angle at full scale (`half`, degrees at DAC 0 and 4095) and which
// mirror comes first. Nine calibration points find all of it; what's left (mirror spacing, driver
// nonlinearity) is taken out by a small correction that makes the nine points exact.
struct Bend {
  float k = 20.0f * (float)M_PI / 180 / 2048;  // radians per DAC unit
  uint8_t yFirst = 0;                           // 1 if the Y mirror is the first one
  void toDac(float p, float q, Pt& o) const {
    float a, b;  // angle of the first and second mirror
    if (!yFirst) { b = atanf(q); a = atanf(p * cosf(b)); o.x = 2048 + a / k; o.y = 2048 + b / k; }
    else         { a = atanf(p); b = atanf(q * cosf(a)); o.x = 2048 + a / k; o.y = 2048 + b / k; }
  }
  void fromDac(Pt d, float& p, float& q) const {
    float a = (d.x - 2048) * k, b = (d.y - 2048) * k;
    if (!yFirst) { q = tanf(b); p = tanf(a) / cosf(b); }
    else         { p = tanf(a); q = tanf(b) / cosf(a); }
  }
};

// The map for one board angle.
struct BoardMap {
  bool ok = false;
  Bend bend;
  Hom H;
  Pt fix[CAL_N];   // correction at the nine points, spread between them bilinearly
  float rms = 0;   // fit error before the correction, DAC units (for the app's "how good" line)

  bool fitWith(const Pt* dac, int n, const int* idx, Bend b, Hom& h, float& err) const {
    Pt src[CAL_N] = {}, dst[CAL_N] = {};
    for (int i = 0; i < n; i++) {
      src[i] = calRef(idx[i]);
      b.fromDac(dac[idx[i]], dst[i].x, dst[i].y);
    }
    if (!homFit(src, dst, n, h)) return false;
    double e = 0;
    for (int i = 0; i < n; i++) {
      Pt f, o;
      if (!homApply(h, src[i], f)) return false;
      b.toDac(f.x, f.y, o);
      e += (o.x - dac[idx[i]].x) * (o.x - dac[idx[i]].x) + (o.y - dac[idx[i]].y) * (o.y - dac[idx[i]].y);
    }
    err = (float)sqrt(e / n);
    return true;
  }

  // `half` is the scan angle to assume when only the four corners are known (no way to measure it).
  bool build(const Pt* dac, bool all9 = true, float half = 20.0f) {
    ok = false;
    static const int idx9[9] = { 0, 1, 2, 3, 4, 5, 6, 7, 8 };
    const int* idx = all9 ? idx9 : CORNER;
    int n = all9 ? 9 : 4;
    Bend best; Hom bh; float be = 1e30f;
    for (int yf = 0; yf < 2; yf++) {
      if (!all9 && yf) break;
      // golden-section search over the scan angle (5..40 degrees at full scale)
      float lo = 5, hi = 40;
      if (!all9) lo = hi = half;
      for (int it = 0; it < 40 && hi - lo > 0.01f; it++) {
        float m1 = lo + (hi - lo) * 0.382f, m2 = lo + (hi - lo) * 0.618f, e1 = 1e30f, e2 = 1e30f;
        Bend b1, b2; Hom h;
        b1.yFirst = b2.yFirst = (uint8_t)yf;
        b1.k = m1 * (float)M_PI / 180 / 2048; b2.k = m2 * (float)M_PI / 180 / 2048;
        if (!fitWith(dac, n, idx, b1, h, e1)) e1 = 1e30f;
        if (!fitWith(dac, n, idx, b2, h, e2)) e2 = 1e30f;
        if (e1 < e2) hi = m2; else lo = m1;
      }
      Bend b; b.yFirst = (uint8_t)yf; b.k = (lo + hi) / 2 * (float)M_PI / 180 / 2048;
      Hom h; float e;
      if (fitWith(dac, n, idx, b, h, e) && e < be) { be = e; best = b; bh = h; }
    }
    if (be > 1e29f) return false;
    bend = best; H = bh; rms = be;
    ok = true;  // needed by raw() below
    for (int i = 0; i < CAL_N; i++) {
      Pt o;
      if (!raw(calRef(i), o)) { ok = false; return false; }
      fix[i] = all9 ? Pt{ dac[i].x - o.x, dac[i].y - o.y } : Pt{ 0, 0 };
    }
    return true;
  }

  bool raw(Pt b, Pt& o) const {
    Pt f;
    if (!ok || !homApply(H, b, f)) return false;
    bend.toDac(f.x, f.y, o);
    return isfinite(o.x) && isfinite(o.y);
  }

  bool map(Pt b, Pt& o) const {
    if (!raw(b, o)) return false;
    // bilinear spread of the nine corrections (clamped to the grid)
    float gx = (b.x + HALF_W) / HALF_W;
    float gy = b.y < REF_Y[1] ? (b.y - REF_Y[0]) / (REF_Y[1] - REF_Y[0]) : 1 + (b.y - REF_Y[1]) / (REF_Y[2] - REF_Y[1]);
    gx = gx < 0 ? 0 : gx > 2 ? 2 : gx;
    gy = gy < 0 ? 0 : gy > 2 ? 2 : gy;
    int c = gx >= 1 ? 1 : 0, r = gy >= 1 ? 1 : 0;
    float fx = gx - c, fy = gy - r;
    const Pt &a = fix[r * 3 + c], &bb = fix[r * 3 + c + 1], &d = fix[(r + 1) * 3 + c], &e = fix[(r + 1) * 3 + c + 1];
    o.x += (a.x * (1 - fx) + bb.x * fx) * (1 - fy) + (d.x * (1 - fx) + e.x * fx) * fy;
    o.y += (a.y * (1 - fx) + bb.y * fx) * (1 - fy) + (d.y * (1 - fx) + e.y * fx) * fy;
    return true;
  }
};

// Fill the five mid points (edges and centre) from the four corners, assuming the default scan
// angle. Used for a quick four-point calibration and as the start before the owner refines them.
inline bool fillFromCorners(Pt* dac, float half = 20.0f) {
  BoardMap m;
  if (!m.build(dac, false, half)) return false;
  for (int i = 0; i < CAL_N; i++) {
    if (i == 0 || i == 2 || i == 6 || i == 8) continue;
    if (!m.raw(calRef(i), dac[i])) return false;
  }
  return true;
}

// The area the beam may be on: the hole grid plus a margin for the shapes. Anything outside it is
// drawn with the laser off, so a bad calibration can't send the beam past the board.
static const float CLIP_MARGIN = 150.0f;
inline bool onBoard(Pt b) {
  return b.x >= -HALF_W - CLIP_MARGIN && b.x <= HALF_W + CLIP_MARGIN &&
         b.y >= -CLIP_MARGIN && b.y <= TOP_Y + CLIP_MARGIN;
}

}  // namespace zk
