// Host test for firmware updates over Bluetooth: the controller's state machine (src/ota.h) with a pretend flash that
// keeps the image in memory and checks its MD5 the way the Update library does.
//   ./test_ota            runs the cases below and prints one line each
//   ./test_ota --serve N  plays the controller for ota_e2e.cjs (the app's own sender) over stdin/stdout, with pieces
//                         of at most N bytes (as if the Bluetooth MTU were N + 5). Lines in: "C hex" control write,
//                         "D hex" data write, "T ms" time passes, "X" disconnect, "Q" quit. Lines out: "N hex" for each
//                         notification, then "." after every command; "Q" prints the final state.
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <iostream>
#include <sstream>
#include <functional>
#include "ota.h"

using namespace zk::ota;
typedef std::vector<uint8_t> Bytes;

// ---- MD5 (RFC 1321), for the pretend flash ----
static void md5(const uint8_t *msg, size_t n, uint8_t out[16]) {
  static const uint32_t K[64] = {
    0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501, 0x698098d8, 0x8b44f7af,
    0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821, 0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa,
    0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8, 0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed, 0xa9e3e905, 0xfcefa3f8,
    0x676f02d9, 0x8d2a4c8a, 0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
    0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05, 0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665, 0xf4292244, 0x432aff97,
    0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1, 0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1,
    0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391 };
  static const uint8_t R[16] = { 7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21 };
  Bytes m(msg, msg + n);
  m.push_back(0x80);
  while (m.size() % 64 != 56) m.push_back(0);
  uint64_t bits = (uint64_t)n * 8;
  for (int i = 0; i < 8; i++) m.push_back((uint8_t)(bits >> (8 * i)));
  uint32_t h[4] = { 0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476 };
  for (size_t o = 0; o < m.size(); o += 64) {
    uint32_t w[16];
    for (int i = 0; i < 16; i++) w[i] = m[o + 4 * i] | (m[o + 4 * i + 1] << 8) | (m[o + 4 * i + 2] << 16) | ((uint32_t)m[o + 4 * i + 3] << 24);
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3];
    for (int i = 0; i < 64; i++) {
      uint32_t f; int g;
      if (i < 16) { f = (b & c) | (~b & d); g = i; }
      else if (i < 32) { f = (d & b) | (~d & c); g = (5 * i + 1) & 15; }
      else if (i < 48) { f = b ^ c ^ d; g = (3 * i + 5) & 15; }
      else { f = c ^ (b | ~d); g = (7 * i) & 15; }
      uint32_t x = a + f + K[i] + w[g], s = R[(i >> 4) * 4 + (i & 3)];
      a = d; d = c; c = b; b = b + ((x << s) | (x >> (32 - s)));
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d;
  }
  for (int i = 0; i < 16; i++) out[i] = (uint8_t)(h[i / 4] >> (8 * (i % 4)));
}

// ---- the pretend flash: what main.cpp's FlashSink does with the Update library ----
struct MemSink {
  uint32_t max = 0x330000, size = 0;
  Bytes img;
  bool running = false, committed = false, failWrites = false, badImage = false;
  int begins = 0, aborts = 0;
  uint32_t maxSize() { return max; }
  bool begin(uint32_t s) { if (running) return false; size = s; img.clear(); running = true; committed = false; begins++; return true; }
  bool write(const uint8_t *d, size_t n) {
    if (!running || failWrites) return false;
    if (img.empty() && d[0] != 0xE9) { running = false; return false; }   // Update checks the first byte is 0xE9
    img.insert(img.end(), d, d + n); return true;
  }
  uint8_t finish(const char *md5hex) {
    if (!running || img.size() != size) { running = false; return E_IMAGE; }
    uint8_t m[16]; char hex[33]; md5(img.data(), img.size(), m); md5Hex(m, hex);
    running = false;
    if (strcmp(hex, md5hex) != 0) return E_MD5;
    if (badImage) return E_IMAGE;
    committed = true; return 0;
  }
  void abort() { running = false; aborts++; }
};

