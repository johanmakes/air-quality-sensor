/*
 * readings.h - the one shared "notebook" where every sensor writes its
 * latest numbers, and where the screen, web page and alarm read them.
 *
 * Plain-language idea: each sensor module fills in its part of
 * `gReadings`; the air_logic module turns the numbers into simple words
 * (GOOD / MODERATE / BAD ...); the screen and web page only DISPLAY.
 *
 */
#pragma once
#include <stdint.h>

// Overall air level, from best to worst. Order matters: bigger = worse.
enum AirLevel : uint8_t {
  AIR_UNKNOWN = 0,   // still warming up / no sensor
  AIR_GOOD,
  AIR_MODERATE,
  AIR_POOR,          // unhealthy for sensitive people (asthma, coughing)
  AIR_BAD,           // unhealthy for everyone -> alarm
  AIR_DANGER         // very unhealthy / hazardous / big gas reading -> alarm
};

enum MoldLevel : uint8_t { MOLD_UNKNOWN = 0, MOLD_LOW, MOLD_WATCH, MOLD_HIGH };

struct Readings {
  // ---- PMS5003 (dust & smoke), micrograms per cubic metre ----
  bool     pmsOk = false;        // got a valid frame recently
  bool     pmsWarm = false;      // fan has run long enough
  uint32_t pmsFrames = 0;        // good frames received (for self-check)
  uint32_t pmsBadFrames = 0;     // frames with a wrong checksum
  float    pm1 = 0, pm25 = 0, pm10 = 0;   // latest values
  float    pm25Avg = 0;          // ~1 minute average (used for the level)
  bool     smokeSpike = false;   // PM2.5 jumped fast (smoke?)

  // ---- BME680 via Bosch BSEC2 ----
  bool     bmeOk = false;
  bool     bmeIs688 = false;     // module may carry a BME688 instead
  float    tempC = 0, rh = 0, pressureHpa = 0;
  float    iaq = 0;              // 0-500 Bosch "indoor air quality" index
  uint8_t  iaqAccuracy = 0;      // 0 = still learning ... 3 = calibrated
  float    co2eq = 0;            // estimated CO2 (ppm) - an estimate, not a CO2 sensor
  float    bvoc = 0;             // estimated breath VOC (ppm)
  float    gasOhm = 0;           // raw gas resistance

  // ---- MiCS5524 (CO / alcohol / methane / propane) ----
  bool     micsHeaterOn = false;
  bool     micsWarm = false;
  bool     micsPresent = false;  // voltage looks plausible
  float    micsMv = 0;           // sensor output, millivolts (already x2)
  float    micsBaseMv = 0;       // learned clean-air level
  float    gasRatio = 1.0f;      // micsMv / micsBaseMv

  // ---- Results from air_logic ----
  AirLevel pmLevel = AIR_UNKNOWN, iaqLevel = AIR_UNKNOWN, gasLevel = AIR_UNKNOWN;
  AirLevel overall = AIR_UNKNOWN;
  int      pmAqi = -1;           // US AQI number for PM2.5 (-1 = unknown)
  MoldLevel mold = MOLD_UNKNOWN;
  float    dampHours24 = 0;      // hours RH >= 70 % in the last 24 h
  float    wetHours24 = 0;       // hours RH >= 80 % in the last 24 h
  float    historyHours = 0;     // how much history we have (max 72)
  float    dewPointC = 0;
  bool     alarm = false;        // something is bad enough to beep
  char     alarmText[48] = "";   // short reason, e.g. "Smoke / dust"
};

extern Readings gReadings;
