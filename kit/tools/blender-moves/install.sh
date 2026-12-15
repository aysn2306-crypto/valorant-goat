#!/usr/bin/env bash
# Installs everything blender-moves needs, pinned, into a venv (default .venv-blender-moves next to this file).
# Usage: bash install.sh [venv_dir]
#   Python 3.13 for bpy 5.2.6 (the pip build of Blender 5.2 LTS; no Blender install or GPU needed).
#   Pose2Sim (BSD-3) and aniposelib (BSD-2) from PyPI; el4cteo/blender-skills (MIT) cloned at a fixed commit
#   into third_party/ (not vendored: it stays with its own LICENSE in its own folder, ignored by git).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
VENV="${1:-$HERE/.venv-blender-moves}"
EL4_COMMIT="ab56338e2c785a959d99fbaf31424e3dbae301fd"   # EL4CTEO/blender-skills v2.0.0, checked 15 Dec 2026
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q "bpy==5.2.6" "pose2sim==0.10.51" "aniposelib==0.8.0" "opencv-python-headless" "numpy" "toml"
mkdir -p "$HERE/third_party"
if [ ! -d "$HERE/third_party/blender-skills/.git" ]; then
  git clone -q https://github.com/EL4CTEO/blender-skills.git "$HERE/third_party/blender-skills"
fi
git -C "$HERE/third_party/blender-skills" fetch -q --depth 1 origin "$EL4_COMMIT" 2>/dev/null || true
git -C "$HERE/third_party/blender-skills" checkout -q "$EL4_COMMIT"
"$VENV/bin/python" -c "import bpy, Pose2Sim, aniposelib, cv2; print('blender-moves OK: bpy', bpy.app.version_string)"
echo "el4cteo/blender-skills at $(git -C "$HERE/third_party/blender-skills" rev-parse --short HEAD)"
