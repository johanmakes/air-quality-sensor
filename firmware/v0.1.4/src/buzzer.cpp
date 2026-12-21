/*
 * buzzer.cpp - see buzzer.h.
 * A "pattern" is a list of on/off times in milliseconds. loop() checks
 * the clock and flips the pin when each step is over.
 */
#include "buzzer.h"
#include "config.h"
#include "settings.h"

static uint16_t sSteps[8];
static int sNSteps = 0, sStep = 0;
static uint32_t sStepStart = 0;
static uint32_t sMuteUntil = 0;

void buzzerBegin() {
  pinMode(PIN_BUZZER, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);   // quiet
}

static void play(const uint16_t* steps, int n) {
  for (int i = 0; i < n && i < 8; i++) sSteps[i] = steps[i];
  sNSteps = n; sStep = 0; sStepStart = millis();
  digitalWrite(PIN_BUZZER, HIGH);  // step 0 is always "on"
}

void buzzerChirp(uint16_t ms) {
  if (!settingsSoundOn()) return;
  if (sNSteps > 0) return;   // never cut off an alarm/test pattern that is playing
  uint16_t s[] = { ms };
  play(s, 1);
}

void buzzerAlarmBurst() {
  if (buzzerMutedNow()) return;
  static const uint16_t s[] = { 200, 150, 200, 150, 200 };  // beep-gap-beep-gap-beep
  play(s, 5);
}

void buzzerTest() {
  static const uint16_t s[] = { 200, 150, 200, 150, 200 };
  play(s, 5);
}

void buzzerLoop() {
  if (sNSteps == 0) return;
  if (millis() - sStepStart < sSteps[sStep]) return;
  sStep++;
  sStepStart = millis();
  if (sStep >= sNSteps) { sNSteps = 0; digitalWrite(PIN_BUZZER, LOW); return; }
  digitalWrite(PIN_BUZZER, (sStep % 2 == 0) ? HIGH : LOW);  // even = on, odd = off
}

void buzzerMuteFor(uint32_t ms) {
  sMuteUntil = millis() + ms;
  if (sMuteUntil == 0) sMuteUntil = 1;
  sNSteps = 0; digitalWrite(PIN_BUZZER, LOW);
}

uint32_t buzzerMuteLeftMs() {
  if (!sMuteUntil) return 0;
  int32_t left = (int32_t)(sMuteUntil - millis());
  if (left <= 0) { sMuteUntil = 0; return 0; }
  return (uint32_t)left;
}

bool buzzerMutedNow() { return !settingsSoundOn() || buzzerMuteLeftMs() > 0; }