// ---- a pretend app for the unit cases ----
struct Rig {
  MemSink sink;
  Session<MemSink> s{sink};
  std::vector<Bytes> out;
  uint32_t now = 1000;
  uint16_t maxChunk = 240;
  std::function<void(const uint8_t *, uint8_t)> send = [this](const uint8_t *m, uint8_t n) { out.push_back(Bytes(m, m + n)); };
  void ctl(Bytes b) { s.control(b.data(), b.size(), maxChunk, now, send); }
  void data(Bytes b) { s.data(b.data(), b.size(), now, send); }
  void begin(uint32_t size, uint16_t chunk) { ctl({ BEGIN, (uint8_t)size, (uint8_t)(size >> 8), (uint8_t)(size >> 16), (uint8_t)(size >> 24), (uint8_t)chunk, (uint8_t)(chunk >> 8) }); }
  void piece(const Bytes &img, uint32_t i, uint16_t chunk) {
    Bytes p = { (uint8_t)i, (uint8_t)(i >> 8) };
    uint32_t from = i * chunk, to = from + chunk < img.size() ? from + chunk : (uint32_t)img.size();
    p.insert(p.end(), img.begin() + from, img.begin() + to);
    data(p);
  }
  void end(const Bytes &img) { uint8_t m[16]; md5(img.data(), img.size(), m); Bytes e = { END }; e.insert(e.end(), m, m + 16); ctl(e); }
  const Bytes &last() { static Bytes none; return out.empty() ? none : out.back(); }
  int count(uint8_t kind) { int n = 0; for (auto &m : out) if (m[0] == kind) n++; return n; }
};
static Bytes image(uint32_t n, uint32_t seed = 1) {
  Bytes b(n); for (uint32_t i = 0; i < n; i++) { seed = seed * 1103515245 + 12345; b[i] = (uint8_t)(seed >> 16); }
  b[0] = 0xE9; return b;
}
static uint32_t off(const Bytes &m) { return rd32(&m[1]); }

static int fails = 0, cases = 0;
static void check(const char *name, bool ok, const std::string &why = "") {
  cases++; if (!ok) fails++;
  printf("%s %s%s%s\n", ok ? "ok  " : "FAIL", name, ok ? "" : ": ", ok ? "" : why.c_str());
}

