"""Check that DAY and DUSK build the same street (same buildings and details)."""
import sys, runpy, os, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["blender"]
g = runpy.run_path(os.path.join(HERE, "..", "tokyo_alley.py"), run_name="lib")
sig = {}
for mode in ("DAY", "DUSK"):
    g["build"](mode)
    sig[mode] = sorted((o.name, round(o.dimensions.z, 2), len(o.data.vertices))
                       for o in bpy.data.objects if o.name.startswith(("Bld_", "Det_")))
print("SAME LAYOUT:", sig["DAY"] == sig["DUSK"], len(sig["DAY"]))
