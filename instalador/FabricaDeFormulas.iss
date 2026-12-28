#define AppVersion "2.4.5"
[Setup]
AppId=FabricaDeFormulas.DouglasCorreaCavasso
AppName=Fábrica de Fórmulas
AppVersion={#AppVersion}
AppPublisher=Douglas Corrêa Cavasso
AppPublisherURL=https://github.com/douglascorreacavasso
DefaultDirName={localappdata}\Programs\FabricaDeFormulas
DefaultGroupName=Fábrica de Fórmulas
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=FabricaDeFormulas-Setup-x64
SetupIconFile=..\assets\icone.ico
UninstallDisplayIcon={app}\FabricaDeFormulas.exe
CompressionThreads=1
Compression=lzma2/fast
SolidCompression=no
WizardStyle=modern
DisableProgramGroupPage=yes
AppMutex=DouglasCorreaCavasso.FabricaDeFormulas.Running
MinVersion=10.0
CloseApplications=no
RestartApplications=no
[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; Flags: checkedonce
[Files]
Source: "..\dist\FabricaDeFormulas\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Fábrica de Fórmulas"; Filename: "{app}\FabricaDeFormulas.exe"; IconFilename: "{app}\FabricaDeFormulas.exe"; AppUserModelID: "DouglasCorreaCavasso.FabricaDeFormulas"
Name: "{autodesktop}\Fábrica de Fórmulas"; Filename: "{app}\FabricaDeFormulas.exe"; IconFilename: "{app}\FabricaDeFormulas.exe"; AppUserModelID: "DouglasCorreaCavasso.FabricaDeFormulas"; Tasks: desktopicon
[Run]
Filename: "{app}\FabricaDeFormulas.exe"; Description: "Abrir Fábrica de Fórmulas"; Flags: nowait postinstall skipifsilent

[Code]
const
  RuntimeKey = 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
function RuntimeAt(Root: Integer): Boolean;
var V: String;
begin
  Result := False;
  if RegQueryStringValue(Root, RuntimeKey, 'pv', V) then
    Result := (Trim(V) <> '') and (Trim(V) <> '0.0.0.0');
end;
function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer; Script: String;
begin
  Result := '';
  if RuntimeAt(HKCU32) or RuntimeAt(HKCU64) or RuntimeAt(HKLM32) or RuntimeAt(HKLM64) then Exit;
  Script := '$ErrorActionPreference=''Stop''; $p=Join-Path $env:TEMP (''FF-WV-''+[guid]::NewGuid()+''.exe''); try { Invoke-WebRequest -UseBasicParsing -Uri ''https://go.microsoft.com/fwlink/p/?LinkId=2124703'' -OutFile $p -TimeoutSec 180; $s=Get-AuthenticodeSignature $p; if ($s.Status -ne ''Valid'' -or $s.SignerCertificate.Subject -notmatch ''Microsoft Corporation'') { throw ''Assinatura invalida'' }; $i=New-Object System.Diagnostics.ProcessStartInfo; $i.FileName=$p; $i.Arguments=''/silent /install''; $i.UseShellExecute=$false; $x=[System.Diagnostics.Process]::Start($i); $null=$x.Handle; if (!$x.WaitForExit(600000)) { Stop-Process -Id $x.Id -Force; throw ''Tempo limite'' }; $x.WaitForExit(); if (($null -eq $x.ExitCode) -or ($x.ExitCode -ne 0 -and $x.ExitCode -ne 3010)) { throw ''Falha no WebView2'' } } finally { Remove-Item $p -ErrorAction SilentlyContinue }';
  if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'), '-NoProfile -NonInteractive -Command "' + Script + '"', '', SW_HIDE, ewWaitUntilTerminated, Code) then begin
    Result := 'Não foi possível iniciar a instalação do WebView2.'; Exit;
  end;
  if (Code <> 0) or not (RuntimeAt(HKCU32) or RuntimeAt(HKCU64) or RuntimeAt(HKLM32) or RuntimeAt(HKLM64)) then
    Result := 'Não foi possível instalar o WebView2. Confira a internet e tente novamente.';
end;
