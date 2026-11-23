// Zekreet Laser controller (classic ESP32, e.g. NodeMCU-32S / ESP32 DevKit V1).
// It replaces the LED controller: the same Bluetooth service and frames (protocol.h), so the Zekreet app drives it
// like the board lights, plus the laser commands in laser.h (roles, board angle, calibration, tuning).
//
// Hardware (the build guide has the full wiring):
//   MCP4922 DAC on VSPI: SCK GPIO18 -> pin 4, MOSI GPIO23 -> pin 5, CS GPIO5 -> pin 3, LDAC GPIO19 -> pin 8.
//     The DAC runs on 3.3 V (VDD, both VREF, and SHDN pin 9 to 3.3 V), so the ESP32's 3.3 V signals are in spec.
//   TL072 turns 0-3.3 V into the galvo drivers' -5..+5 V.
//   Laser TTL from GPIO4 through 330 ohm, 10 k to ground (off while the ESP32 starts or resets).
//   GPIO25 drives the charge pump of the hardware cut-off: the laser can only switch on while this pin keeps toggling,
//   and only the output loop toggles it, point by point. If the firmware stops, crashes, or stops moving the beam
//   through a flash write, the pump stops and the hardware holds the laser off within about 15 ms (470 nF hold capacitor).
//
// Safety in the firmware:
//   - the beam only draws shapes that keep moving (frameMoves() is checked before a frame goes out)
//   - points outside the hole grid plus 150 mm are drawn dark, so a calibration can't send light past the board
//   - nothing is drawn for an angle that isn't calibrated
//   - laser off after the idle time with no command (15 min unless the app says otherwise)
//   - before every flash write the output stops and the laser goes off; during a firmware update nothing is drawn
//   - a task watchdog restarts the controller if the output loop or the command loop hangs

#include <Arduino.h>
#include <SPI.h>
#include <NimBLEDevice.h>
#include <Preferences.h>
#include <Update.h>
#include <esp_ota_ops.h>
#include <esp_task_wdt.h>
#include "protocol.h"
#include "ota.h"
#include "laser.h"

// ---- pins ----
#define PIN_SCK   18
#define PIN_MOSI  23
#define PIN_CS    5
#define PIN_LDAC  19
#define PIN_LASER 4
#define PIN_PUMP  25
#define PIN_LED   2      // the board's blue LED: on while the laser may be lit

#define FW_STR2(x) #x
#define FW_STR(x) FW_STR2(x)
// The app finds this text inside a .bin to know it is laser firmware, and its version.
static const char FW_ID[] = "ZKLASER:" FW_STR(LASER_FW_MAJOR) "." FW_STR(LASER_FW_MINOR) "." FW_STR(LASER_FW_PATCH);

static const char *DEVICE_NAME = "Zekreet Laser";
#define SERVICE_UUID "6b5a0001-2e1f-4c7a-9d3b-5a454b524545"
#define RX_UUID      "6b5a0002-2e1f-4c7a-9d3b-5a454b524545"
#define TX_UUID      "6b5a0003-2e1f-4c7a-9d3b-5a454b524545"
#define OTA_UUID     "6b5a0010-2e1f-4c7a-9d3b-5a454b524545"
#define OTA_CTL_UUID "6b5a0011-2e1f-4c7a-9d3b-5a454b524545"
#define OTA_DAT_UUID "6b5a0012-2e1f-4c7a-9d3b-5a454b524545"
#define OTA_VER_UUID "6b5a0013-2e1f-4c7a-9d3b-5a454b524545"

static zk::Laser L;
static Preferences prefs;
static NimBLECharacteristic *txChar = nullptr, *otaCtl = nullptr;
static NimBLEServer *server = nullptr;
static volatile bool connected = false;
static volatile uint16_t connHandle = 0;
static volatile bool phoneGone = false;   // set by Bluetooth, handled in the command loop
static uint32_t lastCommand = 0;

