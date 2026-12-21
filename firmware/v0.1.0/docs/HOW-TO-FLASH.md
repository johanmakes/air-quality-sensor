# How to load the firmware

## Rule (PCB open risk X1)
- The **first** flash is done with the XIAO **taken out of the board** and plugged straight into the computer by USB-C. Don't connect the board's own charger at the same time.
- After that, **never** plug the XIAO's USB into a computer while it sits in the board. All updates go over Wi-Fi.

## Option A: no software install (Chrome or Edge)
1. Unplug the XIAO from the board and plug it into the PC with a USB-C data cable.
2. If the PC can't see it: hold the XIAO's **B** (boot) button, tap **R** (reset), then let go of B.
3. Open https://espressif.github.io/esptool-js/ and click **Connect**, then choose the XIAO's port.
4. Set the flash address to **0x0**, choose `prebuilt/aqs-v0.1.0-FULL-first-flash.bin`, and click **Program**.
5. When it finishes, press **R**. You can watch the debug text at 115200 baud on that page's console.
6. Unplug it, put the XIAO back in the board socket (U1A/U1B), and power the board from the USB-C charger.

## Option B: PlatformIO (VS Code)
1. Install VS Code and the PlatformIO extension, then open this folder.
2. With the XIAO out of the board and on USB, click **Upload** for env `usb` (or run `pio run -e usb -t upload`).

## Updates after the first flash (over Wi-Fi)
- **Easiest:** join the same Wi-Fi as the sensor (its hotspot or your home Wi-Fi) and open `http://192.168.4.1/update` (hotspot) or `http://airsensor.local/update`. Log in as user `admin` with the PIN from the screen's Settings page. Choose `prebuilt/aqs-v0.1.0-OTA-update.bin` (or `.pio/build/usb/firmware.bin`) and upload.
- **PlatformIO:** in `platformio.ini` under `[env:ota]`, set `--auth=` to your PIN (and `upload_port` to the IP if `airsensor.local` doesn't work), then run `pio run -e ota -t upload`.
- If an update fails, the old firmware keeps running, because the ESP32 has two app slots.

## Building it yourself
The project pins exact versions (platform 55.03.313 = Arduino core 3.3.13, LovyanGFX 1.3.1, BSEC2 1.9.2610). `pio run` downloads everything the first time.
