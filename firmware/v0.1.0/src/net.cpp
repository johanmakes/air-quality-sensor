/*
 * net.cpp - Wi-Fi, one-time login QR, web page/app, OTA updates.
 *
 * How it works (plain language):
 *  HOTSPOT: The sensor makes its own Wi-Fi network called
 *    "AirSensor-XXXX" with a random password (made on first boot).
 *    This works anywhere - even with no Wi-Fi around.
 *  LOGIN QR: On first boot the screen shows a QR code. Scanning it makes
 *    the phone join the hotspot (standard "WIFI:" QR format). The phone
 *    then opens http://192.168.4.1 by itself ("captive portal": we answer
 *    every web address with our page). Once the page has been opened,
 *    the QR goes away for good (it can be shown again from Settings).
 *  HOME WI-FI (optional): On the web Settings page you can type your
 *    home Wi-Fi name and password. Then the sensor joins it, the hotspot
 *    switches off, and the page is at http://airsensor.local or the IP
 *    shown on screen. If home Wi-Fi is lost, the hotspot comes back.
 *  UPDATES (OTA): New firmware is sent over Wi-Fi, either from
 *    PlatformIO ("ota" upload) or by uploading firmware.bin on the
 *    /update page. Both need the 6-digit PIN shown on the screen.
 *    We do NOT use the XIAO's USB port while it sits in the board
 *    (risk X1: power could flow back into the computer).
 *
 * Libraries: ESP32 Arduino core 3.3 (WiFi, WebServer, DNSServer, ESPmDNS,
 *   ArduinoOTA, Update) - Espressif, LGPL-2.1 / Apache-2.0.
 */
#include "net.h"
#include "config.h"
#include "readings.h"
#include "air_logic.h"
#include "settings.h"
#include "buzzer.h"
#include "display_ui.h"
#include "selfcheck.h"
#include "sensor_bme.h"
#include "web_page.h"
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include <Update.h>
#include <time.h>

static WebServer sServer(80);
static DNSServer sDns;
static String sApName;
static bool sApOn = false;
static bool sStaWanted = false;
static uint32_t sStaStartMs = 0, sStaConnectedSince = 0, sLastRetry = 0;
static bool sTimeStarted = false;
static bool sOtaStarted = false;

// ------------------------------------------------------------------
static void startAp() {
  if (sApOn) return;
  WiFi.mode(sStaWanted ? WIFI_AP_STA : WIFI_AP);
  WiFi.softAP(sApName.c_str(), settingsApPass().c_str());
  WiFi.setTxPower(WIFI_TX_POWER);
  sDns.start(53, "*", WiFi.softAPIP());   // captive portal: every name -> us
  sApOn = true;
}

static void stopAp() {
  if (!sApOn) return;
  sDns.stop();
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_TX_POWER);
  sApOn = false;
}

static void startSta() {
  String ssid = settingsWifiSsid();
  sStaWanted = ssid.length() > 0;
  if (!sStaWanted) return;
  WiFi.mode(sApOn ? WIFI_AP_STA : WIFI_STA);
  WiFi.setTxPower(WIFI_TX_POWER);
  WiFi.begin(ssid.c_str(), settingsWifiPass().c_str());
  sStaStartMs = sLastRetry = millis();
}

static bool staUp() { return sStaWanted && WiFi.status() == WL_CONNECTED; }

// ------------------------------------------------------------------
// Web handlers
// ------------------------------------------------------------------
static bool checkAuth() {
  if (sServer.authenticate("admin", settingsPin().c_str())) return true;
  sServer.requestAuthentication(BASIC_AUTH, "Air Sensor (user admin, password = PIN on screen)");
  return false;
}

// Captive portal: phones test "is there internet?" with special URLs.
// Anything not addressed to us gets sent to our main page.
static bool captiveRedirect() {
  String host = sServer.hostHeader();
  if (!sApOn) return false;
  if (host == WiFi.softAPIP().toString() || host.startsWith(MDNS_NAME)) return false;
  sServer.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
  sServer.send(302, "text/plain", "");
  return true;
}

