@echo off
setlocal
if not exist "%~dp0.venv\Scripts\pythonw.exe" goto preparar
if not exist "%~dp0backend\.env" goto preparar
start "" /b "%~dp0.venv\Scripts\pythonw.exe" "%~dp0backend\escritorio.py"
exit /b %errorlevel%

:preparar
if exist "%~dp0Preparar OdontoSoft.cmd" (
    call "%~dp0Preparar OdontoSoft.cmd"
    exit /b
)
echo Extrae todo el ZIP antes de abrir OdontoSoft.
pause
exit /b 1
