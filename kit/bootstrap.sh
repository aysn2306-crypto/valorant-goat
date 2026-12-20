#!/usr/bin/env bash
# bootstrap.sh: put the kit's tools into a new project's shared folder, at the same relative paths the skills name.
#
#   bash kit/bootstrap.sh [--pack <dir>] [--dst /mnt/project-files] [--install-deps]
#
# Copies every file under kit/ (except bootstrap.sh, setup_check.py and README.md) to <dst>/<same path>.
# kit/edit-engine/ goes to <dst>/edit-engine/ without node_modules, out, render-cache, public/_local, demo/media.
# Never overwrites: when <dst> already has a DIFFERENT file at that path, the kit's copy is written beside it as
# <file>.from-kit and listed at the end. Safe to run twice.
#
# --pack <dir>: the private starter pack (not in this public repo). It may hold:
#   starter.zip            unzipped into <dst> with unzip -n (existing files kept)
#   refs/*.zip             each checked against refs/REFS-MANIFEST.md first (table rows: | name.zip | files | MB | md5 |),
#                          then unzipped into <dst> with unzip -n. A zip with a wrong or missing md5 is skipped.
#   memory/                copied to <dst>/handoff/memory/ (the memory seed; write it into project memory from there)
#   text files             START-HERE.md, PROJECT-INSTRUCTIONS.txt, SETUP-MAP.md, LEFT-OUT.md, memory/*.md,
#                          refs/REFS-MANIFEST.md, skills-batch/SKILL-BATCH.md and skills-batch/UPLOAD-ORDER.txt are copied to <dst>/handoff/<same path> (never overwritten), so
#                          the seed and the setup notes survive the setup thread
#   skills-batch/zips/*.zip each zip's <name>/SKILL.md is written to <dst>/handoff/skills-batch/<name>.SKILL.md
#                          (replaced when the pack has a newer one), so setup_check.py can tell an old saved account
#                          skill from the one in the pack
#   Each zip unpacked is logged as "<name> <md5>" in <dst>/handoff/refs/UNPACKED.txt (setup_check reads it).
#   A zip named in REFS-MANIFEST.md that is not in the pack's refs/ is listed as a WARN (the PC-off case: a chat
#   upload that left zips out); setup_check.py then FAILs on the folders and paths it would have filled.
# --install-deps: pip install the OCR packages the checkers need in this container (rapidocr-onnxruntime,
#   opencv-python-headless). Each new cloud container starts without them; qa_gate and script-screen-check need them.
# Afterwards: python3 kit/setup_check.py --dst <dst>
set -uo pipefail
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DST=/mnt/project-files
PACK=""
DEPS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dst) DST="$2"; shift 2 ;;
    --pack) PACK="$2"; shift 2 ;;
    --install-deps) DEPS=1; shift ;;
    -h|--help) sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option $1"; exit 1 ;;
  esac
done
mkdir -p "$DST" || { echo "cannot create $DST"; exit 1; }
DST="$(cd "$DST" && pwd)"

new=0; same=0; side=0; zips_ok=0; zips_bad=0; zip_files=0; zips_absent=0
SIDE_LIST=(); WRITTEN=(); HLIST=(); HWRITTEN=(); SKWRITTEN=()

if [[ $DEPS -eq 1 ]]; then
  echo "installing the OCR packages: pip install rapidocr-onnxruntime opencv-python-headless"
  python3 -m pip install -q rapidocr-onnxruntime opencv-python-headless 2>&1 | grep -v -i "warning\|notice" || true
  python3 -c "import cv2, rapidocr_onnxruntime" 2>/dev/null && echo "OCR packages: installed" || echo "OCR packages: install FAILED (see above)"
fi