static void handleRoot() {
  if (captiveRedirect()) return;
  settingsSetSetupDone(true);           // someone opened the page = "logged in"
  sServer.send_P(200, "text/html", INDEX_HTML);
}

static void handleApi() {
  const Readings& r = gReadings;
  char b[1100];
  snprintf(b, sizeof b,
    "{\"fw\":\"%s\",\"board\":\"%s\",\"uptimeS\":%lu,\"time\":%lu,"
    "\"level\":\"%s\",\"alarm\":%s,\"alarmText\":\"%s\",\"muted\":%s,\"soundOn\":%s,"
    "\"pmOk\":%s,\"pmWarm\":%s,\"pm1\":%.0f,\"pm25\":%.0f,\"pm25avg\":%.1f,\"pm10\":%.0f,\"aqi\":%d,\"pmLevel\":\"%s\",\"smokeSpike\":%s,"
    "\"bmeOk\":%s,\"tempC\":%.2f,\"rh\":%.1f,\"hPa\":%.1f,\"iaq\":%.1f,\"iaqAcc\":%u,\"co2eq\":%.0f,\"bvoc\":%.2f,\"gasOhm\":%.0f,\"iaqLevel\":\"%s\","
    "\"micsWarm\":%s,\"micsPresent\":%s,\"micsMv\":%.0f,\"micsBaseMv\":%.0f,\"gasRatio\":%.3f,\"gasLevel\":\"%s\","
    "\"mold\":\"%s\",\"damp24\":%.2f,\"wet24\":%.2f,\"dew\":%.1f,\"histH\":%.1f}",
    FW_VERSION, FW_BOARD, (unsigned long)(millis() / 1000), (unsigned long)netUnixTime(),
    airLevelName(r.overall), r.alarm ? "true" : "false", r.alarmText,
    buzzerMutedNow() ? "true" : "false", settingsSoundOn() ? "true" : "false",
    r.pmsOk ? "true" : "false", r.pmsWarm ? "true" : "false", r.pm1, r.pm25, r.pm25Avg, r.pm10, r.pmAqi,
    airLevelName(r.pmLevel), r.smokeSpike ? "true" : "false",
    r.bmeOk ? "true" : "false", r.tempC, r.rh, r.pressureHpa, r.iaq, r.iaqAccuracy, r.co2eq, r.bvoc, r.gasOhm,
    airLevelName(r.iaqLevel),
    r.micsWarm ? "true" : "false", r.micsPresent ? "true" : "false", r.micsMv, r.micsBaseMv, r.gasRatio,
    airLevelName(r.gasLevel),
    moldLevelName(r.mold), r.dampHours24, r.wetHours24, isnan(r.dewPointC) ? 0.0f : r.dewPointC, r.historyHours);
  sServer.sendHeader("Cache-Control", "no-store");
  sServer.send(200, "application/json", b);
}

static HistoryPoint sHistCopy[HISTORY_POINTS];

static void handleHistoryJson() {
  int n = historyCopy(sHistCopy, HISTORY_POINTS);
  sServer.setContentLength(CONTENT_LENGTH_UNKNOWN);
  sServer.send(200, "application/json", "");
  // send one array at a time, in small pieces, to save memory
  auto arr = [&](const char* name, int which) {
    String s = String("\"") + name + "\":[";
    for (int i = 0; i < n; i++) {
      const HistoryPoint& p = sHistCopy[i];
      float v = -1;
      if (which == 0) v = p.rh == 255 ? -1 : p.rh;
      if (which == 1) v = p.pm25x10 == 0xFFFF ? -1 : p.pm25x10 / 10.0f;
      if (which == 2) v = p.tempC10 / 10.0f;
      if (which == 3) v = p.iaq == 0xFFFF ? -1 : p.iaq;
      if (which == 4) v = p.gasRatio100 == 0xFFFF ? -1 : p.gasRatio100 / 100.0f;
      if (i) s += ",";
      s += String(v, (which == 4) ? 2 : 1);
      if (s.length() > 1000) { sServer.sendContent(s); s = ""; }
    }
    s += "]";
    sServer.sendContent(s);
  };
  sServer.sendContent("{\"stepMin\":10,");
  arr("rh", 0); sServer.sendContent(",");
  arr("pm25", 1); sServer.sendContent(",");
  arr("tempC", 2); sServer.sendContent(",");
  arr("iaq", 3); sServer.sendContent(",");
  arr("gasRatio", 4);
  sServer.sendContent("}");
  sServer.sendContent("");   // end of chunked reply
}