// ---- the output loop (core 1) and its two frames ----
// The command loop builds the next frame into the spare buffer and hands it over; the output loop swaps at the end
// of a pass, so a frame is never drawn half old, half new.
static zk::FrameBuilder fbA, fbB;
static zk::FrameBuilder *volatile showing = &fbA;   // drawn by the output loop
static zk::FrameBuilder *volatile ready = nullptr;  // waiting to be drawn
static volatile bool pauseReq = false, paused = false;
static volatile uint16_t pps = 20000;
static volatile uint16_t beamU = 2048, beamV = 2048;
static SPIClass vspi(VSPI);

static inline void galvoWrite(uint16_t u, uint16_t v) {
  // MCP4922: bit15 channel (0 = A = X, 1 = B = Y), bit14 VREF unbuffered, bit13 gain 1x, bit12 output on
  digitalWrite(PIN_CS, LOW); vspi.transfer16(0x3000 | (u & 0x0FFF)); digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_CS, LOW); vspi.transfer16(0xB000 | (v & 0x0FFF)); digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_LDAC, LOW); digitalWrite(PIN_LDAC, HIGH);   // both outputs change together
}
static inline void laserOff() { digitalWrite(PIN_LASER, LOW); digitalWrite(PIN_LED, LOW); }

static void outputTask(void *) {
  esp_task_wdt_add(NULL);
  bool pump = false;
  for (;;) {
    esp_task_wdt_reset();
    if (pauseReq) {                       // flash write, update, idle: dark and still
      laserOff(); paused = true;
      vTaskDelay(2);
      continue;
    }
    paused = false;
    if (ready) { showing = ready; ready = nullptr; }
    zk::FrameBuilder *f = showing;
    int n = f->n;
    if (n == 0) { laserOff(); vTaskDelay(2); continue; }
    uint32_t period = 1000000UL / pps;
    int64_t next = esp_timer_get_time();
    digitalWrite(PIN_LED, HIGH);
    for (int i = 0; i < n && !pauseReq; i++) {
      const zk::BeamPt &p = f->pts[i];
      galvoWrite(p.u, p.v);
      digitalWrite(PIN_LASER, p.on ? HIGH : LOW);
      pump = !pump; digitalWrite(PIN_PUMP, pump);
      next += period;
      while (esp_timer_get_time() < next) { }
    }
    beamU = f->pts[n - 1].u; beamV = f->pts[n - 1].v;
    laserOff();                           // between passes the laser is off for an instant; harmless, and safe
  }
}

// Stop the beam before anything that stalls the CPU (flash writes) and wait until the laser is off.
static void quiet(bool on) {
  if (!on) { pauseReq = false; return; }
  pauseReq = true;
  for (int i = 0; i < 50 && !paused; i++) delay(1);
}

// ---- saving ----
static void saveSettings() {
  quiet(true);
  prefs.putUChar("bright", L.brightness);
  prefs.putUChar("idle", L.idleMinutes);
  prefs.putUChar("angle", L.angle);
  quiet(false);
}
static void saveCal() {
  quiet(true);
  prefs.putUChar("calmask", L.calMask);
  prefs.putBytes("cal", L.cal, sizeof(L.cal));
  quiet(false);
}
static void saveTune() {
  quiet(true);
  prefs.putBytes("tune", &L.tune, sizeof(L.tune));
  quiet(false);
}
static void loadAll() {
  L.brightness = prefs.getUChar("bright", 102);
  L.idleMinutes = prefs.getUChar("idle", 15);
  L.angle = prefs.getUChar("angle", 20);
  L.calMask = prefs.getUChar("calmask", 0);
  if (prefs.getBytesLength("cal") == sizeof(L.cal)) prefs.getBytes("cal", L.cal, sizeof(L.cal));
  else L.calMask = 0;
  zk::Tune t;
  if (prefs.getBytesLength("tune") == sizeof(t)) {
    prefs.getBytes("tune", &t, sizeof(t));
    // take each saved value only if it is still inside the limits
    uint16_t v[8] = { t.pps, t.radius, t.spacing, t.jumpStep, t.settle, t.corner, t.shift, t.maxPoints };
    for (int i = 0; i < 8; i++) L.setTune((uint8_t)i, v[i]);
  }
  L.loadMap();
}

