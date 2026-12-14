# Notas da release / Release notes

*Texto pronto a colar na descrição da release do GitHub (*Describe this release*). / Ready to paste into the GitHub release description.*

---

## Português

# Klipper Fácil v2.2

Assistente web, em passos e em **português ou inglês**, que corre no Raspberry Pi e leva quem nunca usou o Klipper desde a placa por configurar até
à primeira impressão: escolhe a placa, compila o firmware, cria o `printer.cfg`, faz testes de segurança e guia as calibrações. A placa pode ligar ao Pi por **USB ou por UART**. Acrescenta um botão
**Klipper Fácil** ao menu do Mainsail, por baixo de *Machine*.

## Ficheiros desta release

### `Instalar-Klipper-Facil.bat` ← é este que a maioria das pessoas quer
Instalador de **um só ficheiro** para Windows 10/11. Descarrega-o e faz duplo clique: ele pergunta o idioma, o nome do Pi, o utilizador e a palavra-passe, liga-se
ao Pi por SSH e o **Pi descobre sozinho a última versão e descarrega o resto daqui**. Não precisas de descarregar mais nada.
- Requisitos: Raspberry Pi com **MainsailOS** ligado à rede e com internet; no Windows, o «Cliente OpenSSH» (vem com o Windows 10/11; se faltar, o `.bat` diz como o ativar).
- No fim abre `http://<nome-do-pi>.local:8099` ou usa o botão **Klipper Fácil** no menu do Mainsail (recarrega a página do Mainsail).

### `klipper-facil-pi-v2.2.zip` ← o programa completo
Todo o código, os README e os scripts. **Não é preciso descarregá-lo se usares o `.bat`** (o Pi descarrega-o sozinho). Serve para:
- instalar **sem internet no Pi** (descompacta, e faz duplo clique em `instalar-windows.bat`, ou copia a pasta para o Pi e corre `bash install.sh`);
- ler ou alterar o código.

## Nota importante
Esta versão ** foi testada num Raspberry Pi 3B real e placa BTT E3 Mini V3 **: foi testada com um Klipper real, um Moonraker simulado e um navegador real. Antes de aquecer ou
mover a máquina, faz os testes de segurança do assistente e tem a mão no botão **PARAR**. Lista completa do que foi e não foi testado no `README`.

---

## English

# Klipper Fácil v2.2

A step-by-step web assistant, in **Portuguese or English**, that runs on the Raspberry Pi and takes someone who has never used Klipper from an unconfigured board to their
first print: it picks the board, builds the firmware, creates `printer.cfg`, runs safety tests and guides the calibrations. The board can connect to the Pi by **USB or UART**. It adds a **Klipper Fácil** button to
Mainsail's menu, below *Machine*.

## Files in this release

### `Instalar-Klipper-Facil.bat` ← this is the one most people want
A **one-file** installer for Windows 10/11. Download it and double-click: it asks for the language, the Pi name, the user and the password, connects to the Pi over SSH
and the **Pi finds the latest version by itself and downloads the rest from here**. You do not need to download anything else.
- Requirements: a Raspberry Pi running **MainsailOS**, on your network and with internet; on Windows, the "OpenSSH Client" (included in Windows 10/11; if missing, the `.bat` explains how to enable it).
- At the end open `http://<pi-name>.local:8099` or use the **Klipper Fácil** button in Mainsail's menu (reload the Mainsail page).

### `klipper-facil-pi-v2.2.zip` ← the complete program
All the code, the READMEs and the scripts. **You do not need to download it if you use the `.bat`** (the Pi downloads it by itself). It is for:
- installing **without internet on the Pi** (unzip, then double-click `instalar-windows.bat`, or copy the folder to the Pi and run `bash install.sh`);
- reading or changing the code.

## Important note
This version has ** been tested on a real Raspberry Pi 3B and BTT E3 Mini V3 **: it was tested with a real Klipper, a simulated Moonraker and a real browser. Before heating or
moving the machine, run the assistant's safety tests and keep your hand on the **STOP** button. The full list of what was and was not tested is in the `README`.
