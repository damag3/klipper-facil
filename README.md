# Klipper Fácil (Pi)

*English version: [README.en.md](README.en.md)*

Assistente web, em passos, que corre **no Raspberry Pi** ao lado do Mainsail, **em português e inglês** (seletor no canto superior direito). Pensado para quem
nunca configurou o Klipper: uma pergunta de cada vez, linguagem simples, botão **PARAR** sempre visível.

## O que faz (por ordem)
1. **Verificação** do Pi (Klipper, compilador, ligação).
2. **Placa**: escolhe-se de uma lista de 84 placas (catálogo oficial do Klipper), com pesquisa.
3. **Impressora**: cama, altura, tensão da fonte, motores do Z.
4. **Sensores**: sonda (simples ou BLTouch), com tabela de ligação e preparação do **ADXL345** (SPI, NumPy,
   microcontrolador Linux e serviço, tudo com um botão).
5. **Ecrã** (opcional): explica o aviso *No printer attached!* dos ecrãs BigTreeTech (o ecrã está em modo tátil, que só
   fala Marlin) e deixa escolher o tipo de ecrã 12864 / TFT em modo Marlin, lido do ficheiro oficial `sample-lcd.cfg`
   do Klipper instalado. Recusa tipos que usam ligações que a placa não tem.
6. **Firmware**: compila no próprio Pi, na versão do Klipper que lá está, e dá o ficheiro com o nome certo
   para o cartão SD. Deteta a placa quando a ligas por USB.
7. **Configuração**: gera o `printer.cfg`, guarda (com cópia do anterior) e liga o Klipper.
8. **Testes de segurança**: temperaturas, fins de curso, sonda, direção dos motores (X, Y, Z **e do extrusor E**), ADXL e **ecrã** (estado, mensagem, apito, reiniciar o Klipper). Se um fim de curso, a
   sonda ou um motor estiver invertido, **corrige sozinho** no `printer.cfg`.
9. **Calibração**: PID do bico e da cama, altura do bico, nivelamento da cama, extrusor (quantidade de plástico),
   avanço de pressão e vibrações (input shaper),
   guardando cada resultado.

## Instalar
1. No Raspberry Pi Imager: *Escolher SO > Other specific-purpose OS > 3D printing > Mainsail OS*
   (define aí o Wi-Fi e o utilizador). Isto já traz Klipper, Moonraker e Mainsail.
2. **Windows:** descompacta esta pasta e faz duplo clique em `instalar-windows.bat` (ou usa o `Instalar-Klipper-Facil.bat`, de um só ficheiro, se o publicares no GitHub) (pede o idioma, o nome do Pi, o
   utilizador e a palavra-passe). **Mac/Linux/Pi:** `bash install.sh` dentro da pasta, no Pi.
3. Abre `http://<nome-do-pi>.local:8099`.

## Botão no menu do Mainsail
O instalador acrescenta ao menu lateral do Mainsail o botão **Klipper Fácil**, logo por baixo de *Machine*, que abre
esta página (num separador novo). Usa o ficheiro `.theme/navi.json` do Mainsail, mantém as entradas que já tenhas e podes
reordená-lo em *Definições do Mainsail → Navigation*.
- O endereço usado é `http://<nome-do-pi>.local:8099`. Se o teu dispositivo não resolver nomes `.local`, instala com
  `KF_PUBLIC_URL=http://<IP-do-Pi>:8099 bash install.sh`.
- Remover o botão: `python3 helpers/kf-navi remove`.
- Só o Mainsail suporta este tipo de botões personalizados (o Fluidd não).

## Distribuir pelo GitHub (sem linha de comandos)
Quem instala só descarrega **um ficheiro pequeno**, `Instalar-Klipper-Facil.bat`; o próprio Pi descarrega o resto do GitHub.
1. Em github.com: *New repository* → nome `klipper-facil` → **Public** → *Create repository*.
2. Descompacta o zip no PC. Na página do repositório carrega em *uploading an existing file*, arrasta o **conteúdo** da
   pasta (não o zip) e carrega em *Commit changes*.
3. O `Instalar-Klipper-Facil.bat` já vem configurado para `damag3/klipper-facil`. Se usares outro utilizador ou outro nome de
   repositório, abre-o no Bloco de Notas e muda a linha `set "REPO=..."` (uma só vez). Grava.
