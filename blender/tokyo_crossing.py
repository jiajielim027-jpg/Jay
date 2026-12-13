"""
踏切 · Railroad Crossing（新海诚风格的「经典镜头」，原创构图）
==============================================================
住宅区的小路通向一个平交道：栏杆放下、红灯交替闪烁、电车正好开过。
两边是独栋住宅、ブロック塀、院子里的树、电线杆和电线，铁轨边长满杂草，
远处是新宿方向的高楼和大积云。

要和 tokyo_alley.py、tokyo_props.py 放在同一个文件夹（共用天空、材质、后期、物件库）。

命令行：
  blender -b -P tokyo_crossing.py -- --render out.png            # 白天
  blender -b -P tokyo_crossing.py -- --dusk --render out.png     # 黄昏（也可以 --morning --night --rain --snow）
  blender -b -P tokyo_crossing.py -- --preview --render out.png  # 快速预览
"""

import bpy
import math
import os
import random
import sys
from mathutils import Vector, Matrix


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

SEED = 5
TIME_OF_DAY = "DAY"
TRAIN = True               # 电车开过
TRACK_Y = (28.0, 32.0)     # 两条轨道的位置
ROAD_HALF = 3.0


def build(mode):
    P = dict(ta.PRESETS[mode])
    ta.clear_scene()
    rng = random.Random(SEED)
    ta.FONT = ta.find_font()

    C_GROUND = ta.get_collection("01_Ground")
    C_HOUSE = ta.get_collection("02_Houses")
    C_RAIL = ta.get_collection("03_Railway")
    C_WIRE = ta.get_collection("05_Poles_Wires")
    C_BG = ta.get_collection("06_Background")
    C_FX = ta.get_collection("07_Light")
    C_FOL = ta.get_collection("08_Foliage")

    # 叶子用自己的随机数：叶子数量会随距离变化，跟街道布局共用的话，改一点植物整条街都会变
    frng = random.Random(SEED * 7919 + 11)
    fol = tp.Foliage("Foliage", frng)
    fol_far = tp.Foliage("Foliage_Far", frng)
    CAM = Vector((0.9, 9.0, 1.35))
    fol.set_lod(CAM, 7.0)
    fol_far.set_lod(CAM, 7.0)
    if P.get("precip") == "snow":
        fol.snow = fol_far.snow = 0.8
    RH = ROAD_HALF
    T0, T1 = TRACK_Y
    night = P.get("night", False)
    LT = P["lights"]

    # ================= 地面 =================
    g = MB("Ground")
    asphalt = ta.asphalt_material(P.get("wet", 0.0))
    paint = ta.plain("RoadPaint", (0.9, 0.9, 0.86), 0.5)
    g.box((0, 40, -0.05), (2 * RH, 120, 0.1), asphalt)
    for sx in (-1, 1):
        g.box((sx * (RH - 0.25), 40, 0.003), (0.12, 120, 0.008), paint)     # 路边白线
        g.box((sx * (RH + 6), 40, -0.06), (12, 120, 0.1), ta.weathered("Lot_Ground", (0.5, 0.48, 0.44), streaks=0.1))
    g.box((0, T0 - 4.5, 0.003), (2 * RH - 0.6, 0.45, 0.008), paint)          # 停止线
    g.box((0, T1 + 4.5, 0.003), (2 * RH - 0.6, 0.45, 0.008), paint)
    g.build(C_GROUND)
    t1 = ta.text(C_GROUND, "止まれ", (-RH / 2, T0 - 7.0, 0.012), (0, 0, 0), 1.3, paint, 0.0)
    t1.scale = (0.9, 2.6, 1)
    t1.pass_index = 0

    # ================= 铁路 =================
    rl = MB("Railway")
    for ty in TRACK_Y:
        tp.track(rl, ty, -160, 160, rng, road=(-RH - 0.2, RH + 0.2))
    # 两条轨道之间、轨道外侧的碎石地
    rl.box((0, (T0 + T1) / 2, 0.05), (320, T1 - T0 + 6, 0.1), tp.mat("Track_Ground", (0.46, 0.44, 0.4), 1.0))
    # 铁轨边的栅栏（路口留空）
    fence = tp.mat("Fence_Green", (0.25, 0.38, 0.3), 0.6, 0.3)
    for fy in (T0 - 2.6, T1 + 2.6):
        for xa, xb in ((-160, -RH - 1.2), (RH + 1.2, 160)):
            rl.box(((xa + xb) / 2, fy, 0.6), (xb - xa, 0.04, 0.05), fence)
            rl.box(((xa + xb) / 2, fy, 1.15), (xb - xa, 0.04, 0.05), fence)
            x = xa
            while x < xb:
                rl.box((x, fy, 0.6), (0.06, 0.06, 1.2), fence)
                x += 2.0
            wa, wb = max(xa, -45), min(xb, 45)            # 杂草只长在看得到的范围
            tp.weeds(fol, (wa, fy + 0.3, 0.1), (wb, fy + 0.3, 0.1), rng, density=1.2, height=0.5)
            tp.weeds(fol, (wa, fy - 0.3, 0.1), (wb, fy - 0.3, 0.1), rng, density=1.0, height=0.4)
    # 踏切警报机 + 遮断机（近处左边一台、远处右边一台）
    tp.crossing_signal(rl, (-RH - 0.6, T0 - 2.3, 0), (0, -1, 0), rng, gate_len=2 * RH + 0.4, lit_left=True)
    tp.crossing_signal(rl, (RH + 0.6, T1 + 2.3, 0), (0, 1, 0), rng, gate_len=2 * RH + 0.4, lit_left=False)
    tp.crossing_signal(rl, (RH + 0.6, T0 - 2.3, 0), (0, -1, 0), rng, gate_len=0, lit_left=True)
    # 电车线杆
    wires = tp.Wires("Catenary", 0.008)
    cx = [-102, -72, -42, -12, 18, 48, 78, 108]
    for x in cx:
        tp.catenary_pole(rl, (x, T0 - 2.0, 0), (T1 - T0) + 4.0, rng)
    for ty in TRACK_Y:
        for xa, xb in zip(cx, cx[1:]):
            wires.add((xa, ty, 7.0), (xb, ty, 7.0), 0.5)          # 吊架线
            wires.add((xa, ty, 6.3), (xb, ty, 6.3), 0.03)         # 接触线（几乎是直的）
    for xa, xb in zip(cx, cx[1:]):
        wires.add((xa, T0 - 2.0, 7.9), (xb, T0 - 2.0, 7.9), 0.9)  # 馈电线
        wires.add((xa, T1 + 2.0, 7.9), (xb, T1 + 2.0, 7.9), 0.9)
    wires.build(C_WIRE)
    rl.build(C_RAIL, bevel=0.005)

    # 电车（远处那条轨道，从右往左开）
    if TRAIN:
        tr = MB("Train")
        x = -14.0
        for k in range(5):
            tp.train_car(tr, (x + k * 20.6, T1, 0.36), rng, livery="sky",
                         cab="front" if k == 0 else None, pantograph=(k % 2 == 1), lit=night or LT > 0.5)
        tr.build(C_RAIL, bevel=0.02)

    # ================= 住宅 =================
    hs = MB("Houses")
    blks = [ta.weathered("Block_Wall", (0.6, 0.59, 0.56), tiles=(0.39, 0.19, True), streaks=0.45),
            ta.weathered("Block_Wall_Dark", (0.5, 0.49, 0.46), tiles=(0.39, 0.19, True), streaks=0.5)]

    def lot(side, y0, y1):
        """一块地：ブロック塀 + 院子 + 房子 + 院子里的树 / 盆栽 / 车。"""
        f = Vector((-side, 0, 0))                       # 房子面向道路
        wx = side * (RH + 0.15)
        setback = rng.uniform(2.5, 4.5)
        w = y1 - y0
        gate = rng.uniform(y0 + 1.0, y1 - 2.5)          # 大门开口
        for ya, yb in ((y0, gate), (gate + 1.4, y1)):
            if yb - ya > 0.3:
                tp.block_wall(hs, (wx, ya, 0), (wx, yb, 0), rng.uniform(1.1, 1.5), rng, material=rng.choice(blks))
        floors = 3 if rng.random() < 0.25 else 2
        hw, hd, hh = tp.house(hs, (wx + side * setback, (y0 + y1) / 2, 0), f, rng, w=w - 1.0, floors=floors)
        hero = y0 <= CAM.y + 6.0 <= y1                  # 镜头前的那块地：一定有树（设计过的前景，不靠随机）
        if rng.random() < 0.8 or hero:                  # 院子里的树，从墙后面探出来
            ty = rng.uniform(y0 + 1.0, y1 - 1.0)
            tx = rng.uniform(1.0, setback - 0.8)
            th, tcr = rng.uniform(4.0, 7.5), rng.uniform(1.4, 2.4)
            kind = rng.choice(("zelkova", "round", "round", "pine", "sakura" if rng.random() < 0.3 else "zelkova"))
            if hero:
                # 离镜头近一点、大一点；右边的树不能挡住远处的警报机
                ty = min(y1 - 1.0, max(y0 + 1.0, CAM.y + 5.0))
                th, tcr = max(th, 6.5), max(tcr, 2.3)
                kind = "pine" if side < 0 else "zelkova"
                if side < 0:                            # 左边：見越しの松，从墙里斜着探到路上，树干进画面
                    ty = min(y1 - 1.0, CAM.y + 6.5)
                    tx = 1.0
                    tp.tree(hs, fol, (wx + side * tx, ty, 0), rng, height=th, crown=tcr,
                            kind=kind, lean=(0.42, -0.12, 1))
                    kind = None
            if kind:
                tp.tree(hs, fol, (wx + side * tx, ty, 0), rng, height=th, crown=tcr, kind=kind)
        if rng.random() < 0.5:
            tp.hedge(fol, (wx + side * 0.5, y0 + 0.3, 0), (wx + side * 0.5, gate - 0.2, 0), 1.4, 0.7, rng)
        if rng.random() < 0.6:                          # 大门边的盆栽
            tp.pot_cluster(hs, fol, (wx - side * 0.05, gate + 1.5, 0), (0, 1, 0), (-side, 0, 0), rng, length=1.2, rows=1)
        if rng.random() < 0.3:
            tp.ivy_wall(fol, (wx - side * 0.1, y1 - 0.2, 0), (0, -1, 0), (-side, 0, 0), min(3.0, w - 2), 1.4, rng)
        if rng.random() < 0.35:
            tp.small_car(hs, (wx + side * 1.4, gate + 0.7, 0), 90 * side + rng.uniform(-3, 3), rng)
        tp.weeds(fol, (wx - side * 0.12, y0, 0), (wx - side * 0.12, y1, 0), rng, density=0.8)
        return hh

    for side in (-1, 1):
        y = -12.0
        while y < T0 - 4.0:
            w = rng.uniform(8.0, 11.0)
            if y + w > T0 - 3.5:
                w = T0 - 3.5 - y
                if w < 6.0:
                    break
            lot(side, y, y + w)
            y += w + 0.3
        y = T1 + 4.0
        while y < 90:
            w = rng.uniform(8.0, 11.0)
            lot(side, y, y + w)
            y += w + 0.3
    hs.build(C_HOUSE, bevel=0.02)

    # 中景：一些公寓、屋顶海
    bg = MB("Midground")
    walls = [ta.weathered(f"Mid_{i}", c, streaks=0.3) for i, c in enumerate(
        [(0.85, 0.83, 0.78), (0.75, 0.72, 0.66), (0.8, 0.82, 0.84), (0.68, 0.6, 0.52)])]
    glass_b = ta.glass_mat("Mid_Glass", (0.12, 0.2, 0.3))
    for i in range(90):
        bx = rng.choice((-1, 1)) * rng.uniform(16, 110)
        by = rng.uniform(-20, 170)
        if abs(by - (T0 + T1) / 2) < 6:
            continue
        bh = rng.uniform(5, 18) + (8 if abs(bx) > 50 else 0)
        s1, s2 = rng.uniform(7, 15), rng.uniform(7, 15)
        bg.box((bx, by, bh / 2), (s1, s2, bh), rng.choice(walls))
        z = 1.2
        while z < bh - 1.5:
            bg.box((bx - (s1 / 2 + 0.03) * (1 if bx > 0 else -1), by, z + 0.6), (0.06, s2 * 0.8, 1.1), glass_b)
            z += 2.9
    # 远景高楼（新宿方向）
    towers = [ta.weathered(f"Tower_{i}", c, streaks=0.15) for i, c in enumerate(
        [(0.72, 0.75, 0.80), (0.62, 0.66, 0.72), (0.80, 0.80, 0.78)])]
    tg = ta.glass_mat("Tower_Glass", (0.12, 0.22, 0.32))
    for i in range(12):
        bx = rng.uniform(-200, 200)
        by = rng.uniform(450, 700)
        bw = rng.uniform(22, 50); bh = rng.uniform(70, 210)
        bg.box((bx, by, bh / 2), (bw, bw * 0.8, bh), rng.choice(towers))
        z = 4.0
        while z < bh - 3:
            bg.box((bx, by - bw * 0.4 - 0.05, z), (bw - 1.5, 0.1, 1.6), tg)
            z += 3.8
    bg_ob = bg.build(C_BG)
    bg_ob.visible_shadow = False
    for i in range(14):                                   # 远处的树
        x = rng.choice((-1, 1)) * rng.uniform(14, 60)
        y = rng.uniform(40, 140)
        tp.tree(MB("tmp"), fol_far, (x, y, 0), rng, height=rng.uniform(7, 12), crown=rng.uniform(2.5, 4), kind="zelkova",
                detail=0.5)

    # ================= 电线杆 + 电线 =================
    pw = MB("Poles")
    wr = tp.Wires("Wires", 0.012)
    px = -RH - 0.35
    prev = None
    for py in (-6.0, 9.0, T0 - 6.0, T1 + 6.5, 50.0, 66.0, 82.0):
        pts = tp.utility_pole(pw, (px, py, 0), rng, arm_dir=(1, 0, 0), lamp=(py == 9.0 or py == 50.0))
        tp.stickers(pw, (px + 0.17, py - 0.12, 0.8), (0, 0.24, 0), (0, 0, 1.4), rng, count=rng.randint(2, 6))
        tp.weeds(fol, (px - 0.15, py - 0.3, 0), (px + 0.15, py + 0.3, 0), rng, density=4)
        if prev is not None:
            for a, b in zip(prev, pts):
                wr.add(a, b, rng.uniform(0.3, 0.7) * (1.6 if abs(py - prev[0].y) > 20 else 1.0))
        for _ in range(rng.randint(2, 3)):               # 引入线（到两边的房子）
            sx = rng.choice((-1, 1))
            wr.add(pts[rng.randrange(len(pts))], (sx * (RH + rng.uniform(3, 5)), py + rng.uniform(-6, 6),
                                                   rng.uniform(4.5, 6.0)), rng.uniform(0.2, 0.5), 16)
        prev = pts
    pw.build(C_WIRE)
    wr.build(C_WIRE)

    # 小物件：路边的自行车、反光镜、「踏切注意」牌
    st = MB("Street")
    tp.mamachari(st, (RH - 0.6, T0 - 6.0, 0), 175, rng)
    my = T0 - 13.0
    mg = MB("Mirror_Glass")
    tp.convex_mirror(st, mg, (RH - 0.25, my, 0), (-0.3, -1, 0), height=2.7, r=0.42)   # 凸面镜：朝向镜头和路口
    mob = mg.build(ta.get_collection("04_Details"), smooth=True)
    mob.pass_index = 2
    st.build(ta.get_collection("04_Details"), bevel=0.01)

    for ob in (fol.build(C_FOL), fol_far.build(C_FOL)):
        if ob:
            ob.pass_index = 1
    far = bpy.data.objects.get("Foliage_Far")
    if far:
        far.visible_shadow = False

    # 雨 / 雪
    if P.get("precip"):
        pr = MB("Precip")
        ta.precip_particles(pr, P["precip"], random.Random(SEED + 99), (-RH - 1.0, RH + 1.0), (-1.5, 40.0))
        pob = pr.build(C_FX)
        pob.visible_shadow = False
        pob.pass_index = 1

    # ================= 太阳、天空、相机 =================
    e, az = math.radians(P["sun_elev"]), math.radians(P["sun_az"] - 25)
    sun_dir = Vector((math.sin(az) * math.cos(e), math.cos(az) * math.cos(e), math.sin(e)))
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy, sd.color, sd.angle = P["sun_str"], P["sun_col"], math.radians(P.get("sun_angle", 6.0))
    so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    C_FX.objects.link(so)
    ta.build_sky(tuple(sun_dir), mode)
    ms = bpy.context.scene.world.mist_settings
    ms.start, ms.depth, ms.falloff = 8.0, 300.0, "QUADRATIC"
    if LT > 0.5:                                          # 路灯 + 警报灯的红光
        for (x, y) in ((px + 1.2, 9.0), (px + 1.2, 50.0)):
            ld = bpy.data.lights.new("StreetLamp", "POINT"); ld.energy = 150 * LT
            ld.color = (1.0, 0.8, 0.55)
            lo = bpy.data.objects.new("StreetLamp", ld); lo.location = (x, y, 5.2)
            C_FX.objects.link(lo)
    for (x, y) in ((-RH - 0.15, T0 - 2.1), (RH + 1.05, T1 + 2.5)):
        ld = bpy.data.lights.new("SignalGlow", "POINT"); ld.energy = 6 + 40 * LT
        ld.color = (1.0, 0.1, 0.05); ld.shadow_soft_size = 0.1
        lo = bpy.data.objects.new("SignalGlow", ld); lo.location = (x, y, 2.55)
        try:
            lo.visible_glossy = False           # 不要在电车车身上反射出一块红斑
        except AttributeError:
            pass
        C_FX.objects.link(lo)

    cd = bpy.data.cameras.new("Camera"); cd.lens = 24; cd.sensor_width = 36
    cam = bpy.data.objects.new("Camera", cd)
    cam.location = CAM
    target = Vector((-0.8, 40.0, 4.6))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


def main(argv):
    mode = TIME_OF_DAY
    for m in ta.MODES:
        if "--" + m.lower() in argv:
            mode = m
    if "--preview" in argv:
        ta.RES, ta.SAMPLES = (960, 540), 24
    build(mode)
    ta.setup_render("CYCLES", mode)
    if "--render" in argv:
        i = argv.index("--render")
        bpy.context.scene.render.filepath = argv[i + 1]
        bpy.ops.render.render(write_still=True)
        print("[tokyo_crossing] saved:", argv[i + 1])


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
