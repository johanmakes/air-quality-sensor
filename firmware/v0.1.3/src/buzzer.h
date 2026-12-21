/*
 * buzzer.h - the beeper (GPIO8 HIGH = beep). Never blocks: patterns are
 * played step by step from loop(). Mute lives in software (Settings
 * page on the screen and the web page) because the device has no buttons.
 */
#pragma once
#include <Arduino.h>

void buzzerBegin();
void buzzerChirp(uint16_t ms = 60);          // one short beep (touch feedback, self-check)
void buzzerAlarmBurst();                     // 3 beeps (skipped while muted)
void buzzerTest();                           // 3 beeps even when muted (Test alarm button)
void buzzerLoop();                           // call often
void buzzerMuteFor(uint32_t ms);             // temporary mute (e.g. 1 hour)
bool buzzerMutedNow();                       // sound off OR temporary mute
uint32_t buzzerMuteLeftMs();
