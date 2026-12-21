/*
 * selfcheck.h - boot self-check: shows on the screen which parts answer.
 */
#pragma once
#include <Arduino.h>

enum CheckStatus : uint8_t { CHK_PASS = 0, CHK_WARN, CHK_FAIL, CHK_INFO };

struct CheckItem {
  char name[16];      // e.g. "Dust PMS5003"
  char detail[56];    // e.g. "frame OK, PM2.5 = 4"
  CheckStatus status;
};

static constexpr int MAX_CHECKS = 12;

// Runs every check, draws the results, then waits (up to 20 s, or a tap).
void selfCheckRun(bool waitForUser);
const CheckItem* selfCheckItems(int& count);
String selfCheckJson();          // same results for the web page
String i2cScanText();            // e.g. "0x38 0x77"
