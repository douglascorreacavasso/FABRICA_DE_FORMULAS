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
echo Falha na verificacao. Seus dados nao serao removidos.
choice /C SN /M "Tentar reparar com um instalador pre-compilado"
if errorlevel 2 exit /b 1
:install
set "SETUP=%~dp0FabricaDeFormulas-Setup-x64.exe"
if not exist "%SETUP%" set "SETUP=%~dp0release\FabricaDeFormulas-Setup-x64.exe"
if not exist "%SETUP%" goto missing
start "" /wait "%SETUP%"
if errorlevel 1 exit /b 1
if not exist "%EXE%" goto missing
call "%~dp0VERIFICAR_WINDOWS.bat"
exit /b %ERRORLEVEL%
:missing
echo Instalador pre-compilado ou aplicativo ausente.
echo Este pacote de codigo-fonte nao instala o programa.
echo Consulte a disponibilidade da Release oficial:
echo https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/releases
echo Nao execute scripts de compilacao como instaladores.
pause
exit /b 1
