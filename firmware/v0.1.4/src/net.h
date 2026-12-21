/*
 * net.h - Wi-Fi, the one-time login QR code, the web page/app and
 * over-the-air (OTA) updates. See net.cpp.
 */
#pragma once
#include <Arduino.h>

void   netBegin();
void   netLoop();
String netStatusLine();   // one line for the screen header/settings
String netShortStatus();  // very short, for the top bar
String netQrPayload();    // text inside the QR code
String netQrHelp();       // what to tell the person scanning it
String netUrl();          // address of the web page
bool   netShowQrNow();    // true while first-time login is not done yet
void   netForgetWifi();   // forget the home Wi-Fi, go back to hotspot
bool   netTimeValid();    // clock set from the internet?
uint32_t netUnixTime();
