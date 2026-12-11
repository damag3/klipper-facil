# Klipper Fácil (Pi) — English

*Versão em português: [README.md](README.md)*

A step-by-step web assistant that runs **on the Raspberry Pi**, next to Mainsail. Built for people who have
never configured Klipper: one question at a time, plain language, and a **STOP** button always visible.
The page, the messages and the generated `printer.cfg` are available in **Portuguese and English**:
use the language selector at the top right (it follows your browser language the first time).

## What it does (in order)
1. **Check** the Pi (Klipper, compiler, connection).
2. **Board**: pick it from the 84 boards in Klipper's official catalogue, with search.
3. **Printer**: bed size, height, supply voltage, Z motors.
4. **Sensors**: probe (simple or BLTouch) and **ADXL345** (SPI, NumPy, Linux microcontroller and service, with one button).
5. **Screen** (optional): explains the *No printer attached!* message of BigTreeTech touchscreens and lets you choose a
   12864 / TFT-in-Marlin-mode screen type, read from Klipper's official `sample-lcd.cfg`.
6. **Firmware**: builds on the Pi itself, with the Klipper version installed there, and gives you the file with the right
   name for the SD card. Detects the board when you plug it in by USB.
7. **Configuration**: generates `printer.cfg`, saves it (keeping a backup) and starts Klipper.
8. **Safety tests**: temperatures, endstops, probe, motor direction (X, Y, Z **and extruder E**), ADXL and screen.
   If an endstop, the probe or a motor is inverted, it **fixes it itself** in `printer.cfg`.
9. **Calibration**: nozzle and bed PID, nozzle height, bed levelling, extruder (amount of plastic), pressure advance
   and vibrations (input shaper), saving each result.

## Install
1. In Raspberry Pi Imager: *Choose OS > Other specific-purpose OS > 3D printing > Mainsail OS*
   (set Wi-Fi and the user there). This already includes Klipper, Moonraker and Mainsail.
2. **Windows:** unzip this folder and double-click `instalar-windows.bat` (it asks for the language, the Pi name, the user
   and the password). **Mac/Linux/Pi:** run `bash install.sh` inside the folder, on the Pi (`KF_LANG=en` for English messages).
3. Open `http://<pi-name>.local:8099` in your browser.

## Button in the Mainsail menu
The installer adds a **Klipper Fácil** button to Mainsail's side menu, right below *Machine*, which opens this page
(in a new tab). It uses Mainsail's `.theme/navi.json` file, keeps any entries you already have, and you can reorder it in
*Mainsail Settings → Navigation*.
- The address used is `http://<pi-name>.local:8099`. If your device cannot resolve `.local` names, install with
  `KF_PUBLIC_URL=http://<Pi-IP>:8099 bash install.sh`.
- To remove the button: `python3 helpers/kf-navi remove`.
- Only Mainsail supports this kind of custom button (Fluidd does not).

## Distributing through GitHub (no command line)
Users only download **one small file**, `Instalar-Klipper-Facil.bat`; the Pi itself downloads the rest from GitHub.
1. On github.com: *New repository* → name `klipper-facil` → **Public** → *Create repository*.
2. Unzip the package on your PC. On the repository page click *uploading an existing file*, drag the **contents** of the
   folder (not the zip) and click *Commit changes*.
3. `Instalar-Klipper-Facil.bat` is already set to `damag3/klipper-facil`. If you use another user or repository name, open it in
   Notepad and change the `set "REPO=..."` line (once). Save.
4. *Releases* → *Create a new release* → tag `v1.0` → drag `klipper-facil-pi.zip` **and** the edited
   `Instalar-Klipper-Facil.bat` into the assets box → *Publish release*. The zip must be named exactly `klipper-facil-pi.zip`.
5. Link for users to download the installer:
   `https://github.com/USER/klipper-facil/releases/latest/download/Instalar-Klipper-Facil.bat`
- The repository must be **public**, so the Pi can download without logging in.
- To update: publish a new release with the new zip and run the `.bat` again.
- License: on GitHub, *Add file → Create new file*, name it `LICENSE`, and pick a template (*Choose a license template*).
  Without a license, others can see the code but cannot legally reuse it.
- I chose a `.bat` over an `.exe`: an unsigned `.exe` is usually blocked by Windows (SmartScreen) and antivirus,
  while a `.bat` is plain text anyone can read before running it.

## Updating
Copy the new folder to the Pi and run the installer again: it restarts the service so the Pi runs the new code.
If the page and the server are different versions, a warning appears at the top. Without the installer:
`sudo systemctl restart klipper-facil`.

## Security
- The page has no password (like Mainsail by default): anyone on your local network can use it. To limit it to the Pi
  itself: `KF_HOST=127.0.0.1`.
- It only accepts a fixed set of Klipper commands (no free G-code), with temperature limits.
- The installer gives the page root permission for only two commands: preparing the ADXL and rebooting the Pi.

## Boards with a ready-to-build firmware
BTT SKR Mini E3 V1.2 / V2.0 / V3, Creality v4.2.7 / v4.2.10, BTT SKR Pico V1.0. For the other 78 boards the
configuration works, and the firmware step accepts build options pasted by hand (Klipper's notes appear in the board step).
To add one, edit `firmware/boards.json`; if Klipper rejects an option, the build fails instead of producing a wrong firmware.

## What was tested
With a real Klipper, a **simulated** Moonraker and a real browser, in both languages: the whole assistant end to end,
the Linux microcontroller build, enabling SPI in a test file, the rest of the ADXL preparation as a dry run, rejection of
invalid requests, and an automated check that every text has a translation (`python3 tools/check_i18n.py`).

## What was NOT tested (no Pi and no printer were available)
- The installer and service on a real Raspberry Pi (and the sudo rule).
- The real ADXL preparation (apt, NumPy for Klipper, Linux MCU service) and the physical wiring.
- Klipper's real command output format: it was written from the documentation, not confirmed on a printer.
  If a reading does not appear, the log shows the raw response.
- Flashing a real board, Klipper starting with the generated configuration, and a physical screen.
- Pin names of the SKR Mini E3 V3 probe port are a BigTreeTech suggestion, not confirmed by Klipper; the probe test checks them.

## Notes
- Klipper's own notes for each board and screen type, and Klipper's responses to commands, are always in English.
- In English, the marker for lines to check in `printer.cfg` is `CONFIRM` (in Portuguese, `CONFIRMAR`).

## Not done yet
- Installing Klipper from scratch (it uses MainsailOS as the base) and a ready-made Pi image.
- KlipperScreen (HDMI/DSI screen on the Pi) and the touchscreen in serial (touch) mode.
