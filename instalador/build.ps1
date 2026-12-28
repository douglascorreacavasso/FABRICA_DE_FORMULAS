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
if (!(Get-Command node.exe -ErrorAction SilentlyContinue)) { throw 'Node.js local necessário ao modo criativo CAIN' }
python -m PyInstaller --noconfirm --clean --onedir --windowed --add-data 'fabrica/bridge.cjs:fabrica' --add-data 'fabrica/vendor:fabrica/vendor' --add-data 'fabrica/cain24:fabrica/cain24' --name FabricaDeFormulas --icon assets/icone.ico --version-file instalador/versao.txt --add-data 'fabrica/index.html:fabrica' --add-data 'fabrica/guide.css:fabrica' --add-data 'fabrica/guide.js:fabrica' --add-data 'fabrica/navigation.js:fabrica' --add-data 'fabrica/icone.png:fabrica' --add-data 'fabrica/icone.ico:fabrica' --add-data 'relatorios/RELATORIO_CICLOS.json:relatorios' --collect-all webview desktop.py
Check-Native
$exe = Join-Path $PWD 'dist/FabricaDeFormulas/FabricaDeFormulas.exe'
$proof = Join-Path $PWD 'smoke-windows.txt'
Remove-Item $proof -ErrorAction SilentlyContinue
$p = Run-Bounded $exe @('--smoke-test','--smoke-output',('"'+$proof+'"'))
if ($p.ExitCode -ne 0 -or !(Test-Path $proof) -or !( (Get-Content $proof -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste do executável falhou' }
$cainProof = Join-Path $PWD 'smoke-cain-r24-frozen.json'
$p = Run-Bounded $exe @('--cain-self-test',('"' + $cainProof + '"')) 180
if ($p.ExitCode -ne 0 -or !(Test-Path $cainProof)) { throw 'CAIN R24 frozen failed' }
$cain = Get-Content -LiteralPath $cainProof -Raw -Encoding UTF8 | ConvertFrom-Json
if (!$cain.ok -or !$cain.frozen -or $cain.r24_proof.samples -ne 10 -or !$cain.r24_proof.deduplicated) { throw 'CAIN R24 receipt invalid' }
python instalador/payload_manifest.py
Check-Native
$iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (!$iscc) { $iscc = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe'; if (!(Test-Path $iscc)) { $iscc = $null } }
if (!$iscc) { throw 'Instale Inno Setup 6.3 ou superior antes de compilar.' }
& $iscc 'instalador/FabricaDeFormulas.iss'
Check-Native
$setup = Join-Path $PWD 'release/FabricaDeFormulas-Setup-x64.exe'
if ($TestInstaller) {
$testdir = Join-Path $env:TEMP ('FF-setup-' + [guid]::NewGuid().ToString('N'))
$log = Join-Path $PWD 'smoke-install.log'
$p = Run-Bounded $setup @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$testdir+'"'),('/LOG="'+$log+'"')) 600
if ($p.ExitCode -ne 0) { throw 'Instalação silenciosa falhou' }
try {
  $installed = Join-Path $testdir 'FabricaDeFormulas.exe'
  $proof2 = Join-Path $PWD 'smoke-installed.txt'
  Remove-Item $proof2 -ErrorAction SilentlyContinue
  $p = Run-Bounded $installed @('--smoke-test','--smoke-output',('"'+$proof2+'"'))
  if ($p.ExitCode -ne 0 -or !(Test-Path $proof2) -or !( (Get-Content $proof2 -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste do programa instalado falhou' }
  $cainInstalled = Join-Path $PWD 'smoke-cain-r24-installed.json'
  $p = Run-Bounded $installed @('--cain-self-test',('"' + $cainInstalled + '"')) 180
  if ($p.ExitCode -ne 0 -or !(Test-Path $cainInstalled)) { throw 'CAIN R24 installed failed' }
  $ci = Get-Content -LiteralPath $cainInstalled -Raw -Encoding UTF8 | ConvertFrom-Json
  if (!$ci.ok -or !$ci.frozen -or $ci.r24_proof.samples -ne 10 -or !$ci.r24_proof.deduplicated) { throw 'CAIN installed receipt invalid' }
  if ($TestUI) {
    $proofUI = Join-Path $PWD 'smoke-ui-windows.txt'
    Remove-Item $proofUI -ErrorAction SilentlyContinue
    $ui = Run-Bounded $installed @('--ui-smoke-test','--smoke-output',('"'+$proofUI+'"')) 120
    if ($ui.ExitCode -ne 0 -or !(Test-Path $proofUI) -or !( (Get-Content $proofUI -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Teste de janela e ícone Windows falhou' }
  }
  # Reinstalação da mesma versão e preservação de dados reais do perfil do runner.
  $dataDir = Join-Path $env:LOCALAPPDATA 'FabricaDeFormulas\dados'
  New-Item -ItemType Directory -Force -Path $dataDir | Out-Null
  $marker = Join-Path $dataDir ('ci-preserve-'+[guid]::NewGuid().ToString('N')+'.txt')
  Set-Content -LiteralPath $marker -Value 'preserve' -Encoding ascii
  $repairLog = Join-Path $PWD 'smoke-repair.log'
  $null = Run-Bounded $setup @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="'+$testdir+'"'),('/LOG="'+$repairLog+'"')) 600
  if (!(Test-Path -LiteralPath $marker)) { throw 'Reinstalação perdeu dados' }
  Remove-Item $proof2 -ErrorAction SilentlyContinue
  $null = Run-Bounded $installed @('--smoke-test','--smoke-output',('"'+$proof2+'"'))
  if (!(Test-Path $proof2) -or !( (Get-Content $proof2 -Raw -Encoding UTF8).StartsWith('OK:') )) { throw 'Verificação após reinstalação falhou' }
} finally {
  $uninstaller = Join-Path $testdir 'unins000.exe'
  if (Test-Path $uninstaller) {
    $uninstallLog = Join-Path $PWD 'smoke-uninstall.log'
    $null = Run-Bounded $uninstaller @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/LOG="'+$uninstallLog+'"')) 600
    if (Test-Path (Join-Path $testdir 'FabricaDeFormulas.exe')) { throw 'Executável permaneceu após desinstalação' }
  }
  if ($marker) {
    if (!(Test-Path -LiteralPath $marker) -or (Get-Content -LiteralPath $marker -Raw).Trim() -ne 'preserve') { throw 'Desinstalação alterou dados' }
    Remove-Item -LiteralPath $marker -Force
  }
}
}
$hash=(Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
Set-Content -Encoding ascii 'release/SHA256SUMS.txt' "$hash  FabricaDeFormulas-Setup-x64.exe"
Write-Host "Instalador e SHA256 gerados em release/"
