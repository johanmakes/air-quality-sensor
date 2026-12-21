/*
 * sensor_bme.h - BME680/BME688 via Bosch BSEC2. See sensor_bme.cpp.
 */
#pragma once
#include <Arduino.h>

bool bmeBegin();                // needs Wire started; false = not found
void bmeLoop();                 // call often
void bmeSaveState();            // store learned calibration in flash
void bmeSetTempOffset(float c); // degrees C to subtract (box self-heating)
int  bmeLastStatus();           // last Bosch status code (0 = OK)
uint8_t bmeAddress();           // I2C address actually used (0x77 or 0x76)
