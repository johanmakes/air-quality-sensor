/*
 * touch_ft6336.h - FT6336U capacitive touch chip on the screen module.
 * Talks over the shared I2C bus (same wires as the BME680).
 */
#pragma once
#include <Arduino.h>

bool touchBegin();                      // true if the chip answers
uint8_t touchChipId();                  // 0x64 expected for FT6336U (self-check)
// Polls the chip (max every 25 ms). Returns true ONCE per finger lift
// ("tap") and gives the screen position of that tap.
bool touchGetTap(int& x, int& y);
bool touchIsDown(int& x, int& y);       // finger on the glass right now?
