/*
 * display_ui.cpp - the touchscreen: pages, buttons and drawing.
 *
 * Screen: Waveshare 3.5" ST7796S, 480 x 320 in landscape, SPI, write-only.
 * Library: LovyanGFX 1.3.1 by lovyan03 (FreeBSD licence).
 *
 * How the screen works (plain language):
 *  - We draw the whole page into a hidden picture in the XIAO's extra
 *    memory (PSRAM "sprite"), then send it to the screen in one go.
 *    That stops flicker. If PSRAM is missing we draw straight to the
 *    screen instead (works, just flickers a little).
 *  - The page is redrawn once a second, or right after a tap.
 *  - The bottom row has 4 tabs: Home | Details | Mold | Settings.
 *  - The screen has no reset wire on our board, so at start-up we send
 *    the ST7796S "software reset" command (0x01) first, then the normal
 *    start-up commands.
 *
 */
#define LGFX_USE_V1
#include <LovyanGFX.hpp>
#include "display_ui.h"
#include "config.h"
#include "readings.h"
#include "air_logic.h"
#include "touch_ft6336.h"
#include "buzzer.h"
#include "settings.h"
#include "net.h"
#include "selfcheck.h"

// ------------------------------------------------------------------
// Screen driver set-up for OUR wiring
// ------------------------------------------------------------------
// ST7796 panel that sends a software reset before the usual init list
class PanelST7796SwReset : public lgfx::Panel_ST7796 {
 protected:
  const uint8_t* getInitCommands(uint8_t listno) const override {
    // command 0x01 (SWRESET), 0 data bytes, then wait 150 ms; 0xFF 0xFF = end
    static constexpr uint8_t kSwReset[] = { 0x01, 0 + CMD_INIT_DELAY, 150, 0xFF, 0xFF };
    if (listno == 0) return kSwReset;
    return lgfx::Panel_ST7796::getInitCommands(listno - 1);
  }
};

class LGFX : public lgfx::LGFX_Device {
  PanelST7796SwReset _panel;
  lgfx::Bus_SPI _bus;
 public:
  LGFX() {
    auto b = _bus.config();
    b.spi_host = SPI2_HOST;
    b.spi_mode = 0;
    b.freq_write = LCD_SPI_HZ;
    b.freq_read = 8000000;
    b.spi_3wire = false;
    b.use_lock = true;
    b.dma_channel = SPI_DMA_CH_AUTO;
    b.pin_sclk = PIN_LCD_SCK;
    b.pin_mosi = PIN_LCD_MOSI;
    b.pin_miso = -1;            // MISO wire is not connected (write-only)
    b.pin_dc = PIN_LCD_DC;
    _bus.config(b);
    _panel.setBus(&_bus);

    auto p = _panel.config();
    p.pin_cs = PIN_LCD_CS;
    p.pin_rst = -1;             // no reset wire -> software reset above
    p.pin_busy = -1;
    p.panel_width = 320;
    p.panel_height = 480;
    p.readable = false;
    p.invert = LCD_INVERT;
    p.rgb_order = LCD_RGB_ORDER;
    p.bus_shared = false;
    _panel.config(p);
    setPanel(&_panel);
  }
};

static LGFX sLcd;
static LGFX_Sprite sCanvas(&sLcd);
static bool sSprite = false;
static LovyanGFX* g = &sLcd;      // where we draw: sprite or the screen itself

static UiPage sPage = PAGE_HOME;
static uint32_t sLastDraw = 0;
static bool sDirty = true;
static bool sForgetArmed = false;  // "tap again to forget Wi-Fi"
static uint32_t sScreenTestLastTap = 0;
static int sTestX = -1, sTestY = -1;
static uint32_t sAlarmTestUntil = 0;  // "Test alarm" banner shown until this time

static const int W = 480, H = 320;
static const int TOP = 36, TABS_Y = 276;