// CSV for spreadsheets / poster graphs (graphs of testing data)
static void handleCsv() {
  int n = historyCopy(sHistCopy, HISTORY_POINTS);
  sServer.sendHeader("Content-Disposition", "attachment; filename=air-sensor-history.csv");
  sServer.setContentLength(CONTENT_LENGTH_UNKNOWN);
  sServer.send(200, "text/csv", "");
  sServer.sendContent("unix_time,local_time,uptime_min,temp_C,rh_pct,pm25_ugm3,iaq,gas_ratio\n");
  String s;
  for (int i = 0; i < n; i++) {
    const HistoryPoint& p = sHistCopy[i];
    char t[24] = "";
    if (p.unixTime) { time_t tt = p.unixTime; struct tm tmv; localtime_r(&tt, &tmv); strftime(t, sizeof t, "%Y-%m-%d %H:%M", &tmv); }
    char line[128];
    snprintf(line, sizeof line, "%lu,%s,%lu,%.1f,%s,%s,%s,%s\n",
      (unsigned long)p.unixTime, t, (unsigned long)p.uptimeMin, p.tempC10 / 10.0f,
      p.rh == 255 ? "" : String(p.rh).c_str(),
      p.pm25x10 == 0xFFFF ? "" : String(p.pm25x10 / 10.0f, 1).c_str(),
      p.iaq == 0xFFFF ? "" : String(p.iaq).c_str(),
      p.gasRatio100 == 0xFFFF ? "" : String(p.gasRatio100 / 100.0f, 2).c_str());
    s += line;
    if (s.length() > 1000) { sServer.sendContent(s); s = ""; }
  }
  if (s.length()) sServer.sendContent(s);
  sServer.sendContent("");
}

static String htmlEscape(const String& in) {
  String o;
  for (char c : in) {
    if (c == '<') o += "&lt;"; else if (c == '>') o += "&gt;";
    else if (c == '"') o += "&quot;"; else if (c == '&') o += "&amp;"; else o += c;
  }
  return o;
}

static void handleSettingsGet() {
  if (!checkAuth()) return;
  String h = FPSTR(SETTINGS_HTML_HEAD);
  h += "<h2>Settings</h2><form method='POST' action='/settings'>";
  h += "<label>Home Wi-Fi name (leave empty = hotspot only)</label><input name='ssid' value='" + htmlEscape(settingsWifiSsid()) + "'>";
  h += "<label>Home Wi-Fi password</label><input name='pass' type='password' placeholder='(unchanged)'>";
  h += "<label>Temperature correction, C (subtract; box self-heating)</label><input name='toff' value='" + String(settingsTempOffset(), 1) + "'>";
  h += String("<label>Alarm sound</label><select name='sound'><option value='1'") + (settingsSoundOn() ? " selected" : "") +
       ">On</option><option value='0'" + (settingsSoundOn() ? "" : " selected") + ">Off</option></select>";
  h += "<button>Save</button></form>";
  h += "<p class='small'>Hotspot: " + sApName + " / password " + htmlEscape(settingsApPass()) + "<br>Firmware " FW_VERSION " for " FW_BOARD "</p>";
  h += "<p><a href='/'>Back</a></p></body></html>";
  sServer.send(200, "text/html", h);
}

