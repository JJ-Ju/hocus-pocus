<#
  Launch an Unreal process for DanchiSlice, record its PID, wait for it, report wall time.
  Usage:
    run_ue.ps1 -Tag probe -Cmd  -UeArgs '-run=pythonscript -script="D:/.../x.py"'
    run_ue.ps1 -Tag capture -UeArgs '/Game/Slice/L_SliceTest -game ...'
  -Cmd uses UnrealEditor-Cmd.exe (commandlets); otherwise UnrealEditor.exe.
  DDC is kept under D:\HocusPocus-work\ue\DDC and the shared Zen server is not used.
#>
param(
  [Parameter(Mandatory)] [string] $Tag,
  [Parameter(Mandatory)] [string] $UeArgs,
  [switch] $Cmd,
  [int] $TimeoutMin = 60
)
$ErrorActionPreference = 'Stop'
$root    = 'D:\HocusPocus-work\ue'
$proj    = "$root\DanchiSlice\DanchiSlice.uproject"
$engine  = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64'
$exe     = if ($Cmd) { "$engine\UnrealEditor-Cmd.exe" } else { "$engine\UnrealEditor.exe" }
$logDir  = "$root\logs"
New-Item -ItemType Directory -Force $logDir, "$root\DDC" | Out-Null
$stamp   = Get-Date -Format 'yyyyMMdd-HHmmss'
$log     = "$logDir\$Tag-$stamp.log"
$common  = "-unattended -nosplash -nopause -stdout -FullStdOutLogOutput -abslog=`"$log`" " +
           "-ddc=InstalledNoZenLocalFallback -LocalDataCachePath=`"$root\DDC`""
$argline = "`"$proj`" $UeArgs $common"
$t0 = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $argline -PassThru -WindowStyle Hidden `
       -RedirectStandardOutput "$logDir\$Tag-$stamp.stdout.txt" -RedirectStandardError "$logDir\$Tag-$stamp.stderr.txt"
"$stamp $Tag pid=$($p.Id) exe=$(Split-Path $exe -Leaf)" | Add-Content "$logDir\pids.txt"
Write-Output "started pid=$($p.Id) log=$log"
if (-not $p.WaitForExit($TimeoutMin * 60 * 1000)) {
  Write-Output "TIMEOUT after $TimeoutMin min; killing own pid $($p.Id)"
  Stop-Process -Id $p.Id -Force
}
$sec = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)
"$stamp $Tag pid=$($p.Id) exit=$($p.ExitCode) seconds=$sec" | Add-Content "$logDir\pids.txt"
Write-Output "exit=$($p.ExitCode) seconds=$sec log=$log"
