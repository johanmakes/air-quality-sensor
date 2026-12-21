/*
 * display_ui.h - everything you SEE and TOUCH on the 3.5" screen.
 */
#pragma once
#include <Arduino.h>
#include "selfcheck.h"

enum UiPage : uint8_t { PAGE_HOME, PAGE_DETAILS, PAGE_MOLD, PAGE_SETTINGS, PAGE_QR, PAGE_SCREENTEST };

void uiBegin();                                   // start the screen (sends SWRESET)
bool uiHasSprite();                               // flicker-free drawing available?
void uiMessage(const char* title, const char* line); // simple full-screen message
void uiColorBars();                               // red/green/blue/white bars (self-check)
void uiChecklist(const CheckItem* items, int n, const char* footer);
void uiLoop();                                    // call often: touch + redraw
void uiGoTo(UiPage p);
UiPage uiPage();
