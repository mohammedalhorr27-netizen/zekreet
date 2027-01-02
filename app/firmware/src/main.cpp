// Zekreet board LED controller (ESP32-S3).
// It lights the LED numbers the Zekreet app sends over Bluetooth LE. It knows nothing about holds: the app maps each
// hole to an LED number, so a new hold layout never needs new firmware.
//
// Protocol v1 (the same in src/lights.js in the app):
//   frame   = 0x01, length, checksum, 0x02, payload[length], 0x03      checksum = ~(sum of payload bytes) & 0xFF
//   payload = one command:
//     'S' flags, then per LED: index low, index high, red, green, blue   show; flags bit0 = first part (start fresh),
//                                                                        bit1 = last part (put it on the board)
//     'C'                    all off
//     'B' level              brightness 0-255 (saved)
//     'O' minutes            turn off after this many minutes with no command, 0 = never (saved)
//     'T' pattern [lo hi]    test: 0 = sweep, 1 = everything white at the power cap, 2 = one LED white
//     'I'                    asks for info; the reply (a notification) is 'i' fwMajor fwMinor countLo countHi
//                            brightness idleMinutes capAmpsTenths fwPatch features (firmware 1.1 added the last two;
//                            features bit 0 = firmware updates over Bluetooth). Older apps read only the first bytes.
// A damaged frame (bad length, checksum or end byte) is dropped.
//
// Firmware 1.1 adds updates over Bluetooth: a second service (ota.h explains the messages). Bluetooth writes for it
// wait in a queue, and loop() writes the image to the spare app slot with the Update library. The new firmware only
// boots after every byte has arrived and its MD5 matches; anything else leaves the old one running.

#include <Arduino.h>
#include <NimBLEDevice.h>
#include <FastLED.h>
#include <Preferences.h>
#include <Update.h>
#include <esp_ota_ops.h>
#include <esp_task_wdt.h>
#include "protocol.h"
#include "ota.h"

// ---- board settings: change these if the wiring differs ----
#define NUM_LEDS    368          // 11 x 18 main holes + 10 x 17 offset holes (the 2.44 x 3.66 m board)
#define DATA_PIN    16           // GPIO to the level shifter input
#define COLOR_ORDER RGB          // 12 mm WS2811 bullets are usually RGB; if red shows as green, try GRB
#define VOLTS       12
#define MAX_MA      7000         // power cap: 7 A x 12 V = 84 W, inside the 102 W supply

#define FW_MAJOR 1
#define FW_MINOR 1
#define FW_PATCH 0
#define FW_STR2(x) #x
#define FW_STR(x) FW_STR2(x)
// The app looks for this text inside a .bin file to know it is firmware for this controller, and which version.
static const char FW_ID[] = "ZKLEDFW:" FW_STR(FW_MAJOR) "." FW_STR(FW_MINOR) "." FW_STR(FW_PATCH);

static const char *DEVICE_NAME = "Zekreet LEDs";
#define SERVICE_UUID "6b5a0001-2e1f-4c7a-9d3b-5a454b524545"
#define RX_UUID      "6b5a0002-2e1f-4c7a-9d3b-5a454b524545"   // the app writes commands here
#define TX_UUID      "6b5a0003-2e1f-4c7a-9d3b-5a454b524545"   // the controller notifies replies here
#define OTA_UUID     "6b5a0010-2e1f-4c7a-9d3b-5a454b524545"   // firmware updates (ota.h)
#define OTA_CTL_UUID "6b5a0011-2e1f-4c7a-9d3b-5a454b524545"   //   commands in, answers out (notify)
#define OTA_DAT_UUID "6b5a0012-2e1f-4c7a-9d3b-5a454b524545"   //   the image, in numbered pieces
#define OTA_VER_UUID "6b5a0013-2e1f-4c7a-9d3b-5a454b524545"   //   FW_ID, read-only

static CRGB leds[NUM_LEDS];
static CRGB staging[NUM_LEDS];
static Preferences prefs;
static NimBLECharacteristic *txChar = nullptr;
static NimBLECharacteristic *otaCtl = nullptr;
static NimBLEServer *server = nullptr;
static volatile bool connected = false;
static volatile uint16_t connHandle = 0;

static uint8_t brightness = 102;      // 40 %
static uint8_t idleMinutes = 30;
static uint32_t lastCommand = 0;
static bool anyLit = false;

// ---- bytes from Bluetooth go through a ring buffer, so the LED work happens in loop(), not in the BLE task ----
static uint8_t ring[2048];
static volatile uint16_t ringHead = 0, ringTail = 0;
static portMUX_TYPE ringLock = portMUX_INITIALIZER_UNLOCKED;