// colours (RGB565 via color565)
static uint16_t colLevel(AirLevel l) {
  switch (l) {
    case AIR_GOOD:     return lgfx::color565(0, 170, 70);
    case AIR_MODERATE: return lgfx::color565(230, 190, 0);
    case AIR_POOR:     return lgfx::color565(240, 120, 0);
    case AIR_BAD:      return lgfx::color565(210, 20, 30);
    case AIR_DANGER:   return lgfx::color565(130, 0, 150);
    default:           return lgfx::color565(90, 90, 90);
  }
}
static uint16_t colMold(MoldLevel m) {
  switch (m) {
    case MOLD_LOW: return colLevel(AIR_GOOD);
    case MOLD_WATCH: return colLevel(AIR_MODERATE);
    case MOLD_HIGH: return colLevel(AIR_BAD);
    default: return colLevel(AIR_UNKNOWN);
  }
}
static const uint16_t BG = TFT_BLACK, FG = TFT_WHITE;
static const uint16_t PANEL = 0x2124;   // dark grey

// ------------------------------------------------------------------
void uiBegin() {
  sLcd.init();                 // runs SWRESET + ST7796 init list
  sLcd.setRotation(LCD_ROTATION);
  sLcd.fillScreen(BG);
  sCanvas.setPsram(true);
  sCanvas.setColorDepth(16);
  sSprite = sCanvas.createSprite(W, H) != nullptr;
  g = sSprite ? (LovyanGFX*)&sCanvas : (LovyanGFX*)&sLcd;
}

bool uiHasSprite() { return sSprite; }
UiPage uiPage() { return sPage; }
void uiGoTo(UiPage p) { sPage = p; sDirty = true; sForgetArmed = false; if (p == PAGE_SCREENTEST) sScreenTestLastTap = millis(); }

static void present() { if (sSprite) sCanvas.pushSprite(0, 0); }

// small helpers ------------------------------------------------------
static void text(int x, int y, const char* s, const lgfx::IFont* f, uint16_t c, textdatum_t d = top_left) {
  g->setFont(f); g->setTextColor(c); g->setTextDatum(d); g->drawString(s, x, y);
}
static void button(int x, int y, int w, int h, const char* label, uint16_t col) {
  g->fillRoundRect(x, y, w, h, 10, col);
  text(x + w / 2, y + h / 2, label, &fonts::FreeSansBold9pt7b, FG, middle_center);
}
static bool inBox(int tx, int ty, int x, int y, int w, int h) {
  return tx >= x && tx < x + w && ty >= y && ty < y + h;
}

void uiMessage(const char* title, const char* line) {
  g->fillScreen(BG);
  text(W / 2, 120, title, &fonts::FreeSansBold18pt7b, FG, middle_center);
  text(W / 2, 175, line, &fonts::FreeSans12pt7b, FG, middle_center);
  present();
}

void uiColorBars() {
  // Red, green, blue, white from left to right. If the order or colours
  // look different, see LCD_RGB_ORDER / LCD_INVERT in config.h.
  g->fillRect(0, 0, 120, H, TFT_RED);
  g->fillRect(120, 0, 120, H, TFT_GREEN);
  g->fillRect(240, 0, 120, H, TFT_BLUE);
  g->fillRect(360, 0, 120, H, TFT_WHITE);
  text(60, 300, "RED", &fonts::FreeSansBold12pt7b, FG, middle_center);
  text(180, 300, "GREEN", &fonts::FreeSansBold12pt7b, TFT_BLACK, middle_center);
  text(300, 300, "BLUE", &fonts::FreeSansBold12pt7b, FG, middle_center);
  text(420, 300, "WHITE", &fonts::FreeSansBold12pt7b, TFT_BLACK, middle_center);
  present();
}

