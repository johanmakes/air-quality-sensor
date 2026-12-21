# Display jumpers: maker-document verification (round 55, 2026-12-14) - for rc5 (JP6/JP7/JP8 closed)
Owner (9:18 AM PT): "i don't wanna solder" -> rc5 (jumpers closed in copper) is the owner's preferred order candidate, subject to loop agreement.

Sources (MFR = Waveshare):
- Wiki "3.5inch Capacitive Touch LCD" (waveshare.com/wiki/3.5inch_Capacitive_Touch_LCD, read 14 Dec): VCC 3.3 V; "operating voltage is 3.3V and the operating current is about 63mA" (typ, whole module incl. backlight; MAX not given). Interface pins VCC GND MISO MOSI SCLK LCD_CS LCD_DC LCD_RST LCD_BL TP_SDA TP_SCL TP_INT TP_RST.
- Schematic 3.5inch_Capacitive_Touch_LCD_Schematic.pdf (files.waveshare.com, read 14 Dec, single page):
  - Backlight: LEDA = 3V3 via R2 0R; LEDK -> R4 10R -> R1 0R -> T1 SS8050 collector; LCD_BL -> R3 1k -> base; emitter GND. => active HIGH; BL tied to 3V3 = backlight on full (no PWM). BL current = panel LED string via 10R, panel LED Vf/current not in Waveshare docs (UNKNOWN); covered by the 63 mA typ module figure (MFR).
  - Power: U2 ME6217C33M5G LDO from VCC -> module 3V3; C3/C4/C5/C6.
  - Touch: TP_SDA/TP_SCL/TP_INT pass through U1 TXS0108EPWR (VCCA module 3V3, VCCB VCC) to the FT6336 FPC (L3). TP_RST via NDC7002N + 4.7k pull-ups. => J9.9/J9.10 -> JP7/JP8 -> our shared I2C (SDA GPIO5/SCL GPIO6) is the intended wiring.
- Touch I2C address 0x38: Waveshare's own driver code: waveshareteam/ESP32-C5-Touch-LCD-3.5 Touch_FT6336.h "#define FT6336_ADDR 0x38"; waveshareteam/Waveshare-ESP32-components esp_epd_ft6336.h "ESP_EPD_FT6336_I2C_ADDRESS 0x38" (MFR code for the same FT6336 chip; different Waveshare boards). BME680 at 0x77 -> no clash.
Residual (stated, not hidden): module revision received may differ (TEST on arrival); max BL/module current not published (typ 63 mA only); TXS0108 on a shared I2C bus with board pull-ups (Waveshare design, its demos use I2C directly); bridges are cuttable if wrong.
