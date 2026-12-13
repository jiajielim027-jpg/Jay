"""
屋上 · Rooftop（新海诚风格的「经典镜头」，原创构图）
=====================================================
一栋 8 层公寓的屋顶：左前方是楼梯间（塔屋）和上面的水箱，地上是雨后的积水（倒映着天空），
空调外机、管子、晾着的床单，高高的铁丝网栏杆外面是低处的楼顶，远处是高楼群，
天空占画面的一大半，有很高的积雨云。

要和 tokyo_alley.py、tokyo_props.py、tokyo_shot.py 放在同一个文件夹。
命令行：
  blender -b -P tokyo_rooftop.py -- --render out.png             # 白天
  blender -b -P tokyo_rooftop.py -- --dusk --render out.png      # 黄昏（也可以 --morning --night --rain --snow）
  blender -b -P tokyo_rooftop.py -- --preview --render out.png   # 快速预览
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

SEED = 44
R = 24.0                      # 屋顶高度（8 层）
RX, RY = 15.0, 11.0           # 屋顶半宽 / 半深
CAM = Vector((1.2, -9.0, R + 1.5))


def fence(mb, p0, p1, mat_, h=2.0, post=2.0, bar=0.11):
    """屋顶的高栏杆：柱子 + 上中下横杆 + 细竖条（远看像铁丝网）。"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    t = d.normalized()
    n = int(L / bar)
    for k in range(n + 1):
        p = p0 + t * (k * bar)
        mb.box(tuple(p + Z * h / 2), (0.018 if abs(t.x) > 0.5 else 0.018, 0.018, h), mat_)
    k = 0.0
    while k <= L + 0.01:
        p = p0 + t * k
        mb.box(tuple(p + Z * (h / 2 + 0.05)), (0.07, 0.07, h + 0.1), mat_)
        k += post
    for zz in (0.08, h * 0.55, h):
        mb.tube(p0 + Z * zz, p1 + Z * zz, 0.03, 0.03, mat_, seg=6)


