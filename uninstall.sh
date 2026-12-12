#!/usr/bin/env bash
# Remove o Klipper Fácil do Pi: serviço, ajudante do ADXL, regra do sudo e botão do Mainsail.
# Removes Klipper Facil from the Pi: service, ADXL helper, sudo rule and Mainsail button.
# NÃO apaga o Klipper, o Moonraker, o Mainsail nem o teu printer.cfg. / It does NOT delete Klipper, Moonraker, Mainsail or your printer.cfg.
# Uso / Usage: bash uninstall.sh      (idioma / language: KF_LANG=pt|en)
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L="${KF_LANG:-}"
if [ -z "$L" ]; then case "${LANG:-}" in pt*) L=pt ;; *) L=en ;; esac; fi
say() { if [ "$L" = "pt" ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }

if [ "$(id -u)" -eq 0 ]; then
  say "Corre este script com o teu utilizador normal, sem sudo à frente." "Run this script as your normal user, without sudo in front."
  exit 1
fi

say "Isto remove o serviço, os ajudantes do ADXL e da UART, a regra do sudo e o botão do menu do Mainsail." "This removes the service, the ADXL helper, the sudo rule and the Mainsail menu button."
say "Não apaga o Klipper, o Moonraker, o Mainsail nem o teu printer.cfg." "It does not delete Klipper, Moonraker, Mainsail or your printer.cfg."
if [ "$L" = "pt" ]; then read -r -p "Continuar? [s/N] " R; else read -r -p "Continue? [y/N] " R; fi
case "$R" in s|S|y|Y|sim|yes) ;; *) say "Cancelado." "Cancelled."; exit 0 ;; esac

sudo systemctl disable --now klipper-facil 2>/dev/null || true
sudo rm -f /etc/systemd/system/klipper-facil.service /usr/local/sbin/kf-adxl-setup /usr/local/sbin/kf-uart-setup /etc/sudoers.d/klipper-facil
sudo systemctl daemon-reload
KF_LANG="$L" python3 "$APP_DIR/helpers/kf-navi" remove "${KF_CONFIG_DIR:-$HOME/printer_data/config}" || true

echo
say "Feito. Podes agora apagar a pasta $APP_DIR e a pasta ~/.klipper_facil (firmware compilado e ficheiros temporários)." "Done. You can now delete the folder $APP_DIR and the folder ~/.klipper_facil (built firmware and temporary files)."
say "O serviço do microcontrolador Linux (klipper-mcu), usado pelo ADXL, não foi removido." "The Linux microcontroller service (klipper-mcu), used by the ADXL, was not removed."
