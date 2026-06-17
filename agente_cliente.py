"""
AGENTE CLIENTE - Sistema de Monitoreo de Red
Ubicación recomendada: C:\\NetController\\agente_cliente.py
"""

import asyncio
import json
import psutil
import socket
import websockets
import sys
import subprocess
import os
import base64
from datetime import datetime

WS_SERVER = "ws://192.168.51.32:8765"  
INTERVALO_REPORTE = 5
PC_NOMBRE = socket.gethostname()
ESTADO_FILE = r"C:\NetController\estado_bloqueo.txt"

proceso_bloqueo = None
BLOQUEADO = False  

def guardar_estado(esta_bloqueado):
    """Guarda el estado en disco para sobrevivir a reinicios o cierres de sesión."""
    try:
        with open(ESTADO_FILE, "w") as f:
            f.write("1" if esta_bloqueado else "0")
    except: pass

def checar_estado_previo():
    """Revisa si la PC se apagó mientras estaba castigada."""
    try:
        if os.path.exists(ESTADO_FILE):
            with open(ESTADO_FILE, "r") as f:
                return f.read().strip() == "1"
    except: pass
    return False

def obtener_procesos():
    procesos = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info', 'username']):
        try:
            info = proc.info
            procesos.append({
                "pid": info['pid'],
                "nombre": info['name'],
                "cpu": round(info['cpu_percent'], 1),
                "ram_mb": round(info['memory_info'].rss / 1024 / 1024, 1),
                "usuario": info['username'] or "SYSTEM"
            })
        except: continue
    procesos.sort(key=lambda x: x['ram_mb'], reverse=True)
    return procesos[:50]

def obtener_info_sistema():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    return {
        "cpu_total": cpu,
        "ram_usada_mb": round(ram.used / 1024 / 1024),
        "ram_total_mb": round(ram.total / 1024 / 1024),
        "ram_porcentaje": ram.percent
    }

def terminar_proceso(pid: int) -> dict:
    try:
        proc = psutil.Process(pid)
        proc.terminate()
        try: proc.wait(timeout=3)
        except: proc.kill()
        return {"ok": True, "mensaje": f"Proceso terminado."}
    except: return {"ok": False, "mensaje": "Fallo al terminar."}

async def vigilante_bloqueo():
    global BLOQUEADO
    while True:
        if BLOQUEADO:
            for proc in psutil.process_iter(['name']):
                try:
                    if proc.info['name'].lower() in ['taskmgr.exe', 'cmd.exe', 'powershell.exe']:
                        proc.kill()
                except: pass
        await asyncio.sleep(0.5)

def bloquear_equipo():
    global proceso_bloqueo, BLOQUEADO
    try:
        BLOQUEADO = True
        guardar_estado(True)
        if proceso_bloqueo is not None and proceso_bloqueo.poll() is None:
            proceso_bloqueo.kill()
            
        proceso_bloqueo = subprocess.Popen(
            [sys.executable.replace("python.exe", "pythonw.exe"), r"C:\NetController\pantalla_bloqueo.py"],
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        return {"ok": True, "mensaje": "Pantalla bloqueada."}
    except Exception as e:
        return {"ok": False, "mensaje": f"Error: {e}"}

def desbloquear_equipo():
    global proceso_bloqueo, BLOQUEADO
    try:
        BLOQUEADO = False
        guardar_estado(False)
        if proceso_bloqueo is not None:
            proceso_bloqueo.kill()
            proceso_bloqueo = None
        return {"ok": True, "mensaje": "Equipo desbloqueado."}
    except Exception as e:
        return {"ok": False, "mensaje": f"Error: {e}"}

def construir_reporte():
    return {
        "tipo": "reporte",
        "pc": PC_NOMBRE,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "sistema": obtener_info_sistema(),
        "procesos": obtener_procesos()
    }

async def manejar_comando(mensaje: dict) -> dict:
    cmd = mensaje.get("comando")
    
    if cmd == "terminar_proceso":
        return {"tipo": "respuesta", "pc": PC_NOMBRE, **terminar_proceso(int(mensaje.get("pid", 0)))}
        
    elif cmd == "bloquear":
        img_b64 = mensaje.get("imagen")
        texto_msg = mensaje.get("mensaje")
        
        if img_b64:
            try:
                with open(r"C:\NetController\fondo_custom.jpg", "wb") as f:
                    f.write(base64.b64decode(img_b64))
            except: pass
        
        if texto_msg:
            try:
                with open(r"C:\NetController\mensaje.txt", "w", encoding="utf-8") as f:
                    f.write(texto_msg)
            except: pass

        return {"tipo": "respuesta", "pc": PC_NOMBRE, **bloquear_equipo()}
        
    elif cmd == "desbloquear":
        return {"tipo": "respuesta", "pc": PC_NOMBRE, **desbloquear_equipo()}
        
    elif cmd == "ping":
        return {"tipo": "respuesta", "pc": PC_NOMBRE, "ok": True, "mensaje": "pong"}
        
    return {"tipo": "respuesta", "pc": PC_NOMBRE, "ok": False}

async def agente():
    # Revisar amnesia al arrancar
    if checar_estado_previo():
        bloquear_equipo()

    while True:
        try:
            async with websockets.connect(WS_SERVER, ping_interval=20, ping_timeout=10, max_size=5_000_000) as ws:
                async def enviar_reportes():
                    while True:
                        await ws.send(json.dumps(construir_reporte()))
                        await asyncio.sleep(INTERVALO_REPORTE)

                async def escuchar_comandos():
                    async for mensaje_raw in ws:
                        try:
                            mensaje = json.loads(mensaje_raw)
                            if mensaje.get("tipo") == "comando":
                                await ws.send(json.dumps(await manejar_comando(mensaje)))
                        except: pass

                await asyncio.gather(enviar_reportes(), escuchar_comandos(), vigilante_bloqueo())
        except:
            await asyncio.sleep(5)

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(agente())