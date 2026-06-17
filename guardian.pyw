# guardian.pyw
# Extensión .pyw = se ejecuta con pythonw.exe (sin ventana de consola)

import subprocess
import time
import sys
import os

# ── CONFIGURACIÓN ──────────────────────────────────────────────
PYTHON_W   = r"C:\Users\TuUsuario\AppData\Local\Programs\Python\Python311\pythonw.exe"
AGENTE     = r"C:\NetController\agente_cliente.py"
LOG_FILE   = r"C:\NetController\guardian_log.txt"
INTERVALO  = 5   # segundos antes de relanzar si el agente muere
# ───────────────────────────────────────────────────────────────

def log(msg):
    """Escribe una línea en el log con timestamp."""
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            from datetime import datetime
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except:
        pass

def agente_corriendo():
    """Revisa si ya hay una instancia del agente ejecutándose."""
    import psutil
    for proc in psutil.process_iter(['pid', 'cmdline']):
        try:
            cmdline = " ".join(proc.info['cmdline'] or [])
            if "agente_cliente.py" in cmdline:
                return True
        except:
            continue
    return False

# ── BUCLE PRINCIPAL ────────────────────────────────────────────
log("Guardián iniciado.")

while True:
    if not agente_corriendo():
        log("Agente no detectado. Relanzando...")
        try:
            subprocess.Popen(
                [PYTHON_W, AGENTE],
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            log("Agente relanzado correctamente.")
        except Exception as e:
            log(f"Error al relanzar: {e}")
    
    time.sleep(INTERVALO)