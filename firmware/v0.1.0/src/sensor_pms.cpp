/*
 * sensor_pms.cpp - PMS5003 laser dust sensor (PM1.0 / PM2.5 / PM10).
 *
 * How it works (plain language):
 *  The PMS5003 has a tiny fan and laser. About once a second it sends a
 *  32-byte "frame" over the serial wire. Every frame starts with the two
 *  bytes 0x42 0x4D ("BM") and ends with a checksum (the sum of all the
 *  other bytes). We collect bytes one at a time; if the checksum matches,
 *  we trust the numbers. Anything else (for example the ESP32's own boot
 *  text that leaks onto this wire at power-on) is simply ignored.
 *
 *  Frame layout (Plantower PMS5003 datasheet v2.3):
 *   [0]0x42 [1]0x4D [2..3]length=28 [4..9] PM1/2.5/10 "CF=1"
 *   [10..15] PM1/2.5/10 "atmospheric"  <- we use these
 *   [16..27] particle counts  [28..29] reserved  [30..31] checksum
 *
 */
#include "sensor_pms.h"
#include "config.h"
#include "readings.h"

static uint8_t  sBuf[32];
static int      sPos = 0;
static uint32_t sStartMs = 0;
static uint32_t sLastFrameMs = 0;

// ~1 minute rolling average of PM2.5 (frames arrive every ~1-2 s)
static const int AVG_N = 40;
static float sAvgBuf[AVG_N];
static int sAvgCount = 0, sAvgHead = 0;

// for smoke-spike detection: PM2.5 from about 2 minutes ago
static float sOldPm25 = -1;
static uint32_t sOldPm25Ms = 0;

void pmsBegin() {
  // UART1 on the PMS pins (UART0 / "Serial" is the XIAO's USB port)
  Serial1.begin(9600, SERIAL_8N1, PIN_PMS_RX, PIN_PMS_TX);
  sStartMs = millis();
}

static uint16_t word16(int i) { return (uint16_t)(sBuf[i] << 8) | sBuf[i + 1]; }

static void handleFrame() {
  uint32_t now = millis();
  Readings& r = gReadings;
  r.pm1  = word16(10);
  r.pm25 = word16(12);
  r.pm10 = word16(14);
  r.pmsFrames++;
  sLastFrameMs = now;

  // rolling average
  sAvgBuf[sAvgHead] = r.pm25;
  sAvgHead = (sAvgHead + 1) % AVG_N;
  if (sAvgCount < AVG_N) sAvgCount++;
  float sum = 0;
  for (int i = 0; i < sAvgCount; i++) sum += sAvgBuf[i];
  r.pm25Avg = sum / sAvgCount;

  // smoke spike: compare with the value ~SMOKE_WINDOW_MS ago
  if (sOldPm25 < 0 || now - sOldPm25Ms >= SMOKE_WINDOW_MS) {
    sOldPm25 = r.pm25Avg;
    sOldPm25Ms = now;
  }
  r.smokeSpike = r.pmsWarm && (r.pm25Avg - sOldPm25) >= SMOKE_JUMP_UGM3;
}

void pmsLoop() {
  // read every byte that is waiting; never wait for more
  while (Serial1.available()) {
    uint8_t b = (uint8_t)Serial1.read();
    if (sPos == 0 && b != 0x42) continue;              // hunt for start byte 1
    if (sPos == 1 && b != 0x4D) { sPos = (b == 0x42) ? 1 : 0; continue; }
    sBuf[sPos++] = b;
    if (sPos == 4 && word16(2) != 28) { sPos = 0; continue; }  // wrong length
    if (sPos == 32) {
      sPos = 0;
      uint16_t sum = 0;
      for (int i = 0; i < 30; i++) sum += sBuf[i];
      if (sum == word16(30)) handleFrame();
      else gReadings.pmsBadFrames++;
    }
  }
  uint32_t now = millis();
  gReadings.pmsOk = sLastFrameMs != 0 && (now - sLastFrameMs) < PMS_TIMEOUT_MS;
  gReadings.pmsWarm = (now - sStartMs) > PMS_WARMUP_MS;
  if (!gReadings.pmsOk) gReadings.smokeSpike = false;
}

uint32_t pmsMsSinceFrame() { return sLastFrameMs ? millis() - sLastFrameMs : 0xFFFFFFFF; }
