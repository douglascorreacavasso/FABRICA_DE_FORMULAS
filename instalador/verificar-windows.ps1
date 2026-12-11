param([switch]$UI)
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'bootstrap/process.ps1')
$exe=Join-Path $env:LOCALAPPDATA 'Programs\FabricaDeFormulas\FabricaDeFormulas.exe'
$proof=Join-Path $env:TEMP ('FF-proof-'+[guid]::NewGuid().ToString('N')+'.txt')
try {
 if (!(Test-Path -LiteralPath $exe)) { throw 'Aplicativo não instalado.' }
 $mode=if ($UI) {'--ui-smoke-test'} else {'--smoke-test'}
 $null=Run-Native $exe @($mode,'--smoke-output',(Quote $proof)) 150
 if (!(Test-Path -LiteralPath $proof)) { throw 'Comprovante ausente.' }
 $result=Get-Content -LiteralPath $proof -Encoding UTF8 -Raw
 if (!$result.StartsWith('OK:')) { throw $result }
 Write-Host $result
} catch { if (Test-Path -LiteralPath $proof) { Get-Content -LiteralPath $proof -Encoding UTF8 | Out-Host }; Write-Error $_; exit 1 }
finally { Remove-Item -LiteralPath $proof -Force -ErrorAction SilentlyContinue }
