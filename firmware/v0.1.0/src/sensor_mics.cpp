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
 *
 */
#include "sensor_mics.h"
#include "config.h"
#include "readings.h"

static uint32_t sHeaterOnMs = 0;
static uint32_t sLastSampleMs = 0;
static bool sBaseSet = false;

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

  if (!sBaseSet) { r.micsBaseMv = r.micsMv; sBaseSet = true; }
  float diff = r.micsMv - r.micsBaseMv;
  // falls: follow within ~20 s.  rises: need ~6 hours to follow.
  float k = diff < 0 ? 0.05f : (1.0f / 21600.0f);
  r.micsBaseMv += diff * k;
  r.gasRatio = r.micsBaseMv > 1.0f ? r.micsMv / r.micsBaseMv : 1.0f;
}
