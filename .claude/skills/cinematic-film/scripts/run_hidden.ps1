# run_hidden.ps1: renders on a Windows PC without a window, without sound, at low priority, so the owner can keep using it.
#   powershell -File run_hidden.ps1 -Scene example_quiet.py -List 0-269 -Part 0,2 -Out frames
# Start it twice (-Part 0,2 and -Part 1,2): two processes share one card and finish sooner than one. Frames that exist are kept,
# so a stopped render goes on where it was. Blender 5 has to be installed already; this script installs nothing.
param([string]$Scene, [string]$List, [string]$Part = '0,1', [string]$Out = 'frames', [int]$Width = 1920, [int]$Samples = 128, [string]$More = '')
$here = $PSScriptRoot
$exe = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
if (-not $exe) { 'Blender is not installed here'; exit 2 }
$n = $Part.Replace(',', 'of')
# cards=0: the PC's Blender has no numba, so pictures of a black hole are made in the cloud and copied over first
$a = "-b -noaudio --factory-startup -P `"$here\$Scene`" -- list=$List part=$Part w=$Width s=$Samples gpu=1 cards=0 skip=1 cdir=`"$here\cards`" out=`"$here\$Out`" $More"
$t = Get-Date
$p = Start-Process $exe.FullName -ArgumentList $a -WorkingDirectory $here -NoNewWindow -PassThru -RedirectStandardOutput "$here\render-$n.log" -RedirectStandardError "$here\render-$n.err"
$null = $p.Handle
$p.PriorityClass = 'BelowNormal'
"pid $($p.Id)"
$p.WaitForExit()
"exit $($p.ExitCode) after $([int]((Get-Date) - $t).TotalSeconds) s"
