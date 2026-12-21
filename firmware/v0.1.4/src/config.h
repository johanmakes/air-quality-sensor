/*
 * =====================================================================
 *  config.h - every pin number and every "magic number" in one place
 * =====================================================================
 *  Project : AQS - home air quality sensor (dust, smoke, gas, VOC,
 *            temperature, humidity, mold/mildew risk)
 *  Board   : Seeed XIAO ESP32-S3 on custom carrier PCB v3.0-rc8 (same pins as rc6/rc7)
 *  Purpose : If a wire, threshold or timing ever needs to change, change
 *            it HERE and nowhere else.
 *
 *  Dec 2026, and reviewed/tested by the project owner. Pin numbers come
 *  from the rc6 schematic review (DEEP-REVIEW-rc5, J9-DISPLAY-WIRE-MAP).
 * =====================================================================
 */
#pragma once
#include <Arduino.h>

// ---------------------------------------------------------------------
// Firmware version (shown on screen, web page and in the CSV export)
// ---------------------------------------------------------------------
#define FW_VERSION "0.1.4"
#define FW_BOARD   "PCB v3.0-rc8"

// ---------------------------------------------------------------------
// PINS (GPIO numbers, NOT the "D" labels printed on the XIAO)
//   XIAO D0=GPIO1  D1=GPIO2  D2=GPIO3  D3=GPIO4  D4=GPIO5  D5=GPIO6
//        D6=GPIO43 D7=GPIO44 D8=GPIO7  D9=GPIO8  D10=GPIO9
// ---------------------------------------------------------------------
// PMS5003 dust sensor (UART, 9600 baud)
static constexpr int PIN_PMS_TX  = 43;  // XIAO D6 -> PMS RX (through 1k)
static constexpr int PIN_PMS_RX  = 44;  // XIAO D7 <- PMS TX (through 10k)

// I2C bus: BME680 (0x77) + FT6336U touch (0x38) share it
static constexpr int PIN_SDA     = 5;   // XIAO D4
static constexpr int PIN_SCL     = 6;   // XIAO D5
static constexpr uint32_t I2C_HZ = 100000;  // 100 kHz: safest with the
                                            // screen's TXS0108E level shifter
static constexpr uint8_t ADDR_BME  = 0x77;  // SDO pulled to 3V3 on the PCB
static constexpr uint8_t ADDR_BME_ALT = 0x76; // fallback if the module straps SDO low
static constexpr uint8_t ADDR_TOUCH = 0x38; // FT6336U fixed address

// MiCS5524 gas sensor
static constexpr int PIN_MICS_ADC  = 1;  // XIAO D0, through 100k/100k divider
static constexpr float MICS_DIVIDER = 2.0f; // multiply pin voltage by 2
static constexpr int PIN_MICS_HEAT_OFF = 4; // XIAO D3 -> 74AHCT125 -> EN
                                            // HIGH = heater OFF, LOW = ON

// Display ST7796S (SPI, write-only, no reset pin, backlight always on)
static constexpr int PIN_LCD_SCK  = 7;  // XIAO D8
static constexpr int PIN_LCD_MOSI = 9;  // XIAO D10
static constexpr int PIN_LCD_CS   = 2;  // XIAO D1
static constexpr int PIN_LCD_DC   = 3;  // XIAO D2
static constexpr uint32_t LCD_SPI_HZ = 20000000; // 20 MHz; lower to
                                    // 10000000 if the picture is garbled

// Buzzer (active 5 V buzzer through a transistor). HIGH = beep.
static constexpr int PIN_BUZZER = 8;    // XIAO D9

// ---------------------------------------------------------------------
// SCREEN ORIENTATION & COLOURS
// If the picture is upside down, change LCD_ROTATION (1 or 3).
// If colours look wrong (blue looks red), flip LCD_RGB_ORDER.
// If colours look like a photo negative, flip LCD_INVERT.
// The "Screen test" button on the Settings page helps you check.
// ---------------------------------------------------------------------
static constexpr uint8_t LCD_ROTATION  = 1;     // 1 = landscape 480x320
static constexpr bool    LCD_INVERT    = true;  // GUESS for Waveshare IPS
static constexpr bool    LCD_RGB_ORDER = false; // false = BGR (GUESS)

// Touch mapping: FT6336U reports raw portrait coordinates (320 x 480).
// These three switches turn them into screen coordinates. They are a
// GUESS until tested: use Settings -> Screen test and tap the corners.
static constexpr bool TOUCH_SWAP_XY  = true;
static constexpr bool TOUCH_INVERT_X = false;
static constexpr bool TOUCH_INVERT_Y = true;

