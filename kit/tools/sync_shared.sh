#!/usr/bin/env bash
# sync_shared.sh: keeps what both repos need the same in valorant-goat (public) and roblox (private).
# kit/SHARED.txt lists the shared paths. valorant-goat holds the master copy: change a shared thing there, merge, and
# roblox takes it by itself (its workflow "Shared with valorant-goat" runs `pull` four times a day).
#   bash kit/tools/sync_shared.sh status              # which shared paths differ between the two clones
#   bash kit/tools/sync_shared.sh to-goat <path> ...  # improved in roblox? copy it to valorant-goat, then a small PR there
#   bash kit/tools/sync_shared.sh pull                # in roblox: take valorant-goat's newest main (files only, no commit)
#   bash kit/tools/sync_shared.sh check               # in roblox: fails on a shared change that valorant-goat doesn't have
#   to-goat also takes --all (every differing path) and --dry (only show the diff). It never puts an older copy over a newer one.
# to-goat refuses text that looks private: PC paths, emails, keys, and the words in roblox's kit/PRIVATE-WORDS.txt.
# pull never overwrites a change made only in roblox: it leaves that path alone and names it, and check stays red until
# the change is in valorant-goat.
# Clones: GOAT=/home/user/valorant-goat and ROBLOX=/home/user/roblox by default; GOAT_URL for pull and check.
set -u
HERE=$(cd "$(dirname "$0")/../.." && pwd)
GOAT=${GOAT:-/home/user/valorant-goat}; ROBLOX=${ROBLOX:-/home/user/roblox}
GOAT_URL=${GOAT_URL:-https://github.com/aysn2306-crypto/valorant-goat.git}
KEY='Users[\\/]+[A-Za-z]|[A-Za-z0-9._%+-]+@(gmail|hotmail|outlook|icloud|yahoo)\.|sk-[A-Za-z0-9]{10}|gh[pousr]_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|api[_-]?key *= *["'"'"'][A-Za-z0-9]'
mode=${1:-status}; shift || true
dry=0; all=0; paths=()
for a in "$@"; do case $a in --dry) dry=1;; --all) all=1;; *) paths+=("$a");; esac; done
listed() { grep -v -e '^#' -e '^[[:space:]]*$'; }

# pull and check compare git's own hashes. A roblox copy that valorant-goat's main once had is only behind, so pull replaces it.
# A copy it never had was changed in roblox, so pull leaves it.
if [ "$mode" = pull ] || [ "$mode" = check ]; then
  cd "$HERE" || exit 1
  if [ -f kit/README.md ]; then echo "$mode runs in the roblox repo; this is the master copy"; exit 2; fi
  if [ "$mode" = pull ] && [ -n "$(git status --porcelain)" ]; then echo "commit or stash first: pull replaces files"; exit 1; fi
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; G=$T/goat
  git clone -q --filter=blob:none --no-checkout --single-branch --branch main "$GOAT_URL" "$G" || { echo "could not read valorant-goat"; exit 1; }
  list=$(git -C "$G" show HEAD:kit/SHARED.txt | listed)
  [ -n "$list" ] || { echo "valorant-goat's kit/SHARED.txt is empty"; exit 1; }
  hash() { git -C "$1" rev-parse -q --verify "$2:$3" 2>/dev/null || echo none; }
  once_there() { local c; for c in $(git -C "$G" log --format=%H -- "$2"); do [ "$(hash "$G" "$c" "$2")" = "$1" ] && return 0; done; return 1; }
  taken=0; ahead=0
  for p in $list; do
    ours=$(hash . HEAD "$p"); theirs=$(hash "$G" HEAD "$p")
    [ "$ours" = "$theirs" ] && continue
    if [ "$ours" != none ] && ! once_there "$ours" "$p"; then
      echo "CHANGED ONLY HERE  $p: bash kit/tools/sync_shared.sh to-goat $p, then a small PR in valorant-goat"; ahead=1
    elif [ "$mode" = pull ]; then
      if [ "$theirs" != none ]; then git -C "$G" checkout -q HEAD -- "$p" || exit 1; fi
      if [ "$ours" != none ]; then git rm -rq -- "$p" || exit 1; fi
      if [ "$theirs" != none ]; then mkdir -p "$(dirname "$p")" && cp -a "$G/$p" "$p" || exit 1; fi
      echo "TOOK  $p"; taken=$((taken + 1))
    fi
  done
  if [ "$mode" = check ]; then [ $ahead = 0 ] && echo "no shared change that valorant-goat lacks"; exit $ahead; fi
  echo "$taken taken from valorant-goat $(git -C "$G" rev-parse --short HEAD)"
  exit 0
