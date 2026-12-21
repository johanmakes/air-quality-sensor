/*
 * sensor_mics.cpp - MiCS5524 gas sensor (CO, alcohol, methane, propane,
 * hydrogen, ammonia...). It does NOT tell which gas or give exact ppm.
 *
 * How it works (plain language):
 *  - The sensor has a tiny heater. We switch it on with GPIO4 = LOW
 *    (the PCB inverts it: HIGH = heater OFF, which is also the safe
 *    default while the chip is starting up).
 *  - When gas is present, the sensor's output VOLTAGE goes UP.
 *  - The board halves the 0-5 V output (two 100k resistors) so the
 *    ESP32 pin never sees more than 2.5 V. We multiply back by 2.
 *  - We read the pin 32 times and average, to smooth out noise.
 *  - Every room is different, so we learn a "clean air" level
 *    (baseline). The baseline follows DROPS quickly but RISES only very
 *    slowly, so a gas leak does not get "learned" as normal.
 *  - gasRatio = now / baseline. 1.0 = normal, 2.5 = alarm (see config.h).
 *  - The baseline is saved to flash every 6 hours, but ONLY while the air
 *    looks clean (ratio < 1.2), and is checked (100-4900 mV) before use.
 *    So after a power cut in smoky/gassy air, the alarm still works
 *    (it compares with the remembered clean level, not today's bad air).
 *
 */
#include "sensor_mics.h"
#include "config.h"
#include "readings.h"
#include "settings.h"

static uint32_t sHeaterOnMs = 0;
static uint32_t sLastSampleMs = 0;
static bool sBaseSet = false;
static uint32_t sLastBaseSave = 0;

static bool baseValid(float mv) { return mv > 100.0f && mv < 4900.0f; }

void micsBegin() {
  pinMode(PIN_MICS_HEAT_OFF, OUTPUT);
  digitalWrite(PIN_MICS_HEAT_OFF, HIGH);          // heater OFF until we decide
  analogSetPinAttenuation(PIN_MICS_ADC, ADC_11db); // lets the pin read up to ~3.1 V
}

void micsHeater(bool on) {
  digitalWrite(PIN_MICS_HEAT_OFF, on ? LOW : HIGH);
  if (on && !gReadings.micsHeaterOn) sHeaterOnMs = millis();
  gReadings.micsHeaterOn = on;
  if (!on) gReadings.micsWarm = false;
}

float micsReadMv() {
  uint32_t sum = 0;
  for (int i = 0; i < MICS_AVG_SAMPLES; i++) sum += analogReadMilliVolts(PIN_MICS_ADC);
  return (sum / (float)MICS_AVG_SAMPLES) * MICS_DIVIDER;   // undo the /2 divider
}

void micsLoop() {
  uint32_t now = millis();
  if (now - sLastSampleMs < MICS_SAMPLE_MS) return;
  sLastSampleMs = now;
  Readings& r = gReadings;

  r.micsMv = micsReadMv();
  // Unplugged sensor: the divider pulls the pin to ~0 V.
  r.micsPresent = r.micsMv > 50.0f && r.micsMv < 4950.0f;
  r.micsWarm = r.micsHeaterOn && (now - sHeaterOnMs) > MICS_WARMUP_MS;
  if (!r.micsPresent || !r.micsWarm) { r.gasRatio = 1.0f; return; }

  if (!sBaseSet) {
    // start from the saved clean-air level if we have a believable one
    float saved = settingsMicsBase();
    r.micsBaseMv = baseValid(saved) ? saved : r.micsMv;
    sBaseSet = true;
    sLastBaseSave = now;
  }
  float diff = r.micsMv - r.micsBaseMv;
  // falls: follow within ~20 s.  rises: need ~6 hours to follow.
  float k = diff < 0 ? 0.05f : (1.0f / 21600.0f);
  r.micsBaseMv += diff * k;
  r.gasRatio = r.micsBaseMv > 1.0f ? r.micsMv / r.micsBaseMv : 1.0f;

  // save the learned level now and then (few flash writes: max 4 a day)
  if (now - sLastBaseSave > MICS_BASE_SAVE_MS && r.gasRatio < 1.2f && baseValid(r.micsBaseMv)) {
    float saved = settingsMicsBase();
    if (!baseValid(saved) || fabsf(saved - r.micsBaseMv) > saved * 0.02f) settingsSetMicsBase(r.micsBaseMv);
    sLastBaseSave = now;
  }
}
