# Klipper Fácil

*[Versão em português](README.md)*

A step-by-step web assistant, **in Portuguese or English**, that runs on the Raspberry Pi and takes someone who has never used
Klipper from an unconfigured board to their first print: it picks the board, builds the firmware, creates `printer.cfg`,
runs safety tests and guides the calibrations. Made for people who do not want to edit files or use the command line.

![Safety tests](docs/screens/en-tests.png)

*The screenshots were taken with a simulated Klipper, just to show the page.*

## What you need
- A **Raspberry Pi** running **MainsailOS** (it already includes Klipper, Moonraker and Mainsail) with internet access.
- A printer board supported by Klipper (the catalogue has 84).
- A PC on the same network. On **Windows 10/11** a double-click is enough; on other systems you use SSH.

## Install
1. In Raspberry Pi Imager: *Choose OS → Other specific-purpose OS → 3D printing → Mainsail OS*. Set the Wi-Fi and the user there.
2. **Windows:** download `Instalar-Klipper-Facil.bat` from the [latest release](https://github.com/damag3/klipper-facil/releases/latest)
   and double-click it. Answer the questions (language, Pi name, user, password). You do not need to download anything else.
   **Other systems / no internet on the Pi:** download `klipper-facil-pi-v2.3.zip` (the number is the version), unzip it, copy the folder to the Pi and run `bash install.sh`.
3. Open `http://<pi-name>.local:8099`, or use the **Klipper Fácil** button that appears in Mainsail's menu, below *Machine*.

## What it does, in order
| Step | What happens |
|---|---|
| 1. Check | Confirms Klipper, the compiler and the connection. |
| 2. Board | You pick the board from Klipper's official catalogue (search). |
| 3. Printer | Bed size, supply voltage, Z motors. |
| 4. Sensors | Probe (simple or BLTouch) and ADXL345 accelerometer, with a wiring table and one-button Pi preparation. |
| 5. Screen | Explains the *No printer attached!* message and lets you choose the screen type. |
| 6. Firmware | You choose whether the board connects to the Pi by **USB** or by **UART** (GPIO pins). Builds on the Pi itself, with the Klipper version installed there, and gives you the file with the right name for the SD card. |
| 7. Configuration | Generates `printer.cfg`, saves it (keeping a backup) and starts Klipper. |
| 8. Tests | Temperatures, endstops, probe, motor direction (X, Y, Z and extruder E), screen and ADXL. If something is inverted, it **fixes it itself**. |
| 9. Calibration | Nozzle and bed PID, nozzle height, levelling, extruder, pressure advance and vibrations (X and Y separately). |
| 10. Done | Shortcut to Mainsail. |

The red **STOP** button is always visible. Your answers are saved: you can close the page and carry on later.

![Sensors](docs/screens/en-sensors.png)

## FAQ
**The printer screen says *No printer attached!*.** Normal: touchscreens (for example BigTreeTech TFT) in touch mode only speak Marlin. The **Screen** step
explains how to put them in Marlin mode. A touchscreen in Marlin mode needs the **Emulated ST7920** type (what Klipper asks for these screens, with a free board pin as a virtual MISO); a normal 12864 screen uses the Creality type. If it stays black, use the screen test (message and beep) in the Tests step.

**The screen list is empty, or a "program out of date" warning appears.** The server on the Pi is an older version than the page.
Run the installer again (it restarts the service) or, on the Pi, `sudo systemctl restart klipper-facil`.

**After saving, Klipper does not become ready.** Check the board's USB cable, pick the connection in the **Firmware** step
(*Detect the board*) and create the configuration again. Lines marked `CONFIRM` must be checked.

**Can I connect the board to the Pi by UART (GPIO pins) instead of USB?** Yes: in the **Firmware** step choose *By UART*. The assistant shows the wiring (TX and RX crossed, GND; the UART is 3.3 V), lets you pick the firmware's UART from a list read from Klipper (STM32 boards only), prepares the Pi (UART enabled and serial console disabled; it **does not touch Bluetooth** unless you tick that option) and writes the port, the `baud` and `restart_method: command` into `printer.cfg` (over UART, Klipper restarts the board by command). The default port is `/dev/serial0`, the main UART of the GPIO pins on every Pi model; you can pick or type another (`/dev/ttyAMA0`, `/dev/ttyS0`…). You need to know which UART your board wires to the connector you use (see the board's schematic) and the firmware must use that same UART. If you already had a firmware that worked, **do not rebuild it** with another UART. If an earlier version moved Bluetooth and the connection stopped working, use *Restore Bluetooth (undo)*. CAN is not supported. It builds and generates the configuration, but it was **not tested with hardware**.

