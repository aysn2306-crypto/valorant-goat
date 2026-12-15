"""Run one EL4CTEO/blender-skills tool with the pip bpy module (it expects a Blender executable otherwise).
Usage: python -I el4run.py <file.blend> <tool.py> -- <tool args>
Example (clothes check over the move; turn the body's Mask modifier OFF first or it sees no covered skin):
  python -I el4run.py shot.blend third_party/blender-skills/skills/blender-clothing/scripts/garment.py \\
      -- --body Body --check Jersey --frames 1-60:5"""
import runpy
import sys

import bpy

blend, tool = sys.argv[1], sys.argv[2]
rest = sys.argv[sys.argv.index("--"):] if "--" in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=blend)
sys.argv = [tool] + rest
runpy.run_path(tool, run_name="__main__")
