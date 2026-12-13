"""
神社の石段 · Shrine Stairs（新海诚风格的「经典镜头」，原创构图）
================================================================
山坡上的长石阶，站在中间的平台往上看：石阶通向山顶的朱色鸟居，鸟居后面是大积云。
石阶右边是长满杉树的山坡，左边是石垣（挡土墙）和玉垣栏杆，墙外是低处的住宅区「屋顶的海」，
更远是新宿方向的高楼群。

要和 tokyo_alley.py、tokyo_props.py、tokyo_shot.py 放在同一个文件夹。
命令行：
  blender -b -P tokyo_shrine.py -- --render out.png             # 白天
  blender -b -P tokyo_shrine.py -- --dusk --render out.png      # 黄昏（也可以 --morning --night --rain --snow）
  blender -b -P tokyo_shrine.py -- --preview --render out.png   # 快速预览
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

SEED = 21
H = 24.0                  # 山顶（神社）的高度
RISE, TREAD = 0.18, 0.34  # 石阶：每级高 18cm、深 34cm（约 28°）
STAIR_W = 3.2
LANDING = 3.0             # 中间的平台
CAM_H = 1.5               # 人眼高度
CAM_YAW = -24.0           # 相机往左转（左边看得到城市）
CAM_PITCH = 10.0          # 往上看


def stair_profile():
    """[(前缘 y, 这一级的顶面高度)]、平台 (y0, y1, z)、石阶顶端 y。石阶从 y=0、z=0 往 +Y 爬。"""
    n = int(round(H / RISE))
    half = int(n * 0.64)          # 平台在 2/3 高的地方（相机站在这里，能俯瞰屋顶，也能仰看鸟居）
    y = 0.0
    steps, landing = [], None
    for i in range(n):
        if i == half:
            landing = (y, y + LANDING, steps[-1][1])
            y += LANDING
        steps.append((y, (i + 1) * RISE))
        y += TREAD
    return steps, landing, y


def stair_z(y, steps):
    z = 0.0
    for sy, sz in steps:
        if sy <= y:
            z = sz
    return z


def smooth_z(y, steps, landing, y_top):
    """石阶的平滑高度（不分级）：用来做山坡、路缘。"""
    ly0, ly1, lz = landing
    if y <= 0:
        return 0.0
    if y < ly0:
        return lz * y / ly0
    if y <= ly1:
        return lz
    if y < y_top:
        return lz + (H - lz) * (y - ly1) / (y_top - ly1)
    return H


def hill_z(x, y, steps, landing, y_top):
    hw = STAIR_W / 2
    return smooth_z(y, steps, landing, y_top) + 0.2 + max(0.0, x - hw) * 0.22


def build(mode):
    P = shot.begin(mode)
    rng = random.Random(SEED)
    frng = random.Random(SEED * 7919 + 3)          # 植物
    trng = random.Random(SEED * 31 + 7)            # 远处的街区
    srng = random.Random(SEED + 5)                 # 石阶的小变化
    night = P.get("night", False)
    LT = P["lights"]

    C_GROUND = ta.get_collection("01_Ground")
    C_SHRINE = ta.get_collection("02_Shrine")
    C_TOWN = ta.get_collection("03_Town")
    C_BG = ta.get_collection("06_Background")
    C_WIRE = ta.get_collection("05_Poles_Wires")

    steps, (ly0, ly1, lz), y_top = stair_profile()
    hw = STAIR_W / 2
    cam = Vector((0.55, ly0 + 0.9, lz + CAM_H))
    yaw = math.radians(CAM_YAW)

    fol = tp.Foliage("Foliage", frng)
    fol_far = tp.Foliage("Foliage_Far", frng)
    fol.set_lod(cam, 9.0)
    fol_far.set_lod(cam, 9.0)
    if P.get("precip") == "snow":
        fol.snow = fol_far.snow = 0.8

    # ================= 石阶、石垣、山坡 =================
    g = MB("Stairs")
    stone = ta.weathered("Stair_Stone", (0.5, 0.49, 0.46), streaks=0.45)
    stone_d = ta.weathered("Stair_Stone_Dark", (0.4, 0.4, 0.38), streaks=0.5)
    ishigaki = ta.weathered("Ishigaki", (0.56, 0.55, 0.5), tiles=(0.7, 0.45, True), streaks=0.55)
    pave = ta.weathered("Shrine_Pave", (0.62, 0.6, 0.56), tiles=(0.9, 0.6, True), streaks=0.25)
    earth = tp.mat("Hill_Earth", (0.17, 0.21, 0.1), 0.95)
    gravel = tp.mat("Shrine_Gravel", (0.74, 0.72, 0.68), 1.0)
    for sy, sz in steps:
        g.box((srng.uniform(-0.02, 0.02), sy + TREAD / 2, sz - 0.25), (STAIR_W, TREAD + 0.01, 0.5),
              stone if srng.random() < 0.75 else stone_d)
        if srng.random() < 0.15:                                       # 缺角
            g.box((srng.uniform(-hw + 0.3, hw - 0.3), sy + 0.03, sz - 0.01), (srng.uniform(0.2, 0.5), 0.08, 0.04), stone_d)
    g.box((0, (ly0 + ly1) / 2, lz - 0.25), (STAIR_W, LANDING, 0.5), pave)                       # 平台
    # 右边的石头路缘：每一段石阶一整条斜的石块
    for ya, yb in ((0.0, ly0), (ly0, ly1), (ly1, y_top)):
        za, zb = smooth_z(ya, steps, (ly0, ly1, lz), y_top) + 0.3, smooth_z(yb, steps, (ly0, ly1, lz), y_top) + 0.3
        g.tube((hw + 0.2, ya, za - 0.15), (hw + 0.2, yb, zb - 0.15), 0.25, 0.25, stone_d, seg=4)
    # 右边的山坡：平滑的斜面（有一点起伏），越往右越高
    hrng = random.Random(SEED + 9)
    xs = [hw + 0.35 + k * 2.0 for k in range(16)]
    ys = [-12.0 + k * 1.5 for k in range(int((y_top + 20) / 1.5))]
    o = g.mark()
    for y in ys:
        for x in xs:
            z = smooth_z(y, steps, (ly0, ly1, lz), y_top) + 0.2 + (x - hw) * 0.22 + hrng.uniform(-0.15, 0.15)
            g.v.append((x, y, z))
    ei = g._mi(earth)
    nx = len(xs)
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a0 = o + j * nx + i
            g.f.append((a0, a0 + 1, a0 + nx + 1, a0 + nx)); g.fm.append(ei)
    # 左边的石垣：沿着石阶的斜面墙，一直到地面
    o = g.mark()
    prof = [(0.0, 0.0), (0.0, 0.3), (ly0, lz + 0.3), (ly1, lz + 0.3), (y_top, H + 0.3), (y_top, 0.0)]
    xa, xb = -hw - 0.7, -hw + 0.05
    for (y, z) in prof:
        g.v.append((xa, y, z))
    for (y, z) in prof:
        g.v.append((xb, y, z))
    mi = g._mi(ishigaki)
    n = len(prof)
    g.f.append(tuple(o + i for i in range(n))); g.fm.append(mi)
    g.f.append(tuple(o + n + i for i in reversed(range(n)))); g.fm.append(mi)
    for i in range(n):
        j = (i + 1) % n
        g.f.append((o + i, o + n + i, o + n + j, o + j)); g.fm.append(mi)
    # 玉垣（石柱 + 横梁的栏杆）沿着石垣顶
    y = 0.4
    prev = None
    while y < y_top:
        z = stair_z(y, steps) if not (ly0 <= y <= ly1) else lz
        top = Vector((-hw - 0.35, y, z + 1.0))
        g.box((-hw - 0.35, y, z + 0.5), (0.16, 0.16, 1.0), stone)
        g.box(tuple(top + Z * 0.05), (0.2, 0.2, 0.06), stone)
        if prev is not None:
            g.tube(prev - Z * 0.1, top - Z * 0.1, 0.05, 0.05, stone, seg=4)
            g.tube(prev - Z * 0.65, top - Z * 0.65, 0.04, 0.04, stone, seg=4)
        prev = top
        y += 1.3
    # 山顶：铺石参道 + 白砂利
    g.box((18.5, y_top + 30, H - 0.5), (53, 60, 1.0), gravel)
    g.box((-8.4, y_top + 30, H / 2), (0.8, 60, H + 0.3), ishigaki)                       # 山顶左边的石垣
    g.box(((-8.8 - hw - 0.7) / 2, y_top + 0.4, H / 2), (8.8 - hw - 0.7, 0.8, H + 0.3), ishigaki)
    g.box((0, y_top + 15, H + 0.02), (STAIR_W + 0.4, 30, 0.06), pave)
    # 山脚的街道（左边一大片）
    asphalt = ta.asphalt_material(P.get("wet", 0.0))
    g.box((-200, 300, -0.12), (400, 800, 0.1), tp.mat("Town_Ground", (0.42, 0.42, 0.4), 0.9))
    g.box((-6.5, 100, -0.05), (5.0, 260, 0.1), asphalt)
    g.build(C_GROUND, bevel=0.01)

    # 中间的扶手（不锈钢管 + 柱子）
    hr = MB("Handrail")
    steel = tp.mat("Handrail_Steel", (0.75, 0.76, 0.78), 0.25, 0.9)
    for ya, yb in ((0.2, ly0 - 0.1), (ly1 + 0.1, y_top - 0.2)):
        za, zb = stair_z(ya, steps), stair_z(yb, steps)
        hr.tube((0, ya, za + 0.85), (0, yb, zb + 0.85), 0.025, 0.025, steel, seg=8)
        y = ya + 0.1
        while y < yb:
            hr.cyl((0, y, stair_z(y, steps)), 0.022, 0.85, steel, seg=6)
            y += 2.4
    hr.build(C_SHRINE)

    # ================= 鸟居、注连绳、石灯笼、拜殿 =================
    sh = MB("Shrine")
    TY = y_top + 1.5
    a, b = tp.torii(sh, (0, TY, H), (0, -1, 0), rng, height=6.0, span=4.6)
    tp.shimenawa(sh, a + Vector((0.25, 0, -0.4)), b + Vector((-0.25, 0, -0.4)), rng, sag=0.35, r=0.09)
    for s in (-1, 1):
        tp.stone_lantern(sh, (s * 3.2, TY + 3.0, H), rng, h=2.1)
    # 远处的拜殿（铜板屋顶，绿青色）
    copper = tp.mat("Copper_Roof", (0.32, 0.56, 0.5), 0.5, 0.3)
    wood = tp.mat("Shrine_Wood", (0.45, 0.3, 0.18), 0.7)
    hy = TY + 18.0
    sh.box((0, hy, H + 2.2), (10.0, 7.0, 4.4), wood)
    tp.bent_beam(sh, -7.0, 7.0, hy - 3.4, H + 4.6, 1.6, 0.25, 0.7, copper)
    o = sh.mark()
    sh.v += [(-7, hy - 4.5, H + 4.4), (7, hy - 4.5, H + 4.4), (7, hy + 4.5, H + 4.4), (-7, hy + 4.5, H + 4.4),
             (-6, hy, H + 7.8), (6, hy, H + 7.8)]
    ci = sh._mi(copper)
    for fc in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)):
        sh.f.append(tuple(o + i for i in fc)); sh.fm.append(ci)
    sh.build(C_SHRINE, bevel=0.01)

    # ================= 树（右边山坡的杉树林 + 山顶的树 + 左下方探上来的树） =================
    tr = MB("Trees")
    # 设计过的前景：右边近处一棵大杉树（压住右边），左上角一棵从下面长上来的大榉树
    tp.cedar(tr, fol, (hw + 2.4, cam.y + 3.0, hill_z(hw + 2.4, cam.y + 3.0, steps, (ly0, ly1, lz), y_top) - 0.2),
             random.Random(SEED + 12),
             height=22.0, crown=2.5)
    tp.tree(tr, fol, (-hw - 3.5, cam.y - 4.5, 0), random.Random(SEED + 11), height=22.0, crown=4.4,
            kind="zelkova", lean=(0.1, 0.2, 1))
    for k in range(70):                      # 右边山坡
        y = rng.uniform(-6.0, y_top + 4.0)
        x = rng.uniform(hw + 1.6, hw + 24.0)
        zz = hill_z(x, y, steps, (ly0, ly1, lz), y_top) - 0.2
        if (Vector((x, y, zz)) - cam).length < 4.0:
            continue
        if rng.random() < 0.6:
            tp.cedar(tr, fol, (x, y, zz), rng, height=rng.uniform(14, 22), crown=rng.uniform(1.8, 2.6), detail=0.7)
        else:
            tp.tree(tr, fol, (x, y, zz), rng, height=rng.uniform(7, 11), crown=rng.uniform(2.4, 3.6),
                    kind=rng.choice(("zelkova", "round", "sakura" if mode != "SNOW" else "round")), detail=0.7)
    for k in range(22):                      # 山顶（鸟居两边和后面），鸟居正上方留空
        x = rng.choice((-1, 1)) * rng.uniform(6.0, 30.0)
        y = rng.uniform(TY + 2.0, TY + 40.0)
        if x < 0:                            # 山顶平台左边只到 x=-8.4（再往外是石垣和下面的街区），树不能种在空中
            x = rng.uniform(-7.6, -5.0)
        tp.cedar(tr, fol, (x, y, H), rng, height=rng.uniform(15, 24), crown=rng.uniform(2.0, 2.8), detail=0.7)
    for k in range(14):                      # 左边石垣下面的树：树顶不超过石阶太多，不挡城市
        y = rng.uniform(4.0, y_top)
        x = -hw - rng.uniform(3.0, 9.0)
        h = min(rng.uniform(6, 10), stair_z(y, steps) + 2.5)
        if h < 4:
            continue
        tp.tree(tr, fol, (x, y, 0), rng, height=h, crown=rng.uniform(2.2, 3.2), kind=rng.choice(("round", "zelkova")),
                detail=0.6)
    # 右边路缘外的杜鹃（つつじ）和小灌木：一团一团，春天开粉色的花
    y = cam.y + 1.5
    while y < y_top - 0.5:
        x = hw + frng.uniform(0.9, 1.6)
        z = hill_z(x, y, steps, (ly0, ly1, lz), y_top)
        r = frng.uniform(0.5, 0.9)
        fl = 0.35 if (mode in ("DAY", "MORNING") and frng.random() < 0.6) else 0.0
        fol.clump((x, y, z + r * 0.5), r, tp.GREENS["leaf"], density=0.9, aniso=(1, 1, 0.7), flowers=fl,
                  flower_cols=[(0.95, 0.35, 0.6), (0.98, 0.6, 0.75)])
        y += frng.uniform(0.9, 1.6)
    for k in range(16):                      # 右边山坡上靠近石阶的小树
        y = frng.uniform(cam.y + 3.0, y_top)
        x = hw + frng.uniform(3.0, 7.0)
        tp.tree(tr, fol, (x, y, hill_z(x, y, steps, (ly0, ly1, lz), y_top) - 0.2), frng,
                height=frng.uniform(4.5, 7.0), crown=frng.uniform(1.6, 2.4),
                kind=frng.choice(("round", "zelkova", "sakura" if mode != "SNOW" else "round")), detail=0.8)
    # 石阶上落的樱花瓣（雪天、雨天不要）
    if mode in ("DAY", "MORNING", "DUSK"):
        petal = tp.mat("Sakura_Petal", (0.98, 0.78, 0.84), 0.6)
        for k in range(260):
            y = frng.uniform(cam.y + 0.8, y_top)
            x = frng.uniform(-hw + 0.1, hw - 0.1) if frng.random() < 0.7 else hw - frng.uniform(0.05, 0.4)
            z = stair_z(y, steps) + 0.004
            a = frng.uniform(0, math.pi)
            u = Vector((math.cos(a), math.sin(a), 0)) * 0.035
            v = Vector((-math.sin(a), math.cos(a), 0)) * 0.025
            tr.panel(Vector((x, y, z)) - u / 2 - v / 2, u, v, petal, thick=0.002)
    # 石阶边的苔藓、杂草
    for sy, sz in steps[::2]:
        if frng.random() < 0.6:
            fol.clump((hw + 0.05, sy + 0.1, sz + 0.05), frng.uniform(0.12, 0.25), tp.GREENS["ivy"], density=0.8,
                      aniso=(1, 1, 0.5))
        if frng.random() < 0.35:
            fol.clump((-hw + 0.05, sy + 0.1, sz + 0.02), frng.uniform(0.08, 0.16), tp.GREENS["ivy"], density=0.8,
                      aniso=(1, 1, 0.4))
        if frng.random() < 0.5:
            fol.blades((hw + 0.5, sy, sz + 0.35), 8, 0.4, tp.GREENS["fresh"])
    # 石垣上的爬墙虎
    for k in range(5):
        y = rng.uniform(2.0, y_top - 4.0)
        tp.ivy_wall(fol, (-hw - 0.72, y, 0), (0, 1, 0), (-1, 0, 0), rng.uniform(1.5, 3.0),
                    max(1.0, stair_z(y, steps) * rng.uniform(0.4, 0.8)), rng)
    tr.build(C_SHRINE, bevel=0.0)

    # ================= 左边低处的街区（屋顶的海） =================
    tw = MB("Town")
    for k in range(1400):
        # 在相机左前方的扇形里撒房子（越远越稀）
        dist = 12 + (trng.random() ** 1.6) * 520
        ang = math.radians(trng.uniform(-70, -6))
        d = Vector((math.sin(ang), math.cos(ang), 0))
        p = Vector((cam.x, cam.y, 0)) + d * dist
        if p.x > -hw - 9.0 or (dist < 45 and p.x > -hw - 14.0):     # 石垣下面留一条路
            continue
        if dist < 70 and trng.random() < 0.5:
            tp.house(tw, tuple(p), (0, -1, 0) if trng.random() < 0.5 else (1, 0, 0), trng,
                     floors=3 if trng.random() < 0.2 else 2)
        elif trng.random() < 0.1 and p.x < -hw - 22.0:
            tp.apartment(tw, tuple(p), trng.choice((0, 90, 180)), trng,
                         floors=trng.randint(3, 8) if dist > 150 else trng.randint(2, 3),
                         lit=P["lit_windows"])
        else:
            tp.simple_house(tw, tuple(p), trng.choice((0, 90)) + trng.uniform(-5, 5), trng)
            if trng.random() < 0.15:
                fol_far.clump(tuple(p + Vector((trng.uniform(-5, 5), trng.uniform(-5, 5), trng.uniform(3, 5)))),
                              trng.uniform(1.5, 2.8), tp.GREENS[trng.choice(("leaf", "deep", "fresh"))],
                              density=0.25, leaf=0.6)
    # 石垣下面那条路的电线杆 + 电线
    pw = MB("Poles")
    wr = tp.Wires("Wires", 0.02)
    prev = None
    for py in range(-10, 90, 18):
        pts = tp.utility_pole(pw, (-hw - 9.5, py, 0), trng, arm_dir=(1, 0, 0), lamp=(py % 36 == 8))
        if prev:
            for p, q in zip(prev, pts):
                wr.add(p, q, 0.5)
        prev = pts
    pw.build(C_WIRE)
    wr.build(C_WIRE)
    tw_ob = tw.build(C_TOWN, bevel=0.0)

    # 远处横穿街区的高架电车
    rl = MB("Railway")
    concrete = ta.weathered("Viaduct", (0.66, 0.65, 0.62), streaks=0.3)
    rd = Vector((math.sin(math.radians(-55)), math.cos(math.radians(-55)), 0))
    RX0 = Vector((cam.x, cam.y, 0)) + rd * 180
    o = rl.mark()
    rl.box((0, 0, 6.6), (800, 8.0, 0.8), concrete)
    for x in range(-400, 401, 14):
        rl.box((x, 0, 3.1), (1.4, 5.0, 6.2), concrete)
    for s in (-1, 1):
        rl.box((0, s * 3.9, 7.5), (800, 0.15, 1.0), concrete)
    t0 = rl.mark()
    for ty in (-1.9, 1.9):
        tp.track(rl, ty, -400, 400, trng)
    rl.transform(t0, Matrix.Translation((0, 0, 7.0)))
    for k in range(6):
        tp.train_car(rl, (-60 + k * 20.6, -1.9, 7.36), trng, livery="sky",
                     cab="front" if k == 0 else None, pantograph=(k % 2 == 1), lit=night or LT > 0.5)
    rl.transform(o, Matrix.Translation(RX0) @ tp.rot_z(-20).to_4x4())
    rl_ob = rl.build(C_TOWN, bevel=0.0)

    # ================= 远景：中层楼 + 新宿方向的高楼群 + 远山 =================
    bg = MB("Background")
    walls = [ta.weathered(f"Mid_{i}", c, streaks=0.3) for i, c in enumerate(
        [(0.85, 0.83, 0.78), (0.75, 0.72, 0.66), (0.8, 0.82, 0.84), (0.68, 0.6, 0.52)])]
    glass_b = ta.glass_mat("Mid_Glass", (0.12, 0.2, 0.3), lit=P["lit_windows"] * 2)
    for i in range(150):
        ang = math.radians(trng.uniform(-75, 10))
        dist = trng.uniform(420, 700)
        x, y = cam.x + math.sin(ang) * dist, cam.y + math.cos(ang) * dist
        if x > 40:
            continue
        bh = trng.uniform(10, 34)
        s1, s2 = trng.uniform(12, 30), trng.uniform(12, 25)
        bg.box((x, y, bh / 2), (s1, s2, bh), trng.choice(walls))
        z = 2.0
        while z < bh - 2:
            bg.box((x + s1 / 2 + 0.05, y, z), (0.1, s2 * 0.85, 1.2), glass_b)
            z += 3.2
    towers = [ta.weathered(f"Tower_{i}", c, streaks=0.15) for i, c in enumerate(
        [(0.74, 0.77, 0.82), (0.64, 0.68, 0.74), (0.82, 0.82, 0.8)])]
    tg = ta.glass_mat("Tower_Glass", (0.12, 0.22, 0.32), lit=P["lit_windows"] * 3)
    for i in range(24):                       # 高楼群：在左前方
        ang = math.radians(trng.gauss(-45, 8))
        dist = trng.uniform(1000, 1300)
        x, y = cam.x + math.sin(ang) * dist, cam.y + math.cos(ang) * dist
        bw = trng.uniform(35, 65)
        bh = trng.uniform(100, 260)
        bg.box((x, y, bh / 2), (bw, bw * 0.8, bh), trng.choice(towers))
        z = 4.0
        while z < bh - 3:
            bg.box((x + bw / 2 + 0.1, y, z), (0.1, bw * 0.7, 1.8), tg)
            z += 4.4
        if trng.random() < 0.4:
            bg.box((x, y, bh + 5), (0.8, 0.8, 10), towers[0])
    mtn = tp.mat("Far_Mountains", (0.45, 0.55, 0.72), 1.0)
    for i in range(8):
        ang = math.radians(-80 + i * 14 + trng.uniform(-4, 4))
        dist = 4200
        bg.sphere((math.sin(ang) * dist, math.cos(ang) * dist, 0), 700, mtn, seg=12, rings=6,
                  scale=(1.0, 1.0, trng.uniform(70, 160) / 700))
    bg_ob = bg.build(C_BG)
    shot.no_shadow(bg_ob)

    shot.finish_foliage(fol, fol_far, far_names=("Foliage_Far",))
    shot.no_shadow(tw_ob)
    shot.no_shadow(rl_ob)

    shot.precip(P, (-4, 6), (cam.y - 2, cam.y + 30), zr=(lz, H + 12))

    # ================= 太阳、天空、灯光、相机 =================
    # 白天：太阳在左前方高处（侧逆光，玉垣的影子一条条落在石阶上）
    # 黄昏：太阳在左边低处（避开高楼群，不然会被挡住），光横扫过石阶，城市逆光
    az = {"DUSK": -70.0, "MORNING": -75.0}.get(mode, -55.0)
    elev = {"DUSK": 11.0, "MORNING": 13.0, "DAY": 42.0}.get(mode)
    shot.sun_and_sky(P, mode, az=az, elev=elev)
    shot.mist(40.0, 2600.0)
    if LT > 0.5:
        m = bpy.data.materials.get("P_Lantern_Glow")
        if m:
            ta.set_in(m.node_tree.nodes.get("Principled BSDF"), "Emission Strength", 6.0 * LT)
        for s in (-1, 1):
            shot.point_light("Lantern", (s * 3.2, TY + 3.0, H + 1.3), 30 * LT, (1.0, 0.7, 0.4))
    pitch = math.radians(CAM_PITCH)
    tgt = cam + Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * 50
    shot.camera(cam, tgt, lens=15.0)


if __name__ == "__main__":
    shot.main(build, "DAY", "tokyo_shrine")