# ---- 1. the kit's own files
while IFS= read -r -d '' f; do
  rel="${f#"$KIT"/}"
  case "$rel" in
    bootstrap.sh|setup_check.py|README.md) continue ;;
    edit-engine/node_modules/*|edit-engine/out/*|edit-engine/render-cache/*|edit-engine/public/_local/*|edit-engine/demo/media/*) continue ;;
    */__pycache__/*|*.pyc) continue ;;
  esac
  d="$DST/$rel"
  if [[ -e "$d" ]]; then
    if cmp -s "$f" "$d"; then same=$((same + 1)); continue; fi
    mkdir -p "$(dirname "$d")"
    cp -p "$f" "$d.from-kit" && { side=$((side + 1)); SIDE_LIST+=("$rel"); WRITTEN+=("$rel.from-kit"); }
  else
    mkdir -p "$(dirname "$d")"
    cp -p "$f" "$d" && { new=$((new + 1)); WRITTEN+=("$rel"); }
  fi
done < <(find "$KIT" -type f -print0 | sort -z)

# ---- 2. the private pack
if [[ -n "$PACK" ]]; then
  [[ -d "$PACK" ]] || { echo "pack folder $PACK not found"; exit 1; }
  if [[ -f "$PACK/starter.zip" ]]; then
    n=$(unzip -Z1 "$PACK/starter.zip" | grep -vc '/$')
    unzip -n -q "$PACK/starter.zip" -d "$DST" && { zips_ok=$((zips_ok + 1)); zip_files=$((zip_files + n)); echo "starter.zip: $n files (existing files kept)"; } \
      || { zips_bad=$((zips_bad + 1)); echo "starter.zip: unzip FAILED"; }
  else
    echo "no starter.zip in the pack"
  fi
  MAN="$PACK/refs/REFS-MANIFEST.md"
  for z in "$PACK"/refs/*.zip; do
    [[ -e "$z" ]] || continue
    name=$(basename "$z")
    want=""
    [[ -f "$MAN" ]] && want=$(awk -F'|' -v n="$name" '{gsub(/^[ \t`]+|[ \t`]+$/, "", $2); gsub(/^[ \t`]+|[ \t`]+$/, "", $5); if ($2 == n) print $5}' "$MAN" | head -1)
    have=$(md5sum "$z" | awk '{print $1}')
    if [[ -z "$want" ]]; then echo "refs/$name: SKIPPED (not in REFS-MANIFEST.md)"; zips_bad=$((zips_bad + 1)); continue; fi
    if [[ "$want" != "$have" ]]; then echo "refs/$name: SKIPPED (md5 $have, manifest says $want)"; zips_bad=$((zips_bad + 1)); continue; fi
    n=$(unzip -Z1 "$z" | grep -vc '/$')
    if unzip -n -q "$z" -d "$DST"; then zips_ok=$((zips_ok + 1)); zip_files=$((zip_files + n)); echo "refs/$name: md5 OK, $n files"
      mkdir -p "$DST/handoff/refs"; touch "$DST/handoff/refs/UNPACKED.txt"
      grep -qx "$name $have" "$DST/handoff/refs/UNPACKED.txt" || echo "$name $have" >> "$DST/handoff/refs/UNPACKED.txt"
    else zips_bad=$((zips_bad + 1)); echo "refs/$name: unzip FAILED"; fi
  done
  # every zip the manifest names must be in the pack (PC-off fallback: a chat upload can leave some out)
  if [[ -f "$MAN" ]]; then
    ABSENT=()
    while IFS= read -r zn; do
      [[ -f "$PACK/refs/$zn" ]] || ABSENT+=("$zn")
    done < <(awk -F'|' '{gsub(/^[ \t`]+|[ \t`]+$/, "", $2); if ($2 ~ /\.zip$/) print $2}' "$MAN")
    zips_absent=${#ABSENT[@]}
    if [[ $zips_absent -gt 0 ]]; then
      echo "WARN: $zips_absent zips named in REFS-MANIFEST.md are not in $PACK/refs/ (their references will be missing; get them from ay's PC folder or the old project's Library and run this again):"
      printf '  %s\n' "${ABSENT[@]}"
    fi
  else
    echo "WARN: no refs/REFS-MANIFEST.md in the pack: no reference zip can be checked or unpacked"
  fi
  # each skill zip's SKILL.md, for setup_check's old-version test (replaced when different: it is a copy, not a note)
  skn=0
  for z in "$PACK"/skills-batch/zips/*.zip; do
    [[ -e "$z" ]] || continue
    name=$(basename "$z" .zip)
    d="$DST/handoff/skills-batch/$name.SKILL.md"
    mkdir -p "$(dirname "$d")"
    tmp=$(mktemp)
    if unzip -p "$z" "$name/SKILL.md" > "$tmp" 2>/dev/null && [[ -s "$tmp" ]]; then
      if ! cmp -s "$tmp" "$d"; then cp "$tmp" "$d" && SKWRITTEN+=("$name"); fi
      skn=$((skn + 1))
    else
      echo "skills-batch/zips/$name.zip: no $name/SKILL.md inside"
    fi
    rm -f "$tmp"
  done
  [[ -d "$PACK/skills-batch/zips" ]] && echo "skill reference copies: $skn in $DST/handoff/skills-batch/ (${#SKWRITTEN[@]} new or replaced)" \
    || echo "WARN: no skills-batch/zips/ in the pack: setup_check cannot tell an old saved skill from the new one"
  # the pack's text files into <dst>/handoff/ (never overwrite)
  hnew=0; hsame=0; hkept=0
  for rel in START-HERE.md PROJECT-INSTRUCTIONS.txt SETUP-MAP.md LEFT-OUT.md refs/REFS-MANIFEST.md skills-batch/SKILL-BATCH.md skills-batch/UPLOAD-ORDER.txt; do
    [[ -f "$PACK/$rel" ]] && HLIST+=("$rel")
  done
  if [[ -d "$PACK/memory" ]]; then
    while IFS= read -r m; do HLIST+=("memory/$(basename "$m")"); done < <(find "$PACK/memory" -maxdepth 1 -type f -name '*.md' | sort)
  fi
  for rel in "${HLIST[@]}"; do
    d="$DST/handoff/$rel"
    if [[ -e "$d" ]]; then
      if cmp -s "$PACK/$rel" "$d"; then hsame=$((hsame + 1)); else hkept=$((hkept + 1)); echo "handoff/$rel: a different file is already there, kept it"; fi
      continue
    fi
    mkdir -p "$(dirname "$d")"
    cp "$PACK/$rel" "$d" && { hnew=$((hnew + 1)); HWRITTEN+=("$rel"); }
  done
  echo "pack text files to $DST/handoff/: $hnew new, $hsame already identical, $hkept different and kept"
  [[ -d "$PACK/memory" ]] && echo "memory seed: $DST/handoff/memory/ (write MEMORY.md and each note into project memory; no memory tool: send them to the coordinator)"
  [[ -d "$PACK/memory" ]] || echo "no memory/ in the pack"
fi

# ---- 3. re-read what was written (the shared folder is a network mount: check after it settles)
bad=0
if [[ $(( ${#WRITTEN[@]} + ${#HWRITTEN[@]} + ${#SKWRITTEN[@]} )) -gt 0 && "${KIT_NO_VERIFY:-0}" != 1 ]]; then
  sleep 10
  for rel in "${WRITTEN[@]}"; do
    src="$KIT/${rel%.from-kit}"
    cmp -s "$src" "$DST/$rel" || { echo "VERIFY FAILED: $DST/$rel"; bad=$((bad + 1)); }
  done
  for rel in "${HWRITTEN[@]}"; do
    cmp -s "$PACK/$rel" "$DST/handoff/$rel" || { echo "VERIFY FAILED: $DST/handoff/$rel"; bad=$((bad + 1)); }
  done
  for name in "${SKWRITTEN[@]}"; do
    unzip -p "$PACK/skills-batch/zips/$name.zip" "$name/SKILL.md" | cmp -s - "$DST/handoff/skills-batch/$name.SKILL.md" \
      || { echo "VERIFY FAILED: $DST/handoff/skills-batch/$name.SKILL.md"; bad=$((bad + 1)); }
  done
fi

echo
if [[ $side -gt 0 ]]; then
  echo "Different files already there (kit copy written beside them as .from-kit; compare and pick one):"
  printf '  %s\n' "${SIDE_LIST[@]}"
fi
echo "kit files: $new new, $same already identical, $side written as .from-kit; pack zips: $zips_ok unzipped ($zip_files files), $zips_bad skipped or failed, $zips_absent named in the manifest but not in the pack; verify failures: $bad"
echo "destination: $DST"
echo "next: python3 $KIT/setup_check.py --dst $DST"
[[ $bad -eq 0 && $zips_bad -eq 0 ]]
