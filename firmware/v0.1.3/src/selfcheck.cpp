/*
 * selfcheck.cpp - boot self-check.
 *
 * What it does (plain language), in this order:
 *  1. Shows red/green/blue/white bars for 2 s (you check the screen).
 *  2. Scans the I2C bus: who answers? Expect 0x38 (touch) and 0x77 (BME680).
 *  3. Checks the BME680 started, and the touch chip's ID.
 *  4. Waits up to 6 s for a valid frame from the PMS5003 dust sensor.
 *  5. Reads the MiCS5524 voltage (0 V = not plugged in).
 *  6. Gives one short beep (you listen for it).
 *  7. Checks WHY the board last restarted: "brownout" means the supply
 *     voltage dipped -> try a shorter USB-C cable or another charger
 *     (this is open risk X3 on the PCB).
 *  Then it shows the list and waits for a tap (or 20 s).
 *
 */
#include "selfcheck.h"
#include "config.h"
#include "readings.h"
#include "display_ui.h"
#include "touch_ft6336.h"
#include "sensor_pms.h"
#include "sensor_mics.h"
#include "sensor_bme.h"
#include "buzzer.h"
#include <Wire.h>
#include <WiFi.h>
#include <esp_system.h>

static CheckItem sItems[MAX_CHECKS];
static int sCount = 0;
static String sI2c;

static void add(const char* name, CheckStatus st, const char* fmt, ...) {
  if (sCount >= MAX_CHECKS) return;
  CheckItem& it = sItems[sCount++];
  strlcpy(it.name, name, sizeof it.name);
  va_list ap; va_start(ap, fmt);
  vsnprintf(it.detail, sizeof it.detail, fmt, ap);
  va_end(ap);
  it.status = st;
}

String i2cScanText() {
  String s;
  for (uint8_t a = 0x08; a < 0x78; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      char b[6]; snprintf(b, sizeof b, "0x%02X", a);
      if (s.length()) s += " ";
      s += b;
    }
  }
  return s.length() ? s : String("nothing");
}

static const char* resetReasonText(esp_reset_reason_t r) {
  switch (r) {
    case ESP_RST_POWERON: return "power switched on";
    case ESP_RST_SW: return "restart by software";
    case ESP_RST_PANIC: return "CRASH (software error)";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "watchdog (froze)";
    case ESP_RST_BROWNOUT: return "BROWNOUT: supply dipped";
    case ESP_RST_DEEPSLEEP: return "woke from sleep";
    default: return "other";
  }
}

void selfCheckRun(bool waitForUser) {
  sCount = 0;
  Readings& r = gReadings;

  // 1. screen
  uiColorBars();
  delay(2000);
  add("Screen", CHK_INFO, "bars were RED GREEN BLUE WHITE?");
  if (!uiHasSprite()) add("Memory", CHK_WARN, "no PSRAM sprite: screen may flicker");

  // 2. I2C scan
  uiMessage("Self-check", "Looking for sensors...");
  sI2c = i2cScanText();
  bool has38 = sI2c.indexOf("0x38") >= 0, hasBme = sI2c.indexOf("0x77") >= 0 || sI2c.indexOf("0x76") >= 0;
  add("I2C bus", (has38 && hasBme) ? CHK_PASS : CHK_FAIL, "found: %s (want 0x38 + 0x77)", sI2c.c_str());

  // 3. BME + touch
  if (r.bmeOk) add("BME68x", bmeAddress() == ADDR_BME ? CHK_PASS : CHK_WARN, "%s at 0x%02X (Bosch BSEC2)%s",
                   r.bmeIs688 ? "BME688" : "BME680", bmeAddress(), bmeAddress() == ADDR_BME ? "" : " - works");
  else add("BME68x", CHK_FAIL, "not started (status %d) - check J10 cable", bmeLastStatus());
  uint8_t tid = touchChipId();
  if (tid == 0x64) add("Touch", CHK_PASS, "FT6336U found (id 0x64)");
  else if (tid) add("Touch", CHK_WARN, "touch chip id 0x%02X (expected 0x64)", tid);
  else add("Touch", CHK_FAIL, "no answer - cut JP7/JP8 if I2C fails");

  // 4. PMS5003 (wait up to 6 s for a frame)
  uiMessage("Self-check", "Waiting for dust sensor...");
  uint32_t t0 = millis(), f0 = r.pmsFrames;
  while (millis() - t0 < 6000 && r.pmsFrames == f0) { pmsLoop(); delay(10); }
  if (r.pmsFrames > f0) add("Dust PMS5003", CHK_PASS, "frame OK, PM2.5 = %.0f ug/m3", r.pm25);
  else if (r.pmsBadFrames) add("Dust PMS5003", CHK_FAIL, "only bad frames (%lu) - check wiring", (unsigned long)r.pmsBadFrames);
  else add("Dust PMS5003", CHK_FAIL, "no data - check J8 cable / fan running?");

  // 5. MiCS5524
  float mv = micsReadMv();
  if (mv < 50) add("Gas MiCS5524", CHK_FAIL, "%.0f mV: sensor not plugged in?", mv);
  else if (mv > 4950) add("Gas MiCS5524", CHK_FAIL, "%.0f mV: too high, wiring fault?", mv);
  else add("Gas MiCS5524", CHK_PASS, "%.0f mV, heater %s", mv, r.micsHeaterOn ? "on" : "off");

  // 6. buzzer
  buzzerChirp(120);
  add("Buzzer", CHK_INFO, "did you hear one short beep?");

  // 7. power / reset reason
  esp_reset_reason_t rr = esp_reset_reason();
  add("Last restart", rr == ESP_RST_BROWNOUT || rr == ESP_RST_PANIC ? CHK_FAIL : CHK_PASS, "%s", resetReasonText(rr));

  // 8. radio
  add("Wi-Fi radio", CHK_PASS, "MAC %s", WiFi.macAddress().c_str());

  uiChecklist(sItems, sCount, waitForUser ? "Tap the screen to continue (or wait 20 s)" : nullptr);
  if (!waitForUser) return;
  uint32_t ts = millis();
  int x, y;
  while (millis() - ts < 20000) {
    buzzerLoop();
    pmsLoop();
    if (touchGetTap(x, y)) break;
    delay(20);
  }
  uiGoTo(PAGE_HOME);
}

const CheckItem* selfCheckItems(int& count) { count = sCount; return sItems; }

String selfCheckJson() {
  static const char* st[] = { "pass", "check", "fail", "info" };
  String s = "[";
  for (int i = 0; i < sCount; i++) {
    if (i) s += ",";
    s += "{\"name\":\"" + String(sItems[i].name) + "\",\"status\":\"" + st[sItems[i].status] +
         "\",\"detail\":\"" + String(sItems[i].detail) + "\"}";
  }
  return s + "]";
}