static void unitTests() {
  { // the whole image in order: READY, an ACK every 8 pieces, OK, and the flash holds exactly the image
    Rig r; Bytes img = image(10000); r.begin(10000, 200);
    bool ready = r.out.size() == 1 && r.out[0] == Bytes({ READY, 200, 0, WINDOW });
    for (uint32_t i = 0; i < 50; i++) r.piece(img, i, 200);
    int acks = r.count(ACK); bool lastAck = r.last()[0] == ACK && off(r.last()) == 10000;
    r.end(img);
    check("whole image: READY, ACKs, OK", ready && acks == 7 && lastAck && r.last() == Bytes({ OK }) && r.s.done() && r.sink.committed && r.sink.img == img,
          "acks " + std::to_string(acks));
  }
  { // the piece size follows the connection, and a too-small one is refused
    Rig r; r.maxChunk = 18; r.begin(5000, 240);
    bool a = r.last() == Bytes({ READY, 18, 0, WINDOW });
    Rig q; q.maxChunk = 10; q.begin(5000, 240);
    check("piece size capped by MTU, under 16 refused", a && q.last() == Bytes({ ERROR, E_MESSAGE }) && !q.s.active());
  }
  { // sizes: 0 and more than the partition
    Rig r; r.begin(0, 100); bool a = r.last() == Bytes({ ERROR, E_SIZE });
    r.begin(0x330001, 100); bool b = r.last() == Bytes({ ERROR, E_SIZE }) && r.sink.begins == 0;
    check("size 0 and too big refused", a && b);
  }
  { // a missing piece: one RESEND for the gap, then the app goes back and it completes
    Rig r; Bytes img = image(4000); r.begin(4000, 100);
    for (uint32_t i = 0; i < 3; i++) r.piece(img, i, 100);
    r.piece(img, 4, 100); r.piece(img, 5, 100); r.piece(img, 6, 100);   // 3 lost
    bool one = r.count(RESEND) == 1 && off(r.last()) == 300;
    for (uint32_t i = 3; i < 40; i++) r.piece(img, i, 100);
    r.end(img);
    check("lost piece: RESEND once, then complete", one && r.s.done() && r.sink.img == img);
  }
  { // a piece sent twice: one ACK saying where it is, and the image is unchanged
    Rig r; Bytes img = image(3000); r.begin(3000, 100);
    for (uint32_t i = 0; i < 5; i++) r.piece(img, i, 100);
    size_t before = r.out.size();
    r.piece(img, 2, 100); r.piece(img, 3, 100);
    bool oneAck = r.out.size() == before + 1 && r.last()[0] == ACK && off(r.last()) == 500;
    for (uint32_t i = 5; i < 30; i++) r.piece(img, i, 100);
    r.end(img);
    check("duplicate piece: one ACK, image intact", oneAck && r.s.done() && r.sink.img == img);
  }
  { // a wrong MD5: ERROR 5, nothing set to boot, back to idle
    Rig r; Bytes img = image(2000); r.begin(2000, 100);
    for (uint32_t i = 0; i < 20; i++) r.piece(img, i, 100);
    Bytes other = img; other[1500] ^= 1; r.end(other);
    check("MD5 mismatch keeps the old firmware", r.last() == Bytes({ ERROR, E_MD5 }) && !r.sink.committed && !r.s.active() && !r.s.done());
  }
  { // END too early
    Rig r; Bytes img = image(2000); r.begin(2000, 100);
    for (uint32_t i = 0; i < 10; i++) r.piece(img, i, 100);
    r.end(img);
    check("END before the last piece: ERROR 4", r.last() == Bytes({ ERROR, E_SHORT }) && r.sink.aborts == 1 && !r.sink.committed);
  }
  { // 15 s with nothing: aborted. 14.9 s is fine
    Rig r; Bytes img = image(2000); r.begin(2000, 100); r.piece(img, 0, 100);
    r.s.tick(r.now + 14999, r.send); bool still = r.s.active();
    r.s.tick(r.now + 15001, r.send);
    check("timeout after 15 s", still && r.last() == Bytes({ ERROR, E_TIMEOUT }) && r.sink.aborts == 1 && !r.s.active());
  }
  { // the phone goes away
    Rig r; Bytes img = image(2000); r.begin(2000, 100); r.piece(img, 0, 100);
    size_t n = r.out.size(); r.s.disconnected();
    check("disconnect aborts quietly", !r.s.active() && r.sink.aborts == 1 && r.out.size() == n && !r.sink.committed);
  }
  { // ABORT from the app
    Rig r; Bytes img = image(2000); r.begin(2000, 100); r.piece(img, 0, 100); r.ctl({ ABORT });
    check("ABORT", r.last() == Bytes({ ERROR, E_ABORTED }) && r.sink.aborts == 1 && !r.s.active());
  }
  { // a piece of the wrong length (not the last one)
    Rig r; Bytes img = image(2000); r.begin(2000, 100);
    r.data({ 0, 0, 0xE9, 1, 2 });
    check("short piece refused", r.last() == Bytes({ ERROR, E_MESSAGE }) && !r.s.active() && r.sink.aborts == 1);
  }
  { // data or END without BEGIN: one ERROR 8, not one per piece
    Rig r; r.data({ 0, 0, 1, 2, 3 }); r.data({ 1, 0, 1, 2, 3 }); Rig q; q.end(image(100));
    check("no BEGIN: ERROR 8 once", r.out.size() == 1 && r.last() == Bytes({ ERROR, E_STATE }) && q.last() == Bytes({ ERROR, E_STATE }));
  }
  { // the flash refuses to write
    Rig r; Bytes img = image(2000); r.begin(2000, 100); r.sink.failWrites = true; r.piece(img, 0, 100);
    check("flash write failure: ERROR 3", r.last() == Bytes({ ERROR, E_WRITE }) && !r.s.active());
  }
  { // an image that doesn't start with 0xE9 (the Update library refuses it)
    Rig r; Bytes img = image(2000); img[0] = 0x00; r.begin(2000, 100); r.piece(img, 0, 100);
    check("no 0xE9 first byte: ERROR 3", r.last() == Bytes({ ERROR, E_WRITE }));
  }
  { // the image arrives whole but won't run
    Rig r; Bytes img = image(1000); r.begin(1000, 100); r.sink.badImage = true;
    for (uint32_t i = 0; i < 10; i++) r.piece(img, i, 100);
    r.end(img);
    check("invalid image: ERROR 6", r.last() == Bytes({ ERROR, E_IMAGE }) && !r.sink.committed);
  }
  { // piece numbers wrap at 65536
    Rig r; uint32_t n = 70000 * 16 + 5; Bytes img = image(n); r.begin(n, 16);
    for (uint32_t i = 0; i < 70001; i++) r.piece(img, i, 16);
    r.end(img);
    check("piece numbers wrap past 65535", r.s.done() && r.sink.img == img);
  }
  { // a new BEGIN in the middle starts again from nothing
    Rig r; Bytes img = image(1000); r.begin(1000, 100);
    for (uint32_t i = 0; i < 4; i++) r.piece(img, i, 100);
    r.begin(1000, 100);
    for (uint32_t i = 0; i < 10; i++) r.piece(img, i, 100);
    r.end(img);
    check("BEGIN again restarts cleanly", r.s.done() && r.sink.img == img && r.sink.aborts == 1 && r.sink.begins == 2);
  }
  { // too many gaps
    Rig r; Bytes img = image(30000); r.begin(30000, 100);
    for (uint32_t i = 0; i < MAX_RESENDS && r.s.active(); i++) { r.piece(img, i + 1, 100); r.piece(img, i, 100); }   // each skip is one gap
    bool still = r.s.active() && r.count(RESEND) == MAX_RESENDS;
    r.piece(img, MAX_RESENDS + 1, 100);
    check("too many missing pieces: ERROR 10", still && r.last() == Bytes({ ERROR, E_RESENDS }) && !r.s.active());
  }
  { // after OK nothing can undo it, and no second update starts before the restart
    Rig r; Bytes img = image(300); r.begin(300, 100);
    for (uint32_t i = 0; i < 3; i++) r.piece(img, i, 100);
    r.end(img); size_t n = r.out.size(); r.ctl({ ABORT }); bool quiet = r.out.size() == n;
    r.begin(300, 100);
    check("after OK: ABORT ignored, BEGIN refused", quiet && r.s.done() && r.last() == Bytes({ ERROR, E_STATE }) && r.sink.committed);
  }
}

