@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File instalador\build.ps1
if errorlevel 1 (echo Falha na compilacao. & pause & exit /b 1)
echo Instalador gerado em release.
pause