// ---- replies ----
// A frame longer than one packet (the 46-byte calibration reply on a phone that kept the 23-byte MTU) goes out in
// several notifications; the app collects bytes until the frame is whole (lights.js lightsReply).
static void sendFrame(const uint8_t *payload, uint8_t len) {
  if (!txChar || !connected) return;
  uint8_t buf[260];
  size_t n = zk::makeFrame(payload, len, buf);
  uint16_t mtu = server ? server->getPeerMTU(connHandle) : 23;
  size_t part = mtu > 23 ? mtu - 3 : 20;
  for (size_t i = 0; i < n; i += part) {
    txChar->setValue(buf + i, n - i < part ? n - i : part);
    txChar->notify();
  }
}

// ---- firmware updates over Bluetooth (ota.h, the same as the LED controller) ----
struct FlashSink {
  uint32_t maxSize() { const esp_partition_t *p = esp_ota_get_next_update_partition(NULL); return p ? p->size : 0; }
  bool begin(uint32_t size);
  bool write(const uint8_t *d, size_t n) { return Update.write(const_cast<uint8_t *>(d), n) == n; }
  uint8_t finish(const char *md5hex) {
    if (!Update.setMD5(md5hex)) { Update.abort(); return zk::ota::E_MD5; }
    if (Update.end()) return 0;
    return Update.getError() == UPDATE_ERROR_MD5 ? zk::ota::E_MD5 : zk::ota::E_IMAGE;
  }
  void abort() { Update.abort(); }
};
static FlashSink flash;
static zk::ota::Session<FlashSink> ota(flash);
static uint32_t restartAt = 0;
extern "C" bool verifyRollbackLater() { return true; }
static bool trialDone = false;
static void confirmFirmware() {
  trialDone = true;
  esp_ota_img_states_t st;
  if (esp_ota_get_state_partition(esp_ota_get_running_partition(), &st) == ESP_OK && st == ESP_OTA_IMG_PENDING_VERIFY)
    esp_ota_mark_app_valid_cancel_rollback();
}
bool FlashSink::begin(uint32_t size) {
  if (!trialDone) confirmFirmware();
  quiet(true);                       // dark for the whole update; the output loop stays paused until restart or abort
  return Update.begin(size);
}
struct OtaPacket { uint8_t kind; uint16_t len; uint8_t d[2 + zk::ota::MAX_CHUNK + 4]; };
static const uint8_t OTA_SLOTS = 24;
static OtaPacket otaQ[OTA_SLOTS];
static volatile uint8_t otaHead = 0, otaTail = 0;
static volatile bool otaGone = false;
static portMUX_TYPE otaLock = portMUX_INITIALIZER_UNLOCKED;
static void otaPush(uint8_t kind, const uint8_t *d, size_t n) {
  if (n > sizeof(otaQ[0].d)) n = sizeof(otaQ[0].d);
  portENTER_CRITICAL(&otaLock);
  uint8_t next = (otaHead + 1) % OTA_SLOTS;
  if (next != otaTail) { OtaPacket &pk = otaQ[otaHead]; pk.kind = kind; pk.len = (uint16_t)n; memcpy(pk.d, d, n); otaHead = next; }
  portEXIT_CRITICAL(&otaLock);
}
static bool otaPop(OtaPacket &out) {
  bool got = false;
  portENTER_CRITICAL(&otaLock);
  if (otaTail != otaHead) { out = otaQ[otaTail]; otaTail = (otaTail + 1) % OTA_SLOTS; got = true; }
  portEXIT_CRITICAL(&otaLock);
  return got;
}
static void otaSend(const uint8_t *m, uint8_t n) { if (otaCtl && connected) otaCtl->notify(m, n); }
static uint16_t otaMaxChunk() {
  uint16_t mtu = (server && connected) ? server->getPeerMTU(connHandle) : 23;
  return mtu > 23 ? mtu - 5 : 18;
}
static bool otaWasActive = false;
static void otaLoop() {
  if (otaGone) {
    otaGone = false;
    portENTER_CRITICAL(&otaLock); otaTail = otaHead; portEXIT_CRITICAL(&otaLock);
    ota.disconnected();
  }
  static OtaPacket pk;
  for (int k = 0; k < OTA_SLOTS && otaPop(pk); k++) {
    if (pk.kind == 0) {
      bool was = ota.active();
      ota.control(pk.d, pk.len, otaMaxChunk(), millis(), otaSend);
      if (ota.active() && !was && server && connected) server->updateConnParams(connHandle, 12, 24, 0, 400);
    } else ota.data(pk.d, pk.len, millis(), otaSend);
    esp_task_wdt_reset();
  }
  ota.tick(millis(), otaSend);
  bool active = ota.active() || ota.done();
  if (ota.done()) {
    if (!restartAt) restartAt = millis() + 1500;
    else if ((int32_t)(millis() - restartAt) >= 0) {
      if (server && connected) server->disconnect(connHandle);
      delay(300);
      ESP.restart();
    }
  } else if (otaWasActive && !active) {
    quiet(false);                    // the update stopped: back to drawing
    L.dirty = true;
  }
  otaWasActive = active;
}

