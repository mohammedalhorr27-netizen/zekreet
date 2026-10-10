// Zekreet LED controller: firmware updates over Bluetooth (OTA), the protocol and its state machine.
// No Arduino code in here, so the same logic runs in the controller (main.cpp, which writes the image with the
// Update library) and in the host tests (firmware/test/test_ota.cpp), which also play it against the app's own
// sender (src/ota.js) in firmware/test/ota_e2e.cjs.
//
// Service 6b5a0010-2e1f-4c7a-9d3b-5a454b524545, next to the lights service (firmware 1.1 and newer):
//   6b5a0011-...  control: the app writes commands here; the controller answers with notifications on it
//   6b5a0012-...  data: the app writes the image here in pieces (write with response; without response also works)
//   6b5a0013-...  version: read-only text "ZKLEDFW:1.1.0" (the app also finds this text inside a .bin file)
// Numbers are little-endian. Every control message fits in 20 bytes, the smallest Bluetooth packet, so the phone
// never has to split one.
//
//   app -> controller, on control
//     0x01 BEGIN  size u32, chunk u16    a new image of `size` bytes follows, in pieces of up to `chunk` bytes
//     0x03 END    md5[16]                all of it is sent: check it against this MD5 and switch to it
//     0x04 ABORT                         stop now and keep the old firmware
//   app -> controller, on data
//     seq u16, payload                   piece number seq (0, 1, 2 ... wrapping at 65536); every piece is exactly
//                                        `chunk` bytes except the last one
//   controller -> app, notifications on control
//     0x81 READY  chunk u16, window u8   use pieces of this size (it fits this connection) and never have more than
//                                        `window` pieces sent and not yet acknowledged
//     0x82 ACK    offset u32             every byte before offset is written to flash. Sent after each window/2
//                                        pieces, after the last piece, and once when a piece arrives a second time
//     0x84 RESEND offset u32             a piece went missing: send again from this offset
//     0x83 OK                            complete, MD5 matches, the image checks out and is set to boot: restarting
//     0x8F ERROR  code                   the update stopped; the old firmware keeps running (codes E_* below)
//
// Safety: the new image only becomes the one that boots after END, when every byte has arrived and both the MD5 and
// the Update library's own image check pass. A disconnect, 15 s with no data, a bad piece or a wrong MD5 aborts
// (Update.abort()) and the controller carries on with the firmware it has.
#pragma once
#include <stdint.h>
#include <stddef.h>

namespace zk {
namespace ota {

enum : uint8_t { BEGIN = 0x01, END = 0x03, ABORT = 0x04, READY = 0x81, ACK = 0x82, OK = 0x83, RESEND = 0x84, ERROR = 0x8F };
enum : uint8_t {
  E_SIZE = 1,      // size 0, or bigger than the space for a new image
  E_BEGIN = 2,     // the flash couldn't be prepared
  E_WRITE = 3,     // writing to flash failed (also: the image doesn't start with the 0xE9 byte)
  E_SHORT = 4,     // END came before every byte had arrived
  E_MD5 = 5,       // the image arrived, but its MD5 is not the one the app sent
  E_IMAGE = 6,     // the image arrived whole but isn't a valid program for this chip
  E_TIMEOUT = 7,   // 15 s with nothing from the app
  E_STATE = 8,     // a piece or END without a BEGIN first
  E_MESSAGE = 9,   // a message too short, a piece of the wrong length, or a piece size under 16 bytes
  E_RESENDS = 10,  // too many missing pieces
  E_ABORTED = 11,  // the app asked to stop
};

static const uint16_t MAX_CHUNK = 240;      // 2 + 240 bytes fit the 247-byte MTU the controller asks for
static const uint16_t MIN_CHUNK = 16;       // 20-byte packets (no MTU exchange) still carry 18
static const uint8_t WINDOW = 16;           // pieces in flight; main.cpp's queue holds more than this
static const uint32_t TIMEOUT_MS = 15000;
static const uint16_t MAX_RESENDS = 200;

inline uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
inline uint32_t rd32(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); }
inline void wr32(uint8_t *p, uint32_t v) { p[0] = v & 0xFF; p[1] = (v >> 8) & 0xFF; p[2] = (v >> 16) & 0xFF; p[3] = (v >> 24) & 0xFF; }
// 16 MD5 bytes as the 32 lower-case hex digits the Update library compares with
inline void md5Hex(const uint8_t *md5, char *out) {
  static const char H[] = "0123456789abcdef";
  for (int i = 0; i < 16; i++) { out[2 * i] = H[md5[i] >> 4]; out[2 * i + 1] = H[md5[i] & 15]; }
  out[32] = 0;
}

// Sink: whatever stores the image. The controller's wraps the Update library; the tests keep it in memory.
//   uint32_t maxSize()                  bytes that fit in the update partition
//   bool begin(uint32_t size)
//   bool write(const uint8_t *data, size_t len)       true when every byte was written
//   uint8_t finish(const char *md5hex)  0 = complete, MD5 matches, set to boot; otherwise E_MD5 or E_IMAGE
//   void abort()                        drop what was written; the old firmware stays
// Send: send(const uint8_t *message, uint8_t length) notifies the app.
template <typename Sink>
struct Session {
  enum State : uint8_t { IDLE, RECEIVING, DONE };
  Sink &sink;
  State state = IDLE;
  uint32_t size = 0, offset = 0, index = 0, lastData = 0;
  uint16_t chunk = 0, resends = 0;
  bool resendAsked = false, dupAcked = false, strayReported = false;
  uint8_t lastError = 0;