static void ringPush(const uint8_t *data, size_t len) {
  portENTER_CRITICAL(&ringLock);
  for (size_t i = 0; i < len; i++) {
    uint16_t next = (ringHead + 1) % sizeof(ring);
    if (next == ringTail) break;       // full: drop the rest; the parser resyncs on the next start byte
    ring[ringHead] = data[i];
    ringHead = next;
  }
  portEXIT_CRITICAL(&ringLock);
}
static int ringPop() {
  int v = -1;
  portENTER_CRITICAL(&ringLock);
  if (ringTail != ringHead) { v = ring[ringTail]; ringTail = (ringTail + 1) % sizeof(ring); }
  portEXIT_CRITICAL(&ringLock);
  return v;
}

// ---- replies ----
static void sendFrame(const uint8_t *payload, uint8_t len) {
  if (!txChar || !connected) return;
  uint8_t buf[260];
  size_t n = zk::makeFrame(payload, len, buf);
  txChar->setValue(buf, n);
  txChar->notify();
}
static void sendInfo() {
  uint8_t p[] = { 'i', FW_MAJOR, FW_MINOR, (uint8_t)(NUM_LEDS & 0xFF), (uint8_t)(NUM_LEDS >> 8), brightness, idleMinutes,
                  (uint8_t)(MAX_MA / 100), FW_PATCH, 1 /* features: bit 0 = updates over Bluetooth */ };
  sendFrame(p, sizeof(p));
}

// ---- light patterns ----
static void showNow() {
  FastLED.show();
  anyLit = false;
  for (int i = 0; i < NUM_LEDS; i++) if (leds[i]) { anyLit = true; break; }
}
static void allOff() { fill_solid(leds, NUM_LEDS, CRGB::Black); showNow(); }

// a colour runs from LED 1 to the last one, so a dead or misplaced pixel shows at once
static void sweep(CRGB colour) {
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  for (int i = 0; i < NUM_LEDS; i++) {
    leds[i] = colour;
    if (i % 8 == 7 || i == NUM_LEDS - 1) { FastLED.show(); esp_task_wdt_reset(); }
  }
  delay(150);
  allOff();
}

// ---- firmware updates over Bluetooth (ota.h) ----
// The Update library writes the new image into the spare app slot (the partition table has two, app0 and app1). What
// boots only changes in Update.end(), after it has checked the whole image.
struct FlashSink {
  uint32_t maxSize() { const esp_partition_t *p = esp_ota_get_next_update_partition(NULL); return p ? p->size : 0; }
  bool begin(uint32_t size);
  bool write(const uint8_t *d, size_t n) { return Update.write(const_cast<uint8_t *>(d), n) == n; }
  uint8_t finish(const char *md5hex) {
    if (!Update.setMD5(md5hex)) { Update.abort(); return zk::ota::E_MD5; }
    if (Update.end()) return 0;   // not end(true): that would also accept an image that stopped short
    return Update.getError() == UPDATE_ERROR_MD5 ? zk::ota::E_MD5 : zk::ota::E_IMAGE;
  }
  void abort() { Update.abort(); }
};
static FlashSink flash;
static zk::ota::Session<FlashSink> ota(flash);
static uint32_t restartAt = 0;
static int otaLit = -1;          // LEDs in the progress bar; -1 = the board isn't showing an update

// After an update the bootloader starts the new image on trial. It only becomes the one that boots for good when this
// firmware has run for 5 s (Bluetooth up, loop going); if it crashes or hangs before that (the watchdog restarts it),
// the next start goes back to the old firmware. verifyRollbackLater() tells the Arduino core we confirm it ourselves.
extern "C" bool verifyRollbackLater() { return true; }
static bool trialDone = false;
static void confirmFirmware() {
  trialDone = true;
  esp_ota_img_states_t st;
  if (esp_ota_get_state_partition(esp_ota_get_running_partition(), &st) == ESP_OK && st == ESP_OTA_IMG_PENDING_VERIFY)
    esp_ota_mark_app_valid_cancel_rollback();
}
bool FlashSink::begin(uint32_t size) {
  if (!trialDone) confirmFirmware();   // it works well enough to take an update, so keep it
  return Update.begin(size);
}

