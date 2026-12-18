# Klipper Fácil

*[English version](README.en.md)*

Assistente web, **em passos e em português ou inglês**, que corre no Raspberry Pi e leva uma pessoa que nunca usou o Klipper
desde a placa por configurar até à primeira impressão: escolhe a placa, compila o firmware, cria o `printer.cfg`, faz testes
de segurança e guia as calibrações. Pensado para quem não quer editar ficheiros nem usar a linha de comandos.

![Testes de segurança](docs/screens/pt-tests.png)

*As capturas foram tiradas com um Klipper simulado, só para mostrar a página.*

## O que precisas
- Um **Raspberry Pi** com o **MainsailOS** (já traz Klipper, Moonraker e Mainsail) e acesso à internet.
- Uma placa de impressora suportada pelo Klipper (há 84 no catálogo).
- Um PC na mesma rede. No **Windows 10/11** basta um duplo clique; nos outros sistemas usa-se o SSH.

## Instalar
1. No Raspberry Pi Imager: *Escolher SO → Other specific-purpose OS → 3D printing → Mainsail OS*. Define aí o Wi-Fi e o utilizador.
2. **Windows:** descarrega o `Instalar-Klipper-Facil.bat` da [última release](https://github.com/damag3/klipper-facil/releases/latest)
   e faz duplo clique. Responde às perguntas (idioma, nome do Pi, utilizador, palavra-passe). Não precisas de descarregar mais nada.
   **Outros sistemas / sem internet no Pi:** descarrega o `klipper-facil-pi-v2.3.zip` (o número é a versão), descompacta-o, copia a pasta para o Pi e corre `bash install.sh`.
3. Abre `http://<nome-do-pi>.local:8099`, ou usa o botão **Klipper Fácil** que aparece no menu do Mainsail, por baixo de *Machine*.

## O que faz, por ordem
| Passo | O que acontece |
|---|---|
| 1. Verificação | Confirma o Klipper, o compilador e a ligação. |
| 2. Placa | Escolhes a placa do catálogo oficial do Klipper (pesquisa). |
| 3. Impressora | Medidas da cama, tensão da fonte, motores do eixo Z. |
| 4. Sensores | Sonda (simples ou BLTouch) e acelerómetro ADXL345, com tabela de ligação e preparação do Pi num botão. |
| 5. Ecrã | Explica o aviso *No printer attached!* e deixa escolher o tipo de ecrã. |
| 6. Firmware | Escolhes se a placa liga ao Pi por **USB** ou por **UART** (pinos GPIO). Compila no próprio Pi, com a versão do Klipper que lá está, e dá o ficheiro com o nome certo para o cartão SD. |
| 7. Configuração | Gera o `printer.cfg`, guarda (com cópia do anterior) e liga o Klipper. |
| 8. Testes | Temperaturas, fins de curso, sonda, direção dos motores (X, Y, Z e extrusor E), ecrã e ADXL. Se algo estiver invertido, **corrige sozinho**. |
| 9. Calibração | PID do bico e da cama, altura do bico, nivelamento, extrusor, avanço de pressão e vibrações (X e Y em separado). |
| 10. Pronto | Atalho para o Mainsail. |

O botão vermelho **PARAR** está sempre visível. As tuas respostas ficam guardadas: podes fechar a página e continuar depois.

![Sensores](docs/screens/pt-sensors.png)

## Perguntas frequentes
**O ecrã da impressora diz *No printer attached!*.** Normal: os ecrãs tácteis (por exemplo os BigTreeTech TFT) em modo tátil só falam Marlin.
O passo do **Ecrã** explica como os pôr em modo Marlin. Um ecrã tátil em modo Marlin precisa do tipo **ST7920 emulado** (o que o Klipper pede para estes ecrãs, com um pino livre da placa como MISO virtual); um ecrã 12864 normal usa o tipo da Creality. Se continuar preto, usa o teste do ecrã (mensagem e apito)
no passo dos Testes.

**A lista de ecrãs aparece vazia, ou aparece um aviso de versão desatualizada.** O servidor no Pi é de uma versão mais antiga que a
página. Corre outra vez o instalador (ele reinicia o serviço) ou, no Pi, `sudo systemctl restart klipper-facil`.

**Depois de guardar, o Klipper não fica pronto.** Confirma o cabo USB da placa, escolhe a ligação no passo do **Firmware**
(*Detetar a placa*) e cria a configuração outra vez. Linhas marcadas `CONFIRMAR` têm de ser verificadas.

**Posso ligar a placa ao Pi por UART (pinos GPIO) em vez de USB?** Sim: no passo do **Firmware** escolhe *Por UART*. O assistente mostra a ligação (TX e RX cruzados, GND; a UART é de 3,3 V), deixa escolher a UART do firmware numa lista lida do Klipper (só placas STM32), prepara o Pi (UART ativa e consola série desligada; **não mexe no Bluetooth**, a não ser que marques essa opção) e escreve no `printer.cfg` a porta, o `baud` e `restart_method: command` (em UART o Klipper reinicia a placa por comando). A porta por omissão é `/dev/serial0`, a UART principal dos pinos GPIO em qualquer modelo de Pi; podes escolher ou escrever outra (`/dev/ttyAMA0`, `/dev/ttyS0`…). Tens de saber qual UART a tua placa liga ao conector que usas (vê o esquema da placa) e o firmware tem de usar essa mesma UART. Se já tinhas um firmware que funcionava, **não o recompiles** com outra UART. Se uma versão anterior moveu o Bluetooth e deixaste de ligar, usa *Repor o Bluetooth (desfazer)*. O CAN não é suportado. Compila e gera a configuração, mas **não foi testado com hardware**.

**A minha placa não tem firmware pronto.** Cola as opções de compilação à mão no passo do Firmware (as notas do Klipper para
a placa aparecem no passo da placa). Para a acrescentares à lista, vê `firmware/README.md`.

**O botão não aparece no Mainsail.** Recarrega a página do Mainsail. Só o Mainsail suporta botões personalizados (o Fluidd não).
Se o teu dispositivo não resolve nomes `.local`, instala com `KF_PUBLIC_URL=http://<IP-do-Pi>:8099 bash install.sh`.

**A leitura do ADXL é estranha ou não responde.** Liga-o só a **3,3 V**, confirma a tabela de ligação, prepara o Pi no passo
dos Sensores e reinicia o Pi se for pedido.

**Quero repetir um teste ou uma calibração.** Usa a barra de progresso no topo para voltar ao passo.

**Abri a página por outro endereço ou dispositivo: perdi as respostas?** Não: as respostas ficam guardadas **no Pi** (`~/.klipper_facil/estado.json`), por isso qualquer browser as vê. Todos os testes e calibrações aparecem sempre; os cartões que dependem de um sensor ou do ecrã trazem a indicação «se tiveres» / «com sonda» / «com ADXL».

## Atualizar e desinstalar
- **Atualizar:** publica/descarrega a versão nova e corre outra vez o instalador.
- **Desinstalar:** `bash uninstall.sh` (remove o serviço, o ajudante do ADXL, a regra do sudo e o botão do Mainsail; não apaga o
  Klipper nem o teu `printer.cfg`).

## Configuração avançada
O serviço lê estas variáveis de ambiente (para as mudar: `sudo systemctl edit klipper-facil`):

| Variável | Por omissão | Para quê |
|---|---|---|
| `KF_PORT` | `8099` | Porta da página. |
| `KF_HOST` | `0.0.0.0` | Endereço de escuta; `127.0.0.1` limita ao próprio Pi. |
| `KF_KLIPPER_DIR` | `~/klipper` | Onde está o Klipper. |
| `KF_CONFIG_DIR` | `~/printer_data/config` | Onde está o `printer.cfg`. |
| `KF_WORK_DIR` | `~/.klipper_facil` | Firmware compilado e ficheiros temporários. |
| `KF_MOONRAKER` | `http://127.0.0.1:7125` | Endereço do Moonraker. |
| `KF_KLIPPY_ENV` | `~/klippy-env` | Ambiente Python do Klipper (para o NumPy do ADXL). |

No instalador: `KF_LANG=pt|en` (idioma das mensagens) e `KF_PUBLIC_URL` (endereço usado no botão do Mainsail).

## Segurança
- A página **não tem palavra-passe** (como o Mainsail por omissão): qualquer pessoa na tua rede local pode usá-la. Usa-a só em redes de confiança.
- Só aceita um conjunto fixo de comandos para o Klipper (nada de G-code livre), com limites de temperatura.
- O instalador dá à página permissão de root apenas para os ajudantes do ADXL e da UART e para reiniciar o Pi.

## O que foi testado
Com um Klipper real, um Moonraker **simulado** e um navegador real, em português e inglês: o assistente completo de ponta a ponta,
a compilação do firmware da SKR Mini E3 V3 pela página, a compilação do microcontrolador Linux, o resto da preparação do ADXL em
simulação, a correção automática da polaridade e da direção, a medição X/Y, o botão do Mainsail (ficheiro e ícone), o desinstalador
(com `sudo` simulado) e a verificação de que todos os textos têm tradução.

**Não foi testado** (não havia Pi nem impressora): o instalador e o serviço num Raspberry Pi real; a preparação real do ADXL e da UART e a ligação
física; o formato exato das respostas do Klipper numa impressora (escrito segundo a documentação; o registo mostra a resposta bruta se
algo não aparecer); o flash numa placa real; o arranque do Klipper com a configuração gerada; um ecrã físico; o `.bat` em Windows e a
descarga a partir do GitHub; o botão com o Mainsail a correr. Os pinos da porta de sonda da SKR Mini E3 V3 são uma sugestão da
BigTreeTech, não confirmada pelo Klipper: o teste da sonda verifica-os.

## Ainda não faz
Instalar o Klipper de raiz (usa o MainsailOS como base) · imagem do Pi já pronta · KlipperScreen (ecrã HDMI/DSI no Pi) · ecrã tátil em
modo série.

## Estrutura do projeto
| Pasta / ficheiro | O que é |
|---|---|
| `Instalar-Klipper-Facil.bat` | Instalador de um só ficheiro para Windows (o Pi descarrega o resto do GitHub). |
| `instalar-windows.bat` | Instalador para Windows que copia a pasta local (sem internet no Pi). |
| `install.sh` · `uninstall.sh` | Instalar e desinstalar no Pi. |
| `kf_server.py` · `kf_core.py` | Servidor da página e geração do `printer.cfg`. |
| [`web/`](web/README.md) | A página e as traduções. |
| [`helpers/`](helpers/README.md) | Ajudante do ADXL e do botão do Mainsail. |
| [`firmware/`](firmware/README.md) | Placas com firmware pronto a compilar e tipos de ecrã. |
| [`tools/`](tools/README.md) | Verificação das traduções. |
| [`docs/`](docs/PUBLICAR-NO-GITHUB.md) | Capturas e guia para publicar no GitHub. |
| [`RELEASE-NOTES.md`](RELEASE-NOTES.md) | Texto pronto para a descrição de cada release. |
