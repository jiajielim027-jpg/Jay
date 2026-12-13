"""
雨の庭園 · Rainy Garden（新海诚风格的「经典镜头」，原创构图）
================================================================
城市里的日本庭园，下着雨：站在池塘南岸，隔着池塘看对岸的东屋（凉亭）。
上面垂下来的枫叶做前景框，水面上有雨滴的涟漪和倒影，石灯笼、修剪成圆球的杜鹃，
树林后面是雨雾里的高楼。雨天要亮（高调子），颜色是很鲜的新绿。

要和 tokyo_alley.py、tokyo_props.py、tokyo_shot.py 放在同一个文件夹。
命令行：
  blender -b -P tokyo_rain_park.py -- --render out.png            # 雨天（默认）
  blender -b -P tokyo_rain_park.py -- --day --render out.png      # 雨停了的白天（也可以 --dusk --morning --night --snow）
  blender -b -P tokyo_rain_park.py -- --preview --render out.png  # 快速预览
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

SEED = 66
POND_C = Vector((0.0, 18.0))
POND_R = (16.0, 10.0)
WATER_Z = 0.12
GROUND_Z = 0.3
CAM = Vector((1.2, 2.6, 1.6))
PAV = Vector((-3.5, 31.5, GROUND_Z))       # 东屋


def pond_r(x, y):
    """池塘的「归一化半径」：<1 在水里。轮廓加一点起伏，不是完美的椭圆。"""
    dx, dy = (x - POND_C.x) / POND_R[0], (y - POND_C.y) / POND_R[1]
    a = math.atan2(dy, dx)
    k = 1.0 + 0.08 * math.sin(3 * a + 0.7) + 0.05 * math.sin(5 * a + 2.0)
    return math.hypot(dx, dy) / k


def water_material(rain=1.0):
    """池水：深绿色、很光滑；下雨时用 Voronoi 做一圈圈的涟漪（法线凹凸）。"""
    m = bpy.data.materials.new("Pond_Water")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.03, 0.07, 0.05, 1)
    b.inputs["Roughness"].default_value = 0.02
    ta.set_in(b, ("Specular IOR Level", "Specular"), 0.8)
    tc = n.new("ShaderNodeTexCoord")
    h = None
    if rain > 0:
        vo = n.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 3.0
        l.new(tc.outputs["Object"], vo.inputs["Vector"])
        # 涟漪：sin(距离 × 频率)，越往外越弱
        mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 60.0
        l.new(vo.outputs["Distance"], mul.inputs[0])
        sn = n.new("ShaderNodeMath"); sn.operation = "SINE"
        l.new(mul.outputs[0], sn.inputs[0])
        fade = n.new("ShaderNodeMapRange")
        fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 0.0, 0.25
        fade.inputs["To Min"].default_value, fade.inputs["To Max"].default_value = 1.0, 0.0
        l.new(vo.outputs["Distance"], fade.inputs["Value"])
        h = n.new("ShaderNodeMath"); h.operation = "MULTIPLY"
        l.new(sn.outputs[0], h.inputs[0]); l.new(fade.outputs[0], h.inputs[1])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.5
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08 if rain > 0 else 0.02
    bp.inputs["Distance"].default_value = 0.02
    if h is not None:
        add = n.new("ShaderNodeMath"); add.operation = "ADD"
        l.new(h.outputs[0], add.inputs[0])
        sc = n.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 0.3
        l.new(nz.outputs["Fac"], sc.inputs[0]); l.new(sc.outputs[0], add.inputs[1])
        l.new(add.outputs[0], bp.inputs["Height"])
    else:
        l.new(nz.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.03, 0.07, 0.05, 1)
    return m


def azumaya(mb, base, rng, size=4.2, post_h=2.4):
    """东屋：四根木柱、四坡顶（深色铜板，四角微微翘起）、里面的长椅和桌子。"""
    wood = tp.mat("Azumaya_Wood", (0.36, 0.24, 0.15), 0.65)
    wood_l = tp.mat("Azumaya_Wood_Light", (0.55, 0.42, 0.3), 0.6)
    roof = tp.mat("Azumaya_Roof", (0.16, 0.2, 0.2), 0.45, 0.4)
    b = Vector(base)
    hs = size / 2
    mb.box(tuple(b + Z * 0.1), (size + 1.2, size + 1.2, 0.2), ta.weathered("Azumaya_Floor", (0.55, 0.53, 0.5), streaks=0.1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(tuple(b + Vector((sx * hs, sy * hs, 0.2 + post_h / 2))), (0.2, 0.2, post_h), wood)
    for s in (-1, 1):                                           # 梁
        mb.box(tuple(b + Vector((0, s * hs, post_h + 0.15))), (size + 0.4, 0.22, 0.3), wood)
        mb.box(tuple(b + Vector((s * hs, 0, post_h + 0.15))), (0.22, size + 0.4, 0.3), wood)
    # 四坡顶：四个三角面 + 一点厚度，四角往上翘
    ov = 1.1
    R_ = hs + ov
    top = b + Z * (post_h + 0.3 + size * 0.55)
    o = mb.mark()
    eave_z = post_h + 0.3
    corners = [b + Vector((sx * R_, sy * R_, eave_z + 0.25)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mids = [b + Vector((mx * R_, my * R_, eave_z)) for mx, my in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    mb.v += [tuple(top)] + [tuple(c) for c in corners] + [tuple(m) for m in mids]
    mi = mb._mi(roof)
    for i in range(4):
        c0, c1, md = o + 1 + i, o + 1 + (i + 1) % 4, o + 5 + i
        mb.f.append((o, c0, md)); mb.fm.append(mi)
        mb.f.append((o, md, c1)); mb.fm.append(mi)
    o2 = mb.mark()                                              # 屋檐的厚度（下面一圈）
    for p in corners + mids:
        mb.v.append(tuple(p - Z * 0.12))
    order = [0, 4, 1, 5, 2, 6, 3, 7]
    allp = [o + 1 + k for k in range(4)] + [o + 5 + k for k in range(4)]
    for k in range(8):
        a, c = order[k], order[(k + 1) % 8]
        mb.f.append((allp[a], allp[c], o2 + c, o2 + a)); mb.fm.append(mi)
    mb.cyl(tuple(top - Z * 0.1), 0.18, 0.45, roof, seg=8, r2=0.05)       # 宝珠
    # 长椅（三面）+ 桌子
    for s in (-1, 1):
        mb.box(tuple(b + Vector((s * (hs - 0.35), 0, 0.62))), (0.45, size - 0.6, 0.06), wood_l)
        mb.box(tuple(b + Vector((s * (hs - 0.35), 0, 0.42))), (0.4, size - 0.8, 0.4), wood)
    mb.box(tuple(b + Vector((0, hs - 0.35, 0.62))), (size - 0.6, 0.45, 0.06), wood_l)
    mb.box(tuple(b + Z * 0.95), (1.4, 0.8, 0.07), wood_l)
    mb.box(tuple(b + Z * 0.6), (0.2, 0.2, 0.7), wood)


def build(mode):
    P = shot.begin(mode)
    rng = random.Random(SEED)
    frng = random.Random(SEED * 7919 + 17)
    crng = random.Random(SEED + 300)
    night = P.get("night", False)
    LT = P["lights"]
    rain = 1.0 if P.get("precip") == "rain" else 0.0
    wet = max(P.get("wet", 0.0), 0.5)            # 雨后：地面一直是湿的

    C_GROUND = ta.get_collection("01_Ground")
    C_GARDEN = ta.get_collection("02_Garden")
    C_DET = ta.get_collection("04_Details")
    C_BG = ta.get_collection("06_Background")

    fol = tp.Foliage("Foliage", frng)
    fol_far = tp.Foliage("Foliage_Far", frng)
    fol.set_lod(CAM, 6.0)
    fol_far.set_lod(CAM, 6.0)
    if P.get("precip") == "snow":
        fol.snow = fol_far.snow = 0.8

    # ================= 地面 + 池塘 =================
    g = MB("Ground")
    moss = ta.weathered("Garden_Moss", (0.12, 0.24, 0.06), streaks=0.0)
    soil = tp.mat("Garden_Soil", (0.22, 0.2, 0.15), 0.9)
    x0, x1, y0, y1, step = -40.0, 40.0, -6.0, 60.0, 1.0
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    o = g.mark()
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * step, y0 + j * step
            r = pond_r(x, y)
            if r < 0.92:
                z = -0.7
            elif r < 1.04:
                z = -0.7 + (GROUND_Z + 0.7) * (r - 0.92) / 0.12
            else:
                z = GROUND_Z + 0.25 * math.sin(x * 0.2) * math.sin(y * 0.15) * min(1.0, (r - 1.04) * 2)
            g.v.append((x, y, z))
    mm, ms = g._mi(moss), g._mi(soil)
    for j in range(ny - 1):
        for i in range(nx - 1):
            a0 = o + j * nx + i
            x, y = x0 + i * step, y0 + j * step
            g.f.append((a0, a0 + 1, a0 + nx + 1, a0 + nx))
            g.fm.append(ms if pond_r(x + 0.5, y + 0.5) < 0.97 else mm)
    g_ob = g.build(C_GROUND, smooth=True)
    # 水
    w = MB("Pond")
    w.sphere((POND_C.x, POND_C.y, WATER_Z), 1.0, water_material(rain), seg=48, rings=3,
             scale=(POND_R[0] * 1.15, POND_R[1] * 1.15, 0.0005))
    w_ob = w.build(C_GROUND)
    w_ob.pass_index = 2

    # 小路：湿的石板（会反光）+ 飞石
    st = MB("Stones")
    flag = ta.weathered("Wet_Flagstone", (0.42, 0.42, 0.4), tiles=(0.9, 0.6, True), streaks=0.15)
    b = flag.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Roughness"].default_value = 0.25 if wet > 0.5 else 0.5
    srng = random.Random(SEED + 5)
    # 南岸沿着水边往右的石板路（镜头脚下）
    for k in range(26):
        t = k / 25
        ang = math.radians(-120 + 110 * t)
        x = POND_C.x + math.cos(ang) * POND_R[0] * 1.28
        y = POND_C.y + math.sin(ang) * POND_R[1] * 1.45
        st.obox((x, y, GROUND_Z + 0.04), (1.1 + srng.uniform(-0.1, 0.2), 0.7, 0.1), flag, tp.rot_z(math.degrees(ang) + 90 +
                srng.uniform(-6, 6)))
    # 水里的飞石（踏み石），通到对岸的东屋
    for k in range(7):
        t = k / 6
        p = Vector((-6.5, POND_C.y - POND_R[1] * 0.75)).lerp(Vector((PAV.x - 2.0, PAV.y - 4.0)), t)
        p += Vector((srng.uniform(-0.4, 0.4), srng.uniform(-0.2, 0.2)))
        st.sphere((p.x, p.y, WATER_Z + 0.05), 0.55, flag, seg=10, rings=4, scale=(1.0, 0.8, 0.35))
    # 池边的石头
    rock = ta.weathered("Garden_Rock", (0.45, 0.45, 0.42), streaks=0.3)
    for k in range(46):
        ang = srng.uniform(0, 2 * math.pi)
        r = srng.uniform(0.96, 1.06)
        x = POND_C.x + math.cos(ang) * POND_R[0] * r * (1.0 + 0.08 * math.sin(3 * ang))
        y = POND_C.y + math.sin(ang) * POND_R[1] * r * (1.0 + 0.08 * math.sin(3 * ang))
        if (Vector((x, y)) - CAM.xy).length < 2.0:
            continue
        s_ = srng.uniform(0.35, 0.9)
        if y < POND_C.y and abs(x - CAM.x + 2.0) < 6.0:
            s_ *= 0.45                                       # 镜头前面的石头小一点
        st.sphere((x, y, WATER_Z + 0.05), s_, rock, seg=9, rings=5, scale=(1.2, 1.0, srng.uniform(0.45, 0.7)))

    def ground_z(x, y):
        r = pond_r(x, y)
        return GROUND_Z + 0.25 * math.sin(x * 0.2) * math.sin(y * 0.15) * min(1.0, max(0.0, (r - 1.04) * 2))

    # 镜头脚下：通往右边石灯笼的一串扁平踏石（前景不再是一整片空草地）
    for k in range(6):
        t = k / 5
        x = 0.6 + 2.6 * t + srng.uniform(-0.15, 0.15)
        y = 6.3 + 1.2 * t * t + srng.uniform(-0.08, 0.08)
        if pond_r(x, y) < 1.08:
            continue
        st.sphere((x, y, ground_z(x, y) + 0.01), 0.42 - 0.06 * t, flag, seg=12, rings=3,
                  scale=(1.15, 0.85, 0.16))
    # 雨里/雨后：草地低洼处的小水洼（反射天空）
    if wet >= 0.5:
        pud = MB("Puddles")
        pm = water_material(rain)
        for (px, py, rx, ry) in ((2.2, 6.6, 0.9, 0.35), (-0.3, 7.6, 0.6, 0.25), (4.6, 6.9, 0.5, 0.2)):
            pud.sphere((px, py, ground_z(px, py) + 0.015), 1.0, pm, seg=20, rings=2, scale=(rx, ry, 0.0005))
        pud_ob = pud.build(C_GROUND)
        pud_ob.pass_index = 2
    st.build(C_GARDEN, bevel=0.0)

    # ================= 东屋、石灯笼、长椅 =================
    pv = MB("Azumaya")
    azumaya(pv, PAV, rng)
    tp.stone_lantern(pv, (PAV.x + 4.2, PAV.y - 3.6, GROUND_Z), rng, h=1.8)       # 对岸的石灯笼（伸向水面）
    tp.stone_lantern(pv, (3.2, 7.7, GROUND_Z), rng, h=1.5)       # 近处的小灯笼（画面右边）
    pv.build(C_GARDEN, bevel=0.01)

    # ================= 植物 =================
    tr = MB("Trees")
    # 设计过的前景：左上角垂下来的枫叶（离镜头很近）
    mrng = random.Random(SEED + 41)
    maple = ("fresh", "yellow")                                  # 新绿的枫叶
    if mode == "DUSK":
        maple = ("autumn", "fresh")
    tp.tree(tr, fol, (CAM.x - 4.5, CAM.y - 1.0, GROUND_Z), mrng, height=6.5, crown=3.6, kind="zelkova",
            lean=(0.45, 0.25, 1), colors=maple)
    for k in range(14):                                          # 垂下来的小枝叶团
        c = Vector((CAM.x - 2.6 + mrng.uniform(-1.2, 1.6), CAM.y + 1.8 + mrng.uniform(-0.6, 1.4), 3.0 + mrng.uniform(-0.4, 0.8)))
        fol.clump(tuple(c), mrng.uniform(0.35, 0.6), tp.GREENS[mrng.choice(maple)], leaf=0.09, density=0.7,
                  aniso=(1.2, 1.0, 0.5), shade=0.3)
    # 池塘周围：枫树、松、圆球杜鹃
    for k in range(34):
        ang = frng.uniform(0, 2 * math.pi)
        r = frng.uniform(1.25, 1.9)
        x = POND_C.x + math.cos(ang) * POND_R[0] * r
        y = POND_C.y + math.sin(ang) * POND_R[1] * r
        if (Vector((x, y)) - CAM.xy).length < 5.0 or y < CAM.y + 1.0:
            continue
        if (Vector((x, y)) - PAV.xy).length < 4.5:
            continue
        kind = frng.choice(("maple", "maple", "pine", "round"))
        if kind == "maple":
            tp.tree(tr, fol, (x, y, GROUND_Z), frng, height=frng.uniform(5, 8), crown=frng.uniform(2.4, 3.4),
                    kind="zelkova", colors=maple, detail=0.8)
        elif kind == "pine":
            tp.tree(tr, fol, (x, y, GROUND_Z), frng, height=frng.uniform(5, 7), crown=frng.uniform(1.8, 2.4),
                    kind="pine", detail=0.8)
        else:
            tp.tree(tr, fol, (x, y, GROUND_Z), frng, height=frng.uniform(4, 6), crown=frng.uniform(1.8, 2.6),
                    kind="round", detail=0.8)
    # 东屋后面的高树林（挡住大部分城市，只露出几栋高楼）
    for k in range(40):
        x = frng.uniform(-40, 40)
        y = frng.uniform(36, 55)
        tp.tree(tr, fol_far, (x, y, GROUND_Z), frng, height=frng.uniform(11, 17), crown=frng.uniform(3.5, 5.0),
                kind=frng.choice(("zelkova", "round", "zelkova")), detail=0.5)
    # 修剪成圆球的杜鹃（池边一排，近处大）
    for k in range(30):
        ang = frng.uniform(math.radians(-150), math.radians(-10)) if k < 14 else frng.uniform(0, 2 * math.pi)
        r = frng.uniform(1.08, 1.22)
        x = POND_C.x + math.cos(ang) * POND_R[0] * r
        y = POND_C.y + math.sin(ang) * POND_R[1] * r
        if (Vector((x, y)) - CAM.xy).length < 2.2 or (y < POND_C.y and abs(x - CAM.x + 2.0) < 6.5):
            continue                                         # 镜头正前方留空，才看得到池塘
        rr = frng.uniform(0.5, 0.95)
        fl = 0.25 if (mode in ("DAY", "RAIN") and frng.random() < 0.5) else 0.0
        fol.clump((x, y, GROUND_Z + rr * 0.6), rr, tp.GREENS["leaf"], density=1.0, aniso=(1.2, 1.2, 0.75), flowers=fl,
                  flower_cols=[(0.92, 0.3, 0.55), (0.97, 0.97, 0.95)], shade=0.4)
    # 东屋后面一排高低不齐的灌木（遮住大树光秃秃的树干，背景变成一整片绿）
    for k in range(70):
        x = frng.uniform(-34, 34)
        y = frng.uniform(34.5, 40.0)
        rr = frng.uniform(1.4, 2.6)
        fol_far.clump((x, y, GROUND_Z + rr * frng.uniform(0.6, 1.4)), rr,
                      tp.GREENS[frng.choice(("leaf", "fresh", "deep"))], density=0.45, aniso=(1.3, 1.0, 0.8))
    # 前景：左下角、右下角的杜鹃丛（离镜头很近，做画面下面的框）
    for (x, y, r_) in ((-1.6, 6.4, 0.95), (-0.5, 7.1, 0.6), (-2.6, 7.4, 0.8), (4.4, 6.3, 0.85), (5.2, 7.3, 0.7)):
        fol.clump((x, y, GROUND_Z + r_ * 0.55), r_, tp.GREENS["leaf"], density=1.1, aniso=(1.2, 1.2, 0.7),
                  flowers=0.3 if mode in ("DAY", "RAIN") else 0.0, flower_cols=[(0.92, 0.3, 0.55)], shade=0.45)
    # 水面的睡莲叶（扁圆）、水边的菖蒲
    lily = MB("Lily")
    lily_m = tp.mat("Lily_Pad", (0.12, 0.3, 0.08), 0.5)
    for k in range(40):
        ang = frng.uniform(math.radians(150), math.radians(260))
        r = frng.uniform(0.45, 0.85)
        x = POND_C.x + math.cos(ang) * POND_R[0] * r
        y = POND_C.y + math.sin(ang) * POND_R[1] * r
        lily.sphere((x, y, WATER_Z + 0.01), frng.uniform(0.18, 0.35), lily_m, seg=10, rings=3, scale=(1, 1, 0.02))
    lily.build(C_GARDEN)
    for k in range(18):
        ang = frng.uniform(0, 2 * math.pi)
        x = POND_C.x + math.cos(ang) * POND_R[0] * 0.95
        y = POND_C.y + math.sin(ang) * POND_R[1] * 0.95
        if (Vector((x, y)) - CAM.xy).length < 3.0:
            continue
        fol.blades((x, y, WATER_Z), 14, frng.uniform(0.7, 1.1), tp.GREENS["fresh"], width=0.03, spread=0.5, lean=0.3)
    # 苔藓上的小草
    for k in range(80):
        x, y = frng.uniform(-14, 18), frng.uniform(CAM.y - 1, 10)
        if pond_r(x, y) < 1.1:
            continue
        fol.blades((x, y, GROUND_Z), 6, 0.18, tp.GREENS["fresh"], spread=0.3)
    # 前景的高一点的草丛和蕨（画面最下沿）
    for k in range(26):
        x, y = frng.uniform(-3.5, 6.5), frng.uniform(5.9, 7.6)
        if pond_r(x, y) < 1.1:
            continue
        fol.blades((x, y, GROUND_Z), 9, frng.uniform(0.25, 0.45), tp.GREENS["fresh"], width=0.04, spread=0.35, lean=0.35)
    tr.build(C_GARDEN)

    # ================= 远处：雨雾里的高楼（只从树林上面露出来） =================
    bg = MB("Skyline")
    shot.skyline(bg, crng, (CAM.x, CAM.y), 6, 14, 520, 800, 12, hmin=150, hmax=240, lit=P["lit_windows"])
    bg.box((0, 600, -0.2), (3000, 1200, 0.1), tp.mat("Far_Ground", (0.35, 0.36, 0.34), 0.9))
    shot.no_shadow(bg.build(C_BG))

    shot.finish_foliage(fol, fol_far, far_names=("Foliage_Far",))
    shot.precip(P, (-8, 10), (CAM.y + 0.5, 34.0), zr=(0.0, 9.0), scale=0.8)

    # ================= 太阳、天空、相机 =================
    # 雨天：阴天的大面积天光（亮、柔和）；白天（雨停了）：太阳在左后方，叶子上的水珠亮晶晶；黄昏：逆光
    az = {"DUSK": 25.0, "MORNING": 50.0, "DAY": -130.0}.get(mode)
    elev = {"DUSK": 8.0, "MORNING": 14.0, "DAY": 45.0}.get(mode)
    shot.sun_and_sky(P, mode, az=az, elev=elev)
    shot.mist(15.0, 700.0)
    if LT > 0.5:
        m = bpy.data.materials.get("P_Lantern_Glow")
        if m:
            ta.set_in(m.node_tree.nodes.get("Principled BSDF"), "Emission Strength", 5.0 * LT)
        shot.point_light("Lantern", (PAV.x + 4.2, PAV.y - 3.6, GROUND_Z + 1.25), 15 * LT, (1.0, 0.72, 0.42))
    shot.camera(CAM, (-2.5, 40.0, -0.2), lens=26.0)


if __name__ == "__main__":
    shot.main(build, "RAIN", "tokyo_rain_park")
