@echo off
setlocal
cd /d "%~dp0"
set "EXE=%LOCALAPPDATA%\Programs\FabricaDeFormulas\FabricaDeFormulas.exe"
if not exist "%EXE%" goto install
call "%~dp0VERIFICAR_WINDOWS.bat"
if errorlevel 1 goto repair
start "" "%EXE%"
exit /b 0
:repair
echo Falha na verificacao do aplicativo. A instalacao anterior e os dados serao preservados durante o reparo.
choice /C SN /M "Tentar reparar agora"
if errorlevel 2 exit /b 1
:install
"%~dp0Instalar-Windows-x64.exe"
exit /b %ERRORLEVEL%
