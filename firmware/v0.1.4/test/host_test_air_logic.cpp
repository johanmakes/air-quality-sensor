/*
 * host_test_air_logic.cpp - checks the "brain" (air_logic.cpp) on a normal
 * computer, no hardware needed. Run:  bash tools/run_host_tests.sh
 */
#include <stdio.h>
#include <string.h>
#include "../src/air_logic.h"
#include "../src/config.h"

Readings gReadings;
static int fails = 0, passes = 0;
#define CHECK(cond, msg) do { if (cond) passes++; else { fails++; printf("FAIL: %s (line %d)\n", msg, __LINE__); } } while (0)

static HistoryPoint pt(int rh, float t) {
  HistoryPoint p{}; p.rh = (uint8_t)rh; p.tempC10 = (int16_t)(t * 10); p.pm25x10 = 0xFFFF; p.iaq = 0xFFFF; p.gasRatio100 = 0xFFFF;
  return p;
}

int main() {
  // --- PM2.5 levels and AQI (EPA 2024 table) ---
  CHECK(levelFromPm25(5) == AIR_GOOD, "pm 5 good");
  CHECK(levelFromPm25(9.0f) == AIR_GOOD, "pm 9.0 good");
  CHECK(levelFromPm25(9.1f) == AIR_MODERATE, "pm 9.1 moderate");
  CHECK(levelFromPm25(35.5f) == AIR_POOR, "pm 35.5 poor");
  CHECK(levelFromPm25(55.5f) == AIR_BAD, "pm 55.5 bad");
  CHECK(levelFromPm25(300) == AIR_DANGER, "pm 300 danger");
  CHECK(aqiFromPm25(0) == 0, "aqi 0");
  CHECK(aqiFromPm25(9.0f) == 50, "aqi 9.0 = 50");
  CHECK(aqiFromPm25(9.1f) == 51, "aqi 9.1 = 51");
  CHECK(aqiFromPm25(35.4f) == 100, "aqi 35.4 = 100");
  CHECK(aqiFromPm25(55.5f) == 151, "aqi 55.5 = 151");
  CHECK(aqiFromPm25(225.4f) == 300, "aqi 225.4 = 300");
  CHECK(aqiFromPm25(325.4f) == 500, "aqi 325.4 = 500");
  CHECK(aqiFromPm25(999) == 500, "aqi cap");

  // --- IAQ / gas ---
  CHECK(levelFromIaq(400, 0) == AIR_UNKNOWN, "iaq accuracy 0 = learning");
  CHECK(levelFromIaq(80, 2) == AIR_GOOD, "iaq 80 good");
  CHECK(levelFromIaq(300, 3) == AIR_BAD, "iaq 300 bad");
  CHECK(levelFromGasRatio(3.0f, false) == AIR_UNKNOWN, "gas cold = unknown");
  CHECK(levelFromGasRatio(1.1f, true) == AIR_GOOD, "gas 1.1 good");
  CHECK(levelFromGasRatio(2.0f, true) == AIR_MODERATE, "gas 2.0 watch");
  CHECK(levelFromGasRatio(3.0f, true) == AIR_BAD, "gas 3.0 alarm");
  CHECK(levelFromGasRatio(5.0f, true) == AIR_DANGER, "gas 5.0 danger");

  // --- dew point (25 C, 50 % -> about 13.9 C) ---
  float dp = dewPoint(25, 50);
  CHECK(dp > 13.5f && dp < 14.3f, "dew point 25C/50%");

  // --- mold risk ---
  static HistoryPoint h[HISTORY_POINTS];
  float damp, wet;
  for (int i = 0; i < 144; i++) h[i] = pt(45, 22);
  CHECK(moldRisk(h, 144, 45, 22, &damp, &wet) == MOLD_LOW, "dry day = LOW");
  CHECK(moldRisk(h, 144, 67, 22, &damp, &wet) == MOLD_WATCH, "RH now 67 = WATCH");
  for (int i = 0; i < 24; i++) h[143 - i] = pt(72, 22);       // 4 damp hours
  CHECK(moldRisk(h, 144, 50, 22, &damp, &wet) == MOLD_WATCH, "4 damp hours = WATCH");
  CHECK(damp > 3.9f && damp < 4.1f, "damp hours counted = 4");
  for (int i = 0; i < 80; i++) h[143 - i] = pt(75, 22);       // 13.3 damp hours
  CHECK(moldRisk(h, 144, 50, 22, &damp, &wet) == MOLD_HIGH, "13 damp hours = HIGH");
  for (int i = 0; i < 144; i++) h[i] = pt(45, 22);
  for (int i = 0; i < 40; i++) h[143 - i] = pt(85, 22);       // 6.7 wet hours
  CHECK(moldRisk(h, 144, 50, 22, &damp, &wet) == MOLD_HIGH, "6.7 wet hours = HIGH");
  for (int i = 0; i < 144; i++) h[i] = pt(90, 5);             // cold and wet
  CHECK(moldRisk(h, 144, 90, 5, &damp, &wet) == MOLD_LOW, "cold (5 C) not counted");
  CHECK(moldRisk(h, 0, -1, 22, &damp, &wet) == MOLD_UNKNOWN, "no sensor = unknown");
  // only the last 24 h count: 200 old damp points then 144 dry
  for (int i = 0; i < 344; i++) h[i] = pt(i < 200 ? 85 : 45, 22);
  CHECK(moldRisk(h, 344, 45, 22, &damp, &wet) == MOLD_LOW, "old damp data ignored");

  // --- overall + alarm ---
  Readings r;
  r.pmsOk = r.pmsWarm = true; r.pm25Avg = 60;   // bad
  r.bmeOk = true; r.iaq = 50; r.iaqAccuracy = 3; r.rh = 45; r.tempC = 22;
  r.micsPresent = r.micsWarm = true; r.gasRatio = 1.0f;
  updateAirLogic(r, h, 0);
  CHECK(r.overall == AIR_BAD && r.alarm && strstr(r.alarmText, "SMOKE"), "pm 60 -> BAD + smoke alarm");
  r.pm25Avg = 5; r.gasRatio = 3.0f;
  updateAirLogic(r, h, 0);
  CHECK(r.alarm && strstr(r.alarmText, "GAS"), "gas x3 -> gas alarm");
  r.gasRatio = 1.0f;
  updateAirLogic(r, h, 0);
  CHECK(!r.alarm && r.overall == AIR_GOOD, "all clean -> GOOD, no alarm");
  r.pmsOk = false; r.bmeOk = false; r.micsPresent = false;
  updateAirLogic(r, h, 0);
  CHECK(r.overall == AIR_UNKNOWN && !r.alarm, "no sensors -> WAIT, no alarm");

  // --- history ring buffer keeps the newest 432 ---
  for (int i = 0; i < 500; i++) { HistoryPoint p = pt(i % 100, 20); p.uptimeMin = i; historyAdd(p); }
  static HistoryPoint out[HISTORY_POINTS];
  int n = historyCopy(out, HISTORY_POINTS);
  CHECK(n == HISTORY_POINTS, "ring full = 432");
  CHECK(out[0].uptimeMin == 500 - HISTORY_POINTS && out[n - 1].uptimeMin == 499, "ring order oldest..newest");

  printf("%d passed, %d failed\n", passes, fails);
  return fails ? 1 : 0;
}
