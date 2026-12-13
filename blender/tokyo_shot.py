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


def scatter_city(mb, rng, center, ang_range, r0, r1, count, height_fn, lit=0.0, avoid=None, detail_r=120.0):
    """
    在 center 周围的扇形（ang_range：从 +Y 往右的角度，度）里撒楼：
    近处（< detail_r）用 office / apartment，远处用简单的盒子 + 窗带。
    height_fn(dist) -> 楼层数的范围 (min, max)。avoid(x, y) 返回 True 的地方不放。
    """
    cx, cy = center[0], center[1]
    walls = [ta.weathered(f"City_{i}", c, streaks=0.3) for i, c in enumerate(
        [(0.85, 0.83, 0.78), (0.75, 0.72, 0.66), (0.8, 0.82, 0.84), (0.68, 0.6, 0.52), (0.6, 0.62, 0.66)])]
    glass = ta.glass_mat("City_Glass", (0.12, 0.2, 0.3), lit=lit * 2.5)
    placed = []
    for _ in range(count):
        ang = math.radians(rng.uniform(*ang_range))
        dist = r0 + (r1 - r0) * rng.random() ** 1.3
        x, y = cx + math.sin(ang) * dist, cy + math.cos(ang) * dist
        if avoid and avoid(x, y):
            continue
        fmin, fmax = height_fn(dist)
        floors = rng.randint(fmin, fmax)
        w, d = rng.uniform(12, 28), rng.uniform(12, 24)
        if any(abs(x - px) < (w + pw) / 2 and abs(y - py) < (d + pd) / 2 for px, py, pw, pd in placed):
            continue
        placed.append((x, y, w, d))
        yaw = math.degrees(math.atan2(x - cx, y - cy)) + 180 + rng.choice((-90, 0, 90, 0))
        yaw = round(yaw / 90) * 90 + rng.uniform(-3, 3)
        if dist < detail_r:
            if rng.random() < 0.5:
                tp.office(mb, (x, y, 0), yaw, rng, w=w, d=d, floors=floors, lit=lit)
            else:
                tp.apartment(mb, (x, y, 0), yaw, rng, w=w, d=d, floors=floors, lit=lit)
        else:
            h = 3.2 * floors + 1.0
            mb.box((x, y, h / 2), (w, d, h), rng.choice(walls))
            z = 2.2
            while z < h - 1.5:
                mb.box((x, y - d / 2 - 0.05, z), (w * 0.86, 0.1, 1.3), glass)
                mb.box((x - w / 2 - 0.05, y, z), (0.1, d * 0.86, 1.3), glass)
                z += 3.2
            if rng.random() < 0.4:
                mb.box((x + rng.uniform(-w / 4, w / 4), y + rng.uniform(-d / 4, d / 4), h + 0.8),
                       (rng.uniform(2, 5), rng.uniform(2, 4), 1.6), walls[0])
    return placed


def skyline(mb, rng, center, ang_mean, ang_sd, r0, r1, count, hmin=100, hmax=240, lit=0.0):
    """远处的超高层楼群（新宿方向）：盒子 + 横向窗带 + 屋顶机房 / 天线。"""
    cx, cy = center[0], center[1]
    towers = [ta.weathered(f"Tower_{i}", c, streaks=0.15) for i, c in enumerate(
        [(0.74, 0.77, 0.82), (0.64, 0.68, 0.74), (0.82, 0.82, 0.8), (0.55, 0.6, 0.68)])]
    tg = ta.glass_mat("Tower_Glass", (0.12, 0.22, 0.32), lit=lit * 3)
    for _ in range(count):
        ang = math.radians(rng.gauss(ang_mean, ang_sd))
        dist = rng.uniform(r0, r1)
        x, y = cx + math.sin(ang) * dist, cy + math.cos(ang) * dist
        bw = rng.uniform(32, 60)
        bh = rng.uniform(hmin, hmax)
        mb.box((x, y, bh / 2), (bw, bw * 0.8, bh), rng.choice(towers))
        nx, ny = -math.sin(ang), -math.cos(ang)            # 朝向中心的那一面
        z = 5.0
        while z < bh - 3:
            if abs(ny) > abs(nx):
                mb.box((x, y + math.copysign(bw * 0.4 + 0.1, ny), z), (bw - 2, 0.12, 1.8), tg)
            else:
                mb.box((x + math.copysign(bw / 2 + 0.1, nx), y, z), (0.12, bw * 0.8 - 2, 1.8), tg)
            z += 4.3
        mb.box((x, y, bh + 1.5), (bw * 0.5, bw * 0.3, 3.0), towers[0])
        if rng.random() < 0.4:
            mb.box((x, y, bh + 9), (0.8, 0.8, 14), towers[1])