// Bluetooth writes for the update service wait here, in order, until loop() handles them (flash writes take time,
// and the Bluetooth task must not wait for them)
struct OtaPacket { uint8_t kind; uint16_t len; uint8_t d[2 + zk::ota::MAX_CHUNK + 4]; };   // kind 0 control, 1 data
static const uint8_t OTA_SLOTS = 24;   // more than the 16-piece window, so it only fills if the app ignores it
static OtaPacket otaQ[OTA_SLOTS];
static volatile uint8_t otaHead = 0, otaTail = 0;
static volatile bool otaGone = false;
static portMUX_TYPE otaLock = portMUX_INITIALIZER_UNLOCKED;

static void otaPush(uint8_t kind, const uint8_t *d, size_t n) {
  if (n > sizeof(otaQ[0].d)) n = sizeof(otaQ[0].d);   // too long: kept cut short, so the length check refuses it
  portENTER_CRITICAL(&otaLock);
  uint8_t next = (otaHead + 1) % OTA_SLOTS;
  if (next != otaTail) {                // full: dropped; the next piece shows the gap and the app sends it again
    OtaPacket &pk = otaQ[otaHead];
    pk.kind = kind; pk.len = (uint16_t)n; memcpy(pk.d, d, n);
    otaHead = next;
  }
  portEXIT_CRITICAL(&otaLock);
}
static bool otaPop(OtaPacket &out) {
  bool got = false;
  portENTER_CRITICAL(&otaLock);
  if (otaTail != otaHead) { out = otaQ[otaTail]; otaTail = (otaTail + 1) % OTA_SLOTS; got = true; }
  portEXIT_CRITICAL(&otaLock);
  return got;
}
static void otaSend(const uint8_t *m, uint8_t n) {
  if (otaCtl && connected) otaCtl->notify(m, n);
}
// the biggest piece one write carries on this connection: MTU - 3 (ATT header) - 2 (piece number)
static uint16_t otaMaxChunk() {
  uint16_t mtu = (server && connected) ? server->getPeerMTU(connHandle) : 23;
  return mtu > 23 ? mtu - 5 : 18;
}

// the board shows the update: a dim blue bar grows along the LEDs in wiring order (left to right across the board)
static void otaShow() {
  int lit = (int)((uint64_t)ota.offset * NUM_LEDS / ota.size);
  if (lit == otaLit) return;
  if (otaLit < 0) FastLED.setBrightness(255);   // fixed dim colours, whatever the brightness setting
  otaLit = lit;
  for (int i = 0; i < NUM_LEDS; i++) leds[i] = i < lit ? CRGB(0, 0, 40) : CRGB::Black;
  if (lit < NUM_LEDS) leds[lit] = CRGB(0, 0, 120);
  FastLED.show();
}
// the update stopped without a new image: back to normal, lights off until the app sends what to show
static void otaStop() {
  if (otaLit < 0) return;
  otaLit = -1;
  FastLED.setBrightness(brightness);
  allOff();
  lastCommand = millis();
}
static void otaLoop() {
  if (otaGone) {                      // the phone disconnected: drop what is queued and any unfinished image
    otaGone = false;
    portENTER_CRITICAL(&otaLock); otaTail = otaHead; portEXIT_CRITICAL(&otaLock);
    ota.disconnected();
  }
  static OtaPacket pk;
  for (int k = 0; k < OTA_SLOTS && otaPop(pk); k++) {
    if (pk.kind == 0) {
      bool was = ota.active();
      ota.control(pk.d, pk.len, otaMaxChunk(), millis(), otaSend);
      if (ota.active() && !was && server && connected) server->updateConnParams(connHandle, 12, 24, 0, 400);   // 15-30 ms
    } else {
      ota.data(pk.d, pk.len, millis(), otaSend);
    }
    esp_task_wdt_reset();
  }
  ota.tick(millis(), otaSend);
  if (ota.active()) otaShow();
  else if (ota.done()) {               // OK went out: show dim green, then restart into the new firmware
    if (!restartAt) { restartAt = millis() + 1500; fill_solid(leds, NUM_LEDS, CRGB(0, 40, 0)); FastLED.show(); }
    else if ((int32_t)(millis() - restartAt) >= 0) {
      if (server && connected) server->disconnect(connHandle);   // so the phone notices now, not after a timeout
      delay(300);
      ESP.restart();
    }
  } else otaStop();
}

