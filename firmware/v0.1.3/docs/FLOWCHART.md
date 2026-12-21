# AQS firmware flowchart 

Paste the code block into https://mermaid.live to get a picture (PNG/SVG) for the poster or notebook. `FLOWCHART.png` in this folder is the same chart.

```mermaid
flowchart TD
    A([Power on: USB-C charger]) --> B[Safe outputs: buzzer OFF, gas heater OFF]
    B --> C[Load saved settings: PIN, Wi-Fi, sound, calibration]
    C --> D[Start screen: software reset + init]
    D --> E[Start I2C 100 kHz, dust sensor UART, BME680 + BSEC2, touch]
    E --> F[Gas heater ON]
    F --> G[Self-check: colour bars, I2C scan, sensors, beep, last restart reason]
    G --> H{Tap or 20 s}
    H --> I[Start Wi-Fi: home Wi-Fi if saved, else hotspot; web page, OTA]
    I --> L

    subgraph LOOP [loop - repeats forever, nothing waits]
      L[Read dust frames / BSEC2 / gas voltage] --> M{1 s passed?}
      M -- yes --> N[Levels: PM2.5 vs EPA table, IAQ, gas ratio. Overall = worst]
      N --> O[Mold risk from damp hours in last 24 h]
      O --> P{Alarm? BAD/DANGER or smoke spike}
      M -- no --> Q
      P -- yes, not muted --> R[Beep x3, repeat every 30 s]
      P -- no --> Q
      R --> Q{10 min passed?}
      Q -- yes --> S[Save history point: RH, temp, PM2.5, IAQ, gas]
      Q -- no --> T
      S --> T[Touch: tabs, mute, settings buttons]
      T --> U{First-time login done?}
      U -- no --> V[Show Wi-Fi QR code]
      U -- yes --> W[Redraw page once a second]
      V --> X
      W --> X[Web page / API / CSV / OTA update requests]
      X --> L
    end
```

Plain-language version:
1. At power-on the board makes everything safe, loads its memory and starts each part.
2. A self-check screen shows which parts answered.
3. Then the loop runs forever: read sensors, decide the air level, beep if dangerous, save history every 10 minutes, react to touches, serve the phone web page, and accept Wi-Fi updates.
