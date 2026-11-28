<#
  One command: (re)build the level from a JSON config, then play it with physics and write PNG frames
  through Movie Render Queue (command-line, -game, offscreen; no window).

    powershell -ExecutionPolicy Bypass -File D:\HocusPocus-work\ue\scripts\capture.ps1 -Config D:\HocusPocus-work\ue\configs\cube_wall.json

  -SkipBuild    reuse the map / sequence / MRQ config already built from this config
  Output: <capture.output_dir>\frame.0000.png ... (fps, seconds, resolution from the config).
#>
param(
  [Parameter(Mandatory)] [string] $Config,
  [switch] $SkipBuild,
  [int] $TimeoutMin = 60
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfg  = Get-Content $Config -Raw | ConvertFrom-Json
$cap  = $cfg.capture
$out  = $cap.output_dir -replace '/', '\'
$res  = if ($cap.resolution) { $cap.resolution } else { @(1280, 720) }
$map  = if ($cfg.map) { $cfg.map } else { '/Game/Slice/L_SliceTest' }
$seq  = if ($cap.sequence) { $cap.sequence } else { '/Game/Slice/LS_SliceTest' }
$mrq  = if ($cap.mrq_config) { $cap.mrq_config } else { '/Game/Slice/MRQ_SliceTest' }
$seqName = $seq.Split('/')[-1]; $mrqName = $mrq.Split('/')[-1]
$cfgFwd = (Resolve-Path $Config).Path -replace '\\', '/'
$tag = [IO.Path]::GetFileNameWithoutExtension($Config)

if (-not $SkipBuild -and $cfg.gc_build) {
  # unattended AssetTools refuses to overwrite: remove the previous stand-in GC files first (/Game only)
  foreach ($g in $cfg.gc_build) {
    if ($g.asset -like '/Game/*') {
      $file = Join-Path "$(Split-Path $here)\DanchiSlice\Content" (($g.asset -replace '^/Game/', '') + '.uasset')
      if (Test-Path $file) { Remove-Item $file -Force }
    }
  }
  # needs the full editor (actor selection does not exist in a commandlet); offscreen, quits itself
  & "$here\run_ue.ps1" -Tag "gcbuild_$tag" -TimeoutMin $TimeoutMin `
     -UeArgs "-ExecutePythonScript=`"$($here -replace '\\','/')/make_gc_from_actors.py $cfgFwd`" -RenderOffscreen"
}
if (-not $SkipBuild) {
  & "$here\run_ue.ps1" -Tag "build_$tag" -Cmd -TimeoutMin $TimeoutMin `
     -UeArgs "-run=pythonscript -script=`"$($here -replace '\\','/')/make_level.py $cfgFwd`""
}
New-Item -ItemType Directory -Force $out | Out-Null
Get-ChildItem $out -Filter *.png -ErrorAction SilentlyContinue | Remove-Item -Force

& "$here\run_ue.ps1" -Tag "capture_$tag" -TimeoutMin $TimeoutMin -UeArgs (
  "$map -game -LevelSequence=`"$seq.$seqName`" -MoviePipelineConfig=`"$mrq.$mrqName`" " +
  "-RenderOffscreen -windowed -resx=$($res[0]) -resy=$($res[1]) -nosound -notexturestreaming -NoLoadingScreen")

$n = (Get-ChildItem $out -Filter *.png -ErrorAction SilentlyContinue).Count
Write-Output "frames written: $n -> $out"
