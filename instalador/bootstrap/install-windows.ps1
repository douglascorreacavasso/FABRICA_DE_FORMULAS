param([switch]$NoLaunch)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
. (Join-Path $PSScriptRoot 'instalador/bootstrap/process.ps1')
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; $env:PYTHONNOUSERSITE='1'
[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
function Has-WebView {
  $k='Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
  foreach ($h in @('HKCU:','HKLM:')) { foreach($path in @("$h\$k", "$h\Software\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}")) {
    $v=(Get-ItemProperty -Path $path -Name pv -ErrorAction SilentlyContinue).pv
    if ($v -match '^\d+\.\d+\.\d+\.\d+$' -and $v -ne '0.0.0.0') { return $true }
  }}; return $false
}
function Fetch([string]$Url,[string]$File,[string]$Hash='') {
  for ($i=1;$i -le 3;$i++) {
    try { Remove-Item -LiteralPath $File -Force -ErrorAction SilentlyContinue; Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile $File -TimeoutSec 180; break }
    catch { if ($i -eq 3) { throw }; Write-Warning "Download $i falhou: $_"; Start-Sleep -Seconds (2*$i) }
  }
  if ($Hash -and (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLower() -ne $Hash) { throw "INTEGRIDADE: SHA-256 inválido: $Url" }
}
$mutex=[System.Threading.Mutex]::new($false,'Local\FabricaDeFormulas.Installing')
$locked=$false; $transcript=$false
$base=Join-Path $env:LOCALAPPDATA 'Programs\FabricaDeFormulas'
$logDir=Join-Path $env:LOCALAPPDATA 'FabricaDeFormulas'; New-Item -ItemType Directory -Force $logDir | Out-Null
try {
  try { $locked=$mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked=$true }
  if (!$locked) { throw 'Outra instalação está em andamento.' }
  Start-Transcript -Path (Join-Path $logDir 'install.log') -Append | Out-Null; $transcript=$true
  $env:FF_BUILD_LOG=Join-Path $logDir 'build-detail.log'
  if (![Environment]::Is64BitOperatingSystem -or ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64')) { throw 'Windows x64 necessário; ARM64 nativo e 32 bits ainda não homologados.' }
  if ((Get-Process -Name FabricaDeFormulas -ErrorAction SilentlyContinue)) { throw 'Feche o aplicativo antes de instalar.' }
  if (!(Has-WebView)) {
    Write-Host 'Preparando WebView2...'
    $wv=Join-Path $PSScriptRoot 'webview2.exe'
    for($attempt=1;$attempt -le 2;$attempt++) {
      try {
        $url=if ($attempt -eq 1) {'https://go.microsoft.com/fwlink/p/?LinkId=2124703'} else {'https://go.microsoft.com/fwlink/?linkid=2124701'}
        Fetch $url $wv
        $sig=Get-AuthenticodeSignature $wv
        if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Microsoft Corporation') { throw 'INTEGRIDADE: assinatura WebView2 inválida.' }
        $null=Run-Native $wv @('/silent','/install') 600 @(0,3010)
      } catch { if ("$_" -match 'INTEGRIDADE') { throw }; Write-Warning "WebView2 tentativa $attempt : $_" }
      if (Has-WebView) { break }
    }
    if (!(Has-WebView)) { throw 'WebView2 indisponível. Reinicie se solicitado ou instale o Evergreen Standalone oficial: https://developer.microsoft.com/microsoft-edge/webview2/' }
  }
  $manifest=(Get-Content -LiteralPath 'instalador/bootstrap/runtimes.json' -Encoding UTF8 -Raw | ConvertFrom-Json).versions
  $candidates=@()
  foreach($v in @('3.13','3.12','3.11','3.14')) {
    $minor=$v.Replace('.','')
    $candidates+= (Join-Path $logDir "runtime-python$minor\python.exe")
    $candidates+= (Join-Path $env:LOCALAPPDATA "Programs\Python\Python$minor\python.exe")
    $candidates+= (Join-Path $env:ProgramFiles "Python$minor\python.exe")
    foreach($h in @('HKCU:','HKLM:')) { $k=Get-Item -Path "$h\Software\Python\PythonCore\$v\InstallPath" -ErrorAction SilentlyContinue; if ($k) { $r=$k.GetValue(''); if ($r) { $candidates+=(Join-Path $r 'python.exe') } } }
  }
  $cmd=Get-Command python.exe -ErrorAction SilentlyContinue; if ($cmd -and $cmd.Source -notmatch '\\WindowsApps\\') { $candidates+=$cmd.Source }
  $success=$false
  function Try-Runtime([string]$py) {
    if (!(Test-Path -LiteralPath $py -PathType Leaf)) { return $false }
    try {
      $null=Run-Native $py @('instalador/recovery.py','--probe') 60
      $null=Run-Native $py @('instalador/recovery.py','--destination',(Quote $base),'--work',(Quote (Join-Path $PSScriptRoot 'work'))) 5400
      return $true
    } catch { Write-Warning "Rota Python $py falhou: $_"; return $false }
  }
  if ($env:FF_FORCE_PRIVATE_RUNTIME -ne '1') { foreach($py in ($candidates | Select-Object -Unique)) { if (Try-Runtime $py) { $success=$true; break } } }
  if (!$success) {
    foreach($r in $manifest) {
      try {
        $minor=($r.version.Split('.')[0..1] -join ''); $runtime=Join-Path $logDir "runtime-python$minor"
        $setup=Join-Path $PSScriptRoot "python-$($r.version).exe"
        Write-Host "Baixando Python oficial $($r.version)..."
        Fetch $r.windows $setup $r.windows_sha256
        $nativeLog=Join-Path $logDir "python-$($r.version).log"
        try { $code=Run-Native $setup @('/quiet','/norestart','/log',(Quote $nativeLog),'InstallAllUsers=0',('TargetDir='+(Quote $runtime)),'PrependPath=0','Include_launcher=0','Include_test=0','Include_pip=1','Shortcuts=0','AssociateFiles=0') 600 @(0,3010,1641) }
        catch { Write-Warning "Instalador Python: $_. Conferindo se runtime ficou disponível." }
        $py=Join-Path $runtime 'python.exe'
        # Python installer can enter maintenance mode if another copy already exists.
        if (Try-Runtime $py) { $success=$true; break }
      } catch { if ("$_" -match 'INTEGRIDADE') { throw }; Write-Warning "Rota $($r.version) falhou: $_" }
    }
  }
  if (!$success) { throw "Nenhuma combinação validada. Instalação anterior preservada. Log: $logDir\install.log" }
  $exe=Join-Path $base 'FabricaDeFormulas.exe'; $ws=New-Object -ComObject WScript.Shell
  foreach($folder in @([Environment]::GetFolderPath('DesktopDirectory'),[Environment]::GetFolderPath('Programs'))) {
    if ($folder) { $lnk=$ws.CreateShortcut((Join-Path $folder 'Fabrica de Formulas.lnk')); $lnk.TargetPath=$exe; $lnk.WorkingDirectory=$base; $lnk.IconLocation="$exe,0"; $lnk.Save() }
  }
  Copy-Item (Join-Path $PSScriptRoot 'desinstalar-windows.ps1') (Join-Path $base 'desinstalar.ps1')
  Write-Host 'Instalação concluída: cálculo e janela nativa verificados.'
  if (!$NoLaunch) { Start-Process -FilePath $exe }
} finally { if ($transcript) { Stop-Transcript | Out-Null }; if ($locked) {$mutex.ReleaseMutex()}; $mutex.Dispose() }
