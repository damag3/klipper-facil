#!/usr/bin/env python3
"""Klipper Fácil (Pi): configuração e firmware numa página web, a correr no Raspberry Pi.

Só usa a biblioteca padrão do Python. Lê os perfis de placa do Klipper já instalado no Pi,
gera o printer.cfg e compila o firmware da placa no próprio Pi, com a mesma versão do Klipper
que lá está (por isso nunca há "protocol version mismatch").
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import kf_core

AQUI = Path(__file__).resolve().parent
HOME = Path.home()
KLIPPER = Path(os.environ.get("KF_KLIPPER_DIR", HOME / "klipper"))
CONFIG_DIR = Path(os.environ.get("KF_CONFIG_DIR", HOME / "printer_data" / "config"))
WORK = Path(os.environ.get("KF_WORK_DIR", HOME / ".klipper_facil"))
MOONRAKER = os.environ.get("KF_MOONRAKER", "http://127.0.0.1:7125")
KLIPPY_ENV = Path(os.environ.get("KF_KLIPPY_ENV", HOME / "klippy-env"))
SUDO = os.environ.get("KF_SUDO", "sudo -n").split()
ADXL_HELPER = os.environ.get("KF_ADXL_HELPER", "/usr/local/sbin/kf-adxl-setup")
UART_HELPER = os.environ.get("KF_UART_HELPER", "/usr/local/sbin/kf-uart-setup")
HOST = os.environ.get("KF_HOST", "0.0.0.0")
PORT = int(os.environ.get("KF_PORT", "8099"))

VERSAO = "2026-12-14-a"  # a página compara com isto para avisar se o servidor no Pi está desatualizado
LCD_RESERVA = (json.loads((AQUI / "firmware" / "lcds.json").read_text(encoding="utf-8"))
               if (AQUI / "firmware" / "lcds.json").exists() else [])
PROGRAMA = (AQUI / "VERSION").read_text(encoding="utf-8").strip() if (AQUI / "VERSION").exists() else ""
MANIFEST = json.loads((AQUI / "firmware" / "boards.json").read_text(encoding="utf-8"))["boards"]

PASSOS = {
    "sd_firmware_bin": [
        ("Desliga a impressora da corrente (e o cabo USB).", "Switch the printer off at the mains (and unplug the USB cable)."),
        ("Copia o ficheiro para a raiz de um cartão SD (FAT32, até 32 GB) com o nome {nome}.",
         "Copy the file to the root of an SD card (FAT32, up to 32 GB) and name it {nome}."),
        ("Põe o cartão na ranhura da placa e liga a impressora.", "Put the card in the board's slot and switch the printer on."),
        ("Espera cerca de 10 segundos. Se correu bem, o ficheiro passa a chamar-se FIRMWARE.CUR.",
         "Wait about 10 seconds. If it worked, the file is renamed FIRMWARE.CUR."),
        ("Tira o cartão SD e liga a placa ao Raspberry Pi por USB.", "Remove the SD card and connect the board to the Raspberry Pi by USB."),
    ],
    "sd_nome_unico": [
        ("Desliga a impressora da corrente.", "Switch the printer off at the mains."),
        ("Copia o ficheiro para a raiz de um cartão SD (FAT32, até 32 GB) com o nome {nome}.",
         "Copy the file to the root of an SD card (FAT32, up to 32 GB) and name it {nome}."),
        ("Põe o cartão na ranhura da placa e liga a impressora.", "Put the card in the board's slot and switch the printer on."),
        ("Espera cerca de 20 segundos. O ecrã da impressora fica em branco quando o Klipper arranca.",
         "Wait about 20 seconds. The printer screen goes blank when Klipper starts."),
        ("Tira o cartão SD e liga a impressora ao Raspberry Pi pelo cabo USB.",
         "Remove the SD card and connect the printer to the Raspberry Pi with the USB cable."),
    ],
    "uf2": [
        ("Desliga a placa da corrente e do USB.", "Disconnect the board from power and USB."),
        ("Carrega no botão BOOT da placa e, sem o largar, liga o cabo USB ao computador.",
         "Press the board's BOOT button and, without releasing it, plug the USB cable into the computer."),
        ("Aparece uma unidade nova chamada RPI-RP2. Copia o ficheiro {nome} para lá.",
         "A new drive called RPI-RP2 appears. Copy the file {nome} to it."),
        ("A placa reinicia sozinha com o Klipper. Liga-a ao Raspberry Pi por USB.",
         "The board restarts by itself running Klipper. Connect it to the Raspberry Pi by USB."),
    ],
}

DEFAULTS = dict(max_x="220", max_y="220", max_z="250", voltage="12", z_motors="1",
                rotation_distance="", therm_hotend="", therm_bed="", probe_pin="",
                probe_x="0", probe_y="0", mcu_serial="", probe_type="", probe_control_pin="", conexao="usb", baud="", uart_porta="/dev/serial0", lcd_miso="")

_ctx = threading.local()


def lang():
    return getattr(_ctx, "lang", "pt")


def T(pt, en):
    """Texto no idioma do pedido (pt por omissão)."""
    return en if lang() == "en" else pt


JOB = {"state": "idle", "lines": [], "result": None}
JOB_LOCK = threading.Lock()


# ------------------------------------------------------------------ ajudantes
def sh(cmd, cwd=None, timeout=5):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def board_files():
    d = KLIPPER / "config"
    return sorted(p.name for p in d.glob("generic-*.cfg")) if d.is_dir() else []


def pretty(name):
    return name[len("generic-"):-len(".cfg")]


def commit():
    return sh(["git", "-C", str(KLIPPER), "rev-parse", "HEAD"])


def uart_ports():
    """Portas série do Pi que o Klipper pode usar. /dev/serial0 (a UART principal dos pinos GPIO) vem sempre primeiro."""
    cands = ["/dev/serial0", "/dev/serial1"] + sorted(glob.glob("/dev/ttyAMA*")) + sorted(glob.glob("/dev/ttyS*"))[:4] \
        + sorted(glob.glob("/dev/ttyUSB*")) + sorted(glob.glob("/dev/ttyACM*"))
    out = []
    for c in cands:
        existe = os.path.exists(c)
        if not existe and c != "/dev/serial0":
            continue
        out.append({"path": c, "existe": existe, "alvo": os.path.realpath(c) if existe and os.path.islink(c) else ""})
    return out


def klippy_state():
    try:
        r = moon("/printer/info", timeout=4)["result"]
        return r.get("state"), r.get("state_message", "")
    except Exception:
        return None, ""


def numpy_ok():
    py = KLIPPY_ENV / "bin" / "python"
    return py.exists() and subprocess.run([str(py), "-c", "import numpy"], capture_output=True).returncode == 0


def status():
    by_id = sorted(p.name for p in Path("/dev/serial/by-id").glob("*")) if Path("/dev/serial/by-id").is_dir() else []
    usb = [l for l in sh(["lsusb"]).splitlines() if "root hub" not in l.lower()]
    cfg = CONFIG_DIR / "printer.cfg"
    estado, msg = klippy_state()
    return {
        "programa": PROGRAMA, "klipper_dir": str(KLIPPER), "klipper_ok": (KLIPPER / "Makefile").exists(),
        "commit": commit(), "config_dir": str(CONFIG_DIR),
        "config_existe": cfg.exists(),
        "config_confirmar": (len(re.findall(r"CONFIRM(?:AR)?\b", "\n".join(l for l in cfg.read_text(encoding="utf-8").split("\n")
                                                                       if not l.lstrip().startswith("#")))) if cfg.exists() else 0),
        "ecra_config": bool(cfg.exists() and re.search(r"^\[display\]", cfg.read_text(encoding="utf-8"), re.M)),
        "apito_config": bool(cfg.exists() and re.search(r"^\[output_pin beeper\]", cfg.read_text(encoding="utf-8"), re.M)),
        "compilador": shutil.which("arm-none-eabi-gcc") is not None,
        "make": shutil.which("make") is not None,
        "serie": by_id, "usb": usb, "placas_n": len(board_files()),
        "klippy": estado, "klippy_msg": msg,
        "spi": Path("/dev/spidev0.0").exists(), "uart": Path("/dev/serial0").exists(), "uart_portas": uart_ports(),
        "mcu_linux": sh(["systemctl", "is-active", "klipper-mcu"]) == "active",
        "numpy": numpy_ok(),
    }


def dicas_da(perfil):
    d = dict((entry_for(perfil) or {}).get("dicas", {}))
    if lang() == "en":
        for k in ("nota", "lcd_miso_nota"):
            if d.get(k + "_en"):
                d[k] = d[k + "_en"]
    return d


def entry_for(perfil):
    return next((b for b in MANIFEST if b["perfil"] == perfil), None)


def find_board(perfil):
    if perfil not in board_files():
        raise ValueError(T("Placa desconhecida.", "Unknown board."))
    return (KLIPPER / "config" / perfil).read_text(encoding="utf-8")


# ------------------------------------------------------------------ ecrãs
def lcd_blocks():
    """Tipos de ecrã do ficheiro oficial config/sample-lcd.cfg do Klipper instalado no Pi.
    Se o ficheiro não existir ou o formato for diferente, usa a lista de reserva embutida."""
    blocos = lcd_do_klipper() or [dict(b, id=i, origem="reserva") for i, b in enumerate(LCD_RESERVA)]
    base = lcd_base_emulado(blocos)
    if base:
        blocos = blocos + [{"id": "emulado", "emulado": True, "secs": None,
                            "titulo": T("ST7920 emulado (ecrã tátil, por exemplo BTT TFT, em modo Marlin)", "Emulated ST7920 (touchscreen, e.g. BTT TFT, in Marlin mode)"),
                            "nota": T("O Klipper usa este tipo para ecrãs tácteis em modo Marlin. Usa as mesmas ligações do ecrã de uma só ligação (EXP1), mas precisa de um pino livre da placa como MISO virtual.",
                                      "Klipper uses this type for touchscreens in Marlin mode. It uses the same connections as the single-connector screen (EXP1), but needs a free board pin as a virtual MISO.")}]
    return blocos


def lcd_base_emulado(blocos):
    """Bloco de ecrã de uma só ligação (cs, sclk, sid, encoder, click, tudo em EXP1) que serve de base ao ST7920 emulado."""
    cand = [b for b in blocos if b.get("secs") and all(k in b["secs"].get("display", {}) for k in ("cs_pin", "sclk_pin", "sid_pin", "encoder_pins", "click_pin"))
            and "EXP2" not in json.dumps(b["secs"])]
    return next((b for b in cand if "Creality" in b["titulo"]), cand[0] if cand else None)


def lcd_do_klipper():
    f = KLIPPER / "config" / "sample-lcd.cfg"
    if not f.exists():
        return []
    linhas, blocos, titulo, corpo, i = f.read_text(encoding="utf-8").split("\n"), [], None, [], 0

    def fecha():
        if titulo:
            secs, nota = kf_core.parse_cfg("\n".join(corpo))
            if "display" in secs:
                blocos.append({"id": len(blocos), "titulo": titulo, "nota": " ".join(nota)[:400], "secs": secs})
    while i < len(linhas):
        l = linhas[i]
        if (l.startswith("####") and i + 2 < len(linhas) and linhas[i + 1].startswith("#")
                and not linhas[i + 1].startswith("####") and linhas[i + 2].startswith("####")):
            fecha()
            titulo, corpo, i = linhas[i + 1].lstrip("# ").strip(), [], i + 3
            continue
        corpo.append(l)
        i += 1
    fecha()
    return blocos


def lcd_para(perfil, lcd, miso=""):
    blocos = lcd_blocks()
    b = next((x for x in blocos if str(x["id"]) == str(lcd)), None)
    if not b:
        raise ValueError(T("Tipo de ecrã desconhecido.", "Unknown screen type."))
    if b.get("emulado"):
        if not re.fullmatch(r"[\^!~]*[A-Za-z0-9_]+", (miso or "").strip()):
            raise ValueError(T("Indica um pino livre da placa para o MISO virtual (por exemplo PD8).", "Enter a free board pin for the virtual MISO (for example PD8)."))
        base = lcd_base_emulado(blocos)
        d = base["secs"]["display"]
        novo = {k: v for k, v in base["secs"].items() if k != "display"}
        disp = {"lcd_type": "emulated_st7920", "en_pin": d["cs_pin"], "spi_software_sclk_pin": d["sclk_pin"],
                "spi_software_mosi_pin": d["sid_pin"], "spi_software_miso_pin": miso.strip(),
                "encoder_pins": d["encoder_pins"], "click_pin": d["click_pin"]}
        b = {"secs": dict([("display", disp)] + list(novo.items()))}
    board = find_board(perfil)
    for alias in sorted(set(re.findall(r"\bEXP\d_\d+\b", json.dumps(b["secs"])))):
        if not re.search(rf"\b{alias}\s*=", board):
            raise ValueError(T(f"Esta placa não tem a ligação {alias}, que este tipo de ecrã usa. Escolhe outro tipo de ecrã (ou nenhum).",
                               f"This board has no {alias} connector, which this screen type uses. Choose another screen type (or none)."))
    return b["secs"]


# ------------------------------------------------------------------ configuração
def generate(perfil, params):
    p = dict(DEFAULTS)
    p.update({k: str(v).strip() for k, v in params.items() if k in DEFAULTS})
    p["z_probe"] = bool(params.get("z_probe"))
    p["adxl"] = bool(params.get("adxl"))
    p["lang"] = lang()
    if p["conexao"] == "uart" and not re.fullmatch(r"/dev/[\w./-]+", p["uart_porta"] or ""):
        raise ValueError(T("Porta série inválida (tem de começar por /dev/).", "Invalid serial port (it must start with /dev/)."))
    if params.get("lcd") not in (None, "", False):
        p["lcd"] = lcd_para(perfil, params["lcd"], params.get("lcd_miso", ""))
    text, header = kf_core.build_config(find_board(perfil), p)
    return text, header


def save_config(text):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    dest = CONFIG_DIR / "printer.cfg"
    backup = None
    if dest.exists():
        backup = CONFIG_DIR / f"printer.cfg.bak-{datetime.now():%Y%m%d-%H%M%S}"
        shutil.copy(dest, backup)
    dest.write_text(text.rstrip() + "\n", encoding="utf-8")
    return str(dest), (backup.name if backup else None)


def restart_klipper():
    req = urllib.request.Request(MOONRAKER + "/printer/firmware_restart", data=b"", method="POST")
    try:
        urllib.request.urlopen(req, timeout=8).read()
        return True, T("Klipper a reiniciar.", "Klipper restarting.")
    except Exception as e:
        return False, T(f"Não consegui falar com o Moonraker ({e}). Reinicia o Klipper na interface.", f"Could not reach Moonraker ({e}). Restart Klipper from the web interface.")


# ------------------------------------------------------------------ firmware
def log(msg):
    JOB["lines"].append(msg.rstrip("\n"))


def run(cmd):
    log("$ " + " ".join(cmd))
    p = subprocess.Popen(cmd, cwd=KLIPPER, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        log(line)
    if p.wait() != 0:
        raise RuntimeError(T("O comando falhou: ", "The command failed: ") + " ".join(cmd[:3]))


def build_job(entry):
    try:
        bdir = WORK / "build" / entry["id"]
        dl = WORK / "dl"
        bdir.mkdir(parents=True, exist_ok=True)
        dl.mkdir(parents=True, exist_ok=True)
        cfg, out = bdir / "x.config", str(bdir / "out") + "/"
        cfg.write_text("\n".join(entry["kconfig"]) + "\n")
        base = ["make", f"KCONFIG_CONFIG={cfg}", f"OUT={out}"]
        log(T(f"A compilar para {entry['nome']} com o Klipper {commit()[:7]} deste Pi...", f"Building for {entry['nome']} with this Pi's Klipper {commit()[:7]}..."))
        run(base + ["olddefconfig"])
        aceites = set(cfg.read_text().splitlines())
        recusadas = [l for l in entry["kconfig"] if l not in aceites]
        if recusadas:
            raise RuntimeError(T("O Klipper não aceitou estas opções: ", "Klipper did not accept these options: ") + ", ".join(recusadas))
        run(base + [f"-j{os.cpu_count() or 1}"])
        uf2 = entry["flash"] == "uf2"
        origem = Path(out) / ("klipper.uf2" if uf2 else "klipper.bin")
        if not origem.exists() or origem.stat().st_size == 0:
            raise RuntimeError(T("A compilação terminou sem gerar o ficheiro.", "The build finished without producing the file."))
        short, ts = commit()[:7], datetime.now().strftime("%Y%m%d%H%M")
        nome = {"sd_firmware_bin": "firmware.bin", "uf2": "klipper.uf2",
                "sd_nome_unico": f"klipper-{short}-{ts}.bin"}[entry["flash"]]
        shutil.copy(origem, dl / nome)
        data = (dl / nome).read_bytes()
        JOB["result"] = {"ficheiro": nome, "tamanho": len(data),
                         "sha256": hashlib.sha256(data).hexdigest(),
                         "passos": [T(*x).format(nome=nome) for x in PASSOS[entry["flash"]]]}
        log(T("Concluído.", "Done."))
        JOB["state"] = "ok"
    except Exception as e:
        log(f"{T('ERRO', 'ERROR')}: {e}")
        JOB["state"] = "erro"


def uart_options():
    """UART do firmware STM32, lidas do Kconfig do Klipper instalado (com os pinos que o Klipper indica)."""
    f = KLIPPER / "src" / "stm32" / "Kconfig"
    if not f.exists():
        return []
    return [{"id": "CONFIG_" + m.group(1), "texto": m.group(2)}
            for m in re.finditer(r'config (STM32_SERIAL_\w+)\n\s+bool "Serial \(on ([^)]+)\)"', f.read_text(encoding="utf-8"))]


def start_build(perfil, custom, uart=None, baud=None):
    if custom:
        kc = [l.strip() for l in custom.get("kconfig", []) if l.strip()]
        if not kc or any(not re.match(r"^CONFIG_[A-Z0-9_]+=[\w\"!.\-/ ]*$", l) for l in kc):
            raise ValueError(T("Linhas de opções inválidas (formato CONFIG_XXX=valor).", "Invalid option lines (format CONFIG_XXX=value)."))
        if custom.get("flash") not in PASSOS:
            raise ValueError(T("Escolhe como a placa recebe o firmware.", "Choose how the board receives the firmware."))
        entry = {"id": "personalizado", "nome": T("Placa personalizada", "Custom board"), "kconfig": kc,
                 "flash": custom["flash"]}
    else:
        entry = entry_for(perfil)
        if not entry:
            raise ValueError(T("Esta placa ainda não tem opções de compilação guardadas.", "This board has no saved build options yet."))
        if uart:
            if uart not in {u["id"] for u in uart_options()}:
                raise ValueError(T("Opção de UART desconhecida.", "Unknown UART option."))
            if not entry["chip"].startswith("STM32"):
                raise ValueError(T("A escolha da UART só está disponível para placas STM32.", "Choosing the UART is only available for STM32 boards."))
            kc = [l for l in entry["kconfig"] if not l.startswith(("CONFIG_STM32_USB_", "CONFIG_STM32_SERIAL_"))] + [uart + "=y"]
            if baud and str(baud).strip() not in ("", "250000"):
                if not re.fullmatch(r"\d{4,7}", str(baud).strip()) or not 9600 <= int(baud) <= 4000000:
                    raise ValueError(T("Velocidade (baud) inválida.", "Invalid baud rate."))
                kc.append(f"CONFIG_SERIAL_BAUD={int(baud)}")
            entry = dict(entry, id=entry["id"] + "-uart", nome=entry["nome"] + " (UART)", kconfig=kc)
    with JOB_LOCK:
        if JOB["state"] == "running":
            raise ValueError(T("Já está uma compilação a decorrer.", "A build is already running."))
        JOB.update(state="running", lines=[], result=None)
    lg = lang()

    def _job():
        _ctx.lang = lg
        build_job(entry)
    threading.Thread(target=_job, daemon=True).start()


# ------------------------------------------------------------------ Moonraker
def moon(path, body=None, timeout=15):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(MOONRAKER + path, data=data, headers={"Content-Type": "application/json"},
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def erro_amigavel(texto):
    t = texto.lower()
    if "not ready" in t or "klippy host" in t or "shutdown" in t or "mcu" in t and "error" in t:
        return T("O Klipper não está pronto. Confirma que a placa está ligada ao Pi por USB, que o "
                 "printer.cfg não tem linhas com CONFIRMAR e carrega em 'Reiniciar o Klipper'. "
                 f"(Detalhe: {texto[:200]})",
                 "Klipper is not ready. Check that the board is connected to the Pi by USB, that "
                 "printer.cfg has no lines marked CONFIRM and press 'Restart Klipper'. "
                 f"(Detail: {texto[:200]})")
    return texto[:300]


def http_error_text(e):
    try:
        j = json.loads(e.read())
        return j.get("error", {}).get("message") or str(j)
    except Exception:
        return f"HTTP {e.code}"


def gcode_store():
    return moon("/server/gcode_store?count=300", timeout=8)["result"]["gcode_store"]


def last_store_time():
    try:
        return max((m.get("time", 0) for m in gcode_store()), default=0)
    except Exception:
        return time.time()


def gcode_lines(depois_de):
    """Respostas do Klipper posteriores ao instante dado (nunca apanha as de testes anteriores)."""
    return [re.sub(r"^//\s*", "", m.get("message", "")) for m in gcode_store()
            if m.get("time", 0) > depois_de and m.get("type") == "response"]


# ------------------------------------------------------------------ tarefas
TASK = {"state": "idle", "nome": "", "lines": [], "result": None}
TASK_LOCK = threading.Lock()


def task_log(msg):
    TASK["lines"].append(str(msg).rstrip("\n"))


def start_task(nome, fn):
    with TASK_LOCK:
        if TASK["state"] == "running":
            raise ValueError(T("Já está uma tarefa a decorrer. Espera que acabe.", "A task is already running. Wait for it to finish."))
        TASK.update(state="running", nome=nome, lines=[], result=None)

    lg = lang()

    def wrap():
        _ctx.lang = lg
        try:
            fn()
            if TASK["state"] == "running":
                TASK["state"] = "ok"
        except Exception as e:
            task_log(f"{T('ERRO', 'ERROR')}: {e}")
            TASK["state"] = "erro"
    threading.Thread(target=wrap, daemon=True).start()


ACTIONS = {
    "endstops": ("QUERY_ENDSTOPS", 20), "probe": ("QUERY_PROBE", 20),
    "adxl": ("ACCELEROMETER_QUERY", 30), "home": ("G28", 300),
    "pid_hotend": ("PID_CALIBRATE HEATER=extruder TARGET={temp}", 900),
    "pid_bed": ("PID_CALIBRATE HEATER=heater_bed TARGET={temp}", 1500),
    "shaper": ("G28\nSHAPER_CALIBRATE", 1800),
    "shaper_x": ("G28\nSHAPER_CALIBRATE AXIS=X", 1800),
    "shaper_y": ("G28\nSHAPER_CALIBRATE AXIS=Y", 1800),
    "mesh": ("G28\nBED_MESH_CALIBRATE", 1500),
    "zoffset": ("G28\nPROBE_CALIBRATE", 400),
    "z_down": ("TESTZ Z=-{step}", 30), "z_up": ("TESTZ Z=+{step}", 30),
    "z_accept": ("ACCEPT", 30), "z_abort": ("ABORT", 30),
    "save": ("SAVE_CONFIG", 30),
    "mover_x": ("FORCE_MOVE STEPPER=stepper_x DISTANCE=10 VELOCITY=5", 60),
    "mover_y": ("FORCE_MOVE STEPPER=stepper_y DISTANCE=10 VELOCITY=5", 60),
    "mover_z": ("FORCE_MOVE STEPPER=stepper_z DISTANCE=5 VELOCITY=3", 60),
    "extrusor": ("M109 S{temp}\nM83\nG1 E100 F60\nM104 S0", 900),
    "esfriar": ("M104 S0\nM140 S0", 20),
    "extrusor_dir": ("M109 S{temp}\nM83\nG1 E10 F60\nM104 S0", 600),
    "pa_preparar": ("SET_VELOCITY_LIMIT SQUARE_CORNER_VELOCITY=1 ACCEL=500\n"
                    "TUNING_TOWER COMMAND=SET_PRESSURE_ADVANCE PARAMETER=ADVANCE START=0 FACTOR={factor}", 30),
    "ecra_msg": ("M117 Klipper Facil OK", 20),
    "ecra_apito": ("SET_PIN PIN=beeper VALUE=1\nG4 P300\nSET_PIN PIN=beeper VALUE=0", 20),
    "bltouch_down": ("BLTOUCH_DEBUG COMMAND=pin_down", 20),
    "bltouch_up": ("BLTOUCH_DEBUG COMMAND=pin_up", 20),
}
TOLERA_LIGACAO = {"save"}  # o Klipper reinicia a meio e fecha a ligação


def make_script(acao, body):
    if acao not in ACTIONS:
        raise ValueError(T("Ação desconhecida.", "Unknown action."))
    tpl, timeout = ACTIONS[acao]
    kw = {}
    if acao == "pid_hotend":
        kw["temp"] = int(body.get("temp", 200))
        if not 150 <= kw["temp"] <= 280:
            raise ValueError(T("Temperatura do hotend fora do intervalo seguro (150 a 280 °C).", "Hotend temperature outside the safe range (150 to 280 °C)."))
    elif acao == "pid_bed":
        kw["temp"] = int(body.get("temp", 60))
        if not 40 <= kw["temp"] <= 110:
            raise ValueError(T("Temperatura da cama fora do intervalo seguro (40 a 110 °C).", "Bed temperature outside the safe range (40 to 110 °C)."))
    elif acao in ("extrusor", "extrusor_dir"):
        kw["temp"] = int(body.get("temp", 200))
        if not 170 <= kw["temp"] <= 260:
            raise ValueError(T("Temperatura do bico fora do intervalo seguro (170 a 260 °C).", "Nozzle temperature outside the safe range (170 to 260 °C)."))
    elif acao == "pa_preparar":
        kw["factor"] = "0.020" if body.get("tipo") == "bowden" else "0.005"
    elif acao in ("z_down", "z_up"):
        kw["step"] = str(body.get("step", "0.1"))
        if kw["step"] not in ("1", "0.5", "0.1", "0.05"):
            raise ValueError(T("Passo inválido.", "Invalid step."))
    return tpl.format(**kw), timeout


def interpret(acao, lines):
    text = "\n".join(lines)
    out = {}
    if acao == "endstops":
        out["endstops"] = dict(re.findall(r"\b([xyz]):\s*(open|TRIGGERED)\b", text))  # o último de cada eixo vence
    elif acao == "probe":
        m = re.findall(r"probe:\s*(open|TRIGGERED)", text)
        out["probe"] = m[-1] if m else None
    elif acao == "adxl":
        m = re.search(r"values \(x, y, z\):\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)", text)
        out["adxl"] = [float(v) for v in m.groups()] if m else None
    elif acao in ("shaper", "shaper_x", "shaper_y"):
        out["shaper"] = re.findall(r"Recommended shaper_type_(\w) = (\w+), shaper_freq_\w = ([\d.]+) Hz", text)
    elif acao in ("pid_hotend", "pid_bed"):
        m = re.search(r"pid_Kp=([\d.]+) pid_Ki=([\d.]+) pid_Kd=([\d.]+)", text)
        out["pid"] = list(m.groups()) if m else None
    return out


def run_gcode(acao, script, timeout):
    t0, box = last_store_time(), {}

    def post():
        try:
            box["r"] = moon("/printer/gcode/script", {"script": script}, timeout=timeout)
        except urllib.error.HTTPError as e:
            box["e"] = http_error_text(e)
        except Exception as e:
            box["e"] = str(e)
    th = threading.Thread(target=post, daemon=True)
    th.start()
    seen, lines = 0, []
    while True:
        th.join(2)
        try:
            lines = gcode_lines(t0)
        except Exception:
            pass
        for l in lines[seen:]:
            task_log(l)
        seen = len(lines)
        if not th.is_alive():
            break
    if "e" in box and acao not in TOLERA_LIGACAO:
        raise RuntimeError(erro_amigavel(box["e"]))
    TASK["result"] = interpret(acao, lines)


def start_action(body):
    acao = body.get("acao", "")
    script, timeout = make_script(acao, body)
    start_task(acao, lambda: run_gcode(acao, script, timeout))


def emergency_stop():
    try:
        moon("/printer/emergency_stop", {}, timeout=5)
        return True
    except Exception:
        try:
            moon("/printer/gcode/script", {"script": "M112"}, timeout=5)
            return True
        except Exception:
            return False


def temperaturas():
    r = moon("/printer/objects/query?extruder&heater_bed", timeout=6)["result"]["status"]
    return {"hotend": r.get("extruder", {}).get("temperature"), "cama": r.get("heater_bed", {}).get("temperature")}


# ------------------------------------------------------------------ polaridade
def toggle_invert(value):
    """Inverte o '!' do pino, mantendo '^'/'~' e o comentário."""
    pin, sep, comment = value.partition(" #")
    pin = pin.strip()
    m = re.match(r"^([!^~]*)(.+)$", pin)
    pref, resto = m.group(1), m.group(2)
    base = ("^" if "^" in pref else "~" if "~" in pref else "")
    novo = base + ("" if "!" in pref else "!") + resto
    return novo + (sep + comment if sep else "")


def edit_cfg_pin(text, section, key):
    """Devolve (texto novo, valor antigo, valor novo) ou None se não encontrar."""
    atual, out, feito = None, [], None
    for line in text.split("\n"):
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            atual = st[1:-1].strip()
        m = re.match(rf"^({re.escape(key)}\s*[:=]\s*)(.*)$", line) if atual == section and not feito else None
        if m:
            valor = m.group(2)
            if valor.strip().startswith("probe:"):
                return None
            novo = toggle_invert(valor)
            out.append(m.group(1) + novo)
            feito = (valor, novo)
        else:
            out.append(line)
    return ("\n".join(out), *feito) if feito else None


ALVOS = {"dir_e": ("extruder", "dir_pin"), "dir_x": ("stepper_x", "dir_pin"), "dir_y": ("stepper_y", "dir_pin"), "dir_z": ("stepper_z", "dir_pin"),
         "x": ("stepper_x", "endstop_pin"), "y": ("stepper_y", "endstop_pin"),
         "z": ("stepper_z", "endstop_pin"), "probe": ("probe", "pin"), "bltouch": ("bltouch", "sensor_pin")}


def invert_pin(alvo):
    if alvo == "probe":
        txt = (CONFIG_DIR / "printer.cfg").read_text(encoding="utf-8")
        alvo = "probe" if "[probe]" in txt else "bltouch"
    if alvo not in ALVOS:
        raise ValueError(T("Alvo desconhecido.", "Unknown target."))
    f = CONFIG_DIR / "printer.cfg"
    if not f.exists():
        raise ValueError(T("Ainda não há printer.cfg guardado. Faz primeiro o passo da configuração.", "There is no saved printer.cfg yet. Do the configuration step first."))
    r = edit_cfg_pin(f.read_text(encoding="utf-8"), *ALVOS[alvo])
    if not r:
        raise ValueError(T("Não encontrei esse pino no printer.cfg (ou o fim de curso do Z é a sonda).", "Could not find that pin in printer.cfg (or the Z endstop is the probe)."))
    texto, antigo, novo = r
    save_config(texto)
    ok, msg = restart_klipper()
    return {"antigo": antigo, "novo": novo, "reiniciou": ok, "msg": msg}


def get_cfg_value(text, section, key):
    atual = None
    for line in text.split("\n"):
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            atual = st[1:-1].strip()
        m = re.match(rf"^{re.escape(key)}\s*[:=]\s*([^#;]*)", line) if atual == section else None
        if m:
            return m.group(1).strip()
    return None


def set_cfg_value(text, section, key, valor, criar=False):
    atual, out, feito, cab = None, [], False, None
    for line in text.split("\n"):
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            atual = st[1:-1].strip()
            out.append(line)
            if atual == section and cab is None:
                cab = len(out)
            continue
        if atual == section and not feito and re.match(rf"^{re.escape(key)}\s*[:=]", line):
            out.append(f"{key}: {valor}")
            feito = True
        else:
            out.append(line)
    if not feito and criar and cab is not None:
        out.insert(cab, f"{key}: {valor}")
        feito = True
    if not feito:
        raise ValueError(T(f"Não encontrei {key} em [{section}] do printer.cfg.", f"Could not find {key} in [{section}] of printer.cfg."))
    return "\n".join(out)


def aplicar_pa(altura, tipo):
    """Avanço de pressão = START + altura medida x FACTOR (Klipper, Pressure_Advance.md)."""
    altura = float(altura)
    if not 0 < altura <= 60:
        raise ValueError(T("Altura invulgar: mede, em mm, a altura da torre onde os cantos ficam melhores.", "Unusual height: measure, in mm, the tower height where the corners look best."))
    valor = round(altura * (0.020 if tipo == "bowden" else 0.005), 4)
    f = CONFIG_DIR / "printer.cfg"
    if not f.exists():
        raise ValueError(T("Ainda não há printer.cfg guardado.", "There is no saved printer.cfg yet."))
    save_config(set_cfg_value(f.read_text(encoding="utf-8"), "extruder", "pressure_advance", valor, criar=True))
    ok, msg = restart_klipper()
    return {"valor": valor, "reiniciou": ok, "msg": msg}


def aplicar_rotation_distance(medido):
    """Fórmula oficial do Klipper: marca a 120 mm, pedido 100 mm, mede-se o que sobrou."""
    medido = float(medido)
    real = 120.0 - medido
    if not 40 <= real <= 130:
        raise ValueError(T("Medida invulgar: confere se mediste da entrada do extrusor até à marca (em mm).", "Unusual measurement: check that you measured from the extruder entrance to the mark (in mm)."))
    f = CONFIG_DIR / "printer.cfg"
    if not f.exists():
        raise ValueError(T("Ainda não há printer.cfg guardado.", "There is no saved printer.cfg yet."))
    txt = f.read_text(encoding="utf-8")
    antigo = get_cfg_value(txt, "extruder", "rotation_distance")
    if antigo is None:
        raise ValueError(T("Não encontrei o rotation_distance do extrusor no printer.cfg.", "Could not find the extruder rotation_distance in printer.cfg."))
    novo = round(float(antigo) * real / 100.0, 3)
    save_config(set_cfg_value(txt, "extruder", "rotation_distance", novo))
    ok, msg = restart_klipper()
    return {"antigo": float(antigo), "novo": novo, "extrudiu_mm": round(real, 1), "reiniciou": ok, "msg": msg}


# ------------------------------------------------------------------ ADXL e sistema
def helper_job(helper, intro, chave, extra=None):
    task_log(intro)
    p = subprocess.Popen(SUDO + [helper, lang()] + ([extra] if extra else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    resultado = None
    for line in p.stdout:
        task_log(line)
        if line.startswith("RESULT:"):
            resultado = line.split(":", 1)[1].strip()
    p.wait()
    if resultado is None:
        raise RuntimeError(T("O ajudante não está instalado ou o sudo pede palavra-passe. Corre outra vez o instalador (bash install.sh) no Pi.",
                             "The helper is not installed or sudo asks for a password. Run the installer (bash install.sh) on the Pi again."))
    if resultado == "erro":
        raise RuntimeError(T("A preparação falhou. Vê o registo acima.", "The preparation failed. See the log above."))
    TASK["result"] = {chave: resultado}


def adxl_job():
    helper_job(ADXL_HELPER, T("A preparar o Pi para o acelerómetro (pode demorar bastante)...", "Preparing the Pi for the accelerometer (this can take a long time)..."), "adxl")


def uart_job(modo=""):
    intro = T("A repor o Bluetooth do Pi...", "Restoring the Pi's Bluetooth...") if modo == "undo" else T("A preparar a UART do Pi...", "Preparing the Pi's UART...")
    helper_job(UART_HELPER, intro, "uart", modo or None)


def reboot_pi():
    subprocess.Popen(SUDO + ["systemctl", "reboot"])


# ------------------------------------------------------------------ HTTP
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_bytes(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, obj, code=200):
        self.send_bytes(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        _ctx.lang = "en" if self.headers.get("X-Lang") == "en" else "pt"
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                self.send_bytes(200, (AQUI / "web" / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif u.path == "/i18n.js":
                self.send_bytes(200, (AQUI / "web" / "i18n.js").read_bytes(), "application/javascript; charset=utf-8")
            elif u.path == "/api/status":
                self.send_json(status())
            elif u.path == "/api/boards":
                self.send_json([{"perfil": f, "nome": pretty(f), "pre": entry_for(f) is not None}
                                for f in board_files()])
            elif u.path == "/api/board":
                perfil = q.get("perfil", [""])[0]
                _, header = kf_core.parse_cfg(find_board(perfil))
                self.send_json({"header": header, "pre": entry_for(perfil) is not None,
                                "dicas": dicas_da(perfil),
                                "ligacao": (entry_for(perfil) or {}).get("ligacao"), "uart_ok": (entry_for(perfil) or {}).get("chip", "").startswith("STM32"),
                                "exp2": bool(re.search(r"\bEXP2_\d+\s*=", find_board(perfil)))})
            elif u.path == "/api/job":
                since = int(q.get("since", ["0"])[0])
                self.send_json({"state": JOB["state"], "lines": JOB["lines"][since:],
                                "next": len(JOB["lines"]), "result": JOB["result"]})
            elif u.path == "/api/versao":
                self.send_json({"versao": VERSAO})
            elif u.path == "/api/estado":
                f = WORK / "estado.json"
                try:
                    self.send_json(json.loads(f.read_text(encoding="utf-8")) if f.exists() else {})
                except ValueError:
                    self.send_json({})
            elif u.path == "/api/uarts":
                self.send_json(uart_options())
            elif u.path == "/api/lcds":
                self.send_json([dict({k: b[k] for k in ("id", "titulo", "nota")}, emulado=bool(b.get("emulado"))) for b in lcd_blocks()])
            elif u.path == "/api/tarefa":
                since = int(q.get("since", ["0"])[0])
                self.send_json({"state": TASK["state"], "nome": TASK["nome"], "lines": TASK["lines"][since:],
                                "next": len(TASK["lines"]), "result": TASK["result"]})
            elif u.path == "/api/temperaturas":
                try:
                    self.send_json(temperaturas())
                except Exception as e:
                    self.send_json({"erro": erro_amigavel(str(e))}, 502)
            elif u.path.startswith("/dl/"):
                nome = urllib.parse.unquote(u.path[4:])
                f = WORK / "dl" / nome
                if not re.match(r"^[\w.\-]+$", nome) or not f.is_file():
                    return self.send_json({"erro": T("Ficheiro não encontrado.", "File not found.")}, 404)
                self.send_bytes(200, f.read_bytes(), "application/octet-stream",
                                {"Content-Disposition": f'attachment; filename="{nome}"'})
            else:
                self.send_json({"erro": T("não existe", "not found")}, 404)
        except ValueError as e:
            self.send_json({"erro": str(e)}, 400)
        except Exception as e:
            self.send_json({"erro": T(f"Erro interno: {e}", f"Internal error: {e}")}, 500)

    def do_POST(self):
        _ctx.lang = "en" if self.headers.get("X-Lang") == "en" else "pt"
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/generate":
                text, _ = generate(body.get("perfil", ""), body.get("params", {}))
                self.send_json({"config": text})
            elif self.path == "/api/save":
                path, backup = save_config(str(body.get("config", "")))
                ok, msg = restart_klipper() if body.get("reiniciar") else (None, "")
                self.send_json({"guardado": path, "backup": backup, "reiniciou": ok, "msg": msg})
            elif self.path == "/api/build":
                start_build(body.get("perfil", ""), body.get("custom"), body.get("uart"), body.get("baud"))
                self.send_json({"ok": True})
            elif self.path == "/api/acao":
                start_action(body)
                self.send_json({"ok": True})
            elif self.path == "/api/stop":
                self.send_json({"parado": emergency_stop()})
            elif self.path == "/api/reiniciar-klipper":
                ok, msg = restart_klipper()
                self.send_json({"ok": ok, "msg": msg})
            elif self.path == "/api/pa":
                self.send_json(aplicar_pa(body.get("altura"), body.get("tipo")))
            elif self.path == "/api/rotation":
                self.send_json(aplicar_rotation_distance(body.get("medido")))
            elif self.path == "/api/inverter":
                self.send_json(invert_pin(body.get("alvo", "")))
            elif self.path == "/api/adxl/preparar":
                start_task("adxl_preparar", adxl_job)
                self.send_json({"ok": True})
            elif self.path == "/api/estado":
                if not isinstance(body, dict) or len(json.dumps(body)) > 20000:
                    raise ValueError(T("Estado inválido.", "Invalid state."))
                WORK.mkdir(parents=True, exist_ok=True)
                tmp = WORK / "estado.json.tmp"
                tmp.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
                tmp.replace(WORK / "estado.json")
                self.send_json({"ok": True})
            elif self.path == "/api/uart/preparar":
                modo = body.get("modo", "")
                if modo not in ("", "miniuart", "undo"):
                    raise ValueError(T("Modo desconhecido.", "Unknown mode."))
                start_task("uart_preparar", lambda: uart_job(modo))
                self.send_json({"ok": True})
            elif self.path == "/api/reiniciar-pi":
                reboot_pi()
                self.send_json({"ok": True})
            else:
                self.send_json({"erro": T("não existe", "not found")}, 404)
        except (ValueError, KeyError) as e:
            self.send_json({"erro": str(e)}, 400)
        except Exception as e:
            self.send_json({"erro": T(f"Erro interno: {e}", f"Internal error: {e}")}, 500)


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Klipper Fácil a correr em http://{HOST}:{PORT}  (Klipper em {KLIPPER})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
