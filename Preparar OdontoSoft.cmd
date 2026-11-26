@echo off
setlocal
if exist "%~dp0.venv\Scripts\python.exe" goto local
where py >nul 2>&1
if errorlevel 1 goto python
py -3.14 -c "import sys" >nul 2>&1
if errorlevel 1 goto python
py -3.14 "%~dp0backend\preparar_demo.py"
goto resultado

:python
where python >nul 2>&1
if errorlevel 1 goto faltante
python -c "import sys" >nul 2>&1
if errorlevel 1 goto faltante
python "%~dp0backend\preparar_demo.py"
goto resultado

:local
"%~dp0.venv\Scripts\python.exe" "%~dp0backend\preparar_demo.py"

:resultado
set "ODONTO_CODIGO=%errorlevel%"
if "%ODONTO_CODIGO%"=="0" goto abrir
echo.
echo Revisa el mensaje anterior. La guia LEEME_ZIP.md explica los requisitos.
pause
exit /b %ODONTO_CODIGO%

:abrir
if not exist "%~dp0.venv\Scripts\pythonw.exe" (
    echo Falta pythonw.exe en el entorno de Python. Repara la instalacion de Python y vuelve a preparar OdontoSoft.
    pause
    exit /b 1
)
call "%~dp0Iniciar OdontoSoft.cmd"
exit /b %errorlevel%

:faltante
echo Instala Python 3.14 de 64 bits desde https://www.python.org/downloads/windows/.
echo Despues de instalarlo, vuelve a abrir este archivo.
pause
exit /b 1