// ---- --serve: the controller for ota_e2e.cjs ----
static Bytes unhex(const std::string &s) { Bytes b; for (size_t i = 0; i + 1 < s.size(); i += 2) b.push_back((uint8_t)std::stoi(s.substr(i, 2), nullptr, 16)); return b; }
static int serve(uint16_t maxChunk) {
  MemSink sink; Session<MemSink> s(sink);
  uint32_t now = 1000;
  auto send = [](const uint8_t *m, uint8_t n) { printf("N "); for (int i = 0; i < n; i++) printf("%02x", m[i]); printf("\n"); };
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty()) continue;
    char k = line[0]; std::string arg = line.size() > 2 ? line.substr(2) : "";
    if (k == 'C') { Bytes b = unhex(arg); s.control(b.data(), b.size(), maxChunk, now, send); }
    else if (k == 'D') { Bytes b = unhex(arg); s.data(b.data(), b.size(), now, send); }
    else if (k == 'T') { now += (uint32_t)std::stoul(arg); s.tick(now, send); }
    else if (k == 'X') s.disconnected();
    else if (k == 'Q') {
      uint8_t m[16]; char hex[33]; md5(sink.img.data(), sink.img.size(), m); md5Hex(m, hex);
      printf("state=%d committed=%d bytes=%u aborts=%d md5=%s\n", (int)s.state, sink.committed ? 1 : 0, (unsigned)sink.img.size(), sink.aborts, hex);
      fflush(stdout); return 0;
    }
    printf(".\n"); fflush(stdout);
  }
  return 0;
}

int main(int argc, char **argv) {
  if (argc > 1 && std::string(argv[1]) == "--serve") return serve(argc > 2 ? (uint16_t)atoi(argv[2]) : 240);
  { uint8_t m[16]; char hex[33]; md5((const uint8_t *)"abc", 3, m); md5Hex(m, hex);   // RFC 1321 test suite
    check("md5(\"abc\") known answer", strcmp(hex, "900150983cd24fb0d6963f7d28e17f72") == 0, hex); }
  unitTests();
  printf("%d cases, %d failed\n", cases, fails);
  return fails ? 1 : 0;
}
