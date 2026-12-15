/*
 * air_logic.cpp - the "brain": numbers in, plain words + alarm decision out.
 *
 * How it decides (plain language):
 *  - Dust/smoke: PM2.5 is compared with the US EPA AQI table (2024).
 *  - VOC/odours: Bosch's IAQ index (0-500) from the BME680.
 *  - Gas: how much higher the MiCS5524 voltage is than its clean-air level.
 *  - The OVERALL level is simply the WORST of the three.
 *  - Alarm (beeping) only for BAD or DANGER, or a sudden smoke spike.
 *  - Mold/mildew risk: counts how many hours in the last 24 h the room
 *    was damp (RH >= 70 %) or wet (RH >= 80 %) at a temperature where
 *    mold grows (10-35 C). Long damp periods = higher risk.
 *
 * Thresholds and sources: docs/THRESHOLDS.md.
 */
#include "air_logic.h"
#include "config.h"
#include <math.h>
#include <string.h>
#include <stdio.h>

// ----------------------------- categories ------------------------------
AirLevel levelFromPm25(float pm25) {
  if (pm25 < 0) return AIR_UNKNOWN;
  if (pm25 <= PM25_GOOD_MAX) return AIR_GOOD;
  if (pm25 <= PM25_MODERATE_MAX) return AIR_MODERATE;
  if (pm25 <= PM25_SENSITIVE_MAX) return AIR_POOR;
  if (pm25 <= PM25_UNHEALTHY_MAX) return AIR_BAD;
  return AIR_DANGER;
}

// US AQI = straight-line interpolation inside each breakpoint band.
int aqiFromPm25(float pm25) {
  if (pm25 < 0) return -1;
  // EPA truncates PM2.5 to one decimal place before looking it up
  float c = floorf(pm25 * 10.0f) / 10.0f;
  struct Band { float cLo, cHi; int iLo, iHi; };
  static const Band bands[] = {
    {0.0f, 9.0f, 0, 50},       {9.1f, 35.4f, 51, 100},
    {35.5f, 55.4f, 101, 150},  {55.5f, 125.4f, 151, 200},
    {125.5f, 225.4f, 201, 300},{225.5f, 325.4f, 301, 500},
  };
  for (const Band& b : bands) {
    if (c <= b.cHi) {
      if (c < b.cLo) c = b.cLo;   // gaps like 9.05 -> next band start
      return (int)lroundf((b.iHi - b.iLo) / (b.cHi - b.cLo) * (c - b.cLo) + b.iLo);
    }
  }
  return 500;  // off the top of the scale
}

AirLevel levelFromIaq(float iaq, uint8_t accuracy) {
  if (accuracy == 0) return AIR_UNKNOWN;  // BSEC still learning the room
  if (iaq <= IAQ_GOOD_MAX) return AIR_GOOD;
  if (iaq <= IAQ_MOD_MAX) return AIR_MODERATE;
  if (iaq <= IAQ_POOR_MAX) return AIR_POOR;
  if (iaq <= IAQ_BAD_MAX) return AIR_BAD;
  return AIR_DANGER;
}

AirLevel levelFromGasRatio(float ratio, bool warm) {
  if (!warm || ratio <= 0) return AIR_UNKNOWN;
  if (ratio < GAS_WATCH_RATIO) return AIR_GOOD;
  if (ratio < GAS_ALARM_RATIO) return AIR_MODERATE;
  if (ratio < GAS_DANGER_RATIO) return AIR_BAD;
  return AIR_DANGER;
}

// Magnus formula: temperature where water would start to condense
float dewPoint(float t, float rh) {
  if (rh <= 0) return NAN;
  const float a = 17.62f, b = 243.12f;
  float g = logf(rh / 100.0f) + a * t / (b + t);
  return b * g / (a - g);
}

const char* airLevelName(AirLevel l) {
  switch (l) {
    case AIR_GOOD: return "GOOD";
    case AIR_MODERATE: return "MODERATE";
    case AIR_POOR: return "POOR";
    case AIR_BAD: return "BAD";
    case AIR_DANGER: return "DANGER";
    default: return "WAIT";
  }
}

const char* moldLevelName(MoldLevel m) {
  switch (m) {
    case MOLD_LOW: return "LOW";
    case MOLD_WATCH: return "WATCH";
    case MOLD_HIGH: return "HIGH";
    default: return "WAIT";
  }
}