void uiChecklist(const CheckItem* items, int n, const char* footer) {
  g->fillScreen(BG);
  text(10, 6, "SELF-CHECK", &fonts::FreeSansBold12pt7b, FG);
  text(W - 10, 8, FW_VERSION " / " FW_BOARD, &fonts::FreeSans9pt7b, TFT_LIGHTGREY, top_right);
  int y = 36;
  for (int i = 0; i < n; i++) {
    const char* tag = "OK"; uint16_t c = colLevel(AIR_GOOD);
    if (items[i].status == CHK_WARN) { tag = "CHECK"; c = colLevel(AIR_MODERATE); }
    if (items[i].status == CHK_FAIL) { tag = "FAIL"; c = colLevel(AIR_BAD); }
    if (items[i].status == CHK_INFO) { tag = "INFO"; c = colLevel(AIR_UNKNOWN); }
    g->fillRoundRect(6, y, 66, 20, 5, c);
    text(39, y + 10, tag, &fonts::FreeSansBold9pt7b, FG, middle_center);
    text(80, y + 2, items[i].name, &fonts::FreeSansBold9pt7b, FG);
    text(210, y + 2, items[i].detail, &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
    y += 23;
  }
  if (footer) text(W / 2, H - 14, footer, &fonts::FreeSans9pt7b, TFT_YELLOW, middle_center);
  present();
}

// ------------------------------------------------------------------
// Page parts
// ------------------------------------------------------------------
static void drawTopBar() {
  g->fillRect(0, 0, W, TOP - 2, PANEL);
  text(10, 8, "AIR SENSOR", &fonts::FreeSansBold12pt7b, FG);
  String right = netShortStatus();
  if (!settingsSoundOn()) right = "Sound OFF  " + right;
  else if (buzzerMuteLeftMs()) right = "Muted " + String(buzzerMuteLeftMs() / 60000 + 1) + " min  " + right;
  text(W - 8, 10, right.c_str(), &fonts::FreeSans9pt7b, TFT_LIGHTGREY, top_right);
}

static void drawTabs() {
  const char* names[] = { "Home", "Details", "Mold", "Settings" };
  for (int i = 0; i < 4; i++) {
    bool on = (int)sPage == i;
    g->fillRoundRect(i * 120 + 3, TABS_Y + 2, 114, H - TABS_Y - 4, 8, on ? (uint16_t)TFT_DARKCYAN : PANEL);
    text(i * 120 + 60, TABS_Y + 22, names[i], &fonts::FreeSansBold12pt7b, FG, middle_center);
  }
}

// One small tile on the Home page
static void tile(int x, int y, const char* label, const char* value, const char* sub, uint16_t col) {
  g->fillRoundRect(x, y, 112, 74, 8, PANEL);
  g->fillRect(x, y + 8, 6, 58, col);
  text(x + 12, y + 4, label, &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
  text(x + 12, y + 24, value, &fonts::FreeSansBold12pt7b, FG);
  text(x + 12, y + 52, sub, &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
}

static void drawHome() {
  const Readings& r = gReadings;
  char a[32], b[32];

  // Big status card on the left
  uint16_t c = colLevel(r.overall);
  g->fillRoundRect(6, TOP + 4, 232, 232, 14, c);
  text(122, TOP + 16, "AIR QUALITY", &fonts::FreeSansBold12pt7b, FG, top_center);
  text(122, TOP + 80, airLevelName(r.overall), &fonts::FreeSansBold24pt7b, FG, middle_center);
  if (r.alarm) {
    text(122, TOP + 128, r.alarmText, &fonts::FreeSansBold9pt7b, FG, middle_center);
    if (!buzzerMutedNow()) text(122, TOP + 200, "Tap here: mute 1 hour", &fonts::FreeSans9pt7b, FG, middle_center);
    else text(122, TOP + 200, "Alarm sound muted", &fonts::FreeSans9pt7b, FG, middle_center);
  } else {
    const char* tip = "Air looks fine";
    if (r.overall == AIR_UNKNOWN) tip = "Sensors warming up...";
    else if (r.overall == AIR_MODERATE) tip = "OK for most people";
    else if (r.overall == AIR_POOR) tip = "Sensitive people: take care";
    text(122, TOP + 140, tip, &fonts::FreeSans9pt7b, FG, middle_center);
  }
  snprintf(a, sizeof a, "Mold risk: %s", moldLevelName(r.mold));
  text(122, TOP + 170, a, &fonts::FreeSansBold9pt7b, FG, middle_center);

  // Six tiles on the right (2 columns x 3 rows)
  int x1 = 244, x2 = 362, y = TOP + 4;
  // Dust
  if (r.pmsOk && r.pmsWarm) { snprintf(a, sizeof a, "%.0f", r.pm25Avg); snprintf(b, sizeof b, "AQI %d", r.pmAqi); }
  else { snprintf(a, sizeof a, "--"); snprintf(b, sizeof b, r.pmsOk ? "warming up" : "no sensor"); }
  tile(x1, y, "PM2.5 ug/m3", a, b, colLevel(r.pmLevel));
  // VOC / IAQ
  if (r.bmeOk && r.iaqAccuracy > 0) { snprintf(a, sizeof a, "%.0f", r.iaq); snprintf(b, sizeof b, "accuracy %u/3", r.iaqAccuracy); }
  else { snprintf(a, sizeof a, "--"); snprintf(b, sizeof b, r.bmeOk ? "learning room" : "no sensor"); }
  tile(x2, y, "VOC (IAQ)", a, b, colLevel(r.iaqLevel));
  y += 79;
  // Gas
  if (r.micsPresent && r.micsWarm) { snprintf(a, sizeof a, "x%.2f", r.gasRatio); snprintf(b, sizeof b, "vs clean air"); }
  else { snprintf(a, sizeof a, "--"); snprintf(b, sizeof b, r.micsPresent ? "heating up" : "no sensor"); }
  tile(x1, y, "Gas (CO etc.)", a, b, colLevel(r.gasLevel));
  // Temperature
  if (r.bmeOk && r.rh > 0) { snprintf(a, sizeof a, "%.1f C", r.tempC); snprintf(b, sizeof b, "%.0f F", r.tempC * 9 / 5 + 32); }
  else { snprintf(a, sizeof a, "--"); snprintf(b, sizeof b, " "); }
  tile(x2, y, "Temperature", a, b, colLevel(AIR_UNKNOWN));
  y += 79;
  // Humidity
  if (r.bmeOk && r.rh > 0) { snprintf(a, sizeof a, "%.0f %%", r.rh); snprintf(b, sizeof b, r.rh > 60 ? "too damp" : (r.rh < 30 ? "dry" : "good")); }
  else { snprintf(a, sizeof a, "--"); snprintf(b, sizeof b, " "); }
  tile(x1, y, "Humidity", a, b, r.rh > 60 ? colLevel(AIR_MODERATE) : colLevel(AIR_GOOD));
  // Mold
  snprintf(b, sizeof b, "%.1f damp h/24h", r.dampHours24);
  tile(x2, y, "Mold risk", moldLevelName(r.mold), b, colMold(r.mold));
}

static void drawDetails() {
  const Readings& r = gReadings;
  char s[64];
  int y = TOP + 6;
  auto line = [&](const char* k, const char* v) {
    text(12, y, k, &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
    text(200, y, v, &fonts::FreeSansBold9pt7b, FG);
    y += 21;
  };
  snprintf(s, sizeof s, "%.0f / %.0f / %.0f  (avg %.1f)", r.pm1, r.pm25, r.pm10, r.pm25Avg); line("PM1 / PM2.5 / PM10", s);
  snprintf(s, sizeof s, "%s, %lu frames, %lu bad", r.pmsOk ? "OK" : "NOT ANSWERING", (unsigned long)r.pmsFrames, (unsigned long)r.pmsBadFrames); line("Dust sensor", s);
  snprintf(s, sizeof s, "%.0f (accuracy %u/3)", r.iaq, r.iaqAccuracy); line("IAQ index", s);
  snprintf(s, sizeof s, "%.0f ppm (estimate)", r.co2eq); line("CO2 equivalent", s);
  snprintf(s, sizeof s, "%.2f ppm (estimate)", r.bvoc); line("Breath VOC", s);
  snprintf(s, sizeof s, "%.1f C  %.0f %%  %.0f hPa", r.tempC, r.rh, r.pressureHpa); line("Temp / RH / pressure", s);
  snprintf(s, sizeof s, "%.0f kOhm  (%s)", r.gasOhm / 1000, r.bmeIs688 ? "BME688" : "BME680"); line("BME gas resistance", s);
  snprintf(s, sizeof s, "%.0f mV, base %.0f mV, x%.2f", r.micsMv, r.micsBaseMv, r.gasRatio); line("MiCS gas sensor", s);
  snprintf(s, sizeof s, "%s%s", r.micsHeaterOn ? "heater ON" : "heater OFF", r.micsWarm ? ", warm" : ", warming up"); line("MiCS heater", s);
  snprintf(s, sizeof s, "%lu min", (unsigned long)(millis() / 60000)); line("Running for", s);
  line("Network", netStatusLine().c_str());
}

static void drawMold() {
  const Readings& r = gReadings;
  char s[64];
  g->fillRoundRect(6, TOP + 4, 200, 120, 12, colMold(r.mold));
  text(106, TOP + 14, "MOLD RISK", &fonts::FreeSansBold12pt7b, FG, top_center);
  text(106, TOP + 104, "indicator (estimate)", &fonts::FreeSans9pt7b, FG, middle_center);
  text(106, TOP + 80, moldLevelName(r.mold), &fonts::FreeSansBold24pt7b, FG, middle_center);

  int y = TOP + 8;
  auto line = [&](const char* k, const char* v) {
    text(218, y, k, &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
    text(360, y, v, &fonts::FreeSansBold9pt7b, FG);
    y += 22;
  };
  snprintf(s, sizeof s, "%.0f %%", r.rh); line("Humidity now", s);
  snprintf(s, sizeof s, "%.1f h", r.dampHours24); line("Damp (>=70%) 24h", s);
  snprintf(s, sizeof s, "%.1f h", r.wetHours24); line("Wet (>=80%) 24h", s);
  snprintf(s, sizeof s, "%.1f C", r.dewPointC); line("Dew point", s);
  snprintf(s, sizeof s, "%.1f of 72 h", r.historyHours); line("History", s);

  // Humidity graph, last 24 h (one bar per 10 minutes)
  static HistoryPoint pts[HISTORY_POINTS];
  int n = historyCopy(pts, HISTORY_POINTS);
  int gx = 10, gy = TOP + 132, gw = 460, gh = 100;
  g->drawRect(gx, gy, gw, gh, TFT_DARKGREY);
  int y70 = gy + gh - (70 * gh / 100);
  g->drawFastHLine(gx, y70, gw, TFT_ORANGE);
  text(gx + gw - 4, y70 - 14, "70%", &fonts::Font0, TFT_ORANGE, top_right);
  int start = n > 144 ? n - 144 : 0;
  float bw = gw / 144.0f;
  for (int i = start; i < n; i++) {
    if (pts[i].rh == 255) continue;
    int hgt = pts[i].rh * gh / 100;
    uint16_t c = pts[i].rh >= MOLD_WET_RH ? colLevel(AIR_BAD) : (pts[i].rh >= MOLD_DAMP_RH ? colLevel(AIR_MODERATE) : TFT_DARKCYAN);
    g->fillRect(gx + (int)((i - start) * bw), gy + gh - hgt, (int)bw + 1, hgt, c);
  }
  text(gx, gy + gh + 2, "humidity, last 24 h (10-min steps). Shows damp conditions; it cannot see mold itself.", &fonts::Font0, TFT_LIGHTGREY);
}

// Settings page buttons: 2 columns x 3 rows
static const int NCOL = 3, NROW = 3;
static const int BX[NCOL] = { 6, 164, 322 }, BY[NROW] = { TOP + 4, TOP + 62, TOP + 120 }, BW = 152, BH = 52;
// Button numbers: row * 3 + column
enum { B_SOUND = 0, B_QR, B_SELFTEST, B_SCREEN, B_ALARMTEST, B_FORGET, B_RESTART };

static void drawSettings() {
  auto b = [&](int id, const char* label, uint16_t col) { button(BX[id % NCOL], BY[id / NCOL], BW, BH, label, col); };
  b(B_SOUND, settingsSoundOn() ? "Sound: ON" : "Sound: OFF", settingsSoundOn() ? (uint16_t)TFT_DARKGREEN : (uint16_t)TFT_MAROON);
  b(B_QR, "Login QR", TFT_NAVY);
  b(B_SELFTEST, "Self-check", TFT_NAVY);
  b(B_SCREEN, "Screen test", TFT_NAVY);
  b(B_ALARMTEST, "Test alarm", TFT_NAVY);
  b(B_FORGET, sForgetArmed ? "Tap again!" : "Forget Wi-Fi", sForgetArmed ? (uint16_t)TFT_RED : PANEL);
  b(B_RESTART, "Restart", PANEL);
  int y = TOP + 180;
  String pin = "PIN (web settings/updates): " + settingsPin();
  text(10, y, pin.c_str(), &fonts::FreeSansBold9pt7b, TFT_YELLOW); y += 20;
  text(10, y, netStatusLine().c_str(), &fonts::FreeSans9pt7b, FG); y += 20;
  String v = String("Firmware ") + FW_VERSION + " for " + FW_BOARD;
  text(10, y, v.c_str(), &fonts::FreeSans9pt7b, TFT_LIGHTGREY);
}

static void drawQr() {
  g->fillScreen(TFT_WHITE);
  String payload = netQrPayload();
  g->qrcode(payload.c_str(), 10, 10, 300, 1);   // auto-grows the QR version
  g->setTextColor(TFT_BLACK);
  int y = 20;
  text(320, y, "Scan with", &fonts::FreeSansBold12pt7b, TFT_BLACK); y += 26;
  text(320, y, "your phone", &fonts::FreeSansBold12pt7b, TFT_BLACK); y += 36;
  // help text, wrapped by hand at "|" characters
  String help = netQrHelp();
  int from = 0;
  while (from < (int)help.length()) {
    int bar = help.indexOf('|', from);
    if (bar < 0) bar = help.length();
    text(320, y, help.substring(from, bar).c_str(), &fonts::FreeSans9pt7b, TFT_BLACK);
    y += 19; from = bar + 1;
  }
  g->fillRoundRect(330, 260, 140, 50, 10, TFT_DARKGREEN);
  text(400, 285, "Done", &fonts::FreeSansBold12pt7b, FG, middle_center);
}

static void drawScreenTest() {
  // colour bars on top, touch test area below
  g->fillRect(0, 0, 120, 60, TFT_RED);
  g->fillRect(120, 0, 120, 60, TFT_GREEN);
  g->fillRect(240, 0, 120, 60, TFT_BLUE);
  g->fillRect(360, 0, 120, 60, TFT_WHITE);
  text(W / 2, 70, "Bars should read: RED GREEN BLUE WHITE", &fonts::FreeSans9pt7b, FG, top_center);
  text(W / 2, 92, "Tap the 4 corners: the cross must land under your finger.", &fonts::FreeSans9pt7b, FG, top_center);
  text(W / 2, 114, "Leaves by itself after 20 s without a tap.", &fonts::FreeSans9pt7b, TFT_LIGHTGREY, top_center);
  for (int i = 0; i < 4; i++) {   // corner targets
    int cx = (i & 1) ? W - 20 : 20, cy = (i & 2) ? H - 20 : 150;
    g->drawCircle(cx, cy, 12, TFT_YELLOW);
  }
  if (sTestX >= 0) {
    g->drawFastHLine(sTestX - 15, sTestY, 30, TFT_CYAN);
    g->drawFastVLine(sTestX, sTestY - 15, 30, TFT_CYAN);
    char s[32]; snprintf(s, sizeof s, "x=%d y=%d", sTestX, sTestY);
    text(W / 2, 200, s, &fonts::FreeSansBold12pt7b, TFT_CYAN, top_center);
  }
}

// Red banner across the top bar while an alarm is active. It is shown on
// EVERY page and stays even when the sound is muted (mute = sound only).
static void drawAlarmBanner() {
  // a REAL alarm always wins over the test banner
  bool test = !gReadings.alarm && sAlarmTestUntil && (int32_t)(sAlarmTestUntil - millis()) > 0;
  if (!gReadings.alarm && !test) return;
  uint16_t c = colLevel(test ? AIR_BAD : gReadings.overall);
  g->fillRect(0, 0, W, TOP - 2, c);
  String s = test ? String("ALARM TEST") : String("ALARM: ") + gReadings.alarmText;
  if (!test && buzzerMutedNow()) s += "  (sound muted)";
  text(W / 2, TOP / 2 - 1, s.c_str(), &fonts::FreeSansBold12pt7b, FG, middle_center);
}

static void redraw() {
  if (sPage == PAGE_QR) { drawQr(); present(); return; }
  g->fillScreen(BG);
  if (sPage == PAGE_SCREENTEST) { drawScreenTest(); present(); return; }
  drawTopBar();
  drawAlarmBanner();
  switch (sPage) {
    case PAGE_HOME: drawHome(); break;
    case PAGE_DETAILS: drawDetails(); break;
    case PAGE_MOLD: drawMold(); break;
    case PAGE_SETTINGS: drawSettings(); break;
    default: break;
  }
  drawTabs();
  present();
}

// ------------------------------------------------------------------
// Taps
// ------------------------------------------------------------------
static void handleTap(int x, int y) {
  if (sPage == PAGE_SCREENTEST) { sTestX = x; sTestY = y; sScreenTestLastTap = millis(); sDirty = true; return; }
  if (sPage == PAGE_QR) {
    if (inBox(x, y, 320, 250, 160, 70)) { settingsSetSetupDone(true); uiGoTo(PAGE_HOME); }
    return;
  }
  buzzerChirp(20);   // tiny click so you know the tap registered
  if (y >= TABS_Y) { uiGoTo((UiPage)constrain(x / 120, 0, 3)); return; }

  if (sPage == PAGE_HOME) {
    if (inBox(x, y, 6, TOP + 4, 232, 232) && gReadings.alarm) { buzzerMuteFor(MUTE_FOR_MS); sDirty = true; }
    return;
  }
  if (sPage != PAGE_SETTINGS) return;
  int col = -1, row = -1;
  for (int c = 0; c < NCOL; c++) if (x >= BX[c] && x < BX[c] + BW) col = c;
  for (int r = 0; r < NROW; r++) if (y >= BY[r] && y < BY[r] + BH) row = r;
  if (col < 0 || row < 0) { sForgetArmed = false; sDirty = true; return; }
  int id = row * NCOL + col;
  if (id != B_FORGET) sForgetArmed = false;
  switch (id) {
    case B_SOUND: settingsSetSoundOn(!settingsSoundOn()); break;
    case B_QR: uiGoTo(PAGE_QR); break;
    case B_SELFTEST: selfCheckRun(true); break;
    case B_SCREEN: sTestX = -1; uiGoTo(PAGE_SCREENTEST); break;
    case B_ALARMTEST:
      // Plays the real alarm pattern even if muted, and shows a banner,
      // so you can check the buzzer and the screen warning work.
      sAlarmTestUntil = millis() + 4000;
      buzzerTest();
      break;
    case B_FORGET:
      if (sForgetArmed) { netForgetWifi(); sForgetArmed = false; }
      else sForgetArmed = true;
      break;
    case B_RESTART: uiMessage("Restarting...", ""); delay(300); ESP.restart(); break;
    default: break;
  }
  sDirty = true;
}

void uiLoop() {
  int x, y;
  if (touchGetTap(x, y)) handleTap(x, y);

  // first-time login: keep the QR on screen until someone logs in
  static bool autoQr = false;   // true = the QR was opened automatically
  if (netShowQrNow() && sPage != PAGE_QR && sPage != PAGE_SCREENTEST) { uiGoTo(PAGE_QR); autoQr = true; }
  if (autoQr && !netShowQrNow()) {
    // the phone opened the page: the QR leaves by itself (first time only)
    autoQr = false;
    if (sPage == PAGE_QR) uiGoTo(PAGE_HOME);
  }
  if (sPage == PAGE_SCREENTEST && millis() - sScreenTestLastTap > 20000) uiGoTo(PAGE_SETTINGS);

  if (sAlarmTestUntil && (int32_t)(sAlarmTestUntil - millis()) <= 0) { sAlarmTestUntil = 0; sDirty = true; }
  uint32_t period = (sPage == PAGE_QR) ? 5000 : 1000;
  if (sDirty || millis() - sLastDraw > period) {
    sDirty = false;
    sLastDraw = millis();
    redraw();
  }
}
