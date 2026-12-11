$ErrorActionPreference='Stop'
if (Get-Process -Name FabricaDeFormulas -ErrorAction SilentlyContinue) { throw 'Feche o aplicativo antes de desinstalar.' }
$base=Join-Path $env:LOCALAPPDATA 'Programs\FabricaDeFormulas'
if ($PSScriptRoot -ne $base) { throw 'Execute somente a cópia instalada.' }
foreach($folder in @([Environment]::GetFolderPath('DesktopDirectory'),[Environment]::GetFolderPath('Programs'))) { if ($folder) { Remove-Item -LiteralPath (Join-Path $folder 'Fabrica de Formulas.lnk') -ErrorAction SilentlyContinue } }
Set-Location $env:TEMP
Remove-Item -LiteralPath $base -Recurse -Force
Write-Host 'Aplicativo removido. Dados e runtime preservados.'
