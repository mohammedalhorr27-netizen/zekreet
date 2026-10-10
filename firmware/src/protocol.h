// Zekreet LED protocol v1: frame parsing and the Show command, with no Arduino code in it, so the same logic runs in
// the controller and in the host test (firmware/test/test_protocol.cpp) that checks it against the app's encoder.
//   frame = 0x01, length, checksum, 0x02, payload[length], 0x03     checksum = ~(sum of payload bytes) & 0xFF
#pragma once
#include <stdint.h>
#include <stddef.h>

namespace zk {

struct FrameParser {
  uint8_t buf[256];              // payload of the frame being read
  uint8_t raw[264];              // every byte of that frame from its start byte, to re-read if it turns out bad
  uint16_t rawLen = 0;
  uint8_t q[1024];               // bytes waiting to be read (re-read bytes go back in at the front)
  uint16_t qh = 0, qn = 0;
  int state = 0;                 // 0 wait start, 1 length, 2 checksum, 3 wait STX, 4 payload, 5 wait ETX
  uint8_t len = 0, chk = 0, pos = 0;
  uint32_t dropped = 0;          // frames thrown away for a bad STX, checksum or end byte

  void reset() { state = 0; rawLen = 0; qn = 0; }

  bool busy() const { return state != 0; }
  // nothing more arrived: a half-read frame will never complete, so drop it and re-read what it swallowed
  template <typename F>
  void flush(F onFrame) {
    if (state == 0) return;
    fail();
    while (qn) { uint8_t x = q[qh]; qh = (qh + 1) % sizeof(q); qn--; step(x, onFrame); }
    if (state != 0) flush(onFrame);   // the re-read can itself end half-way; each round starts later, so it ends
  }

  // feeds one byte; calls onFrame(payload, length) for every complete, valid frame
  template <typename F>
  void feed(uint8_t b, F onFrame) {
    if (qn < sizeof(q)) { q[(qh + qn) % sizeof(q)] = b; qn++; }
    while (qn) { uint8_t x = q[qh]; qh = (qh + 1) % sizeof(q); qn--; step(x, onFrame); }
  }

 private:
  template <typename F>
  void step(uint8_t b, F onFrame) {
    if (state == 0) { if (b == 0x01) { state = 1; rawLen = 0; raw[rawLen++] = b; } return; }
    raw[rawLen++] = b;
    switch (state) {
      case 1: len = b; state = 2; break;
      case 2: chk = b; state = 3; break;
      case 3: if (b == 0x02) { pos = 0; state = len ? 4 : 5; } else fail(); break;
      case 4: buf[pos++] = b; if (pos >= len) state = 5; break;
      case 5: {
        if (b != 0x03) { fail(); break; }
        uint8_t sum = 0;
        for (uint8_t i = 0; i < len; i++) sum += buf[i];
        if ((uint8_t)~sum != chk) { fail(); break; }
        state = 0; rawLen = 0;
        onFrame(buf, len);
        break;
      }
    }
  }
  // a bad frame: drop it, and read again every byte after its start byte, in case a real frame begins in there.
  // Each re-read starts at least one byte later, so this always finishes.
  void fail() {
    dropped++; state = 0;
    for (uint16_t i = rawLen; i-- > 1;) if (qn < sizeof(q)) { qh = (qh + sizeof(q) - 1) % sizeof(q); q[qh] = raw[i]; qn++; }
    rawLen = 0;
  }
};

// writes one frame around a payload; returns the frame length (payload + 5)
inline size_t makeFrame(const uint8_t *payload, uint8_t len, uint8_t *out) {
  uint8_t sum = 0;
  for (uint8_t i = 0; i < len; i++) sum += payload[i];
  out[0] = 0x01; out[1] = len; out[2] = (uint8_t)~sum; out[3] = 0x02;
  for (uint8_t i = 0; i < len; i++) out[4 + i] = payload[i];
  out[4 + len] = 0x03;
  return (size_t)len + 5;
}

// 'S' flags, then per LED: index low, index high, red, green, blue.
// flags bit0 = first part (start from all off), bit1 = last part. Returns true when the result should be shown.
template <typename Px>
bool applyShow(const uint8_t *p, uint8_t len, Px *staging, uint16_t count) {
  if (len < 2 || p[0] != 'S') return false;
  uint8_t flags = p[1];
  if (flags & 1) for (uint16_t i = 0; i < count; i++) staging[i] = Px(0, 0, 0);
  for (uint16_t i = 2; i + 5 <= len; i += 5) {
    uint16_t idx = p[i] | (p[i + 1] << 8);
    if (idx < count) staging[idx] = Px(p[i + 2], p[i + 3], p[i + 4]);
  }
  return (flags & 2) != 0;
}

}  // namespace zk
