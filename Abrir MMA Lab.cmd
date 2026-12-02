@echo off
setlocal
cd /d "%~dp0"
set "MMA_PYTHON=.venv\Scripts\python.exe"
if not exist "%MMA_PYTHON%" (
    echo Falta el entorno de Python del proyecto. Consulta el README para instalarlo.
    pause
    exit /b 1
)
"%MMA_PYTHON%" scripts\prepare_web.py
if errorlevel 1 (
    echo No se pudo preparar la web. Revisa el mensaje anterior.
    pause
    exit /b 1
)
"%MMA_PYTHON%" -u scripts\serve_web.py --port 0 --open
if errorlevel 1 pause