// ---------------------------------------------------------------------
// SENSOR TIMING
// ---------------------------------------------------------------------
static constexpr uint32_t PMS_WARMUP_MS    = 30000;  // fan needs ~30 s (Plantower DS)
static constexpr uint32_t PMS_TIMEOUT_MS   = 10000;  // no frame for 10 s = "not answering"
static constexpr uint32_t MICS_WARMUP_MS   = 180000; // 3 min heater warm-up (ASSUME)
static constexpr uint32_t MICS_SAMPLE_MS   = 1000;   // read gas sensor once a second
static constexpr int      MICS_AVG_SAMPLES = 32;     // ADC readings averaged each time
static constexpr uint32_t HISTORY_STEP_MS  = 600000; // history point every 10 min
static constexpr int      HISTORY_POINTS   = 432;    // 432 x 10 min = 72 hours
static constexpr uint32_t MICS_BASE_SAVE_MS = 6UL * 3600UL * 1000UL; // save gas baseline every 6 h (in clean air only)
static constexpr uint32_t BSEC_STATE_SAVE_MS = 6UL * 3600UL * 1000UL; // save calibration every 6 h

// Temperature correction: the BME680 sits in a warm box next to the
// ESP32, so it reads a little high. Measure with a normal thermometer
// and put the difference here (or set it on the web Settings page).
static constexpr float DEFAULT_TEMP_OFFSET_C = 2.0f; // GUESS until measured

// ---------------------------------------------------------------------
// ALARM THRESHOLDS (sources in docs/THRESHOLDS.md)
// ---------------------------------------------------------------------
// PM2.5 (ug/m3) - US EPA AQI breakpoints, updated Feb 2024
static constexpr float PM25_GOOD_MAX       = 9.0f;
static constexpr float PM25_MODERATE_MAX   = 35.4f;
static constexpr float PM25_SENSITIVE_MAX  = 55.4f;   // "unhealthy for sensitive groups"
static constexpr float PM25_UNHEALTHY_MAX  = 125.4f;
static constexpr float PM25_VERY_UNH_MAX   = 225.4f;
// Smoke spike: PM2.5 jumps by this much within SMOKE_WINDOW_MS
static constexpr float    SMOKE_JUMP_UGM3 = 30.0f;
static constexpr uint32_t SMOKE_WINDOW_MS = 120000;

// BME680 IAQ index (Bosch BSEC scale 0-500)
static constexpr float IAQ_GOOD_MAX = 100.0f;
static constexpr float IAQ_MOD_MAX  = 150.0f;
static constexpr float IAQ_POOR_MAX = 250.0f;   // above this = alarm
static constexpr float IAQ_BAD_MAX  = 350.0f;   // above this = DANGER

// MiCS5524: ratio = (voltage now) / (clean-air baseline voltage)
// Higher voltage = more reducing gas (CO, alcohol, methane, propane...)
// These are STARTING GUESSES - test with a known gas source and adjust.
static constexpr float GAS_WATCH_RATIO = 1.5f;
static constexpr float GAS_ALARM_RATIO = 2.5f;
static constexpr float GAS_DANGER_RATIO = 4.0f;

// Mold / mildew risk (EPA: keep indoor RH below 60 %, ideally 30-50 %)
static constexpr float MOLD_DAMP_RH     = 70.0f; // "damp" hour
static constexpr float MOLD_WET_RH      = 80.0f; // "wet" hour
static constexpr float MOLD_MIN_TEMP_C  = 10.0f; // mold grows slowly when cold
static constexpr float MOLD_MAX_TEMP_C  = 35.0f;
static constexpr float MOLD_WATCH_DAMP_H = 3.0f;  // >=3 damp hours in 24 h -> WATCH
static constexpr float MOLD_HIGH_DAMP_H  = 12.0f; // >=12 damp hours in 24 h -> HIGH
static constexpr float MOLD_HIGH_WET_H   = 6.0f;  // >=6 wet hours in 24 h  -> HIGH
static constexpr float MOLD_WATCH_NOW_RH = 65.0f; // RH right now above this -> at least WATCH

// Buzzer pattern while an alarm is active (and not muted)
static constexpr uint32_t ALARM_REPEAT_MS = 30000; // beep burst every 30 s
static constexpr uint32_t MUTE_FOR_MS     = 3600000; // "Mute 1 h" button

// ---------------------------------------------------------------------
// WI-FI
// ---------------------------------------------------------------------
static constexpr const char* AP_NAME_PREFIX = "AirSensor-"; // + 4 hex digits
static constexpr const char* MDNS_NAME      = "airsensor";  // http://airsensor.local
static constexpr uint32_t STA_CONNECT_TIMEOUT_MS = 20000;
static constexpr uint32_t STA_RETRY_MS           = 60000;
// Lower radio power = lower current peaks on the USB-C supply (risk USB-CC).
// WIFI_POWER_11dBm is plenty for one room. Raise to WIFI_POWER_15dBm if weak.
#define WIFI_TX_POWER WIFI_POWER_11dBm
#define TIMEZONE "PST8PDT,M3.2.0,M11.1.0"   // Pacific time (Lynwood, CA)
