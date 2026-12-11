param([switch]$TestInstaller, [switch]$TestUI)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
. (Join-Path $PSScriptRoot 'bootstrap/process.ps1')
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
function Run-Bounded($File,$Arguments,$Seconds=180) {
  $code=Run-Native $File $Arguments $Seconds
  return [pscustomobject]@{ExitCode=$code}
}
function Check-Native { if ($LASTEXITCODE -ne 0) { throw "Falha: código $LASTEXITCODE" } }
python -m pip install -r requirements-windows.txt
Check-Native
python -m unittest discover -s testes -v
Check-Native
python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaDeFormulas --icon assets/icone.ico --version-file instalador/versao.txt --add-data 'fabrica/index.html:fabrica' --add-data 'fabrica/guide.css:fabrica' --add-data 'fabrica/guide.js:fabrica' --add-data 'fabrica/navigation.js:fabrica' --add-data 'fabrica/icone.png:fabrica' --add-data 'fabrica/icone.ico:fabrica' --add-data 'relatorios/RELATORIO_CICLOS.json:relatorios' --collect-all webview desktop.py
Check-Native
$exe = Join-Path $PWD 'dist/FabricaDeFormulas/FabricaDeFormulas.exe'
$proof = Join-Path $PWD 'smoke-windows.txt'
Remove-Item $proof -ErrorAction SilentlyContinue
$p = Run-Bounded $exe @('--smoke-test','--smoke-output',('"'+$proof+'"'))
if ($p.ExitCode -ne 0 -or !(Test-Path $proof) -or !( (Get-Content $proof -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste do executável falhou' }
$iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (!$iscc) { throw 'Instale Inno Setup 6.3 ou superior antes de compilar.' }
& $iscc 'instalador/FabricaDeFormulas.iss'
Check-Native
$setup = Join-Path $PWD 'release/FabricaDeFormulas-Setup-x64.exe'
if ($TestInstaller) {
$testdir = Join-Path $env:TEMP ('FF-setup-' + [guid]::NewGuid().ToString('N'))
$p = Run-Bounded $setup @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$testdir+'"')) 600
if ($p.ExitCode -ne 0) { throw 'Instalação silenciosa falhou' }
try {
  $installed = Join-Path $testdir 'FabricaDeFormulas.exe'
  $proof2 = Join-Path $PWD 'smoke-installed.txt'
  Remove-Item $proof2 -ErrorAction SilentlyContinue
  $p = Run-Bounded $installed @('--smoke-test','--smoke-output',('"'+$proof2+'"'))
  if ($p.ExitCode -ne 0 -or !(Test-Path $proof2) -or !( (Get-Content $proof2 -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste do programa instalado falhou' }
  if ($TestUI) {
    $proofUI = Join-Path $PWD 'smoke-ui-windows.txt'
    Remove-Item $proofUI -ErrorAction SilentlyContinue
    $ui = Run-Bounded $installed @('--ui-smoke-test','--smoke-output',('"'+$proofUI+'"')) 120
    if ($ui.ExitCode -ne 0 -or !(Test-Path $proofUI) -or !( (Get-Content $proofUI -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste de janela e ícone Windows falhou' }
  }
} finally {
  $uninstaller = Join-Path $testdir 'unins000.exe'
  if (Test-Path $uninstaller) { $p = Run-Bounded $uninstaller @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART'); if ($p.ExitCode -ne 0) { throw 'Desinstalação falhou' } }
}
}
$hash=(Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
Set-Content -Encoding ascii 'release/SHA256SUMS.txt' "$hash  FabricaDeFormulas-Setup-x64.exe"
Write-Host "Instalador e SHA256 gerados em release/"
