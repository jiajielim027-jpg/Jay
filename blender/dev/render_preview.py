"""Quick preview (960x540, 24 samples). Usage with the pip `bpy` module:
    python blender/dev/render_preview.py out.png [--dusk]
Set TOKYO_FONT to a Japanese .ttf/.otf for the sign text."""
import sys, runpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]; extra = sys.argv[2:]
sys.argv = ["blender", "--", "--preview", "--render", out] + extra
runpy.run_path(os.path.join(HERE, "..", "tokyo_alley.py"), run_name="__main__")
