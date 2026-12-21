/*
 * settings.cpp - see settings.h.
 * The PIN and hotspot password are made RANDOMLY on the very first boot
 * (esp_random uses the radio's noise), so every device is different.
 */
#include "settings.h"
#include "config.h"
#include <Preferences.h>

static Preferences sPrefs;
static String sSsid, sPass, sApPass, sPin;
static bool sSound = true, sSetupDone = false;
static float sTempOffset = DEFAULT_TEMP_OFFSET_C;

// Random text from an alphabet without look-alike letters (no 0/O, 1/l)
static String randomText(int len, const char* alphabet) {
  String s;
  int n = strlen(alphabet);
  for (int i = 0; i < len; i++) s += alphabet[esp_random() % n];
  return s;
}

void settingsBegin() {
  sPrefs.begin("aqs", false);
  sSsid = sPrefs.getString("ssid", "");
  sPass = sPrefs.getString("pass", "");
  sApPass = sPrefs.getString("appass", "");
  sPin = sPrefs.getString("pin", "");
  if (sApPass.length() < 8) {   // first boot: invent a hotspot password
    sApPass = randomText(8, "abcdefghjkmnpqrstuvwxyz23456789");
    sPrefs.putString("appass", sApPass);
  }
  if (sPin.length() != 6) {     // first boot: invent a 6-digit PIN
    sPin = randomText(6, "0123456789");
    sPrefs.putString("pin", sPin);
  }
  sSound = sPrefs.getBool("sound", true);
  sSetupDone = sPrefs.getBool("setup", false);
  sTempOffset = sPrefs.getFloat("toff", DEFAULT_TEMP_OFFSET_C);
}

String settingsWifiSsid() { return sSsid; }
String settingsWifiPass() { return sPass; }
void settingsSetWifi(const String& ssid, const String& pass) {
  sSsid = ssid; sPass = pass;
  sPrefs.putString("ssid", ssid);
  sPrefs.putString("pass", pass);
}
String settingsApPass() { return sApPass; }
String settingsPin() { return sPin; }
bool settingsSoundOn() { return sSound; }
void settingsSetSoundOn(bool on) { sSound = on; sPrefs.putBool("sound", on); }
bool settingsSetupDone() { return sSetupDone; }
void settingsSetSetupDone(bool d) { if (d != sSetupDone) { sSetupDone = d; sPrefs.putBool("setup", d); } }
float settingsTempOffset() { return sTempOffset; }
void settingsSetTempOffset(float c) { sTempOffset = c; sPrefs.putFloat("toff", c); }

float settingsMicsBase() { return sPrefs.getFloat("micsb", 0); }
void settingsSetMicsBase(float mv) { sPrefs.putFloat("micsb", mv); }

bool settingsLoadBsecState(uint8_t* buf, size_t len) {
  return sPrefs.getBytesLength("bsec") == len && sPrefs.getBytes("bsec", buf, len) == len;
}
void settingsSaveBsecState(const uint8_t* buf, size_t len) { sPrefs.putBytes("bsec", buf, len); }

void settingsFactoryReset() {
  sPrefs.clear();
  settingsBegin();   // makes a NEW PIN and hotspot password
}
