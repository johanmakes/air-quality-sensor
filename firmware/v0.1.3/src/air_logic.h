/*
 * air_logic.h - turns raw numbers into plain words and decides when to
 * sound the alarm. No hardware here, so it can be tested on a computer
 * (see test/host_test_air_logic.cpp).
 *
 */
#pragma once
#include <stdint.h>
#include "readings.h"

// One history point every 10 minutes (kept for 72 hours in RAM)
struct HistoryPoint {
  uint32_t unixTime;   // 0 if the clock was not set (no internet)
  uint32_t uptimeMin;  // minutes since power-on
  int16_t  tempC10;    // temperature x10 (so 23.4 C = 234)
  uint8_t  rh;         // relative humidity %, 255 = unknown
  uint16_t pm25x10;    // PM2.5 x10, 0xFFFF = unknown
  uint16_t iaq;        // 0-500, 0xFFFF = unknown
  uint16_t gasRatio100;// MiCS ratio x100, 0xFFFF = unknown
};

// Category helpers (pure functions)
AirLevel levelFromPm25(float pm25);
int      aqiFromPm25(float pm25);              // US AQI 0-500
AirLevel levelFromIaq(float iaq, uint8_t accuracy);
AirLevel levelFromGasRatio(float ratio, bool warm);
float    dewPoint(float tempC, float rh);
const char* airLevelName(AirLevel l);          // "GOOD", "MODERATE", ...
const char* moldLevelName(MoldLevel m);        // "LOW", "WATCH", "HIGH"

// Mold risk from history. `points` oldest..newest, every 10 minutes.
MoldLevel moldRisk(const HistoryPoint* points, int count, float rhNow,
                   float tempNow, float* dampHours, float* wetHours);

// Whole update: fills the "results" part of `r` and decides the alarm.
void updateAirLogic(Readings& r, const HistoryPoint* hist, int histCount);

// History ring buffer
void historyAdd(const HistoryPoint& p);
int  historyCount();
// copies history oldest..newest into out (size >= HISTORY_POINTS)
int  historyCopy(HistoryPoint* out, int maxCount);
