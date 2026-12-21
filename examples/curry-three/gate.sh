#!/usr/bin/env bash
# Supply kit directory and output directory as arguments.
set -eu
K=$(realpath "$1")
O=$(realpath "$2")
P="$K/.venv-blender-moves/bin/python"
export PYTHONPATH="$K" OPENBLAS_NUM_THREADS=1
tools="$K/third_party/blender-skills/skills"
runcheck() {
    local name="$1"
    shift
    "$@" > "$O/logs/$name.log" 2>&1 || echo "Error running $name" >&2
    cat "$O/logs/$name.log"
}
el=("$P" -I "$K/el4run.py" "$O/curry_three.blend")
runcheck rig "${el[@]}" "$tools/blender-character-rigging/scripts/rig_check.py" "--" --armature rig --meshes Body
for garment in Jersey Shorts; do
    for surface in Body "${garment}_skin"; do
        runcheck "${garment}_vs_${surface}" "${el[@]}" "$tools/blender-clothing/scripts/garment.py" "--" --body "$surface" --check "$garment" --frames 145-444:1
    done
done
runcheck feet "$P" "$K/foot_checks.py" "$O/curry_three.blend" --rig rig --ball ball
runcheck audit "$P" "$(dirname "$0")/audit.py" "$O"