  explicit Session(Sink &s) : sink(s) {}
  bool active() const { return state == RECEIVING; }
  bool done() const { return state == DONE; }   // OK was sent: restart into the new image

  // one write to the control characteristic. maxChunk: the biggest piece this connection carries (MTU - 5)
  template <typename Send>
  void control(const uint8_t *p, size_t n, uint16_t maxChunk, uint32_t now, Send send) {
    if (n == 0) return;
    switch (p[0]) {
      case BEGIN: {
        if (state == DONE) { report(E_STATE, send); return; }
        if (state == RECEIVING) { sink.abort(); state = IDLE; }   // a new BEGIN replaces an unfinished update
        if (n < 7) { fail(E_MESSAGE, send); return; }
        uint32_t sz = rd32(p + 1);
        uint16_t ch = rd16(p + 5);
        if (ch > maxChunk) ch = maxChunk;
        if (ch > MAX_CHUNK) ch = MAX_CHUNK;
        if (ch < MIN_CHUNK) { fail(E_MESSAGE, send); return; }
        if (sz == 0 || sz > sink.maxSize()) { fail(E_SIZE, send); return; }
        if (!sink.begin(sz)) { fail(E_BEGIN, send); return; }
        size = sz; chunk = ch; offset = index = 0; resends = 0; lastData = now;
        resendAsked = dupAcked = strayReported = false; lastError = 0;
        state = RECEIVING;
        uint8_t m[4] = { READY, (uint8_t)(ch & 0xFF), (uint8_t)(ch >> 8), WINDOW };
        send(m, 4);
        return;
      }
      case END: {
        if (state != RECEIVING) { report(E_STATE, send); return; }
        if (n < 17) { fail(E_MESSAGE, send); return; }
        if (offset != size) { fail(E_SHORT, send); return; }
        char hex[33];
        md5Hex(p + 1, hex);
        uint8_t r = sink.finish(hex);
        if (r) { fail(r, send); return; }
        state = DONE;
        uint8_t m[1] = { OK };
        send(m, 1);
        return;
      }
      case ABORT:
        if (state == DONE) return;   // too late: the new image is already set to boot
        fail(E_ABORTED, send);
        return;
      default:
        return;                      // unknown commands are left for newer firmware
    }
  }

  // one write to the data characteristic: seq u16, then the piece
  template <typename Send>
  void data(const uint8_t *p, size_t n, uint32_t now, Send send) {
    if (state != RECEIVING) {
      if (state == IDLE && !strayReported) { strayReported = true; report(E_STATE, send); }
      return;
    }
    if (n < 3) { fail(E_MESSAGE, send); return; }
    lastData = now;
    uint16_t seq = rd16(p), want = (uint16_t)index;
    if (seq != want) {
      if ((uint16_t)(want - seq) <= 0x8000) {   // a piece we already have, sent again: say where we are, once
        if (!dupAcked) { dupAcked = true; sendOffset(ACK, send); }
        return;
      }
      if (!resendAsked) {                       // a piece went missing: ask for everything from it, once per gap
        resendAsked = true;
        if (++resends > MAX_RESENDS) { fail(E_RESENDS, send); return; }
        sendOffset(RESEND, send);
      }
      return;
    }
    uint32_t len = (uint32_t)n - 2, left = size - offset, expect = left < chunk ? left : chunk;
    if (len != expect) { fail(E_MESSAGE, send); return; }
    if (!sink.write(p + 2, len)) { fail(E_WRITE, send); return; }
    offset += len; index++;
    resendAsked = dupAcked = false;
    if (offset == size || index % (WINDOW / 2) == 0) sendOffset(ACK, send);
  }

  // call often: gives up after TIMEOUT_MS with nothing from the app
  template <typename Send>
  void tick(uint32_t now, Send send) {
    if (state == RECEIVING && now - lastData > TIMEOUT_MS) fail(E_TIMEOUT, send);
  }

  // the phone went away: nobody to tell, just drop the unfinished image
  void disconnected() {
    if (state == RECEIVING) { sink.abort(); state = IDLE; lastError = E_TIMEOUT; }
    strayReported = false;
  }

 private:
  template <typename Send>
  void sendOffset(uint8_t kind, Send send) {
    uint8_t m[5] = { kind };
    wr32(m + 1, offset);
    send(m, 5);
  }
  template <typename Send>
  void report(uint8_t code, Send send) {
    uint8_t m[2] = { ERROR, code };
    send(m, 2);
  }
  template <typename Send>
  void fail(uint8_t code, Send send) {
    if (state == RECEIVING) sink.abort();
    state = IDLE; lastError = code;
    report(code, send);
  }
};

}  // namespace ota
}  // namespace zk
