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
//                            brightness idleMinutes capAmpsTenths
// A damaged frame (bad length, checksum or end byte) is dropped.

#include <Arduino.h>
#include <NimBLEDevice.h>
#include <FastLED.h>
#include <Preferences.h>
#include <esp_task_wdt.h>
#include "protocol.h"

// ---- board settings: change these if the wiring differs ----
#define NUM_LEDS    463          // 13 x 19 main holes + 12 x 18 offset holes
#define DATA_PIN    16           // GPIO to the level shifter input
#define COLOR_ORDER RGB          // 12 mm WS2811 bullets are usually RGB; if red shows as green, try GRB
#define VOLTS       12
#define MAX_MA      7000         // power cap: 7 A x 12 V = 84 W, inside the 102 W supply

#define FW_MAJOR 1
#define FW_MINOR 0

static const char *DEVICE_NAME = "Zekreet LEDs";
#define SERVICE_UUID "6b5a0001-2e1f-4c7a-9d3b-5a454b524545"
#define RX_UUID      "6b5a0002-2e1f-4c7a-9d3b-5a454b524545"   // the app writes commands here
#define TX_UUID      "6b5a0003-2e1f-4c7a-9d3b-5a454b524545"   // the controller notifies replies here

static CRGB leds[NUM_LEDS];
static CRGB staging[NUM_LEDS];
static Preferences prefs;
static NimBLECharacteristic *txChar = nullptr;
static volatile bool connected = false;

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
                  (uint8_t)(MAX_MA / 100) };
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

// ---- commands ----
static void handle(const uint8_t *p, uint8_t len) {
  if (len == 0) return;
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
  void onConnect(NimBLEServer *s) override { connected = true; }
  void onDisconnect(NimBLEServer *s) override { connected = false; parser.reset(); NimBLEDevice::startAdvertising(); }
};
class RxCallbacks : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *c) override {
    NimBLEAttValue v = c->getValue();
    ringPush(v.data(), v.length());
  }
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
  NimBLEServer *server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  NimBLEService *svc = server->createService(SERVICE_UUID);
  NimBLECharacteristic *rx = svc->createCharacteristic(RX_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  rx->setCallbacks(new RxCallbacks());
  txChar = svc->createCharacteristic(TX_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  svc->start();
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
  if (anyLit && idleMinutes && millis() - lastCommand > (uint32_t)idleMinutes * 60000UL) allOff();
  delay(2);
}