// ----------------------------- mold risk -------------------------------
MoldLevel moldRisk(const HistoryPoint* pts, int count, float rhNow,
                   float tempNow, float* dampHours, float* wetHours) {
  float damp = 0, wet = 0;
  const float stepH = HISTORY_STEP_MS / 3600000.0f;          // 10 min = 0.1667 h
  const int last24 = (int)(24.0f / stepH + 0.5f);            // 144 points
  int start = count > last24 ? count - last24 : 0;
  for (int i = start; i < count; i++) {
    const HistoryPoint& p = pts[i];
    if (p.rh == 255) continue;                               // unknown sample
    float t = p.tempC10 / 10.0f;
    if (t < MOLD_MIN_TEMP_C || t > MOLD_MAX_TEMP_C) continue; // too cold/hot to grow fast
    if (p.rh >= MOLD_DAMP_RH) damp += stepH;
    if (p.rh >= MOLD_WET_RH) wet += stepH;
  }
  if (dampHours) *dampHours = damp;
  if (wetHours) *wetHours = wet;

  if (rhNow <= 0) return MOLD_UNKNOWN;                       // no humidity sensor
  bool tempOk = tempNow >= MOLD_MIN_TEMP_C && tempNow <= MOLD_MAX_TEMP_C;
  if (damp >= MOLD_HIGH_DAMP_H || wet >= MOLD_HIGH_WET_H) return MOLD_HIGH;
  if (damp >= MOLD_WATCH_DAMP_H || (tempOk && rhNow >= MOLD_WATCH_NOW_RH)) return MOLD_WATCH;
  return MOLD_LOW;
}

// ----------------------------- whole update ----------------------------
void updateAirLogic(Readings& r, const HistoryPoint* hist, int histCount) {
  r.pmLevel  = (r.pmsOk && r.pmsWarm) ? levelFromPm25(r.pm25Avg) : AIR_UNKNOWN;
  r.pmAqi    = (r.pmsOk && r.pmsWarm) ? aqiFromPm25(r.pm25Avg) : -1;
  r.iaqLevel = r.bmeOk ? levelFromIaq(r.iaq, r.iaqAccuracy) : AIR_UNKNOWN;
  r.gasLevel = (r.micsPresent) ? levelFromGasRatio(r.gasRatio, r.micsWarm) : AIR_UNKNOWN;

  // overall = worst of the three (enum order: bigger number = worse)
  AirLevel worst = AIR_UNKNOWN;
  if (r.pmLevel > worst) worst = r.pmLevel;
  if (r.iaqLevel > worst) worst = r.iaqLevel;
  if (r.gasLevel > worst) worst = r.gasLevel;
  r.overall = worst;

  // mold
  r.mold = r.bmeOk ? moldRisk(hist, histCount, r.rh, r.tempC, &r.dampHours24, &r.wetHours24)
                   : MOLD_UNKNOWN;
  r.historyHours = histCount * (HISTORY_STEP_MS / 3600000.0f);
  r.dewPointC = r.bmeOk ? dewPoint(r.tempC, r.rh) : 0;

  // alarm: say the most important reason first
  r.alarm = false;
  r.alarmText[0] = 0;
  if (r.gasLevel >= AIR_BAD) {
    r.alarm = true; snprintf(r.alarmText, sizeof r.alarmText, "GAS - open windows");
  } else if (r.smokeSpike || r.pmLevel >= AIR_BAD) {
    r.alarm = true; snprintf(r.alarmText, sizeof r.alarmText, "SMOKE / DUST");
  } else if (r.iaqLevel >= AIR_BAD) {
    r.alarm = true; snprintf(r.alarmText, sizeof r.alarmText, "CHEMICAL FUMES (VOC)");
  }
}

// ----------------------------- history ring ----------------------------
static HistoryPoint sHist[HISTORY_POINTS];
static int sHead = 0;    // next slot to write
static int sCount = 0;

void historyAdd(const HistoryPoint& p) {
  sHist[sHead] = p;
  sHead = (sHead + 1) % HISTORY_POINTS;
  if (sCount < HISTORY_POINTS) sCount++;
}

int historyCount() { return sCount; }

int historyCopy(HistoryPoint* out, int maxCount) {
  int n = sCount < maxCount ? sCount : maxCount;
  int first = (sHead - sCount + HISTORY_POINTS) % HISTORY_POINTS;  // oldest
  int skip = sCount - n;                                             // drop oldest if too many
  for (int i = 0; i < n; i++) out[i] = sHist[(first + skip + i) % HISTORY_POINTS];
  return n;
}
