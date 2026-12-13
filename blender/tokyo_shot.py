"""
新经典镜头共用的小工具（神社楼梯、天桥、天台、河堤、雨天公园……）。
天空、材质、后期都来自 tokyo_alley.py，物件来自 tokyo_props.py。

每个镜头脚本只要写 build(mode)，最后调用 shot.main(build, "DAY")。
命令行：
  blender -b -P tokyo_shrine.py -- --dusk --preview --render out.png
  python blender/dev/render_shot.py tokyo_shrine out.png --dusk --preview
"""

import bpy
import math
import os
import sys
from mathutils import Vector


def _import_libs():
    import importlib
    dirs = []
    try:
        dirs.append(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        pass
    for t in bpy.data.texts:
        if t.filepath:
            dirs.append(os.path.dirname(bpy.path.abspath(t.filepath)))
    for d in dirs:
        if os.path.isfile(os.path.join(d, "tokyo_alley.py")) and d not in sys.path:
            sys.path.insert(0, d)
    import tokyo_alley
    return importlib.reload(tokyo_alley)


ta = _import_libs()
tp = ta.tp
MB = tp.MB
Z = Vector((0, 0, 1))


def begin(mode):
    """清空场景，返回这个时间/天气的参数（PRESETS 的拷贝）。"""
    P = dict(ta.PRESETS[mode])
    ta.clear_scene()
    ta.FONT = ta.find_font()
    return P


def sun_and_sky(P, mode, az_offset=0.0, elev=None, az=None):
    """太阳（方位 = 预设方位 + az_offset，单位度）+ 程序化天空 + 雾。返回太阳方向。"""
    e = math.radians(P["sun_elev"] if elev is None else elev)
    a = math.radians((P["sun_az"] if az is None else az) + az_offset)
    sun_dir = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy, sd.color, sd.angle = P["sun_str"], P["sun_col"], math.radians(P.get("sun_angle", 6.0))
    so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    ta.get_collection("07_Light").objects.link(so)
    ta.build_sky(tuple(sun_dir), mode)
    return sun_dir


def mist(start=8.0, depth=300.0):
    ms = bpy.context.scene.world.mist_settings
    ms.start, ms.depth, ms.falloff = start, depth, "QUADRATIC"


def camera(loc, target, lens=24.0, shift_y=0.0):
    cd = bpy.data.cameras.new("Camera")
    cd.lens, cd.sensor_width = lens, 36
    cd.shift_y = shift_y
    cam = bpy.data.objects.new("Camera", cd)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def point_light(name, loc, energy, color, radius=0.1, glossy=True):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = energy, color, radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    if not glossy:
        try:
            lo.visible_glossy = False
        except AttributeError:
            pass
    ta.get_collection("07_Light").objects.link(lo)
    return lo


def finish_foliage(*fols, far_names=()):
    """植物：pass_index=1（不描边）；远处的植物不投影（省时间，也不会把整个画面弄暗）。"""
    for f in fols:
        ob = f.build(ta.get_collection("08_Foliage"))
        if ob:
            ob.pass_index = 1
            if f.name in far_names:
                ob.visible_shadow = False


def precip(P, xr, yr, zr=(0.0, 14.0), seed=99, scale=1.0):
    import random
    if not P.get("precip"):
        return None
    pr = MB("Precip")
    ta.precip_particles(pr, P["precip"], random.Random(seed), xr, yr, zr, scale=scale)
    ob = pr.build(ta.get_collection("07_Light"))
    ob.visible_shadow = False
    ob.pass_index = 1
    return ob


def no_shadow(ob):
    if ob:
        ob.visible_shadow = False
    return ob


def main(build, default_mode="DAY", name="tokyo_shot"):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = default_mode
    for m in ta.MODES:
        if "--" + m.lower() in argv:
            mode = m
    if "--preview" in argv:
        ta.RES, ta.SAMPLES = (960, 540), 24
    if "--res" in argv:
        w, h = argv[argv.index("--res") + 1].lower().split("x")
        ta.RES = (int(w), int(h))
    if "--samples" in argv:
        ta.SAMPLES = int(argv[argv.index("--samples") + 1])
    build(mode)
    ta.setup_render("CYCLES", mode)
    if "--render" in argv:
        out = argv[argv.index("--render") + 1]
        bpy.context.scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"[{name}] saved:", out)