static void handleSettingsPost() {
  if (!checkAuth()) return;
  bool wifiChanged = false;
  if (sServer.hasArg("ssid")) {
    String ssid = sServer.arg("ssid"); ssid.trim();
    String pass = sServer.arg("pass");
    if (ssid != settingsWifiSsid() || pass.length()) {
      settingsSetWifi(ssid, pass.length() ? pass : (ssid == settingsWifiSsid() ? settingsWifiPass() : String("")));
      wifiChanged = true;
    }
  }
  if (sServer.hasArg("toff")) {
    float t = constrain(sServer.arg("toff").toFloat(), -5.0f, 10.0f);
    settingsSetTempOffset(t);
    bmeSetTempOffset(t);
  }
  if (sServer.hasArg("sound")) settingsSetSoundOn(sServer.arg("sound") == "1");
  String h = FPSTR(SETTINGS_HTML_HEAD);
  h += "<h2>Saved.</h2>";
  if (wifiChanged) h += "<p>The sensor will now try to join <b>" + htmlEscape(settingsWifiSsid()) +
                        "</b>. If it works, open <b>http://airsensor.local</b> (or the address on the screen) "
                        "from a device on that Wi-Fi. If it fails, the hotspot stays on.</p>";
  h += "<p><a href='/'>Back</a></p></body></html>";
  sServer.send(200, "text/html", h);
  if (wifiChanged) { delay(300); WiFi.disconnect(false); startSta(); }
}

static void handleUpdateGet() {
  if (!checkAuth()) return;
  sServer.send_P(200, "text/html", UPDATE_HTML);
}

static bool sUploadAuthed = false;

static void handleUpdateUpload() {
  HTTPUpload& up = sServer.upload();
  if (up.status == UPLOAD_FILE_START) {
    sUploadAuthed = sServer.authenticate("admin", settingsPin().c_str());
    if (!sUploadAuthed) return;
    uiMessage("Updating firmware", "Do not unplug...");
    bmeSaveState();                                   // keep learned calibration
    Update.begin(UPDATE_SIZE_UNKNOWN);
  } else if (up.status == UPLOAD_FILE_WRITE && sUploadAuthed) {
    Update.write(up.buf, up.currentSize);
  } else if (up.status == UPLOAD_FILE_END && sUploadAuthed) {
    Update.end(true);
  }
}

static void handleUpdateDone() {
  if (!sUploadAuthed) { sServer.requestAuthentication(); return; }
  bool ok = !Update.hasError() && Update.isFinished();
  sServer.send(200, "text/html", ok ? "<h2>Update OK - restarting...</h2><a href='/'>Back</a>"
                                    : "<h2>Update FAILED</h2><p>Old firmware kept. Check the file and try again.</p>");
  if (ok) { delay(500); ESP.restart(); }
  else uiGoTo(PAGE_HOME);
}

static void handleMute() {
  buzzerMuteFor(MUTE_FOR_MS);
  sServer.send(200, "text/plain", "muted");
}

static void handleSelfCheck() { sServer.send(200, "application/json", selfCheckJson()); }

// ------------------------------------------------------------------
static void startOta() {
  if (sOtaStarted) return;
  ArduinoOTA.setHostname((String(MDNS_NAME)).c_str());
  ArduinoOTA.setPassword(settingsPin().c_str());
  ArduinoOTA.onStart([]() { bmeSaveState(); uiMessage("Updating firmware", "Do not unplug..."); });
  ArduinoOTA.onError([](ota_error_t e) { uiMessage("Update failed", "Old firmware kept"); });
  ArduinoOTA.setMdnsEnabled(false);   // we start mDNS ourselves below
  ArduinoOTA.begin();
  MDNS.begin(MDNS_NAME);
  MDNS.addService("http", "tcp", 80);
  MDNS.enableArduino(3232, true);     // PlatformIO finds us as airsensor.local
  sOtaStarted = true;
}

