@echo off
rem Actualización diaria: limpia las ventas y genera la alerta de stock.
rem Pensado para correr a mano o desde el Programador de tareas de Windows.
rem Cada corrida queda registrada en logs\actualizacion.log.

setlocal
chcp 65001 > nul
set PYTHONIOENCODING=utf-8

rem La raíz del proyecto es la carpeta de arriba de este .bat, desde donde se lo llame.
cd /d "%~dp0.."
set PYTHON=.venv\Scripts\python.exe
set LOG=logs\actualizacion.log
if not exist logs mkdir logs

echo ================================================== >> "%LOG%"
echo Inicio: %date% %time% >> "%LOG%"

"%PYTHON%" scripts\limpiar.py >> "%LOG%" 2>&1
if errorlevel 1 (
    echo ERROR en la limpieza. La alerta no se ejecuta. >> "%LOG%"
    echo ERROR en la limpieza: revisar %LOG%
    exit /b 1
)

"%PYTHON%" scripts\alerta_stock.py >> "%LOG%" 2>&1
if errorlevel 1 (
    echo ERROR en la alerta de stock. >> "%LOG%"
    echo ERROR en la alerta de stock: revisar %LOG%
    exit /b 1
)

echo Fin OK: %date% %time% >> "%LOG%"
echo Actualizacion completa. Detalle en %LOG%
exit /b 0
