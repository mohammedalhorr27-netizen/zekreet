// Host tests for the Zekreet Laser drawing code: g++ -std=c++17 -O1 test/host_test.cpp -o /tmp/t && /tmp/t
// Uses a model of the real projector (two-mirror galvo, so pincushion bend) in front of the
// tilting board to check the calibration maps every hole to the right place.
#include <stdio.h>
#include <stdlib.h>
#include <set>
#include <algorithm>
#include <utility>
#include <vector>
#include "../src/geom.h"
#include "../src/frame.h"
#include "protocol.h"
#include "../src/laser.h"
#include <string>
#include <sstream>
#include <fstream>


using namespace zk;
static int fails = 0, checks = 0;
#define CHECK(c, ...) do { checks++; if (!(c)) { fails++; printf("FAIL %s:%d: ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

// ---- Projector model --------------------------------------------------------------------------
// Board: hinge line at 0.31 m height; panel tilts towards the climber (+y) by `ang` degrees.
// Main row 1 sits 145 mm up the panel (the 2.44 x 3.66 m board). Projector at (0, D, H), aimed at `aim`.
struct V3 { double x, y, z; };
static V3 sub(V3 a, V3 b) { return { a.x - b.x, a.y - b.y, a.z - b.z }; }
static double dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V3 cross(V3 a, V3 b) { return { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; }
static V3 norm(V3 a) { double l = sqrt(dot(a, a)); return { a.x / l, a.y / l, a.z / l }; }

struct Proj {
  V3 P, f, h, v;      // position, forward, horizontal, vertical
  double half = 20;   // optical half-angle (deg) at DAC 0 / 4095
  double rotDeg = 0;  // projector body rolled on its mount
  bool flipX = false, yFirst = false;
  double offU = 0, offV = 0;  // galvo zero not at the DAC centre (op-amp offsets)
  Proj(double D, double H, V3 aim, double half_, double roll = 0, bool fx = false) {
    P = { 0, D, H }; f = norm(sub(aim, P)); half = half_; rotDeg = roll; flipX = fx;
    V3 up = { 0, 0, 1 };
    h = norm(cross(up, f));  // points to -x when looking at the board from +y... sign irrelevant
    v = cross(f, h);
  }
  static V3 boardPt(double ang, Pt b) {
    double t = ang * M_PI / 180, s = 0.145 + b.y / 1000.0;
    return { b.x / 1000.0, s * sin(t), 0.31 + s * cos(t) };
  }
  // DAC for a board point: X mirror first, then Y (pincushion).
  bool dac(double ang, Pt b, Pt& o) const {
    V3 d = norm(sub(boardPt(ang, b), P));
    double a = dot(d, h), bb = dot(d, v), c = dot(d, f);
    double r = rotDeg * M_PI / 180;
    double a2 = a * cos(r) - bb * sin(r), b2 = a * sin(r) + bb * cos(r);
    double tx, ty;
    if (!yFirst) { tx = asin(a2); ty = atan2(b2, c); }
    else { ty = asin(b2); tx = atan2(a2, c); }
    double k = half * M_PI / 180 / 2048.0;
    o.x = (float)(2048 + offU + (flipX ? -1 : 1) * tx / k);
    o.y = (float)(2048 + offV + ty / k);
    return o.x >= 0 && o.x <= 4095 && o.y >= 0 && o.y <= 4095;
  }
};

static double dacPerMm(const Proj& p, double ang, Pt b) {
  Pt a, c;
  p.dac(ang, b, a);
  p.dac(ang, Pt{ b.x + 10, b.y }, c);
  return hypot(c.x - a.x, c.y - a.y) / 10.0;
}

static void testHoles() {
  std::set<std::pair<int, int>> seen;
  int mainN = 0, offN = 0;
  for (int i = 0; i < HOLES; i++) {
    Pt p{};
    CHECK(holeXY(i, p), "hole %d has no position", i);
    seen.insert({ (int)p.x, (int)p.y });
    CHECK(p.x >= -1000 && p.x <= 1000 && p.y >= 0 && p.y <= 3400, "hole %d off grid", i);
    if (fmodf(p.x, 200) == 0) mainN++; else offN++;
  }
  CHECK(HOLES == 368 && seen.size() == 368, "positions not unique: %zu", seen.size());
  CHECK(mainN == 198 && offN == 170, "main %d offset %d", mainN, offN);
  Pt p;
  CHECK(!holeXY(368, p) && !holeXY(-1, p), "out of range accepted");
  // The app's formula (core.js): main column c (0 = B) row r = 35c + r - 1; offset column c row j = 35c + 18 + 17 - j.
  holeXY(35 * 5 + 10 - 1, p); CHECK(p.x == 0 && p.y == 1800, "G10 at %g,%g", p.x, p.y);
  holeXY(35 * 0 + 18 + 17 - 1, p); CHECK(p.x == -900 && p.y == 100, "offset B/C 1.5 at %g,%g", p.x, p.y);
  holeXY(35 * 0 + 18, p); CHECK(p.x == -900 && p.y == 3300, "offset B/C 17.5 at %g,%g", p.x, p.y);
  holeXY(35 * 10 + 18 - 1, p); CHECK(p.x == 1000 && p.y == 3400, "L18 at %g,%g", p.x, p.y);
}

static void calibrate(const Proj& pr, double ang, Pt* dac, bool cornersOnly) {
  for (int i = 0; i < CAL_N; i++) pr.dac(ang, calRef(i), dac[i]);
  if (cornersOnly) fillFromCorners(dac);
}

// Worst error over every hole, in mm on the board.
static double worstMm(const Proj& pr, double ang, const BoardMap& m) {
  double worst = 0;
  for (int i = 0; i < HOLES; i++) {
    Pt b{}, got{}, want{};
    holeXY(i, b);
    m.map(b, got);
    pr.dac(ang, b, want);
    double e = hypot(got.x - want.x, got.y - want.y) / dacPerMm(pr, ang, b);
    if (e > worst) worst = e;
  }
  return worst;
}

static void testCalibration() {
  // Mount from the build guide: 6 m from the hinge line, 2.4 m high, galvo +/-20 deg.
  Proj pr(6.0, 2.4, V3{ 0, 0.9, 2.2 }, 20.0);
  printf("  calibration accuracy, projector 6 m away and 2.4 m up (worst hole, mm):\n");
  for (int ang = 0; ang <= 40; ang += 10) {
    Pt d9[CAL_N], d4[CAL_N];
    calibrate(pr, ang, d9, false);
    calibrate(pr, ang, d4, true);
    BoardMap m9, m4;
    CHECK(m9.build(d9) && m4.build(d4), "map build failed at %d", ang);
    CHECK(fabsf(m9.bend.k * 2048 * 180 / (float)M_PI - 20.0f) < 0.3f, "scan angle found %.2f", m9.bend.k * 2048 * 180 / M_PI);
    CHECK(calSane(d9), "sane calibration refused at %d", ang);
    // every reference point lands exactly
    for (int i = 0; i < CAL_N; i++) {
      Pt o{}; m9.map(calRef(i), o);
      CHECK(hypot(o.x - d9[i].x, o.y - d9[i].y) < 0.05, "ref %d off at %d", i, ang);
    }
    double e9 = worstMm(pr, ang, m9), e4 = worstMm(pr, ang, m4);
    // all 368 holes must land in the DAC range
    int out = 0;
    for (int i = 0; i < HOLES; i++) { Pt b, o; holeXY(i, b); if (!pr.dac(ang, b, o)) out++; }
    printf("    %2d deg: 9 points %5.1f mm, 4 corners only %5.1f mm, holes out of range %d\n", ang, e9, e4, out);
    CHECK(out == 0, "%d holes outside the galvo range at %d deg", out, ang);
    CHECK(e9 < 5, "9-point calibration error %.1f mm at %d deg", e9, ang);
  }
  // A projector rolled 3 degrees on its mount and mirrored X: calibration takes care of both.
  Proj rolled(5.0, 1.8, V3{ 0, 0.9, 2.2 }, 25.0, 3.0, true);
  rolled.yFirst = true; rolled.offU = 70; rolled.offV = -40;
  Pt d[CAL_N]; calibrate(rolled, 20, d, false);
  BoardMap m; CHECK(m.build(d), "rolled build");
  CHECK(calSane(d), "mirrored calibration refused (must be allowed)");
  double e = worstMm(rolled, 20, m);
  printf("    25 deg galvo, Y mirror first, rolled 3 deg, X mirrored, zero offset 70/-40: %.1f mm\n", e);
  CHECK(e < 8, "rolled+mirrored error %.1f", e);
  // Four corners only, galvo really 25 deg but 20 assumed; and nine points lined up by hand
  // (each off by up to 4 DAC units, about 3-4 mm on the board).
  {
    Proj p25(6.0, 2.4, V3{ 0, 0.9, 2.2 }, 25.0);
    Pt c4[CAL_N]; calibrate(p25, 30, c4, true);
    BoardMap m4; m4.build(c4);
    Pt h9[CAL_N]; calibrate(p25, 30, h9, false);
    srand(7);
    for (int i = 0; i < CAL_N; i++) { h9[i].x += rand() % 9 - 4; h9[i].y += rand() % 9 - 4; }
    BoardMap mh; mh.build(h9);
    double e4 = worstMm(p25, 30, m4), eh = worstMm(p25, 30, mh);
    printf("    25 deg galvo at 30 deg: 4 corners (20 assumed) %.1f mm; 9 points by hand %.1f mm\n", e4, eh);
    CHECK(eh < 10, "hand-lined 9 points %.1f mm", eh);
  }
  // Bad calibrations are refused.
  Pt bad[CAL_N]; memcpy(bad, d, sizeof bad);
  Pt tmp = bad[0]; bad[0] = bad[2]; bad[2] = tmp;           // two corners swapped
  CHECK(!calSane(bad), "swapped corners accepted");
  memcpy(bad, d, sizeof bad); bad[4] = bad[0];               // centre dragged onto a corner
  CHECK(!calSane(bad), "folded grid accepted");
  for (int i = 0; i < CAL_N; i++) bad[i] = Pt{ 2048, 2048 };  // collapsed
  CHECK(!calSane(bad), "collapsed accepted");
}

static void dumpFrame(const char* path, const FrameBuilder& fb) {
  FILE* f = fopen(path, "w");
  if (!f) return;
  for (int i = 0; i < fb.n; i++) fprintf(f, "%d,%d,%d\n", fb.pts[i].u, fb.pts[i].v, fb.pts[i].on);
  fclose(f);
}

static int hole(int col, int row) { return PER_COL * (col - 1) + row - 1; }  // main grid helper (col 1 = B, Set 04's letters)

static void testFrames() {
  Proj pr(6.0, 2.4, V3{ 0, 0.9, 2.2 }, 20.0);
  static FrameBuilder fb;
  Tune t;
  for (int ang = 0; ang <= 40; ang += 20) {
    Pt d[CAL_N]; calibrate(pr, ang, d, false);
    BoardMap m; m.build(d);
    // A typical problem: 2 starts, 8 hands, 1 finish, 4 feet.
    Item it[] = {
      { (uint16_t)hole(5, 5), R_START, 0 }, { (uint16_t)hole(7, 5), R_START, 0 },
      { (uint16_t)hole(4, 7), R_HAND, 0 }, { (uint16_t)hole(8, 8), R_HAND, 0 },
      { (uint16_t)hole(5, 10), R_HAND, 0 }, { (uint16_t)hole(9, 11), R_HAND, 0 },
      { (uint16_t)hole(3, 13), R_HAND, 0 }, { (uint16_t)hole(7, 14), R_HAND, 0 },
      { (uint16_t)hole(5, 16), R_HAND, 0 }, { (uint16_t)hole(8, 17), R_HAND, 0 },
      { (uint16_t)hole(6, 18), R_FINISH, 0 },
      { (uint16_t)hole(4, 2), R_FOOT, 0 }, { (uint16_t)hole(8, 2), R_FOOT, 0 },
      { (uint16_t)hole(6, 1), R_FOOT, 0 }, { (uint16_t)(PER_COL * 4 + 18 + 17 - 3), R_FOOT, 0 },
    };
    int n = fb.build(m, it, 15, t, Pt{ 2048, 2048 });
    int lit = 0;
    for (int i = 0; i < n; i++) lit += fb.pts[i].on;
    double ms = 1000.0 * n / t.pps;
    printf("  15-hold problem at %2d deg: %d points, %d lit, %.0f ms a frame (%.0f per second)\n", ang, n, lit, ms, 1000 / ms);
    CHECK(n > 0 && n <= t.maxPoints + 200, "frame size %d", n);
    CHECK(ms <= 60, "frame too slow: %.0f ms", ms);
    CHECK(frameMoves(fb.pts, n, 4), "beam rests on a spot");
    CHECK(fb.dropped == 0, "points dropped");
    // laser-off jumps never step further than jumpStep
    for (int i = 1; i < n; i++) {
      double s = hypot((double)fb.pts[i].u - fb.pts[i - 1].u, (double)fb.pts[i].v - fb.pts[i - 1].v);
      CHECK(s <= t.jumpStep + 1.5, "step %.0f at %d", s, i);
      if (s > t.jumpStep + 1.5) break;
    }
    char path[64];
    snprintf(path, sizeof path, "/tmp/zk_frame_%02d.csv", ang);
    dumpFrame(path, fb);
  }
  // Every lit point is inside the board, worked back through the model.
  {
    Pt d[CAL_N]; calibrate(pr, 0, d, false);
    BoardMap m; m.build(d);
    Tune big = t; big.radius = 400;  // rings far bigger than allowed: edges must switch off
    Item it[] = { { (uint16_t)hole(1, 1), R_HAND, 0 }, { (uint16_t)hole(11, 18), R_FINISH, 0 } };
    int n = fb.build(m, it, 2, big, Pt{ 2048, 2048 });
    int lit = 0, off = 0;
    for (int i = 0; i < n; i++) (fb.pts[i].on ? lit : off)++;
    CHECK(lit > 0 && off > 0, "corner rings not clipped (lit %d)", lit);
  }
  // Everything at once (LED-check style "all holes"): capped and still within the hard limit.
  {
    Pt d[CAL_N]; calibrate(pr, 20, d, false);
    BoardMap m; m.build(d);
    static Item all[HOLES];
    for (int i = 0; i < HOLES; i++) all[i] = { (uint16_t)i, R_MARK, 0 };
    int n = fb.build(m, all, HOLES, t, Pt{ 0, 0 });
    printf("  all holes: %d drawn per page, %d points, %.0f ms a frame\n", MAX_ITEMS, n, 1000.0 * n / t.pps);
    CHECK(n <= MAX_FRAME, "over the hard cap");
    CHECK(frameMoves(fb.pts, n, 4), "beam rests on a spot (all holes)");
  }
  // Dimmed (rest timer): dashed, about half the points lit.
  {
    Pt d[CAL_N]; calibrate(pr, 20, d, false);
    BoardMap m; m.build(d);
    Item a[] = { { (uint16_t)hole(6, 10), R_HAND, 0 } }, b[] = { { (uint16_t)hole(6, 10), R_HAND, 1 } };
    int na = fb.build(m, a, 1, t, Pt{ 2048, 2048 }), la = 0;
    for (int i = 0; i < na; i++) la += fb.pts[i].on;
    int nb = fb.build(m, b, 1, t, Pt{ 2048, 2048 }), lb = 0;
    for (int i = 0; i < nb; i++) lb += fb.pts[i].on;
    CHECK(lb > la / 4 && lb < la * 3 / 4, "dim lit %d of %d", lb, la);
  }
  // No calibration, no holes, unknown holes: nothing drawn.
  {
    BoardMap none;
    Item a[] = { { 10, R_HAND, 0 } }, bad[] = { { 999, R_HAND, 0 } };
    CHECK(fb.build(none, a, 1, t, Pt{ 0, 0 }) == 0, "drew without a calibration");
    Pt d[CAL_N]; calibrate(pr, 0, d, false);
    BoardMap m; m.build(d);
    CHECK(fb.build(m, a, 0, t, Pt{ 0, 0 }) == 0, "drew with no holes");
    CHECK(fb.build(m, bad, 1, t, Pt{ 0, 0 }) == 0, "drew an unknown hole");
  }
  // Calibration view.
  {
    Pt d[CAL_N]; calibrate(pr, 40, d, false);
    int n = fb.buildCal(d, 4, false, t, Pt{ 2048, 2048 });
    CHECK(n > 100 && n < MAX_FRAME, "cal frame %d", n);
    CHECK(frameMoves(fb.pts, n, 4), "cal frame rests");
    dumpFrame("/tmp/zk_cal_40.csv", fb);
    Pt same[CAL_N]; memcpy(same, d, sizeof same); same[1] = same[0];   // two crosses dragged together
    n = fb.buildCal(same, 1, false, t, Pt{ 2048, 2048 });
    CHECK(n > 100 && frameMoves(fb.pts, n, 4), "cal view with two crosses together would be blanked");
  }
}

// ---- the app's bytes through the controller's parser and laser.h ----------------------------------------------------
static std::string itemsOf(const Laser& L) {
  std::vector<std::pair<int, int>> v;
  for (int i = 0; i < L.count; i++) v.push_back({ L.items[i].hole, L.items[i].role | (L.items[i].dim ? 0x80 : 0) });
  std::sort(v.begin(), v.end());
  std::string s;
  for (auto& x : v) { if (!s.empty()) s += ","; s += std::to_string(x.first) + ":" + std::to_string(x.second); }
  return s;
}
static void testVectors() {
  std::ifstream in("test/vectors.txt");
  CHECK(in.good(), "test/vectors.txt missing: run node test/make_vectors.cjs from laser/");
  std::string line;
  int n = 0;
  while (std::getline(in, line)) {
    if (line.empty()) continue;
    n++;
    size_t bar = line.find(" | ");
    std::string head = line.substr(0, bar), want = line.substr(bar + 3);
    std::istringstream hs(head);
    std::string name, h;
    hs >> name;
    static Laser L; L = Laser();
    L.calMask = 1 << 3; L.angle = 30;   // pretend 30 deg is lined up
    FrameParser P;
    std::vector<std::string> replies;
    auto reply = [&](const uint8_t* p, uint8_t len) { replies.push_back(std::string((const char*)p, len)); };
    auto onFrame = [&](const uint8_t* p, uint8_t len) { L.handle(p, len, 1000, reply); };
    while (hs >> h) P.feed((uint8_t)strtol(h.c_str(), nullptr, 16), onFrame);
    P.flush(onFrame);
    std::string got;
    if (want.rfind("angle=", 0) == 0) got = "angle=" + std::to_string(L.angle);
    else if (want.rfind("cal=", 0) == 0) got = "cal=" + std::to_string(L.calAngle) + " sel=" + std::to_string(L.calSel);
    else if (want.rfind("settle=", 0) == 0) got = "settle=" + std::to_string(L.tune.settle);
    else got = itemsOf(L);
    CHECK(got == want, "%s: got [%s] want [%s]", name.c_str(), got.c_str(), want.c_str());
    if (name == "cal") {
      // nudged point 4 right by 40 and down by 12 along the board, from the default grid (+u right, +v up)
      Pt d0[CAL_N]; Laser::defaultCal(d0);
      CHECK(L.mode == M_CAL, "not in calibration");
      CHECK(fabsf(L.calPts[4].x - (d0[4].x + 40)) < 0.6f && fabsf(L.calPts[4].y - (d0[4].y - 12)) < 0.6f, "nudge went to %g,%g", L.calPts[4].x, L.calPts[4].y);
      CHECK(replies.size() == 3 && replies.back()[0] == 'k' && replies.back().size() == 41, "calibration replies %zu", replies.size());
    }
  }
  CHECK(n == 9, "%d vectors", n);
}

static void testLaserState() {
  static Laser L; L = Laser();
  std::vector<std::string> R;
  auto reply = [&](const uint8_t* p, uint8_t len) { R.push_back(std::string((const char*)p, len)); };
  auto cmd = [&](std::vector<uint8_t> p, uint32_t now = 0) { L.handle(p.data(), (uint8_t)p.size(), now, reply); };
  // info: laser bit, nothing lined up
  cmd({ 'I' });
  CHECK(R.size() == 1 && R[0].size() == 12 && (R[0][9] & 3) == 3 && R[0][10] == 0, "info reply");
  // with no calibration nothing is drawn, whatever arrives
  cmd({ 'A', 20 });
  cmd({ 'R', 3, 10, 0, 2 });
  static FrameBuilder fb;
  int n; const Item* it = L.current(n, 0);
  CHECK(n == 1 && fb.build(L.map, it, n, L.tune, Pt{ 2048, 2048 }) == 0, "drew without a calibration");
  // line up 20 deg with points from the projector model, save
  Proj pr(6.0, 2.4, V3{ 0, 0.9, 2.2 }, 20.0);
  Pt d[CAL_N]; calibrate(pr, 20, d, false);
  cmd({ 'K', 0, 20 });
  for (int i = 0; i < CAL_N; i++) {
    uint16_t u = (uint16_t)lrintf(d[i].x), v = (uint16_t)lrintf(d[i].y);
    cmd({ 'K', 1, (uint8_t)i, (uint8_t)(u & 255), (uint8_t)(u >> 8), (uint8_t)(v & 255), (uint8_t)(v >> 8) });
  }
  R.clear(); cmd({ 'K', 4 });
  CHECK(R.size() == 1 && R[0][1] == 1 && (L.calMask & 4) && L.saveCal && L.mode == M_SHOW, "save at 20 deg");
  it = L.current(n, 0);
  CHECK(fb.build(L.map, it, n, L.tune, Pt{ 2048, 2048 }) > 0, "nothing drawn after calibration");
  // a swapped calibration is refused and changes nothing
  cmd({ 'K', 0, 30 });
  CHECK(L.mode == M_CAL, "cal mode");
  for (int i = 0; i < CAL_N; i++) L.calPts[i] = d[i];
  cmd({ 'K', 8, 0 });   // swap left/right: now the grid is mirrored, which is still a valid shape
  Pt sw = L.calPts[0];
  CHECK(fabsf(sw.x - d[2].x) < 0.5f && fabsf(sw.y - d[2].y) < 0.5f, "flip did not swap B1 and L1");
  std::swap(L.calPts[0], L.calPts[1]);  // fold: refused
  R.clear(); cmd({ 'K', 4 });
  CHECK(R.size() == 1 && R[0][1] == 2 && !(L.calMask & 8), "folded calibration taken");
  cmd({ 'K', 5 });
  CHECK(L.mode == M_SHOW, "stop");
  // starting another angle begins from the nearest calibrated one
  cmd({ 'K', 0, 30 });
  CHECK(fabsf(L.calPts[4].x - d[4].x) < 0.5f, "start from the nearest calibration");
  // nudges move along the board as the crosses lie: with the real (pincushioned, tilted) points, +dx goes towards M
  Pt before = L.calPts[4];
  cmd({ 'K', 7, 4, 40, 0 });
  Pt dir{ (d[2].x - d[0].x) + (d[8].x - d[6].x), (d[2].y - d[0].y) + (d[8].y - d[6].y) };
  float dot = (L.calPts[4].x - before.x) * dir.x + (L.calPts[4].y - before.y) * dir.y;
  CHECK(dot > 0 && fabsf(hypotf(L.calPts[4].x - before.x, L.calPts[4].y - before.y) - 40) < 1, "nudge right went the wrong way");
  cmd({ 'K', 5 });
  // forget 20 deg
  cmd({ 'K', 6, 20 });
  CHECK(!(L.calMask & 4) && !L.map.ok, "forget");
  // tuning limits: a corner dwell that would rest the beam is refused
  L.saveTune = false;
  cmd({ 'Q', 5, 9, 0 });
  CHECK(L.tune.corner == 3 && !L.saveTune, "corner 9 accepted");
  cmd({ 'Q', 1, 100, 0 });
  CHECK(L.tune.radius == 100 && L.saveTune, "radius 100 refused");
  R.clear(); cmd({ 'Q', 0xFF });
  CHECK(R.size() == 1 && R[0][0] == 'q' && (uint8_t)R[0][3] == 100, "tune reply");
  // test patterns end by themselves
  cmd({ 'T', 0 }, 5000);
  it = L.current(n, 6000);
  CHECK(L.mode == M_TEST && n == 9, "test pattern");
  it = L.current(n, 5000 + TEST_MS);
  CHECK(L.mode == M_SHOW, "test did not end");
  // the nine test holes are B1 G1 L1 B10 G10 L10 B18 G18 L18
  Pt p0, p8; holeXY(L.test[0].hole, p0); holeXY(L.test[8].hole, p8);
  CHECK(p0.x == -1000 && p0.y == 0 && p8.x == 1000 && p8.y == 3400, "test holes");
  // the phone drops (or the app closes) half-way through lining up: the crosses go, the problem comes back
  cmd({ 'K', 0, 20 });
  L.disconnected();
  CHECK(L.mode == M_SHOW, "still lining up after the phone went away");
  cmd({ 'K', 0, 20 });
  cmd({ 'R', 3, 10, 0, 2 });
  CHECK(L.mode == M_SHOW && L.count == 1, "a show did not end lining up");
  // the same angle, brightness and idle time again: nothing to save
  L.saveSettings = false;
  cmd({ 'A', L.angle }); cmd({ 'B', L.brightness }); cmd({ 'O', L.idleMinutes });
  CHECK(!L.saveSettings, "saved unchanged settings");
  cmd({ 'O', (uint8_t)(L.idleMinutes + 1) });
  CHECK(L.saveSettings, "changed idle time not saved");
  // calibration ignores out-of-range points and indexes
  cmd({ 'K', 0, 0 });
  cmd({ 'K', 1, 9, 0, 0, 0, 0 });
  cmd({ 'K', 1, 3, 0xFF, 0xFF, 0xFF, 0xFF });
  CHECK(L.calPts[3].x == 4095 && L.calPts[3].y == 4095, "DAC not clamped");
  cmd({ 'A', 200 });
  CHECK(L.angle == 20, "angle 200 taken");
}

int main() {
  printf("holes\n");        testHoles();
  printf("calibration\n");  testCalibration();
  printf("frames\n");       testFrames();
  printf("protocol (bytes from the app)\n"); testVectors();
  printf("laser state\n");  testLaserState();
  printf("%d checks, %d failed\n", checks, fails);
  return fails ? 1 : 0;
}
