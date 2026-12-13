# Psych video reference pull. Runs hidden, below-normal priority, never opens a window or browser.
$ErrorActionPreference = "Continue"
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass = "BelowNormal"
$root = if ($env:KIT_ROOT) { $env:KIT_ROOT } else { "$env:USERPROFILE\Documents\psych-video-refs" }
$log = "$root\pull.log"
New-Item -ItemType Directory -Force $root | Out-Null
foreach ($line in Get-Content "$root\ids.txt") {
  $p = $line.Split("|"); $id = $p[0]; $slug = $p[1]
  $d = "$root\$slug"; New-Item -ItemType Directory -Force $d | Out-Null
  # 1. captions (English + Chinese), info json
  python -m yt_dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*,zh.*" --sub-format vtt --write-info-json --no-playlist -o "$d\$id.%(ext)s" "https://www.youtube.com/watch?v=$id" *>> $log
  Start-Sleep -Seconds 20
  # 2. video 480p with audio (frames + listening), then audio-only mp3 for transcription
  python -m yt_dlp -f "b[height<=480]/bv*[height<=480]+ba/b" --no-playlist -o "$d\v.%(ext)s" "https://www.youtube.com/watch?v=$id" *>> $log
  $v = Get-ChildItem $d -Filter "v.*" | Select-Object -First 1
  if ($v) {
    ffmpeg -hide_banner -loglevel error -y -i $v.FullName -vn -ac 1 -ar 16000 -b:a 48k "$d\audio.mp3"
    # 3. frames every 2 s (screenshot method)
    New-Item -ItemType Directory -Force "$d\frames-2s" | Out-Null
    ffmpeg -hide_banner -loglevel error -y -i $v.FullName -vf "fps=1/2,scale=480:-2" -q:v 5 "$d\frames-2s\f%05d.jpg"
    # 4. scene-change frames (cuts and animation keys) for the quick-screenshot pass
    New-Item -ItemType Directory -Force "$d\frames-scene" | Out-Null
    ffmpeg -hide_banner -loglevel error -y -i $v.FullName -vf "select='gt(scene,0.25)',showinfo,scale=480:-2" -vsync vfr -q:v 5 "$d\frames-scene\s%05d.jpg" 2> "$d\scene-times.txt"
  }
  Add-Content $log "DONE $id"
}
Add-Content $log "ALLDONE"
