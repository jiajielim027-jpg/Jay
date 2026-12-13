"""HD render (1600x900, 48 Cycles samples). Usage:
    python blender/dev/render_hd.py DAY|DUSK out.png"""
import sys, runpy, os, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
mode, out = sys.argv[1], sys.argv[2]
sys.argv = ["blender"]
g = runpy.run_path(os.path.join(HERE, "..", "tokyo_alley.py"), run_name="lib")
g["build"](mode); g["setup_render"]("CYCLES", mode)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.cycles.samples = 48
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("DONE", out)