fi

LIST="$GOAT/kit/SHARED.txt"; [ -f "$LIST" ] || LIST="$ROBLOX/kit/SHARED.txt"
shared=$(listed < "$LIST")
last() { git -C "$1" log -1 --format=%ct -- "$2" 2>/dev/null || echo 0; }
differs() { ! diff -rq --exclude=__pycache__ --exclude='.venv*' --exclude=third_party "$GOAT/$1" "$ROBLOX/$1" >/dev/null 2>&1; }
private_hits() {
  local words="$ROBLOX/kit/PRIVATE-WORDS.txt"
  { grep -rnIE --exclude-dir=third_party --exclude-dir=node_modules "$KEY" "$1" | grep -vE "KEY='|private_hits|STOP: private"
    [ -f "$words" ] && listed < "$words" | grep -rnIiwF --exclude-dir=third_party --exclude-dir=node_modules -f - "$1"; } 2>/dev/null | cut -c1-200 | head -5
}
if [ "$mode" = status ]; then
  for p in $shared; do
    if [ ! -e "$GOAT/$p" ] || [ ! -e "$ROBLOX/$p" ]; then echo "MISSING  $p (goat:$( [ -e "$GOAT/$p" ] && echo y || echo n) roblox:$( [ -e "$ROBLOX/$p" ] && echo y || echo n))"
    elif differs "$p"; then
      g=$(last "$GOAT" "$p"); r=$(last "$ROBLOX" "$p")
      if [ "$g" -gt "$r" ]; then echo "DIFFERS  $p  (valorant-goat newer: roblox takes it by itself)"; else echo "DIFFERS  $p  (roblox newer: to-goat)"; fi
    else echo "same     $p"; fi
  done; exit 0
fi
[ "$mode" = to-goat ] || { sed -n '2,13s/^# //p' "$0"; exit 2; }
SRC=$ROBLOX; DST=$GOAT
tree() { git -C "$1" rev-parse -q --verify "$2:$3" 2>/dev/null || echo none; }
# roblox once held what valorant-goat has now, so nothing newer there gets lost
built_on_newest() {
  local now c; now=$(tree "$GOAT" HEAD "$1"); [ "$now" = none ] && return 0
  for c in $(git -C "$ROBLOX" log --format=%H -- "$1"); do [ "$(tree "$ROBLOX" "$c" "$1")" = "$now" ] && return 0; done; return 1
}
if [ $all = 1 ]; then paths=(); for p in $shared; do [ -e "$SRC/$p" ] && differs "$p" && paths+=("$p"); done; fi
[ ${#paths[@]} -gt 0 ] || { echo "nothing to copy"; exit 0; }
rc=0
for p in "${paths[@]}"; do
  grep -qxF "$p" <<<"$shared" || { echo "SKIP $p: not in kit/SHARED.txt (add it there in valorant-goat first)"; rc=1; continue; }
  [ -e "$SRC/$p" ] || { echo "SKIP $p: missing in source"; rc=1; continue; }
  if ! built_on_newest "$p"; then
    echo "SKIP $p: valorant-goat has a newer version than the one roblox started from. Put your change into that one by hand"
    [ "$(git -C "$ROBLOX" rev-parse --is-shallow-repository)" = true ] && echo "     (or the roblox clone lacks history: git -C $ROBLOX fetch --unshallow --filter=blob:none, then try again)"
    rc=1; continue; fi
  if hits=$(private_hits "$SRC/$p") && [ -n "$hits" ]; then
    echo "STOP $p: looks private, not copied to the public repo:"; echo "$hits"; rc=1; continue; fi
  diff -ru --exclude=__pycache__ --exclude='.venv*' --exclude=third_party "$DST/$p" "$SRC/$p" 2>/dev/null | head -40
  if [ $dry = 0 ]; then
    if [ -d "$SRC/$p" ]; then rm -rf "${DST:?}/$p"; mkdir -p "$DST/$p" && tar -C "$SRC/$p" --exclude=__pycache__ --exclude='.venv*' --exclude=third_party -cf - . | tar -C "$DST/$p" -xf -
    else mkdir -p "$(dirname "$DST/$p")" && cp "$SRC/$p" "$DST/$p"; fi
    echo "COPIED $p -> $DST"
  fi
done
echo "Now commit on a branch in $DST and open a small PR (kit and rules PRs are merged by Claude, ay 15 Dec)."
exit $rc
