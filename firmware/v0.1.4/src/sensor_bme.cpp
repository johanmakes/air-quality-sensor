/*
 * sensor_bme.cpp - BME680 (or BME688) environment sensor using Bosch's
 * official BSEC2 library.
 *
 * What it measures: temperature, humidity, air pressure, and a heated
 * "gas resistance" that drops when there are VOCs (paint, cleaners,
 * cooking, breath). Bosch's BSEC2 software turns the raw numbers into:
 *   IAQ 0-500 (indoor air quality index), estimated CO2, estimated VOC.
 *
 * Important plain-language notes:
 *  - IAQ needs time to LEARN the room. "Accuracy" goes 0 -> 3. At 0 we
 *    show "learning". Full calibration can take hours to days.
 *  - We save what it learned ("state") to flash every 6 hours, so it does
 *    not start from zero after every power cut.
 *  - The sensor is warmed by the electronics in the box; a temperature
 *    offset (config.h / web settings) corrects that.
 *  - Bosch config "33v_3s_4d" = 3.3 V supply, a reading every 3 s,
 *    4-day calibration memory. Different files for BME680 and BME688;
 *    we detect which chip is fitted and load the matching one.
 *
 * Library: Bosch Sensortec BSEC2 v1.9.2610 + BME68x Sensor library
 *          (Bosch license; see docs/ATTRIBUTION.md).
 */
#include "sensor_bme.h"
#include "config.h"
#include "readings.h"
#include "settings.h"
#include <Wire.h>
#include <bsec2.h>

// Bosch calibration settings (binary blobs shipped with BSEC2)
static const uint8_t kCfgBme680[] = {
#include "config/bme680/bme680_iaq_33v_3s_4d/bsec_iaq.txt"
};
static const uint8_t kCfgBme688[] = {
#include "config/bme688/bme688_sel_33v_3s_4d/bsec_selectivity.txt"
};

static Bsec2 sBsec;
static uint32_t sLastSaveMs = 0;
static uint32_t sLastDataMs = 0;
static int sLastStatus = 0;
static uint8_t sAddr = ADDR_BME;   // 0x77 expected; 0x76 accepted as a fallback

// Read one register straight from the chip (used before BSEC starts)
static bool readReg(uint8_t reg, uint8_t& val) {
  Wire.beginTransmission(sAddr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)sAddr, 1) != 1) return false;
  val = Wire.read();
  return true;
}

// Called by BSEC2 every ~3 s when new results are ready
static void onBsecData(const bme68xData data, const bsecOutputs outputs, const Bsec2 bsec) {
  Readings& r = gReadings;
  for (uint8_t i = 0; i < outputs.nOutputs; i++) {
    const bsecData& o = outputs.output[i];
    switch (o.sensor_id) {
      case BSEC_OUTPUT_IAQ:                r.iaq = o.signal; r.iaqAccuracy = o.accuracy; break;
      case BSEC_OUTPUT_CO2_EQUIVALENT:     r.co2eq = o.signal; break;
      case BSEC_OUTPUT_BREATH_VOC_EQUIVALENT: r.bvoc = o.signal; break;
      case BSEC_OUTPUT_RAW_PRESSURE:       r.pressureHpa = o.signal / 100.0f; break; // Pa -> hPa
      case BSEC_OUTPUT_RAW_GAS:            r.gasOhm = o.signal; break;
      case BSEC_OUTPUT_SENSOR_HEAT_COMPENSATED_TEMPERATURE: r.tempC = o.signal; break;
      case BSEC_OUTPUT_SENSOR_HEAT_COMPENSATED_HUMIDITY:    r.rh = o.signal; break;
      default: break;
    }
  }
  sLastDataMs = millis();
}

bool bmeBegin() {
  Readings& r = gReadings;
  uint8_t chipId = 0, variant = 0;
  // Look at 0x77 first (our PCB pulls SDO high). If the module's own
  // jumper overrides that, the chip answers at 0x76 instead - accept it.
  sAddr = ADDR_BME;
  if (!readReg(0xD0, chipId) || chipId != 0x61) {   // 0x61 = BME680/688 chip id
    sAddr = ADDR_BME_ALT;
    if (!readReg(0xD0, chipId) || chipId != 0x61) {
      r.bmeOk = false;
      return false;
    }
  }
  readReg(0xF0, variant);                            // 0 = BME680, 1 = BME688
  r.bmeIs688 = (variant == 1);

  if (!sBsec.begin(sAddr, Wire)) { sLastStatus = sBsec.status; return false; }
  // Load the Bosch settings that match the chip
  if (!sBsec.setConfig(r.bmeIs688 ? kCfgBme688 : kCfgBme680)) { sLastStatus = sBsec.status; return false; }

  // Restore what the sensor learned before (if saved)
  uint8_t state[BSEC_MAX_STATE_BLOB_SIZE];
  if (settingsLoadBsecState(state, sizeof state)) sBsec.setState(state);

  sBsec.setTemperatureOffset(settingsTempOffset());

  bsecSensor list[] = {
    BSEC_OUTPUT_IAQ, BSEC_OUTPUT_CO2_EQUIVALENT, BSEC_OUTPUT_BREATH_VOC_EQUIVALENT,
    BSEC_OUTPUT_RAW_PRESSURE, BSEC_OUTPUT_RAW_GAS,
    BSEC_OUTPUT_SENSOR_HEAT_COMPENSATED_TEMPERATURE,
    BSEC_OUTPUT_SENSOR_HEAT_COMPENSATED_HUMIDITY,
  };
  if (!sBsec.updateSubscription(list, ARRAY_LEN(list), BSEC_SAMPLE_RATE_LP)) {
    sLastStatus = sBsec.status;
    return false;
  }
  sBsec.attachCallback(onBsecData);
  sLastSaveMs = millis();
  r.bmeOk = true;
  return true;
}

void bmeLoop() {
  if (!gReadings.bmeOk) return;
  if (!sBsec.run()) sLastStatus = sBsec.status;   // BSEC decides when to measure

  // no data for 30 s -> treat sensor as lost (wire came loose?)
  if (sLastDataMs && millis() - sLastDataMs > 30000) gReadings.bmeOk = false;

  // save calibration every 6 h, but only once it has learned something
  if (millis() - sLastSaveMs > BSEC_STATE_SAVE_MS && gReadings.iaqAccuracy >= 3) {
    bmeSaveState();
    sLastSaveMs = millis();
  }
}

void bmeSaveState() {
  uint8_t state[BSEC_MAX_STATE_BLOB_SIZE];
  if (sBsec.getState(state)) settingsSaveBsecState(state, BSEC_MAX_STATE_BLOB_SIZE);
}

void bmeSetTempOffset(float c) { sBsec.setTemperatureOffset(c); }
int  bmeLastStatus() { return sLastStatus; }
uint8_t bmeAddress() { return sAddr; }
