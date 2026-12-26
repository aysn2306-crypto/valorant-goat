# Commands on ay's Windows PC

Each line cost real time or put a window on ay's screen, in a video or a Roblox project.

**Nothing on the screen**
- Never `Start-Process`, `start`, `cmd /c start`, `Invoke-Item` or `explorer`. One wrongly quoted `Start-Process` put an error window over ay's game.
- Paths there have spaces in them. Build paths with `Join-Path $env:USERPROFILE ...`, run programs with `& $exe args`, and
  `Test-Path` the program first. Try the exact command on one small file before the whole batch.

**Scripts**
- Write a script to a file, then run the file. Heredocs and long one-liners break on quotes and backslashes. `python -` with no input hangs.
- Python writes CRLF line ends on Windows: `open(p, "w", encoding="utf-8", newline="\n")`. `sed -i` strips them from a file that needs them.
- Plain tools run with `python -I -X utf8`. Scripts that use packages from the user's own install (cv2, scikit-image) run without `-I`.
- Remove `\r` from output before it goes into another command.
- Python's certificates there are old: download with curl, or use certifi.

**Long jobs**
- Run them in the background. Stopping the command doesn't stop the Blender it started: find that process by its command line and stop only that one.
- Give new renders new file names. A picture opened again under the old name can be the old picture.

**Deleting and overwriting, on any machine**
- `set -e` and full paths in every script that deletes or overwrites. A `cd` that failed once made a clean-up run in the real repo.
- Commit before such a step. In a folder other threads use, commit only your own paths: never `git add -A`, `git stash` or `git checkout -- <folder>`.
