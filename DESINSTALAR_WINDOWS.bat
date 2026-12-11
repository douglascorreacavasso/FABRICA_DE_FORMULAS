@echo off
setlocal
set "DIR=%LOCALAPPDATA%\Programs\FabricaDeFormulas"
if exist "%DIR%\unins000.exe" (start "" /wait "%DIR%\unins000.exe" & exit /b)
if not exist "%DIR%\desinstalar.ps1" (echo Programa nao instalado. & exit /b 1)
choice /C SN /N /M "Remover o programa e preservar os dados? [S/N] "
if errorlevel 2 exit /b 0
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%DIR%\desinstalar.ps1"
