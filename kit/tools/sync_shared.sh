#!/usr/bin/env bash
# sync_shared.sh: copy an improved shared skill, rule or tool between valorant-goat (public) and roblox
# (private). The shared paths are listed in kit/SHARED.txt (same list in both repos).
#   bash kit/tools/sync_shared.sh status                    # which shared paths differ, and which side is newer
#   bash kit/tools/sync_shared.sh to-goat  <path> [...]     # roblox -> valorant-goat (then PR there)
#   bash kit/tools/sync_shared.sh to-roblox <path> [...]    # valorant-goat -> roblox (then PR here)
#   add --all instead of paths to copy every differing path in that direction; --dry to only show the diff
# Clones: GOAT=/home/user/valorant-goat and ROBLOX=/home/user/roblox by default (override with env vars).
# Going to the PUBLIC repo it refuses text that looks private (PC user paths, emails, keys): fix it first.
# It copies files only; it never commits or pushes. Each side then gets its own small PR.
set -u
GOAT=${GOAT:-/home/user/valorant-goat}; ROBLOX=${ROBLOX:-/home/user/roblox}
LIST="$ROBLOX/kit/SHARED.txt"; [ -f "$LIST" ] || LIST="$GOAT/kit/SHARED.txt"
mode=${1:-status}; shift || true
dry=0; all=0; paths=()
for a in "$@"; do case $a in --dry) dry=1;; --all) all=1;; *) paths+=("$a");; esac; done
shared=$(grep -v -e '^#' -e '^\s*$' "$LIST")
last() { git -C "$1" log -1 --format=%ct -- "$2" 2>/dev/null || echo 0; }
differs() { ! diff -rq --exclude=__pycache__ --exclude='.venv*' --exclude=third_party "$GOAT/$1" "$ROBLOX/$1" >/dev/null 2>&1; }
private_hits() { grep -rnIE 'Users\\\\|Users/[A-Z]|@gmail|sk-[A-Za-z0-9]{10}|api[_-]?key *= *["'"'"'][A-Za-z0-9]' "$1" 2>/dev/null | grep -v 'STOP: private text' | head -5; }
if [ "$mode" = status ]; then
  for p in $shared; do
    if [ ! -e "$GOAT/$p" ] || [ ! -e "$ROBLOX/$p" ]; then echo "MISSING  $p (goat:$( [ -e "$GOAT/$p" ] && echo y || echo n) roblox:$( [ -e "$ROBLOX/$p" ] && echo y || echo n))"
    elif differs "$p"; then
      g=$(last "$GOAT" "$p"); r=$(last "$ROBLOX" "$p")
      if [ "$g" -gt "$r" ]; then echo "DIFFERS  $p  (valorant-goat newer: to-roblox)"; else echo "DIFFERS  $p  (roblox newer: to-goat)"; fi
    else echo "same     $p"; fi
  done; exit 0
fi
case $mode in to-goat) SRC=$ROBLOX; DST=$GOAT;; to-roblox) SRC=$GOAT; DST=$ROBLOX;; *) echo "mode: status | to-goat | to-roblox"; exit 2;; esac
if [ $all = 1 ]; then paths=(); for p in $shared; do [ -e "$SRC/$p" ] && differs "$p" && paths+=("$p"); done; fi
[ ${#paths[@]} -gt 0 ] || { echo "nothing to copy"; exit 0; }
rc=0
for p in "${paths[@]}"; do
  grep -qxF "$p" <<<"$shared" || { echo "SKIP $p: not in kit/SHARED.txt (add it there in both repos first)"; rc=1; continue; }
  [ -e "$SRC/$p" ] || { echo "SKIP $p: missing in source"; rc=1; continue; }
  if [ $mode = to-goat ] && hits=$(private_hits "$SRC/$p") && [ -n "$hits" ]; then
    echo "STOP $p: looks private, not copied to the public repo:"; echo "$hits"; rc=1; continue; fi
  diff -ru --exclude=__pycache__ --exclude='.venv*' --exclude=third_party "$DST/$p" "$SRC/$p" 2>/dev/null | head -40
  if [ $dry = 0 ]; then
    if [ -d "$SRC/$p" ]; then mkdir -p "$DST/$p" && tar -C "$SRC/$p" --exclude=__pycache__ --exclude='.venv*' --exclude=third_party -cf - . | tar -C "$DST/$p" -xf -
    else mkdir -p "$(dirname "$DST/$p")" && cp "$SRC/$p" "$DST/$p"; fi
    echo "COPIED $p -> $DST"
  fi
done
echo "Now commit on a branch in $DST and open a small PR (kit and rules PRs are merged by Claude, ay 15 Dec)."
exit $rc