// ---- commands ----
static void reply(const uint8_t *p, uint8_t n) { sendFrame(p, n); }
static void handle(const uint8_t *p, uint8_t len) {
  if (!len) return;
  if ((ota.active() || ota.done()) && p[0] != 'I') return;
  lastCommand = millis();
  L.handle(p, len, millis(), reply);
}
static zk::FrameParser parser;
static uint32_t lastByte = 0;

// ---- Bluetooth: bytes go through a ring buffer to the command loop ----
static uint8_t ring[2048];
static volatile uint16_t ringHead = 0, ringTail = 0;
static portMUX_TYPE ringLock = portMUX_INITIALIZER_UNLOCKED;
static void ringPush(const uint8_t *data, size_t len) {
  portENTER_CRITICAL(&ringLock);
  for (size_t i = 0; i < len; i++) {
    uint16_t next = (ringHead + 1) % sizeof(ring);
    if (next == ringTail) break;
    ring[ringHead] = data[i]; ringHead = next;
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
class ServerCallbacks : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *, ble_gap_conn_desc *desc) override { connHandle = desc->conn_handle; connected = true; }
  void onDisconnect(NimBLEServer *, ble_gap_conn_desc *) override {
    connected = false; parser.reset(); otaGone = true; phoneGone = true; NimBLEDevice::startAdvertising();
  }
};
class RxCallbacks : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *c) override { NimBLEAttValue v = c->getValue(); ringPush(v.data(), v.length()); }
};
class OtaCallbacks : public NimBLECharacteristicCallbacks {
 public:
  explicit OtaCallbacks(uint8_t k) : kind(k) {}
  void onWrite(NimBLECharacteristic *c) override { NimBLEAttValue v = c->getValue(); otaPush(kind, v.data(), v.length()); }
 private:
  uint8_t kind;
};

// ---- the command loop (core 0) ----
static uint32_t lastBuild = 0, lastPage = 0;
static int page = 0;
static bool idleOff = false;

