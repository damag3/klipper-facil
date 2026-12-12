# helpers

*Português · English abaixo / below*

## Português
Três scripts auxiliares, chamados pelo instalador e pela página.

### `kf-adxl-setup` — preparar o Pi para o ADXL345
Corre como **root** (a página chama-o por `sudo`; o instalador copia-o para `/usr/local/sbin/kf-adxl-setup`). Segue os passos da
documentação do Klipper (*RPi_microcontroller* e *Measuring_Resonances*):
1. ativa o SPI (`dtparam=spi=on` no ficheiro de arranque; se mudou, pede reinício);
2. instala as dependências do sistema (`python3-numpy`, `python3-matplotlib`, `libopenblas-dev`, e `libatlas-base-dev` se existir);
3. instala o NumPy (`numpy<1.26`) no ambiente do Klipper;
4. compila o microcontrolador Linux (`CONFIG_MACH_LINUX=y`, num `.config` e pasta de saída próprios, sem tocar nos teus);
5. instala `/usr/local/bin/klipper_mcu` e o serviço `klipper-mcu`, e arranca-o.

Uso: `kf-adxl-setup [pt|en]` (idioma das mensagens). A saída tem linhas `==> n/5 ...` e termina com `RESULT: ok`, `RESULT: reiniciar`
(falta reiniciar o Pi) ou `RESULT: erro`.

Permissão do sudo (criada pelo instalador em `/etc/sudoers.d/klipper-facil`): só estes comandos, sem palavra-passe —
`kf-adxl-setup` e `kf-uart-setup` (sem argumentos, `pt` ou `en`) e `systemctl reboot`.

Teste sem alterar o sistema: `KF_DRYRUN=1` mostra os comandos de sistema sem os executar. Outras variáveis: `KF_USER`,
`KF_KLIPPER_DIR`, `KF_KLIPPY_ENV`, `KF_WORK_DIR`, `KF_BOOT_CONFIG` (ficheiro de arranque alternativo, para testes).

### `kf-uart-setup` — preparar a UART do Pi
Corre como **root** (a página chama-o por `sudo`; o instalador copia-o para `/usr/local/sbin/kf-uart-setup`). Prepara a UART de hardware do Pi (GPIO14/15, `/dev/ttyAMA0`)
para falar com a placa:
1. `enable_uart=1` e `dtoverlay=miniuart-bt` no ficheiro de arranque (o Bluetooth passa para a mini UART e a UART completa fica nos pinos GPIO; se já existir `disable-bt` ou `miniuart-bt`, não muda);
2. remove `console=serial0,...` / `ttyAMA0` / `ttyS0` do `cmdline.txt`;
3. desativa o login por série (`serial-getty`);
4. dá ao utilizador acesso à UART (grupo `dialout`).

É idempotente: numa segunda execução diz que já estava feito. Usa `KF_BOOT_CONFIG` e `KF_CMDLINE` para apontar para ficheiros de teste e `KF_DRYRUN=1` para não executar comandos de sistema.
Termina com `RESULT: ok` ou `RESULT: reiniciar`. **Não foi testado num Pi real** (os passos seguem a documentação habitual do Raspberry Pi para a UART).

### `kf-navi` — botão no menu do Mainsail
Acrescenta ou remove a entrada **Klipper Fácil** em `<config>/.theme/navi.json`, o ficheiro de navegação personalizada do Mainsail.
- `kf-navi install <endereço> [pasta_config]` · `kf-navi remove [pasta_config]` (por omissão `~/printer_data/config`).
- A entrada abre o endereço num separador novo, usa a posição **95** (o *Machine* está na 90, por isso fica logo abaixo) e um ícone de engrenagem.
- Mantém as outras entradas. Se o `navi.json` existente não for válido, guarda uma cópia `navi.json.bak-<data>` e recomeça.
- Sai com código 2 se a pasta de configuração não existir. Mensagens em `KF_LANG=pt|en`.

## English
Three helper scripts, called by the installer and by the page.

### `kf-adxl-setup` — prepare the Pi for the ADXL345
Runs as **root** (the page calls it through `sudo`; the installer copies it to `/usr/local/sbin/kf-adxl-setup`). It follows Klipper's
documentation (*RPi_microcontroller* and *Measuring_Resonances*):
1. enables SPI (`dtparam=spi=on` in the boot file; if it changed, a reboot is requested);
2. installs the system dependencies (`python3-numpy`, `python3-matplotlib`, `libopenblas-dev`, and `libatlas-base-dev` if available);
3. installs NumPy (`numpy<1.26`) in Klipper's environment;
4. builds the Linux microcontroller (`CONFIG_MACH_LINUX=y`, using its own `.config` and output folder, without touching yours);
5. installs `/usr/local/bin/klipper_mcu` and the `klipper-mcu` service, and starts it.

Usage: `kf-adxl-setup [pt|en]` (message language). The output has `==> n/5 ...` lines and ends with `RESULT: ok`, `RESULT: reiniciar`
(the Pi must be rebooted) or `RESULT: erro`.

sudo permission (created by the installer in `/etc/sudoers.d/klipper-facil`): only these commands, without a password —
`kf-adxl-setup` and `kf-uart-setup` (no arguments, `pt` or `en`) and `systemctl reboot`.

Testing without changing the system: `KF_DRYRUN=1` prints the system commands instead of running them. Other variables: `KF_USER`,
`KF_KLIPPER_DIR`, `KF_KLIPPY_ENV`, `KF_WORK_DIR`, `KF_BOOT_CONFIG` (alternative boot file, for tests).

### `kf-uart-setup` — prepare the Pi's UART
Runs as **root** (the page calls it through `sudo`; the installer copies it to `/usr/local/sbin/kf-uart-setup`). It prepares the Pi's hardware UART (GPIO14/15, `/dev/ttyAMA0`)
to talk to the board:
1. `enable_uart=1` and `dtoverlay=miniuart-bt` in the boot file (Bluetooth moves to the mini UART and the full UART stays on the GPIO pins; if `disable-bt` or `miniuart-bt` is already there, it changes nothing);
2. removes `console=serial0,...` / `ttyAMA0` / `ttyS0` from `cmdline.txt`;
3. disables the serial login (`serial-getty`);
4. gives the user access to the UART (`dialout` group).

It is idempotent: on a second run it says it was already done. Use `KF_BOOT_CONFIG` and `KF_CMDLINE` to point to test files and `KF_DRYRUN=1` to avoid running system commands.
It ends with `RESULT: ok` or `RESULT: reiniciar`. **Not tested on a real Pi** (the steps follow the usual Raspberry Pi UART documentation).

### `kf-navi` — button in Mainsail's menu
Adds or removes the **Klipper Fácil** entry in `<config>/.theme/navi.json`, Mainsail's custom navigation file.
- `kf-navi install <address> [config_folder]` · `kf-navi remove [config_folder]` (default `~/printer_data/config`).
- The entry opens the address in a new tab, uses position **95** (*Machine* is 90, so it sits right below it) and a gear icon.
- It keeps the other entries. If the existing `navi.json` is not valid, it keeps a copy `navi.json.bak-<date>` and starts over.
- Exits with code 2 if the configuration folder does not exist. Messages in `KF_LANG=pt|en`.
