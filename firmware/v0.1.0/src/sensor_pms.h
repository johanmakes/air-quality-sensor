/*
 * sensor_pms.h - PMS5003 dust sensor. See sensor_pms.cpp.
 */
#pragma once
#include <Arduino.h>

void pmsBegin();              // start the serial port
void pmsLoop();               // call often: reads waiting bytes, never blocks
uint32_t pmsMsSinceFrame();   // time since the last good frame (for self-check)
