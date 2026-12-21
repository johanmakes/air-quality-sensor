/*
 * touch_ft6336.cpp - see touch_ft6336.h.
 *
 * How it works: register 0x02 holds how many fingers are touching
 * (0, 1 or 2). Registers 0x03-0x06 hold finger 1's X and Y (12 bits each).
 * There is no "touch" interrupt wire on our board (TP_INT not connected),
 * so we ask the chip about 40 times a second ("polling").
 * The chip's reset pin is only an RC circuit; if touch ever freezes,
 * unplug power for a few seconds.
 *
 * Raw numbers are in portrait (320 wide x 480 tall). config.h has three
 * switches (swap / invert X / invert Y) that turn them into landscape.
 *
 */
#include "touch_ft6336.h"
#include "config.h"
#include <Wire.h>

static bool sOk = false;
static bool sWasDown = false;
static int sLastX = 0, sLastY = 0;
static uint32_t sLastPoll = 0;

static bool readRegs(uint8_t reg, uint8_t* buf, int n) {
  Wire.beginTransmission(ADDR_TOUCH);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)ADDR_TOUCH, n) != n) return false;
  for (int i = 0; i < n; i++) buf[i] = Wire.read();
  return true;
}

uint8_t touchChipId() {
  uint8_t id = 0;
  return readRegs(0xA3, &id, 1) ? id : 0;
}

bool touchBegin() {
  sOk = touchChipId() != 0;
  return sOk;
}

// raw portrait -> screen landscape coordinates
static void mapXY(int rx, int ry, int& x, int& y) {
  if (TOUCH_SWAP_XY) { int t = rx; rx = ry; ry = t; }
  int w = TOUCH_SWAP_XY ? 480 : 320, h = TOUCH_SWAP_XY ? 320 : 480;
  if (TOUCH_INVERT_X) rx = w - 1 - rx;
  if (TOUCH_INVERT_Y) ry = h - 1 - ry;
  x = constrain(rx, 0, w - 1);
  y = constrain(ry, 0, h - 1);
}

static bool poll(bool& down, int& x, int& y) {
  uint8_t b[5];
  if (!readRegs(0x02, b, 5)) return false;
  int n = b[0] & 0x0F;
  down = (n >= 1 && n <= 2);
  if (down) {
    int rx = ((b[1] & 0x0F) << 8) | b[2];
    int ry = ((b[3] & 0x0F) << 8) | b[4];
    mapXY(rx, ry, x, y);
  }
  return true;
}

bool touchIsDown(int& x, int& y) {
  bool d = false;
  if (!sOk || !poll(d, x, y)) return false;
  return d;
}

bool touchGetTap(int& x, int& y) {
  if (!sOk) return false;
  if (millis() - sLastPoll < 25) return false;
  sLastPoll = millis();
  bool down = false; int px = 0, py = 0;
  if (!poll(down, px, py)) return false;
  if (down) { sLastX = px; sLastY = py; sWasDown = true; return false; }
  if (sWasDown) { sWasDown = false; x = sLastX; y = sLastY; return true; }  // finger lifted = tap
  return false;
}
