@echo off
color 0B
echo ===================================================
echo   Instalador en Red - NetController Cliente
echo ===================================================
echo.

:: --- CONFIGURACION ---
set "SERVER_URL=http://192.168.51.32/descargas"

:: 1. Validar Administrador
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Permisos de Administrador detectados.
) else (
    color 0C
    echo [ERROR] Debes ejecutar este archivo como Administrador.
    pause
    exit /b
)

:: 2. Crear directorio
echo [1/6] Creando directorio C:\NetController...
if not exist "C:\NetController" mkdir "C:\NetController"

:: 3. Descargar archivos principales
echo [2/6] Descargando archivos del sistema...
curl -s -o "C:\NetController\agente_cliente.py" "%SERVER_URL%/agente_cliente.py"
curl -s -o "C:\NetController\pantalla_bloqueo.py" "%SERVER_URL%/pantalla_bloqueo.py"
curl -s -o "C:\NetController\fondo.jpg" "%SERVER_URL%/fondo.jpg"

:: 4. Validar e instalar Python si no existe
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo [3/6] Python ya esta instalado en este equipo.
) else (
    echo [3/6] Python no detectado. Descargando instalador desde el servidor...
    curl -s -o "C:\NetController\python-installer.exe" "%SERVER_URL%/python-installer.exe"
    
    echo [!] Instalando Python silenciosamente (esto tomara un par de minutos)...
    :: InstallAllUsers=1 lo instala para toda la PC. PrependPath=1 marca la casilla del PATH.
    start /wait "" "C:\NetController\python-installer.exe" /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
    echo [OK] Python instalado con exito.
)

:: 5. Instalar librerias de Python
echo [4/6] Instalando dependencias (psutil, websockets, pillow)...
:: Usamos 'py -m' para asegurar que encuentre el comando recien instalado
py -m pip install psutil websockets pillow -q

:: 6. Crear Tarea Programada
echo [5/6] Configurando el arranque oculto y automatico...
schtasks /delete /tn "NetController_Agente" /f >nul 2>&1
:: Usamos 'pyw' (Python Windowless) para que nunca salga la pantalla negra
schtasks /create /tn "NetController_Agente" /tr "pyw C:\NetController\agente_cliente.py" /sc onlogon /rl highest /f >nul

:: 7. Iniciar el agente
echo [6/6] Iniciando el agente en segundo plano...
schtasks /run /tn "NetController_Agente" >nul

echo.
echo ===================================================
echo   [EXITO] Instalacion completada en esta PC.
echo   El equipo ya deberia aparecer en tu panel web.
echo ===================================================
timeout /t 5