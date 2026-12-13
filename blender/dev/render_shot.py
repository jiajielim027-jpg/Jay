"""Render any scene script with the pip `bpy` module:
    python blender/dev/render_shot.py tokyo_crossing out.png [--dusk] [--preview] [--res 480x270]
Set TOKYO_FONT to a Japanese .ttf/.otf for the sign text."""
import sys, runpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
script, out = sys.argv[1], sys.argv[2]
extra = sys.argv[3:]
if not script.endswith(".py"):
    script += ".py"
sys.argv = ["blender", "--", "--render", out] + extra
runpy.run_path(os.path.join(HERE, "..", script), run_name="__main__")