// ---- commands ----
static void handle(const uint8_t *p, uint8_t len) {
  if (len == 0) return;
  if ((ota.active() || ota.done()) && p[0] != 'I') return;   // the board is showing an update: light commands wait
  lastCommand = millis();
  switch (p[0]) {
    case 'S':
      if (zk::applyShow(p, len, staging, NUM_LEDS)) { memcpy(leds, staging, sizeof(leds)); showNow(); }
      break;
    case 'C':
      fill_solid(staging, NUM_LEDS, CRGB::Black);
      allOff();
      break;
    case 'B':
      if (len < 2) return;
      brightness = p[1];
      FastLED.setBrightness(brightness);
      prefs.putUChar("bright", brightness);
      showNow();
      break;
    case 'O':
      if (len < 2) return;
      idleMinutes = p[1];
      prefs.putUChar("idle", idleMinutes);
      break;
    case 'T':
      if (len < 2) return;
      if (p[1] == 0) sweep(CRGB(0, 255, 60));
      else if (p[1] == 1) { fill_solid(leds, NUM_LEDS, CRGB::White); showNow(); }   // the power cap keeps this safe
      else if (p[1] == 2 && len >= 4) {
        uint16_t idx = p[2] | (p[3] << 8);
        fill_solid(leds, NUM_LEDS, CRGB::Black);
        if (idx < NUM_LEDS) leds[idx] = CRGB::White;
        showNow();
      }
      break;
    case 'I':
      sendInfo();
      break;
  }
}

// ---- frame parser (protocol.h) ----
static zk::FrameParser parser;
static uint32_t lastByte = 0;
static void feed(uint8_t b) { parser.feed(b, handle); lastByte = millis(); }

// ---- Bluetooth ----
class ServerCallbacks : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *s, ble_gap_conn_desc *desc) override { connHandle = desc->conn_handle; connected = true; }
  void onDisconnect(NimBLEServer *s, ble_gap_conn_desc *desc) override {
    connected = false; parser.reset(); otaGone = true; NimBLEDevice::startAdvertising();
  }
};
class RxCallbacks : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *c) override {
    NimBLEAttValue v = c->getValue();
    ringPush(v.data(), v.length());
  }
};
class OtaCallbacks : public NimBLECharacteristicCallbacks {
 public:
  explicit OtaCallbacks(uint8_t kind) : kind(kind) {}
  void onWrite(NimBLECharacteristic *c) override {
    NimBLEAttValue v = c->getValue();
    otaPush(kind, v.data(), v.length());
  }
 private:
  uint8_t kind;   // 0 control, 1 data
};

void setup() {
  prefs.begin("zekreet", false);
  brightness = prefs.getUChar("bright", 102);
  idleMinutes = prefs.getUChar("idle", 30);

  FastLED.addLeds<WS2811, DATA_PIN, COLOR_ORDER>(leds, NUM_LEDS);
  FastLED.setMaxPowerInVoltsAndMilliamps(VOLTS, MAX_MA);
  FastLED.setBrightness(brightness);
  allOff();

  esp_task_wdt_init(8, true);   // restart if the loop ever stalls for 8 s
  esp_task_wdt_add(NULL);

  sweep(CRGB(0, 255, 60));      // start-up check

  NimBLEDevice::init(DEVICE_NAME);
  NimBLEDevice::setMTU(247);
  server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  NimBLEService *svc = server->createService(SERVICE_UUID);
  NimBLECharacteristic *rx = svc->createCharacteristic(RX_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  rx->setCallbacks(new RxCallbacks());
  txChar = svc->createCharacteristic(TX_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  svc->start();
  NimBLEService *up = server->createService(OTA_UUID);   // firmware updates (ota.h)
  otaCtl = up->createCharacteristic(OTA_CTL_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::NOTIFY);
  otaCtl->setCallbacks(new OtaCallbacks(0));
  NimBLECharacteristic *dat = up->createCharacteristic(OTA_DAT_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  dat->setCallbacks(new OtaCallbacks(1));
  NimBLECharacteristic *ver = up->createCharacteristic(OTA_VER_UUID, NIMBLE_PROPERTY::READ);
  ver->setValue((const uint8_t *)FW_ID, sizeof(FW_ID) - 1);
  up->start();
  NimBLEAdvertising *adv = NimBLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  adv->setScanResponse(true);
  adv->start();
  lastCommand = millis();
}

void loop() {
  esp_task_wdt_reset();
  int b, n = 0;
  while ((b = ringPop()) >= 0 && n++ < 1024) feed((uint8_t)b);
  if (parser.busy() && millis() - lastByte > 50) parser.flush(handle);   // a cut-off frame: resync on what followed
  otaLoop();
  if (!trialDone && millis() > 5000) confirmFirmware();   // a new image has run 5 s: keep it
  if (otaLit < 0 && anyLit && idleMinutes && millis() - lastCommand > (uint32_t)idleMinutes * 60000UL) allOff();
  delay(2);
}