void netBegin() {
  uint8_t mac[6];
  WiFi.macAddress(mac);
  char n[32];
  snprintf(n, sizeof n, "%s%02X%02X", AP_NAME_PREFIX, mac[4], mac[5]);
  sApName = n;
  WiFi.persistent(false);      // we store Wi-Fi details ourselves
  WiFi.setSleep(true);         // modem sleep: lower average current
  startSta();
  if (!sStaWanted) startAp();  // no home Wi-Fi saved -> hotspot

  sServer.on("/", HTTP_GET, handleRoot);
  sServer.on("/api", HTTP_GET, handleApi);
  sServer.on("/api/history", HTTP_GET, handleHistoryJson);
  sServer.on("/api/selfcheck", HTTP_GET, handleSelfCheck);
  sServer.on("/history.csv", HTTP_GET, handleCsv);
  sServer.on("/settings", HTTP_GET, handleSettingsGet);
  sServer.on("/settings", HTTP_POST, handleSettingsPost);
  sServer.on("/update", HTTP_GET, handleUpdateGet);
  sServer.on("/update", HTTP_POST, handleUpdateDone, handleUpdateUpload);
  sServer.on("/mute", HTTP_POST, handleMute);
  sServer.onNotFound([]() { if (!captiveRedirect()) sServer.send(404, "text/plain", "Not found"); });
  const char* keep[] = { "Host" };
  sServer.collectHeaders(keep, 1);
  sServer.begin();
  startOta();
}

void netLoop() {
  uint32_t now = millis();
  if (sApOn) sDns.processNextRequest();
  sServer.handleClient();
  ArduinoOTA.handle();

  if (sStaWanted) {
    if (staUp()) {
      if (!sStaConnectedSince) sStaConnectedSince = now;
      if (!sTimeStarted) { configTzTime(TIMEZONE, "pool.ntp.org", "time.nist.gov"); sTimeStarted = true; }
      // home Wi-Fi stable for 60 s and setup done -> switch hotspot off
      if (sApOn && settingsSetupDone() && now - sStaConnectedSince > 60000) stopAp();
    } else {
      sStaConnectedSince = 0;
      if (!sApOn && now - sStaStartMs > STA_CONNECT_TIMEOUT_MS) startAp();  // fallback hotspot
      if (now - sLastRetry > STA_RETRY_MS) { sLastRetry = now; WiFi.reconnect(); }
    }
  } else if (!sApOn) {
    startAp();
  }
}

String netStatusLine() {
  String s;
  if (staUp()) s = "Wi-Fi " + settingsWifiSsid() + "  http://" + WiFi.localIP().toString();
  if (sApOn) { if (s.length()) s += "  |  "; s += "Hotspot " + sApName + "  http://192.168.4.1"; }
  if (!s.length()) s = sStaWanted ? "Joining " + settingsWifiSsid() + "..." : "Wi-Fi off";
  return s;
}

String netShortStatus() {
  if (staUp()) return WiFi.localIP().toString();
  if (sApOn) return sApName;
  return "no Wi-Fi";
}

String netQrPayload() {
  if (staUp() && settingsSetupDone()) return "http://" + WiFi.localIP().toString() + "/";
  // Standard Wi-Fi QR: phone joins our hotspot
  return "WIFI:T:WPA;S:" + sApName + ";P:" + settingsApPass() + ";;";
}

String netQrHelp() {
  if (staUp() && settingsSetupDone())
    return "Opens the live page|on your home Wi-Fi:|http://" + WiFi.localIP().toString() + "|or http://airsensor.local";
  return "1. Phone joins the|   sensor's hotspot|2. Page opens by itself|   (or go to 192.168.4.1)||Hotspot: " + sApName +
         "|Password: " + settingsApPass() + "|Settings PIN: " + settingsPin();
}

String netUrl() { return staUp() ? "http://" + WiFi.localIP().toString() + "/" : String("http://192.168.4.1/"); }

bool netShowQrNow() { return !settingsSetupDone(); }

void netForgetWifi() {
  settingsSetWifi("", "");
  WiFi.disconnect(true);
  sStaWanted = false;
  if (sApOn) { sDns.stop(); sApOn = false; }   // restart the hotspot cleanly
  startAp();
}

bool netTimeValid() { return time(nullptr) > 1700000000; }   // after Nov 2023 = real clock
uint32_t netUnixTime() { return netTimeValid() ? (uint32_t)time(nullptr) : 0; }
