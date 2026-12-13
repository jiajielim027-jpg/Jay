"""
河川敷の夕暮れ · Riverbank at Dusk（新海诚风格的「经典镜头」，原创构图）
======================================================================
站在河堤（土手）顶上的小路，沿着河往前看：宽宽的河、河川敷的草地和棒球场的挡网，
前面有一座铁桁架桥，电车正在过桥；桥后面是送电塔和对岸的街区、远处的高楼，
夕阳压在桥的后面，河面上有一条金色的反光。近处是河堤的草和芒草。

要和 tokyo_alley.py、tokyo_props.py、tokyo_shot.py 放在同一个文件夹。
命令行：
  blender -b -P tokyo_riverbank.py -- --render out.png             # 黄昏（默认）
  blender -b -P tokyo_riverbank.py -- --day --render out.png       # 白天（也可以 --morning --night --rain --snow）
  blender -b -P tokyo_riverbank.py -- --preview --render out.png   # 快速预览
"""

import bpy
import math
import os
import random
import sys
from mathutils import Vector, Matrix

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
except NameError:
    pass
import importlib
import tokyo_shot as shot
importlib.reload(shot)
ta, tp, MB, Z = shot.ta, shot.tp, shot.MB, shot.Z

SEED = 55
RIVER = (-18.0, 62.0)          # 河的左右岸（x）
WATER_Z = 0.3
PLAIN_Z = 1.0                 # 河川敷
DIKE_Z = 7.5                  # 河堤顶
BRIDGE_Y = 120.0
DECK_Z = 10.5
CAM = Vector((-45.2, 0.0, DIKE_Z + 1.55))