**My board has no ready firmware.** Paste the build options by hand in the Firmware step (Klipper's notes for the board appear in the
board step). To add it to the list, see `firmware/README.md`.

**The button does not appear in Mainsail.** Reload the Mainsail page. Only Mainsail supports custom buttons (Fluidd does not).
If your device cannot resolve `.local` names, install with `KF_PUBLIC_URL=http://<Pi-IP>:8099 bash install.sh`.

**The ADXL reading is odd or it does not respond.** Connect it to **3.3 V** only, check the wiring table, prepare the Pi in the Sensors
step and reboot the Pi if asked.

**I want to repeat a test or calibration.** Use the progress bar at the top to go back to the step.

**I opened the page from another address or device: did I lose my answers?** No: the answers are saved **on the Pi** (`~/.klipper_facil/estado.json`), so any browser sees them. All tests and calibrations are always shown; the cards that depend on a sensor or the screen are marked "if you have one" / "with a probe" / "with an ADXL".

## Updating and uninstalling
- **Update:** publish/download the new version and run the installer again.
- **Uninstall:** `bash uninstall.sh` (removes the service, the ADXL helper, the sudo rule and the Mainsail button; it does not delete
  Klipper or your `printer.cfg`).

## Advanced configuration
The service reads these environment variables (to change them: `sudo systemctl edit klipper-facil`):

| Variable | Default | Purpose |
|---|---|---|
| `KF_PORT` | `8099` | Page port. |
| `KF_HOST` | `0.0.0.0` | Listening address; `127.0.0.1` limits it to the Pi itself. |
| `KF_KLIPPER_DIR` | `~/klipper` | Where Klipper is. |
| `KF_CONFIG_DIR` | `~/printer_data/config` | Where `printer.cfg` is. |
| `KF_WORK_DIR` | `~/.klipper_facil` | Built firmware and temporary files. |
| `KF_MOONRAKER` | `http://127.0.0.1:7125` | Moonraker address. |
| `KF_KLIPPY_ENV` | `~/klippy-env` | Klipper's Python environment (for the ADXL's NumPy). |

For the installer: `KF_LANG=pt|en` (message language) and `KF_PUBLIC_URL` (address used by the Mainsail button).

## Security
- The page has **no password** (like Mainsail by default): anyone on your local network can use it. Use it only on trusted networks.
- It only accepts a fixed set of Klipper commands (no free G-code), with temperature limits.
- The installer gives the page root permission only for the ADXL and UART helpers and for rebooting the Pi.

## What was tested
With a real Klipper, a **simulated** Moonraker and a real browser, in Portuguese and English: the whole assistant end to end, building the
SKR Mini E3 V3 firmware from the page, building the Linux microcontroller, the rest of the ADXL preparation as a dry run, automatic
polarity and direction fixes, X/Y measurement, the Mainsail button (file and icon), the uninstaller (with a simulated `sudo`) and a check
that every text has a translation.

**Not tested** (no Pi or printer available): the installer and service on a real Raspberry Pi; the real ADXL and UART preparation and the physical
wiring; the exact format of Klipper's replies on a printer (written from the documentation; the log shows the raw reply if something does
not appear); flashing a real board; Klipper starting with the generated configuration; a physical screen; the `.bat` on Windows and
downloading from GitHub; the button with Mainsail running. The SKR Mini E3 V3 probe-port pins are a BigTreeTech suggestion, not confirmed
by Klipper: the probe test checks them.

## Not done yet
Installing Klipper from scratch (it uses MainsailOS as the base) · a ready-made Pi image · KlipperScreen (HDMI/DSI screen on the Pi) ·
touchscreen in serial (touch) mode.

## Project layout
| Folder / file | What it is |
|---|---|
| `Instalar-Klipper-Facil.bat` | One-file Windows installer (the Pi downloads the rest from GitHub). |
| `instalar-windows.bat` | Windows installer that copies the local folder (no internet on the Pi). |
| `install.sh` · `uninstall.sh` | Install and uninstall on the Pi. |
| `kf_server.py` · `kf_core.py` | The page's server and `printer.cfg` generation. |
| [`web/`](web/README.md) | The page and its translations. |
| [`helpers/`](helpers/README.md) | ADXL helper and Mainsail button helper. |
| [`firmware/`](firmware/README.md) | Boards with ready-to-build firmware and screen types. |
| [`tools/`](tools/README.md) | Translation check. |
| [`docs/`](docs/PUBLICAR-NO-GITHUB.md) | Screenshots and the guide to publish on GitHub. |
| [`RELEASE-NOTES.md`](RELEASE-NOTES.md) | Text ready to paste into each release description. |
