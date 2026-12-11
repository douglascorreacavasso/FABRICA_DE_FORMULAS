# Hold the actual process handle and obtain a numeric exit code, including GUI executables.
function Run-Native([string]$File,[string[]]$Arguments,[int]$Timeout=900,[int[]]$Accepted=@(0)) {
  $info=New-Object System.Diagnostics.ProcessStartInfo
  $info.FileName=$File; $info.Arguments=($Arguments -join ' '); $info.UseShellExecute=$false
  $info.WorkingDirectory=(Get-Location).Path
  $p=New-Object System.Diagnostics.Process; $p.StartInfo=$info
  try {
    if (!$p.Start()) { throw "Falha ao iniciar: $File" }
    $null=$p.Handle
    if (!$p.WaitForExit($Timeout*1000)) {
      & "$env:SystemRoot\System32\taskkill.exe" /PID $p.Id /T /F | Out-Host
      throw "Tempo limite: $File ($Timeout segundos)"
    }
    $p.WaitForExit(); $code=$p.ExitCode
    if ($null -eq $code) { throw "Código de saída indisponível: $File" }
    Write-Host "Processo: $File | código: $code"
    if ($Accepted -notcontains $code) { throw "Falha: $File (código $code)" }
    return [int]$code
  } finally { $p.Dispose() }
}
function Quote([string]$s) { '"'+$s+'"' }