def dike_profile(x):
    """左岸的地面高度（x 方向的剖面）：街区 → 外坡 → 堤顶小路 → 内坡 → 河川敷 → 护岸 → 河。"""
    pts = [(-200, 0.0), (-60, 0.0), (-48.5, DIKE_Z), (-42.5, DIKE_Z), (-29, PLAIN_Z), (RIVER[0] - 2.5, PLAIN_Z),
           (RIVER[0] + 0.5, WATER_Z - 0.6)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return pts[-1][1]


def water_material(name="River_Water", tint=(0.03, 0.08, 0.13)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = 0.025
    ta.set_in(b, ("Specular IOR Level", "Specular"), 0.7)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.25, 0.04, 1.0)        # 波纹横向拉长（河水往下游流）
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 4.0
    l.new(mp.outputs[0], nz.inputs["Vector"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.05
    l.new(nz.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*tint, 1)
    return m


def susuki(fol, base, rng, height=1.5, count=18, autumn=True):
    """芒草（すすき）：细长叶子一丛，顶上是浅金色的穗（逆光时会发亮）。"""
    b = Vector(base)
    leaf = (0.32, 0.42, 0.14) if autumn else (0.2, 0.45, 0.12)
    fol.blades(b, count, height * 0.75, leaf, width=0.025, spread=0.5, lean=0.6)
    plume = (0.95, 0.82, 0.55) if autumn else (0.75, 0.75, 0.55)
    for _ in range(max(2, count // 4)):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.15, 0.45)
        tip = b + Vector((math.cos(a) * lean, math.sin(a) * lean, 0)) * height + Z * height * rng.uniform(0.8, 1.05)
        fol.blades(tip - Z * 0.25, 6, 0.32, plume, width=0.03, spread=0.12, lean=0.9, shade=0.1)


def build(mode):
    P = shot.begin(mode)
    if P.get("beams"):        # 光束少一点（阈值越高越少），不然水面的反光会被拉成一条白带
        ta.PRESETS[mode] = dict(ta.PRESETS[mode], beams=P["beams"] * 1.5)
    rng = random.Random(SEED)
    crng = random.Random(SEED + 300)
    frng = random.Random(SEED * 7919 + 13)
    night = P.get("night", False)
    LT = P["lights"]
    autumn = mode in ("DUSK", "MORNING")

    C_GROUND = ta.get_collection("01_Ground")
    C_RAIL = ta.get_collection("03_Railway")
    C_DET = ta.get_collection("04_Details")
    C_CITY = ta.get_collection("05_City")
    C_BG = ta.get_collection("06_Background")
    C_WIRE = ta.get_collection("05_Poles_Wires")

    fol = tp.Foliage("Foliage", frng)
    fol_far = tp.Foliage("Foliage_Far", frng)
    fol.set_lod(CAM, 7.0)
    fol_far.set_lod(CAM, 7.0)
    if P.get("precip") == "snow":
        fol.snow = fol_far.snow = 0.8

    # ================= 地形：两岸的河堤 + 河川敷 =================
    g = MB("Terrain")
    grass = tp.mat("Dike_Grass", (0.1, 0.15, 0.06) if not autumn else (0.3, 0.34, 0.1), 0.95)
    grass2 = tp.mat("Plain_Grass", (0.12, 0.17, 0.07) if not autumn else (0.32, 0.35, 0.12), 0.95)
    path = ta.asphalt_material(P.get("wet", 0.0))
    revet = ta.weathered("Revetment", (0.55, 0.55, 0.52), tiles=(1.0, 0.5, True), streaks=0.3)
    xs = [-200, -60, -48.5, -42.5, -29, RIVER[0] - 2.5, RIVER[0] + 0.5]
    Y0, Y1 = -60.0, 1400.0
    for (xa, xb) in zip(xs, xs[1:]):
        za, zb = dike_profile(xa), dike_profile(xb)
        m = path if (xa, xb) == (-48.5, -42.5) else (revet if xa == RIVER[0] - 2.5 else (grass2 if xa == -29 else grass))
        o = g.mark()
        g.v += [(xa, Y0, za), (xb, Y0, zb), (xb, Y1, zb), (xa, Y1, za)]
        g.f.append((o, o + 1, o + 2, o + 3)); g.fm.append(g._mi(m))
    # 右岸（镜像）
    for (xa, xb) in zip(xs, xs[1:]):
        za, zb = dike_profile(xa), dike_profile(xb)
        ra, rb = RIVER[1] + (RIVER[0] - xa) + 0.0, RIVER[1] + (RIVER[0] - xb)
        m = path if (xa, xb) == (-48.5, -42.5) else (revet if xa == RIVER[0] - 2.5 else (grass2 if xa == -29 else grass))
        o = g.mark()
        g.v += [(rb, Y0, zb), (ra, Y0, za), (ra, Y1, za), (rb, Y1, zb)]
        g.f.append((o, o + 1, o + 2, o + 3)); g.fm.append(g._mi(m))
    # 堤顶小路的白线
    g.box((-42.9, (Y0 + Y1) / 2, DIKE_Z + 0.005), (0.12, Y1 - Y0, 0.01), tp.mat("Path_Line", (0.9, 0.9, 0.85), 0.5))
    # 河川敷的小路（土路）
    g.box((-25.5, (Y0 + Y1) / 2, PLAIN_Z + 0.01), (2.0, Y1 - Y0, 0.02), tp.mat("Dirt_Path", (0.55, 0.48, 0.38), 1.0))
    # 棒球场（土的内野）
    g.sphere((RIVER[1] + 16.0, 57.0, PLAIN_Z - 0.05), 11.0, tp.mat("Infield_Dirt", (0.62, 0.48, 0.35), 1.0), seg=24, rings=4,
             scale=(1.0, 1.0, 0.006))
    g.build(C_GROUND)

    # 河
    w = MB("River")
    w.box(((RIVER[0] + RIVER[1]) / 2, (Y0 + Y1) / 2, WATER_Z - 0.05), (RIVER[1] - RIVER[0] + 2, Y1 - Y0, 0.1),
          water_material())
    w_ob = w.build(C_GROUND)
    w_ob.pass_index = 2                 # 水面：不描边、不糊（倒影要清楚）

    # ================= 铁桥 + 电车 =================
    rl = MB("Bridge")
    concrete = ta.weathered("Pier_Concrete", (0.62, 0.61, 0.58), streaks=0.4)
    steel = tp.mat("Truss_Steel", (0.42, 0.3, 0.26) if mode != "DAY" else (0.35, 0.42, 0.5), 0.5, 0.4)
    gx = [-140.0, -110, -85, -60, -40, -20, RIVER[0] - 5, (RIVER[0] + RIVER[1]) / 2, RIVER[1] + 5, 105, 125, 150,
          175, 230]
    for x in gx:                                                  # 桥墩（椭圆形）
        zb = WATER_Z - 1 if RIVER[0] - 6 < x < RIVER[1] + 6 else 0.0
        rl.sphere((x, BRIDGE_Y, zb), 1.0, concrete, seg=12, rings=3, scale=(1.4, 3.2, 0.0001))
        rl.cyl((x, BRIDGE_Y, zb), 1.2, DECK_Z - 0.6 - zb, concrete, seg=12)
        rl.box((x, BRIDGE_Y, DECK_Z - 0.7), (2.4, 6.5, 0.6), concrete)
    for xa, xb in zip(gx, gx[1:]):
        if xa >= RIVER[0] - 6 and xb <= RIVER[1] + 6:
            tp.truss_span(rl, xa, xb, BRIDGE_Y, DECK_Z - 0.4, height=7.0, width=5.6, mat_=steel)
        else:
            rl.box(((xa + xb) / 2, BRIDGE_Y, DECK_Z - 0.9), (xb - xa, 5.0, 1.4), steel)   # 钢板梁
            rl.box(((xa + xb) / 2, BRIDGE_Y, DECK_Z - 0.15), (xb - xa, 5.4, 0.3), concrete)
    t0 = rl.mark()
    tp.track(rl, 0.0, -150, 240, crng)
    rl.transform(t0, Matrix.Translation((0, BRIDGE_Y, DECK_Z)))
    rl_ob = rl.build(C_RAIL, bevel=0.0)
    tr = MB("Train")
    for k in range(7):                                            # 电车从右往左过桥
        tp.train_car(tr, (-8 + k * 20.6, BRIDGE_Y, DECK_Z + 0.36), crng, livery="orange",
                     cab="front" if k == 0 else None, pantograph=(k % 2 == 1), lit=night or LT > 0.5)
    tr.build(C_RAIL, bevel=0.02)

    # ================= 河川敷：棒球场挡网、送电塔 =================
    dt = MB("Details")
    tp.backstop(dt, (RIVER[1] + 14.0, 46.0, PLAIN_Z), (-0.3, 1, 0), crng, width=13.0, height=7.0)
    # 送电塔：在桥的后面，电线跨过河
    pyl = MB("Pylons")
    wr = tp.Wires("Power_Lines", 0.04)
    tow = [(-25.0, 210.0), (RIVER[1] + 30.0, 235.0), (190.0, 265.0)]
    prev = None
    for (x, y) in tow:
        pts = tp.pylon(pyl, (x, y, PLAIN_Z if x < 120 else 0.0), height=52.0)
        if prev:
            for (pa, pb), (qa, qb) in zip(prev, pts):
                wr.add(pa, qa, 4.0, 32)
                wr.add(pb, qb, 4.0, 32)
        prev = pts
    # 往左边延伸出画面
    for (pa, pb) in tp.pylon(MB("tmp"), (-25.0, 210.0, PLAIN_Z), height=52.0):
        wr.add(pa, pa + Vector((-260, -40, -10)), 5.0, 32)
        wr.add(pb, pb + Vector((-260, -40, -10)), 5.0, 32)
    pyl.build(C_WIRE)
    wr.build(C_WIRE)
    # 堤顶小路边：一辆自行车、一根车止め（桩）、一个「川で遊ぶな」的小牌子
    tp.mamachari(dt, (-47.6, 6.0, DIKE_Z), 172, crng)
    bol = tp.mat("Bollard", (0.9, 0.9, 0.88), 0.5)
    dt.cyl((-45.5, 11.0, DIKE_Z), 0.08, 0.85, bol, seg=10)
    dt.box((-45.5, 11.0, DIKE_Z + 0.55), (0.17, 0.17, 0.12), tp.mat("Bollard_Band", (0.85, 0.2, 0.1), 0.5))
    dt.cyl((-48.0, 16.0, DIKE_Z), 0.03, 1.4, tp.mat("Sign_Pole", (0.6, 0.62, 0.62), 0.4, 0.6), seg=6)
    dt.box((-48.0, 15.98, DIKE_Z + 1.25), (0.5, 0.03, 0.65), tp.mat("Notice_White", (0.95, 0.95, 0.92), 0.5))
    dt.build(C_DET, bevel=0.01)
    ta.text(ta.get_collection("04_Signs"), "川で\n遊ばない", (-48.0, 15.96, DIKE_Z + 1.25), (math.radians(90), 0, 0),
            0.13, ta.plain("Notice_Ink", (0.75, 0.08, 0.08), 0.5), 0.002)

    # ================= 植物 =================
    # 河堤内坡的芒草（近处，做前景框），河川敷的草丛，河边的芦苇
    for k in range(90):
        x = frng.uniform(-44.0, -36.0)
        y = frng.uniform(-6.0, 60.0)
        d = (Vector((x, y)) - CAM.xy).length
        if d < 2.5:
            continue
        susuki(fol, (x, y, dike_profile(x) - 0.05), frng, height=frng.uniform(1.1, 1.8) * (1.0 if d < 25 else 0.8),
               count=14 if d < 25 else 8, autumn=autumn)
    # 前景：左下角一大丛
    for k in range(4):
        susuki(fol, (-44.6 + frng.uniform(-0.3, 0.3), 3.0 + k * 0.6, DIKE_Z - 0.3), frng, height=1.9, count=22,
               autumn=autumn)
    for k in range(260):                                          # 河边的芦苇（一长条）
        y = frng.uniform(-20.0, 420.0)
        x = RIVER[0] - frng.uniform(0.5, 3.0)
        fol.blades((x, y, PLAIN_Z - 0.2), 10, frng.uniform(1.2, 2.0), (0.35, 0.42, 0.15) if autumn else (0.2, 0.42, 0.12),
                   width=0.03, spread=1.2, lean=0.4)
    for k in range(60):                                           # 河川敷的灌木丛（两岸）
        y = frng.uniform(10.0, 600.0)
        x = frng.uniform(-28.0, RIVER[0] - 3.0) if k % 2 else frng.uniform(RIVER[1] + 3.0, RIVER[1] + 32.0)
        if abs(y - 57) < 16 and abs(x - RIVER[1] - 16) < 14:
            continue
        (fol if y < 150 else fol_far).clump((x, y, PLAIN_Z + 0.4), frng.uniform(0.6, 1.4),
                                            tp.GREENS[frng.choice(("leaf", "fresh", "deep"))], density=0.5,
                                            aniso=(1, 1, 0.6))
    trs = MB("Trees")
    for k in range(14):                                           # 河川敷的几棵树（柳、榉）
        y = frng.uniform(120.0, 700.0)
        x = frng.uniform(-28.0, RIVER[0] - 4.0) if frng.random() < 0.6 else frng.uniform(RIVER[1] + 3, RIVER[1] + 20)
        tp.tree(trs, fol_far, (x, y, PLAIN_Z), frng, height=frng.uniform(7, 11), crown=frng.uniform(2.5, 3.5),
                kind="zelkova", detail=0.4)
    trs.build(C_DET)

    # ================= 两岸的街区 + 远处的高楼 =================
    city = MB("City")
    def avoid_l(x, y):
        return x > -64
    def avoid_r(x, y):
        return x < RIVER[1] + 64
    shot.scatter_city(city, crng, (CAM.x, CAM.y), (-150, -28), 60, 500, 500, lambda d: (1, 3) if d < 150 else (2, 6),
                      lit=P["lit_windows"] * 0.6, avoid=avoid_l, detail_r=0)
    shot.scatter_city(city, crng, (CAM.x, CAM.y), (12, 60), 150, 1100, 700, lambda d: (2, 5) if d < 400 else (3, 10),
                      lit=P["lit_windows"] * 0.6, avoid=avoid_r, detail_r=0)
    city_ob = city.build(C_CITY)
    shot.no_shadow(city_ob)
    bg = MB("Skyline")
    shot.skyline(bg, crng, (CAM.x, CAM.y), 18, 7, 1500, 2100, 20, hmin=110, hmax=250, lit=P["lit_windows"])
    mtn = tp.mat("Far_Mountains", (0.45, 0.55, 0.72), 1.0)
    for i in range(10):
        ang = math.radians(-30 + i * 9 + crng.uniform(-3, 3))
        bg.sphere((CAM.x + math.sin(ang) * 6000, CAM.y + math.cos(ang) * 6000, 0), 900, mtn, seg=12, rings=6,
                  scale=(1.0, 1.0, crng.uniform(120, 260) / 900))
    bg.box((0, 3000, -0.2), (8000, 6000, 0.1), tp.mat("Far_Ground", (0.35, 0.36, 0.34), 0.9))
    shot.no_shadow(bg.build(C_BG))

    shot.finish_foliage(fol, fol_far, far_names=("Foliage_Far",))
    shot.precip(P, (-50, -30), (-2.0, 40.0), zr=(0.0, 18.0))

    # ================= 太阳、天空、相机 =================
    # 黄昏：夕阳在桥的后面偏右，河面上一条金色的反光，桁架和送电塔是剪影
    # 白天：太阳在左后方高处，顺光，河是很深的蓝
    az = {"DUSK": 30.0, "MORNING": 40.0}.get(mode, -120.0)
    elev = {"DUSK": 4.5, "MORNING": 9.0, "DAY": 50.0}.get(mode)
    shot.sun_and_sky(P, mode, az=az, elev=elev)
    shot.mist(60.0, 3000.0)
    shot.camera(CAM, (CAM.x + 115.0, 250.0, DIKE_Z + 28.0), lens=24.0)


if __name__ == "__main__":
    shot.main(build, "DUSK", "tokyo_riverbank")
