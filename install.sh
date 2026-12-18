#!/usr/bin/env bash
# Instala o Klipper Fácil num Raspberry Pi que já tem o Klipper (MainsailOS, KIAUH, etc.).
# Installs Klipper Facil on a Raspberry Pi that already runs Klipper (MainsailOS, KIAUH, etc.).
# Uso / Usage: bash install.sh   (utilizador normal, sem sudo à frente / normal user, no sudo in front)
# Idioma / Language: KF_LANG=pt|en (por omissão segue o idioma do sistema / defaults to the system language)
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${KF_PORT:-8099}"
KLIPPER_DIR="${KF_KLIPPER_DIR:-$HOME/klipper}"

L="${KF_LANG:-}"
if [ -z "$L" ]; then case "${LANG:-}" in pt*) L=pt ;; *) L=en ;; esac; fi
say() { if [ "$L" = "pt" ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }
VER="$(cat "$APP_DIR/VERSION" 2>/dev/null || echo "?")"
say "Klipper Fácil v$VER" "Klipper Fácil v$VER"

if [ "$(id -u)" -eq 0 ]; then
  say "Corre este script com o teu utilizador normal, sem sudo à frente." "Run this script as your normal user, without sudo in front."
  exit 1
fi

if [ ! -f "$KLIPPER_DIR/Makefile" ]; then
  say "Não encontrei o Klipper em $KLIPPER_DIR." "Klipper was not found in $KLIPPER_DIR."
  echo
  say "O caminho mais simples: no Raspberry Pi Imager escolhe" "The easiest way: in Raspberry Pi Imager choose"
  say "  Escolher SO > Other specific-purpose OS > 3D printing > Mainsail OS" "  Choose OS > Other specific-purpose OS > 3D printing > Mainsail OS"
  say "(define aí o Wi-Fi e o utilizador) e volta a correr este script depois do primeiro arranque." "(set the Wi-Fi and the user there) and run this script again after the first boot."
  exit 1
fi

say "==> A instalar o compilador do firmware (pode demorar uns minutos)..." "==> Installing the firmware compiler (this can take a few minutes)..."
sudo apt-get update
sudo apt-get install -y python3 git build-essential python3-dev \
  gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi

say "==> A instalar o ajudante do acelerómetro (com permissão restrita)..." "==> Installing the accelerometer helper (with restricted permission)..."
sudo install -m 755 -o root -g root "$APP_DIR/helpers/kf-adxl-setup" /usr/local/sbin/kf-adxl-setup
sudo install -m 755 -o root -g root "$APP_DIR/helpers/kf-uart-setup" /usr/local/sbin/kf-uart-setup
SUDOERS_TMP="$(mktemp)"
cat > "$SUDOERS_TMP" <<RULE
# Klipper Facil: permite à página preparar o ADXL e a UART e reiniciar o Pi, e mais nada.
# Klipper Facil: lets the page prepare the ADXL and the UART and reboot the Pi, and nothing else.
$USER ALL=(root) NOPASSWD: /usr/local/sbin/kf-adxl-setup, /usr/local/sbin/kf-adxl-setup pt, /usr/local/sbin/kf-adxl-setup en, /usr/local/sbin/kf-uart-setup, /usr/local/sbin/kf-uart-setup pt, /usr/local/sbin/kf-uart-setup en, /usr/local/sbin/kf-uart-setup pt miniuart, /usr/local/sbin/kf-uart-setup en miniuart, /usr/local/sbin/kf-uart-setup pt undo, /usr/local/sbin/kf-uart-setup en undo, /usr/bin/systemctl reboot
RULE
if sudo visudo -cf "$SUDOERS_TMP" >/dev/null; then
  sudo install -m 440 -o root -g root "$SUDOERS_TMP" /etc/sudoers.d/klipper-facil
else
  say "Aviso: não consegui validar a regra do sudo; a preparação do ADXL pela página não vai funcionar." "Warning: could not validate the sudo rule; preparing the ADXL from the page will not work."
fi
rm -f "$SUDOERS_TMP"

say "==> A criar o serviço..." "==> Creating the service..."
sudo tee /etc/systemd/system/klipper-facil.service >/dev/null <<UNIT
[Unit]
Description=Klipper Facil
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment=KF_PORT=$PORT
Environment=KF_KLIPPER_DIR=$KLIPPER_DIR
ExecStart=/usr/bin/python3 $APP_DIR/kf_server.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable klipper-facil
sudo systemctl restart klipper-facil   # restart (e não só --now): garante que corre o código novo / ensures the new code runs
sleep 2

if systemctl is-active --quiet klipper-facil; then
  PUBLIC_URL="${KF_PUBLIC_URL:-http://$(hostname).local:$PORT}"
  say "==> A adicionar o botão \"Klipper Fácil\" ao menu do Mainsail..." "==> Adding the \"Klipper Fácil\" button to the Mainsail menu..."
  KF_LANG="$L" python3 "$APP_DIR/helpers/kf-navi" install "$PUBLIC_URL" "${KF_CONFIG_DIR:-$HOME/printer_data/config}" \
    || say "(não foi possível adicionar o botão; a página continua a funcionar em $PUBLIC_URL)" "(could not add the button; the page still works at $PUBLIC_URL)"
  echo
  say "Pronto. Abre no browser:  $PUBLIC_URL" "Done. Open in your browser:  $PUBLIC_URL"
  say "No Mainsail, o botão \"Klipper Fácil\" aparece no menu, por baixo de Machine (recarrega a página do Mainsail)." "In Mainsail, the \"Klipper Fácil\" button appears in the menu, below Machine (reload the Mainsail page)."
else
  say "O serviço não arrancou. Vê o motivo com:  journalctl -u klipper-facil -n 30" "The service did not start. See why with:  journalctl -u klipper-facil -n 30"
  exit 1
fi