4. *Releases* → *Create a new release* → etiqueta `v1.0` → arrasta para a caixa de anexos o `klipper-facil-pi.zip`
   **e** o `Instalar-Klipper-Facil.bat` já editado → *Publish release*. O zip tem de se chamar exatamente `klipper-facil-pi.zip`.
5. Link para os utilizadores descarregarem o instalador:
   `https://github.com/UTILIZADOR/klipper-facil/releases/latest/download/Instalar-Klipper-Facil.bat`
- O repositório tem de ser **público**, para o Pi descarregar sem iniciar sessão.
- Para atualizar: publica uma nova release com o zip novo e volta a correr o `.bat`.
- Licença: no GitHub, *Add file → Create new file*, nome `LICENSE`, e escolhe um modelo (*Choose a license template*). Sem licença,
  os outros podem ver o código mas não o podem reutilizar legalmente.
- Preferi um `.bat` a um `.exe`: um `.exe` sem assinatura costuma ser bloqueado pelo Windows (SmartScreen) e por antivírus,
  e o `.bat` é texto que qualquer pessoa pode ler antes de o correr.

## Atualizar
Copia a pasta nova para o Pi e corre outra vez o instalador (`instalar-windows.bat` ou `bash install.sh`): ele reinicia o
serviço, para o Pi usar o código novo. Se a página e o servidor forem de versões diferentes, aparece um aviso no topo.
Sem instalador: `sudo systemctl restart klipper-facil`.

## Segurança
- A página não tem palavra-passe (como o Mainsail por omissão): qualquer pessoa na tua rede local pode usá-la.
  Para a limitar ao próprio Pi: `KF_HOST=127.0.0.1`.
- Só aceita um conjunto fixo de comandos para o Klipper (nada de G-code livre), com limites de temperatura.
- O instalador dá à página permissão de root apenas para dois comandos: preparar o ADXL e reiniciar o Pi.

## Placas com firmware pronto a compilar
BTT SKR Mini E3 V1.2 / V2.0 / V3, Creality v4.2.7 / v4.2.10, BTT SKR Pico V1.0. Nas outras 78 placas a
configuração funciona, e o firmware aceita as opções de compilação coladas à mão (as notas do Klipper
aparecem no passo da placa). Para acrescentar uma: `firmware/boards.json`; se o Klipper recusar alguma
opção, a compilação falha em vez de gerar firmware errado.

## O que foi testado
Com um Klipper real, um Moonraker **simulado** e um navegador real: o assistente completo de ponta a ponta
(placa, compilação da SKR Mini E3 V3, escolha do ecrã, configuração, os testes incluindo a direção do extrusor, correção automática da sonda e da direção
de um motor, PID, altura do bico, nivelamento, avanço de pressão, vibrações, extrusor, recarregar a página sem perder respostas),
a compilação do microcontrolador Linux, a ativação do SPI num ficheiro de teste e o resto da preparação do ADXL
em simulação, e a proteção contra pedidos inválidos.

## O que NÃO foi testado (não havia Pi nem impressora)
- O instalador e o serviço num Raspberry Pi real (e a regra do sudo).
- A preparação do ADXL de verdade (apt, NumPy no Klipper, serviço do MCU Linux) e a ligação física.
- Os comandos reais do Klipper: o formato das respostas foi escrito segundo a documentação, mas não confirmado
  numa impressora. Se uma leitura não aparecer, o registo mostra a resposta bruta.
- O flash numa placa real e o arranque do Klipper com a configuração gerada.
- Os pinos da porta de sonda da SKR Mini E3 V3 são uma sugestão da BigTreeTech, não confirmada pelo Klipper;
  o teste da sonda verifica-os.

- O ecrã: gera a configuração a partir dos blocos oficiais do Klipper, mas não testei com um ecrã físico. Com o TFT
  BigTreeTech, o modo Marlin, os cabos EXP e o tipo certo podem exigir tentativas.

## Ainda não faz
- KlipperScreen (ecrã HDMI/DSI ligado ao Pi) e a ligação do ecrã tátil em modo série (modo tátil).
- Instalar o Klipper de raiz: usa o MainsailOS como base.
- Uma imagem do Pi com isto já dentro (dispensaria o passo 2 da instalação).