def sheet_mat(name, color):
    """晾的布：漫反射 + 透光（逆光时会发亮，新海诚画里的白床单常常是这样）。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.85
    tr = n.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (color[0] * 0.9, color[1] * 0.85, color[2] * 0.75, 1)
    mix = n.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.35
    out = n.get("Material Output")
    l.new(b.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*color, 1)
    return m


def build(mode):
    P = shot.begin(mode)
    if P.get("beams"):
        ta.PRESETS[mode] = dict(ta.PRESETS[mode], beams=P["beams"] * (1.6 if mode == "DAY" else 1.0))   # 阈值越高光束越少
    rng = random.Random(SEED)
    crng = random.Random(SEED + 300)          # 周围的城市
    frng = random.Random(SEED * 7919 + 9)     # 植物
    night = P.get("night", False)
    LT = P["lights"]
    wet = max(P.get("wet", 0.0), 0.0)

    C_ROOF = ta.get_collection("01_Roof")
    C_DET = ta.get_collection("04_Details")
    C_CITY = ta.get_collection("03_City")
    C_BG = ta.get_collection("06_Background")

    fol = tp.Foliage("Foliage", frng)
    fol.set_lod(CAM, 8.0)
    if P.get("precip") == "snow":
        fol.snow = 0.8

    # ================= 屋顶 =================
    rf = MB("Roof")
    floor = ta.weathered("Roof_Floor", (0.2, 0.3, 0.25), tiles=(1.2, 1.2, False), streaks=0.0)   # 绿色防水涂装
    concrete = ta.weathered("Roof_Concrete", (0.62, 0.61, 0.58), streaks=0.55)
    wall = ta.weathered("Apt_Wall_Main", (0.78, 0.74, 0.66), streaks=0.3)
    rf.box((0, 0, R / 2), (2 * RX + 0.6, 2 * RY + 0.6, R), wall)              # 楼本身
    rf.box((0, 0, R + 0.05), (2 * RX, 2 * RY, 0.1), floor)
    for s in (-1, 1):                                                        # 女儿墙
        rf.box((s * RX, 0, R + 0.4), (0.3, 2 * RY + 0.3, 0.8), concrete)
        rf.box((0, s * RY, R + 0.4), (2 * RX + 0.3, 0.3, 0.8), concrete)
    # 排水沟（沿着女儿墙内侧）
    gutter = tp.mat("Roof_Gutter", (0.35, 0.37, 0.36), 0.6)
    for s in (-1, 1):
        rf.box((s * (RX - 0.35), 0, R + 0.11), (0.4, 2 * RY - 0.6, 0.02), gutter)
        rf.box((0, s * (RY - 0.35), R + 0.11), (2 * RX - 0.6, 0.4, 0.02), gutter)
    rf.build(C_ROOF, bevel=0.01)

    # 积水：深色、很光滑的薄片（倒映天空和栏杆）。雨天更多更大
    pd = MB("Puddles")
    pm = ta.plain("Puddle", (0.04, 0.05, 0.07), 0.03, 0.0)
    ta.set_in(pm.node_tree.nodes.get("Principled BSDF"), ("Specular IOR Level", "Specular"), 1.0)
    prng = random.Random(SEED + 7)
    n_p = 10 if wet < 0.5 else 22
    for k in range(n_p):
        x = prng.uniform(-RX + 1.5, RX - 1.5)
        y = prng.uniform(-6.0, RY - 1.2)
        rx, ry = prng.uniform(0.8, 2.6) * (1.4 if wet > 0.5 else 1.0), prng.uniform(0.4, 1.4)
        o = pd.mark()
        nv = 22
        for i in range(nv):                      # 不规则的水洼轮廓（逆时针，法线朝上）
            a = 2 * math.pi * i / nv
            rr = 1.0 + 0.18 * math.sin(3 * a + k) + 0.1 * math.sin(5 * a + 2 * k)
            pd.v.append((x + math.cos(a) * rx * rr, y + math.sin(a) * ry * rr, R + 0.104))
        pd.f.append(tuple(o + i for i in range(nv))); pd.fm.append(pd._mi(pm))
    pd_ob = pd.build(C_ROOF)
    pd_ob.pass_index = 2                     # 不描边、不糊（倒影要清楚）

    # ================= 楼梯间（塔屋）+ 水箱 =================
    tw = MB("Tower_Room")
    tx0, tx1, ty0, ty1 = -9.0, -3.2, -1.0, 4.5
    th = 3.2
    tcx, tcy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    tw.box((tcx, tcy, R + th / 2), (tx1 - tx0, ty1 - ty0, th), wall)
    tw.box((tcx, tcy, R + th + 0.25), (tx1 - tx0 + 0.3, ty1 - ty0 + 0.3, 0.5), concrete)
    door = tp.mat("Steel_Door", (0.36, 0.46, 0.42), 0.45, 0.4)
    tw.box((tx1 + 0.03, ty0 + 1.4, R + 1.05), (0.06, 0.95, 2.05), door)                  # 铁门（朝镜头这边）
    tw.box((tx1 + 0.07, ty0 + 1.75, R + 1.0), (0.04, 0.05, 0.18), tp.mat("Steel", (0.6, 0.6, 0.62), 0.3, 0.9))
    tw.box((tx1 + 0.25, ty0 + 1.4, R + 2.3), (0.5, 1.3, 0.08), concrete)                  # 门上的小雨棚
    lamp = tp.mat("Door_Lamp", (1.0, 0.88, 0.65), 0.4, emit=0.3 + 6 * LT)
    tw.box((tx1 + 0.08, ty0 + 2.3, R + 2.15), (0.12, 0.2, 0.25), lamp)
    tw.box((tx1 + 0.02, ty1 - 1.3, R + 2.0), (0.04, 1.0, 0.8), ta.glass_mat("Tower_Window", (0.1, 0.14, 0.2)))
    # 墙上的「関係者以外立入禁止」牌子
    tw.box((tx1 + 0.03, ty0 + 3.0, R + 1.6), (0.02, 0.7, 0.45), tp.mat("Notice_White", (0.95, 0.95, 0.92), 0.5))
    # 铁梯（塔屋侧面爬到上面）
    steel = tp.mat("Roof_Steel", (0.5, 0.52, 0.52), 0.4, 0.7)
    for s in (-0.25, 0.25):
        tw.box((tx1 + 0.12, ty1 - 0.4 + s, R + th / 2 + 0.6), (0.05, 0.05, th + 1.2), steel)
    for k in range(int((th + 1.0) / 0.3)):
        tw.box((tx1 + 0.12, ty1 - 0.4, R + 0.3 + k * 0.3), (0.04, 0.5, 0.04), steel)
    # 水箱（FRP 板拼起来的方箱 + 钢架）
    tank = ta.weathered("Water_Tank_FRP", (0.82, 0.84, 0.8), tiles=(1.0, 1.0, False), streaks=0.3)
    tz = R + th + 0.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            tw.box((tcx + sx * 1.4, tcy + sy * 1.1, tz + 0.6), (0.12, 0.12, 1.2), steel)
    tw.box((tcx, tcy, tz + 1.25), (3.2, 2.6, 0.12), steel)
    tw.box((tcx, tcy, tz + 2.4), (3.0, 2.4, 2.2), tank)
    tw.box((tcx, tcy, tz + 3.55), (0.7, 0.7, 0.1), tank)
    # 避雷针 + 电视天线
    tw.cyl((tcx - 1.0, tcy + 0.8, tz + 3.5), 0.025, 3.0, steel, seg=6)
    ax, ay = tx0 + 1.0, ty1 - 0.5
    tw.cyl((ax, ay, R + th + 0.5), 0.03, 3.2, steel, seg=6)
    for k in range(6):
        tw.box((ax, ay, R + th + 2.4 + k * 0.22), (0.03, 1.4 - k * 0.15, 0.02), steel)
    tw.build(C_ROOF, bevel=0.01)

    # ================= 栏杆、空调、管子、晾衣 =================
    dt = MB("Roof_Details")
    green = tp.mat("Fence_Green", (0.25, 0.42, 0.34), 0.55, 0.3)
    fence(dt, (-RX + 0.1, RY - 0.1, R + 0.8), (RX - 0.1, RY - 0.1, R + 0.8), green, h=2.0)
    fence(dt, (RX - 0.1, -RY + 0.1, R + 0.8), (RX - 0.1, RY - 0.1, R + 0.8), green, h=2.0)
    fence(dt, (-RX + 0.1, -RY + 0.1, R + 0.8), (-RX + 0.1, RY - 0.1, R + 0.8), green, h=2.0)
    # 空调外机一排 + 冷媒管
    ac = tp.mat("AC_Unit_P", (0.82, 0.82, 0.78), 0.45)
    dark = tp.mat("Dark_Metal", (0.12, 0.12, 0.13), 0.4, 0.6)
    pipe = tp.mat("Pipe_Cream", (0.85, 0.82, 0.7), 0.5)
    for k in range(6):
        x = 5.8
        y = -2.5 + k * 1.25
        dt.box((x, y, R + 0.45), (0.75, 1.0, 0.7), ac)
        dt.cyl((x - 0.39, y, R + 0.45), 0.25, 0.01, dark, seg=14, axis="X")
        dt.box((x, y, R + 0.12), (0.9, 1.1, 0.06), concrete)                              # 底座
    dt.tube((6.0, -3.0, R + 0.95), (6.0, 4.6, R + 0.95), 0.07, 0.07, pipe, seg=8)
    dt.tube((6.0, 4.6, R + 0.95), (RX - 0.4, 4.6, R + 0.95), 0.07, 0.07, pipe, seg=8)
    dt.tube((6.0, -3.0, R + 0.95), (6.0, -3.0, R + 0.2), 0.07, 0.07, pipe, seg=8)
    # 卫星天线
    dish = tp.mat("Dish_White", (0.92, 0.92, 0.9), 0.4)
    dt.cyl((7.2, 5.6, R + 0.1), 0.04, 0.9, steel, seg=6)
    o = dt.mark()
    dt.sphere((0, 0, 0), 0.45, dish, seg=14, rings=6, scale=(1, 0.25, 1))
    dt.transform(o, Matrix.Translation((7.2, 5.5, R + 1.15)) @ Matrix.Rotation(math.radians(30), 4, "X") @
                 Matrix.Rotation(math.radians(-35), 4, "Z"))
    # 地上的管子（架在小支座上，跑过屋顶）
    for y in (-0.6, -0.3):
        dt.tube((tx1 + 0.2, y, R + 0.35), (RX - 2.0, y, R + 0.35), 0.06, 0.06, tp.mat("Pipe_Grey", (0.6, 0.62, 0.6), 0.5), seg=8)
    x = tx1 + 0.6
    while x < RX - 2.0:
        dt.box((x, -0.45, R + 0.2), (0.12, 0.6, 0.2), concrete)
        x += 2.0
    # 晾衣杆 + 床单（被风吹得微微鼓起来）
    lx0, lx1, ly = -1.5, 5.0, 5.5
    for x in (lx0, lx1):
        dt.cyl((x, ly, R + 0.1), 0.035, 1.9, steel, seg=8)
        dt.box((x, ly, R + 0.15), (0.4, 0.4, 0.1), concrete)
    dt.tube((lx0, ly, R + 1.85), (lx1, ly, R + 1.85), 0.025, 0.025, steel, seg=6)
    sheet_cols = [(0.97, 0.97, 0.95), (0.98, 0.95, 0.88), (0.75, 0.85, 0.95), (0.97, 0.97, 0.95)]
    x = lx0 + 0.2
    srng = random.Random(SEED + 17)
    for k, c in enumerate(sheet_cols):
        w = srng.uniform(1.1, 1.5)
        m = sheet_mat(f"Sheet_{k}", c)
        n = 10
        o = dt.mark()
        drop = [srng.uniform(1.15, 1.35) for _ in range(n + 1)]
        ph = srng.uniform(0, 6)
        for i in range(n + 1):                                   # 被风吹鼓的布：一片有皱褶的曲面
            u = i / n
            bulge = math.sin(u * math.pi) * 0.22 + 0.05 * math.sin(u * 13 + ph)
            for j in range(5):
                v = j / 4
                dt.v.append((x + u * w + 0.06 * v * math.sin(ph + u * 4), ly + bulge * (0.3 + v) + v * 0.18,
                             R + 1.85 - v * drop[i]))
        mi = dt._mi(m)
        for i in range(n):
            for j in range(4):
                a0 = o + i * 5 + j
                dt.f.append((a0, a0 + 5, a0 + 6, a0 + 1)); dt.fm.append(mi)
        for i in range(n):                                       # 夹子
            pass
        x += w + 0.12
    # 一把旧椅子 + 塑料桶 + 几个盆栽（住户偷偷在屋顶种菜）
    chair = tp.mat("Chair_Blue", (0.2, 0.4, 0.65), 0.5)
    cx, cy = 4.5, -4.0
    dt.box((cx, cy, R + 0.55), (0.45, 0.45, 0.05), chair)
    dt.box((cx, cy + 0.22, R + 0.8), (0.45, 0.05, 0.5), chair)
    for sx in (-0.2, 0.2):
        for sy in (-0.2, 0.2):
            dt.box((cx + sx, cy + sy, R + 0.33), (0.03, 0.03, 0.45), steel)
    dt.cyl((cx + 1.0, cy + 0.6, R + 0.1), 0.22, 0.45, tp.mat("Bucket_Red", (0.8, 0.2, 0.15), 0.5), seg=12, r2=0.26)
    for k in range(5):
        tp.potted_plant(dt, fol, (-1.2 + k * 0.7 + frng.uniform(-0.1, 0.1), RY - 1.0, R + 0.1), frng,
                        kind=frng.choice(("bush", "tall", "flower")), scale=1.1)
    # 地面的裂缝里长出的草，排水沟里的青苔
    for k in range(30):
        x = frng.uniform(-RX + 0.5, RX - 0.5)
        y = frng.choice((-RY + 0.45, RY - 0.45)) if frng.random() < 0.5 else frng.uniform(-RY + 1, RY - 1)
        fol.blades((x, y, R + 0.1), 6, 0.25, tp.GREENS["fresh"], spread=0.4)
    for k in range(14):
        s = frng.choice((-1, 1))
        fol.clump((s * (RX - 0.35) if frng.random() < 0.5 else frng.uniform(-RX + 1, RX - 1),
                   frng.uniform(-RY + 0.5, RY - 0.5) if frng.random() < 0.5 else RY - 0.35, R + 0.12),
                  frng.uniform(0.1, 0.22), tp.GREENS["ivy"], density=0.9, aniso=(1, 1, 0.35))
    dt.build(C_DET, bevel=0.005)

    # ================= 周围的城市 =================
    city = MB("City")
    def avoid(x, y):
        return abs(x) < RX + 8 and abs(y) < RY + 8
    def hfn(dist):
        if dist < 60:
            return (2, 6)
        if dist < 200:
            return (3, 9)
        return (4, 12)
    shot.scatter_city(city, crng, (0, 0), (-80, 80), 22, 650, 900, hfn, lit=P["lit_windows"] * 0.6, avoid=avoid,
                      detail_r=140)
    # 右前方一栋比较高的楼（画面右边的「墙」，让视线往左边的远景走）
    tp.office(city, (RX + 26, RY + 22, 0), -90, crng, w=26, d=20, floors=14, lit=P["lit_windows"] * 0.6,
              style="grid")
    city_ob = city.build(C_CITY, bevel=0.0)
    shot.no_shadow(city_ob)
    bg = MB("Skyline")
    shot.skyline(bg, crng, (0, 0), -28, 10, 1200, 1700, 22, hmin=120, hmax=260, lit=P["lit_windows"])
    # 地平线上的远山
    mtn = tp.mat("Far_Mountains", (0.45, 0.55, 0.72), 1.0)
    for i in range(9):
        ang = math.radians(-90 + i * 22 + crng.uniform(-6, 6))
        bg.sphere((math.sin(ang) * 5000, math.cos(ang) * 5000, 0), 800, mtn, seg=12, rings=6,
                  scale=(1.0, 1.0, crng.uniform(80, 180) / 800))
    shot.no_shadow(bg.build(C_BG))
    ground = MB("Ground")
    ground.box((0, 0, -0.1), (6000, 6000, 0.1), tp.mat("City_Ground", (0.4, 0.4, 0.4), 0.9))
    ground.build(C_BG)

    shot.finish_foliage(fol)
    shot.precip(P, (-8, 10), (-6.0, 30.0), zr=(R, R + 12))

    # ================= 太阳、天空、相机 =================
    # 白天：太阳在左后方（顺光：栏杆、床单被照亮，前方的天空是很深的蓝，积水倒映蓝天）
    # 黄昏：太阳在正前方低处，城市逆光，栏杆和床单的长影子一直拖到镜头前
    az = {"DUSK": -8.0, "MORNING": 30.0}.get(mode, -135.0)
    elev = {"DUSK": 6.0, "MORNING": 12.0, "DAY": 42.0}.get(mode)
    shot.sun_and_sky(P, mode, az=az, elev=elev)
    shot.mist(40.0, 2200.0)
    if LT > 0.5:
        shot.point_light("DoorLamp", (tx1 + 0.4, ty0 + 2.3, R + 2.0), 30 * LT, (1.0, 0.82, 0.6), radius=0.15)
    shot.camera(CAM, (-9.0, 60.0, R + 10.0), lens=22.0)


if __name__ == "__main__":
    shot.main(build, "DAY", "tokyo_rooftop")
