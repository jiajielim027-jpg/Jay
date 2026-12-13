"""物件库测试场景：python blender/dev/props_test.py out.png [samples]"""
import sys, os, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tokyo_props as tp

out = sys.argv[1]
samples = int(sys.argv[2]) if len(sys.argv) > 2 else 24
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
coll = sc.collection
rng = random.Random(3)

mb = tp.MB("Props")
fol = tp.Foliage("Foliage", rng)
mb.box((0, 4, -0.05), (30, 30, 0.1), tp.mat("Ground", (0.3, 0.3, 0.32), 0.9))
mb.box((-3.0, 4, 2.5), (0.3, 14, 5), tp.mat("Wall", (0.8, 0.75, 0.66), 0.8))    # 墙（面朝 +X）
tp.ivy_wall(fol, (-2.85, 6.5, 0), (0, 1, 0), (1, 0, 0), 3.0, 4.2, rng)
tp.pot_cluster(mb, fol, (-2.85, 0.5, 0), (0, 1, 0), (1, 0, 0), rng, length=2.2)
tp.tree(mb, fol, (2.5, 9, 0), rng, height=6.5, crown=2.4, kind="zelkova")
tp.tree(mb, fol, (-1.0, 12, 0), rng, height=5.0, crown=2.2, kind="sakura")
tp.mamachari(mb, (0.8, 2.5, 0), 8, rng)
tp.notice_board(mb, (-2.75, 4.0, 0), (1, 0, 0), rng)
tp.garbage_station(mb, (2.5, 3.5, 0), (-1, 0, 0), rng)
tp.weeds(fol, (-2.8, -1, 0), (-2.8, 10, 0), rng)
tp.hedge(fol, (1.2, 6, 0), (4.5, 6, 0), 0.9, 0.6, rng)
for i, k in enumerate(("bush", "flower", "tall", "blades", "box", "bonsai")):
    tp.potted_plant(mb, fol, (-1.5 + i * 0.55, 0.6, 0), rng, kind=k)
mb.build(coll, bevel=0.01)
fol.build(coll)

sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 5; sd.angle = math.radians(5)
so = bpy.data.objects.new("Sun", sd); coll.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(-130))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.65, 1.0, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
cd = bpy.data.cameras.new("Cam"); cd.lens = 24
cam = bpy.data.objects.new("Cam", cd); coll.objects.link(cam); sc.camera = cam
cam.location = (3.2, -4.0, 1.7)
cam.rotation_euler = (Vector((-0.8, 6, 2.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1000, 562
sc.view_settings.view_transform = "Standard"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("DONE", out, len(fol.v), "foliage verts")
