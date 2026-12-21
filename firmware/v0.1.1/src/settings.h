/*
 * settings.h - things the device must remember after a power cut,
 * stored in the ESP32's flash ("NVS" = non-volatile storage).
 */
#pragma once
#include <Arduino.h>

void   settingsBegin();            // load everything (creates PIN etc. on first boot)
String settingsWifiSsid();
String settingsWifiPass();
void   settingsSetWifi(const String& ssid, const String& pass);
String settingsApPass();           // password of the device's own hotspot
String settingsPin();              // 6-digit PIN for settings page + OTA
bool   settingsSoundOn();
void   settingsSetSoundOn(bool on);
bool   settingsSetupDone();        // true once someone logged in via the QR code
void   settingsSetSetupDone(bool done);
float  settingsTempOffset();
void   settingsSetTempOffset(float c);
float  settingsMicsBase();        // saved MiCS clean-air level, mV (0 = none)
void   settingsSetMicsBase(float mv);
bool   settingsLoadBsecState(uint8_t* buf, size_t len);
void   settingsSaveBsecState(const uint8_t* buf, size_t len);
void   settingsFactoryReset();     // forget Wi-Fi, PIN, calibration
