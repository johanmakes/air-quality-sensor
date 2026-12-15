/*
 * =====================================================================
 *  AQS - Home Air Quality Sensor  |  main.cpp (program starts here)
 * =====================================================================
 *  PURPOSE
 *   Measures the air in a home and tells people, in plain words and
 *   colours, whether it is safe: dust and smoke (PMS5003), chemical
 *   fumes / VOCs (BME680 + Bosch BSEC2), burnable or toxic gases such
 *   as CO, propane and alcohol (MiCS5524), temperature and humidity, and
 *   an estimated MOLD / MILDEW RISK from how long the room stays damp.
 *   Shows everything on a 3.5" touchscreen, beeps for danger, and serves
 *   a web page to phones (no app store needed). Designed for families in
 *   Lynwood, CA.
 *
 *  HARDWARE
 *   Seeed XIAO ESP32-S3 on custom PCB v3.0-rc8 (pins in config.h; same as rc6/rc7).
 *   Powered from a USB-C charger + USB-C-to-C cable ONLY.
 *
 *  AUTHOR
 *   Johan (@johanmakes). Libraries (see docs/ATTRIBUTION.md):
 *   LovyanGFX (lovyan03, FreeBSD), Bosch BSEC2 + BME68x (Bosch
 *   Sensortec licence), Espressif ESP32 Arduino core (LGPL/Apache).
 *   Flowchart: docs/FLOWCHART.md.
 *
 *  HOW THE PROGRAM IS ORGANISED
 *   setup(): runs once at power-on -> start every part -> self-check.
 *   loop():  runs forever, thousands of times a second. Each part gets a
 *            quick turn and NEVER waits, so the screen, sensors, alarm and
 *            Wi-Fi all keep working at the same time.
 * =====================================================================
 */
#include <Arduino.h>
#include <Wire.h>
#include <esp_task_wdt.h>
#include "config.h"
#include "readings.h"
#include "air_logic.h"
#include "settings.h"
#include "buzzer.h"
#include "sensor_pms.h"
#include "sensor_bme.h"
#include "sensor_mics.h"
#include "touch_ft6336.h"
#include "display_ui.h"
#include "selfcheck.h"
#include "net.h"

Readings gReadings;   // the shared "notebook" (see readings.h)

static uint32_t sLastLogic = 0, sLastHistory = 0, sLastAlarmBeep = 0, sLastLog = 0;
static bool sWasAlarm = false;
static HistoryPoint sHistTmp[HISTORY_POINTS];

// Save one history point (every 10 minutes)
static void recordHistory() {
  const Readings& r = gReadings;
  HistoryPoint p;
  p.unixTime = netUnixTime();
  p.uptimeMin = millis() / 60000;
  p.tempC10 = r.bmeOk ? (int16_t)lroundf(r.tempC * 10) : 0;
  p.rh = (r.bmeOk && r.rh > 0) ? (uint8_t)lroundf(r.rh) : 255;
  p.pm25x10 = (r.pmsOk && r.pmsWarm) ? (uint16_t)lroundf(r.pm25Avg * 10) : 0xFFFF;
  p.iaq = (r.bmeOk && r.iaqAccuracy > 0) ? (uint16_t)lroundf(r.iaq) : 0xFFFF;
  p.gasRatio100 = (r.micsPresent && r.micsWarm) ? (uint16_t)lroundf(r.gasRatio * 100) : 0xFFFF;
  historyAdd(p);
}

// Alarm: beep 3 times when it starts, then again every 30 s (unless muted)
static void alarmLoop() {
  bool a = gReadings.alarm;
  uint32_t now = millis();
  if (a && (!sWasAlarm || now - sLastAlarmBeep > ALARM_REPEAT_MS)) {
    buzzerAlarmBurst();          // does nothing while muted
    sLastAlarmBeep = now;
  }
  sWasAlarm = a;
}

// Debug text on the XIAO's USB port (only useful while it is on a
// computer for the FIRST flash - never plug USB in while it is in the board)
static void debugLog() {
  if (millis() - sLastLog < 10000) return;
  sLastLog = millis();
  const Readings& r = gReadings;
  Serial.printf("[%lus] %s PM2.5=%.1f IAQ=%.0f(acc%u) T=%.1f RH=%.0f gas=x%.2f (%.0fmV) mold=%s %s\n",
                (unsigned long)(millis() / 1000), airLevelName(r.overall), r.pm25Avg, r.iaq, r.iaqAccuracy,
                r.tempC, r.rh, r.gasRatio, r.micsMv, moldLevelName(r.mold), netShortStatus().c_str());
}

void setup() {
  // 1. Put outputs in a SAFE state first: buzzer quiet, gas heater off
  buzzerBegin();
  micsBegin();
  Serial.begin(115200);

  // 2. Remembered settings (PIN, Wi-Fi, sound on/off...)
  settingsBegin();

  // 3. Screen
  uiBegin();
  uiMessage("Air Sensor", "Starting...");

  // 4. Sensors. I2C at 100 kHz (shared by BME680 and touch)
  Wire.begin(PIN_SDA, PIN_SCL, I2C_HZ);
  Wire.setTimeOut(50);   // a stuck I2C device can't hang the loop for more than 50 ms
                         // (50 ms is also the core 3.3 default, per Wire.h; set explicitly)
  pmsBegin();
  bmeBegin();
  touchBegin();

  // 5. Gas heater on a moment later, so power use rises step by step
  //    (gentler on the USB-C supply - open risk USB-CC/X3)
  delay(500);
  micsHeater(true);

  // 6. Self-check screen (tap to continue)
  selfCheckRun(true);

  // 7. Wi-Fi last: it draws the most current
  netBegin();

  // 8. Watchdog: if loop() ever freezes for 60 s, restart automatically
  esp_task_wdt_config_t wdt = { .timeout_ms = 60000, .idle_core_mask = 0, .trigger_panic = true };
  esp_task_wdt_reconfigure(&wdt);
  esp_task_wdt_add(NULL);

  sLastHistory = millis();
}

void loop() {
  esp_task_wdt_reset();         // "I'm still alive"
  uint32_t now = millis();

  // sensors (each returns immediately if it has nothing to do)
  pmsLoop();
  bmeLoop();
  micsLoop();

  // once a second: turn numbers into levels, decide the alarm
  if (now - sLastLogic >= 1000) {
    sLastLogic = now;
    int n = historyCopy(sHistTmp, HISTORY_POINTS);
    updateAirLogic(gReadings, sHistTmp, n);
  }
  // every 10 minutes: remember a history point (mold risk, graphs, CSV)
  if (now - sLastHistory >= HISTORY_STEP_MS) {
    sLastHistory = now;
    recordHistory();
  }

  alarmLoop();
  buzzerLoop();
  uiLoop();
  netLoop();
  debugLog();
}
