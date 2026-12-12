# firmware

*Português · English abaixo / below*

## Português
### `boards.json` — placas com firmware pronto a compilar
Cada placa tem estes campos:

| Campo | Significado |
|---|---|
| `id` | Nome curto, sem espaços. |
| `nome` | Nome que o utilizador vê. |
| `perfil` | Nome do ficheiro da placa em `config/` do Klipper (ex.: `generic-bigtreetech-skr-mini-e3-v3.0.cfg`). É por aqui que a página liga a placa escolhida a estas opções. |
| `chip` | Microcontrolador. Só as placas `STM32...` aceitam a escolha de UART. |
| `ligacao` | Como a placa liga ao Pi de origem (informativo, mostrado no passo do Firmware): `usb` ou `usb-serie` (USB através de um conversor série da placa, como o CH340 das Creality). |
| `flash` | Como a placa recebe o firmware: `sd_firmware_bin` (cartão SD, ficheiro `firmware.bin`, que passa a `FIRMWARE.CUR`), `sd_nome_unico` (cartão SD com um nome diferente de cada vez, `klipper-<versão>-<data>.bin`) ou `uf2` (unidade USB `RPI-RP2`, ficheiro `klipper.uf2`). |
| `kconfig` | Linhas `CONFIG_...=valor` do menu de compilação do Klipper. |
| `dicas` | Opcional: `probe_pin`, `probe_control_pin`, `nota` e `nota_en` (sugestões de pinos mostradas no passo dos Sensores). |

Placas atuais: BTT SKR Mini E3 V1.2 / V2.0 / V3, Creality v4.2.7 / v4.2.10, BTT SKR Pico V1.0.

### Como a compilação funciona
A página corre `make` no Klipper **que está no Pi**, com `KCONFIG_CONFIG=<ficheiro próprio>` e `OUT=<pasta própria>`: o teu `.config`
do Klipper não é tocado. Depois do `olddefconfig` confirma que o Klipper **aceitou todas as linhas** de `kconfig` (uma opção desconhecida
é descartada em silêncio pelo Klipper e daria um firmware errado); se alguma for recusada, a compilação falha com essa indicação.

### Firmware com UART
Se escolheres *Por UART* no passo do Firmware, a página parte das opções da placa, tira as linhas `CONFIG_STM32_USB_*` e `CONFIG_STM32_SERIAL_*` e acrescenta a UART escolhida (`CONFIG_STM32_SERIAL_...=y`) e, se o baud não for 250000, `CONFIG_SERIAL_BAUD`. A lista de UART é lida do `src/stm32/Kconfig` do Klipper do Pi (com os pinos que o Klipper indica). Como antes, a compilação falha se o Klipper recusar a combinação (por exemplo, uma UART que o chip não tem).

### Acrescentar uma placa
1. Abre o ficheiro da placa em `config/` do Klipper: o cabeçalho diz as opções de compilação (processador, bootloader, relógio, comunicação).
2. Traduz essas opções para linhas `CONFIG_...` (os nomes estão nos `Kconfig` de `src/`) e acrescenta uma entrada a `boards.json`.
3. Testa a compilação na página. Só deves acrescentar placas que compilem e que perceba como se faz o flash.

### `lcds.json` — reserva dos tipos de ecrã
Cópia dos tipos de ecrã do ficheiro oficial `config/sample-lcd.cfg` do Klipper (`titulo`, `nota`, `secs`). É usada **só** se esse ficheiro
não existir no Klipper do Pi ou tiver um formato que não se consiga ler.

## English
### `boards.json` — boards with ready-to-build firmware
Each board has these fields:

| Field | Meaning |
|---|---|
| `id` | Short name, no spaces. |
| `nome` | Name shown to the user. |
| `perfil` | File name of the board in Klipper's `config/` (e.g. `generic-bigtreetech-skr-mini-e3-v3.0.cfg`). This is how the page links the chosen board to these options. |
| `chip` | Microcontroller. Only `STM32...` boards accept the UART choice. |
| `ligacao` | How the board connects to the Pi by default (informative, shown in the Firmware step): `usb` or `usb-serie` (USB through a serial converter on the board, such as the CH340 on Creality boards). |
| `flash` | How the board receives the firmware: `sd_firmware_bin` (SD card, file `firmware.bin`, which becomes `FIRMWARE.CUR`), `sd_nome_unico` (SD card with a different name each time, `klipper-<version>-<date>.bin`) or `uf2` (USB drive `RPI-RP2`, file `klipper.uf2`). |
| `kconfig` | `CONFIG_...=value` lines from Klipper's build menu. |
| `dicas` | Optional: `probe_pin`, `probe_control_pin`, `nota` and `nota_en` (pin suggestions shown in the Sensors step). |

Current boards: BTT SKR Mini E3 V1.2 / V2.0 / V3, Creality v4.2.7 / v4.2.10, BTT SKR Pico V1.0.

### How the build works
The page runs `make` in the Klipper **installed on the Pi**, with `KCONFIG_CONFIG=<its own file>` and `OUT=<its own folder>`: your Klipper
`.config` is not touched. After `olddefconfig` it checks that Klipper **accepted every line** of `kconfig` (an unknown option is silently
dropped by Klipper and would produce a wrong firmware); if any is refused, the build fails and says so.

### UART firmware
If you choose *By UART* in the Firmware step, the page starts from the board's options, removes the `CONFIG_STM32_USB_*` and `CONFIG_STM32_SERIAL_*` lines and adds the chosen UART (`CONFIG_STM32_SERIAL_...=y`) and, if the baud is not 250000, `CONFIG_SERIAL_BAUD`. The UART list is read from the Pi's Klipper `src/stm32/Kconfig` (with the pins Klipper lists). As before, the build fails if Klipper rejects the combination (for example, a UART the chip does not have).

### Adding a board
1. Open the board's file in Klipper's `config/`: its header gives the build options (processor, bootloader, clock, communication).
2. Translate those options into `CONFIG_...` lines (the names are in the `Kconfig` files under `src/`) and add an entry to `boards.json`.
3. Test the build from the page. Only add boards that build and whose flashing method you understand.

### `lcds.json` — screen type fallback
A copy of the screen types in Klipper's official `config/sample-lcd.cfg` (`titulo`, `nota`, `secs`). It is used **only** if that file does
not exist in the Pi's Klipper or has a format that cannot be read.
