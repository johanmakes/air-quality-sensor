/*
 * sensor_mics.h - MiCS5524 gas sensor. See sensor_mics.cpp.
 */
#pragma once
#include <Arduino.h>

void  micsBegin();          // set pins (heater stays OFF)
void  micsHeater(bool on);  // turn the heater on/off
float micsReadMv();         // one averaged reading, millivolts (x2 applied)
void  micsLoop();           // call often; samples once a second
