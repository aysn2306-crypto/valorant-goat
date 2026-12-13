$ErrorActionPreference = "Continue"
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass = "BelowNormal"
$root = if ($env:KIT_ROOT) { $env:KIT_ROOT } else { "$env:USERPROFILE\Documents\jxmy-graphs" }
$ids = Get-Content "$root\tools\ids.txt"
foreach ($id in $ids) {
  $d = "$root\videos\$id"
  New-Item -ItemType Directory -Force $d | Out-Null
  if (Test-Path "$d\v.mp4") { continue }
  python -m yt_dlp -f "bv*[height<=720][ext=mp4]/bv*[height<=720]" --no-playlist -o "$d\v.%(ext)s" --write-info-json "https://www.youtube.com/watch?v=$id" *>> "$root\tools\dl.log"
  Get-ChildItem $d -Filter "v.*" | Where-Object { $_.Extension -ne ".mp4" -and $_.Extension -ne ".json" } | ForEach-Object { Add-Content "$root\tools\dl.log" "NONMP4 $($_.FullName)" }
  Add-Content "$root\tools\dl.log" "DONE $id"
}
Add-Content "$root\tools\dl.log" "ALLDONE"