// Builds the next frame. Only while the last one has been picked up (`ready` empty): then `showing` can't change
// under us, and the spare buffer is free. Returns false to try again on the next loop.
static bool rebuild(uint32_t now) {
  if (ready && !pauseReq) return false;
  ready = nullptr;
  zk::FrameBuilder *spare = (showing == &fbA) ? &fbB : &fbA;
  zk::Pt at{ (float)beamU, (float)beamV };
  if (idleOff) spare->n = 0;
  else if (L.mode == zk::M_CAL) {
    bool blink = (now / 300) % 2;
    spare->buildCal(L.calPts, L.calSel, blink, L.tune, at);
  } else {
    int n; const zk::Item *it = L.current(n, now);
    int pages = (n + zk::MAX_ITEMS - 1) / zk::MAX_ITEMS;
    if (pages > 1) { page %= pages; it += page * zk::MAX_ITEMS; n = n - page * zk::MAX_ITEMS; }
    spare->build(L.map, it, n, L.tune, at);
  }
  // last check before the beam sees it: never a lit point that stands still
  if (spare->n && !zk::frameMoves(spare->pts, spare->n, 4)) spare->n = 0;
  pps = L.tune.pps;
  ready = spare;
  lastBuild = now;
  return true;
}

static void commandTask(void *) {
  esp_task_wdt_add(NULL);
  for (;;) {
    esp_task_wdt_reset();
    uint32_t now = millis();
    int b, k = 0;
    while ((b = ringPop()) >= 0 && k++ < 1024) { parser.feed((uint8_t)b, handle); lastByte = now; }
    if (parser.busy() && now - lastByte > 50) parser.flush(handle);
    otaLoop();
    if (phoneGone) { phoneGone = false; L.disconnected(); }
    if (!trialDone && now > 5000) confirmFirmware();

    if (L.saveSettings) { L.saveSettings = false; saveSettings(); }
    if (L.saveCal) { L.saveCal = false; saveCal(); }
    if (L.saveTune) { L.saveTune = false; saveTune(); }

    bool idle = L.idleMinutes && now - lastCommand > (uint32_t)L.idleMinutes * 60000UL;
    if (idle != idleOff) { idleOff = idle; L.dirty = true; }
    int n; L.current(n, now);   // ends a test when its time is up (sets dirty)
    if (n > zk::MAX_ITEMS && now - lastPage > 700) { page++; lastPage = now; L.dirty = true; }
    if (L.mode == zk::M_CAL && now - lastBuild > 300) L.dirty = true;   // the selected cross flashes
    if (L.dirty && !ota.active() && !ota.done() && rebuild(now)) L.dirty = false;
    vTaskDelay(pdMS_TO_TICKS(5));
  }
}

void setup() {
  pinMode(PIN_LASER, OUTPUT); digitalWrite(PIN_LASER, LOW);   // first thing: laser off
  pinMode(PIN_PUMP, OUTPUT); digitalWrite(PIN_PUMP, LOW);
  pinMode(PIN_LED, OUTPUT); digitalWrite(PIN_LED, LOW);
  pinMode(PIN_CS, OUTPUT); digitalWrite(PIN_CS, HIGH);
  pinMode(PIN_LDAC, OUTPUT); digitalWrite(PIN_LDAC, HIGH);
  vspi.begin(PIN_SCK, -1, PIN_MOSI, -1);
  vspi.beginTransaction(SPISettings(20000000, MSBFIRST, SPI_MODE0));
  galvoWrite(2048, 2048);

  prefs.begin("zklaser", false);
  loadAll();

  esp_task_wdt_init(8, true);

  NimBLEDevice::init(DEVICE_NAME);
  NimBLEDevice::setMTU(247);
  server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  NimBLEService *svc = server->createService(SERVICE_UUID);
  NimBLECharacteristic *rx = svc->createCharacteristic(RX_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  rx->setCallbacks(new RxCallbacks());
  txChar = svc->createCharacteristic(TX_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  svc->start();
  NimBLEService *up = server->createService(OTA_UUID);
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

  // nothing is lit at start: the beam waits for the app
  xTaskCreatePinnedToCore(outputTask, "beam", 4096, nullptr, configMAX_PRIORITIES - 2, nullptr, 1);
  xTaskCreatePinnedToCore(commandTask, "cmd", 8192, nullptr, 3, nullptr, 0);
}

void loop() { vTaskDelete(NULL); }   // the work runs in the two tasks above
