"""
歩道橋から · Overpass View（新海诚风格的「经典镜头」，原创构图）
================================================================
站在横跨大马路的人行天桥上，越过蓝色的栏杆往前看：8 车道的大马路一直延伸到远处，
两边是办公楼和行道树，马路尽头是一群超高层大楼，头顶挂着蓝色的道路指示牌，
天空是大朵的积雨云。

要和 tokyo_alley.py、tokyo_props.py、tokyo_shot.py 放在同一个文件夹。
命令行：
  blender -b -P tokyo_overpass.py -- --render out.png             # 白天
  blender -b -P tokyo_overpass.py -- --dusk --render out.png      # 黄昏（也可以 --morning --night --rain --snow）
  blender -b -P tokyo_overpass.py -- --preview --render out.png   # 快速预览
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

SEED = 33
LANE = 3.3
LANES = 4                      # 每个方向的车道数
MEDIAN = 2.2                   # 中央分隔带
WALK = 6.0                     # 人行道宽
DECK_Z = 5.4                   # 天桥桥面高度
ROAD_LEN = 700.0
CAM = Vector((3.2, -0.4, DECK_Z + 1.55))


def build(mode):
    P = shot.begin(mode)
    rng = random.Random(SEED)
    brng = random.Random(SEED + 101)        # 两边的楼
    crng = random.Random(SEED + 202)        # 车
    frng = random.Random(SEED * 7919 + 5)   # 植物
    night = P.get("night", False)
    LT = P["lights"]
    wet = P.get("wet", 0.0)

    C_GROUND = ta.get_collection("01_Ground")
    C_BLD = ta.get_collection("02_Buildings")
    C_BRIDGE = ta.get_collection("03_Overpass")
    C_DET = ta.get_collection("04_Details")
    C_SIGN = ta.get_collection("04_Signs")
    C_BG = ta.get_collection("06_Background")

    fol = tp.Foliage("Foliage", frng)
    fol.set_lod(CAM, 12.0)
    if P.get("precip") == "snow":
        fol.snow = 0.8

    road_half = MEDIAN / 2 + LANES * LANE
    bx = road_half + WALK                  # 楼的正面
    # ================= 路面 =================
    g = MB("Road")
    asphalt = ta.asphalt_material(wet)
    paint = ta.plain("RoadPaint", (0.92, 0.92, 0.88), 0.5)
    yellow = ta.plain("RoadPaint_Y", (0.95, 0.75, 0.15), 0.5)
    walk = ta.weathered("Sidewalk_Tile", (0.6, 0.58, 0.55), tiles=(0.6, 0.6, False), streaks=0.1)
    curb = tp.mat("Curb", (0.7, 0.7, 0.68), 0.8)
    L = ROAD_LEN
    g.box((0, L / 2 - 40, -0.05), (2 * road_half, L, 0.1), asphalt)
    for s in (-1, 1):
        g.box((s * (road_half + WALK / 2), L / 2 - 40, 0.07), (WALK, L, 0.15), walk)
        g.box((s * (road_half + 0.12), L / 2 - 40, 0.08), (0.24, L, 0.17), curb)
        g.box((s * (MEDIAN / 2 + 0.1), L / 2 - 40, 0.003), (0.15, L, 0.008), yellow)
        g.box((s * (road_half - 0.4), L / 2 - 40, 0.003), (0.15, L, 0.008), paint)
        for k in range(1, LANES):                       # 车道线（虚线）
            x = s * (MEDIAN / 2 + k * LANE)
            y = -40.0
            while y < L - 40:
                g.box((x, y + 3, 0.003), (0.14, 6.0, 0.008), paint)
                y += 14.0
    g.box((0, L / 2 - 40, 0.1), (MEDIAN, L, 0.2), curb)                    # 中央分隔带
    # 路口：斑马线 + 停止线（y=58 和 y=190）
    for cy in (58.0, 190.0, 330.0):
        for k in range(int(2 * road_half / 0.9)):
            x = -road_half + 0.45 + k * 0.9
            if abs(x) < MEDIAN / 2 + 0.2:
                continue
            g.box((x, cy, 0.004), (0.45, 4.0, 0.008), paint)
        g.box((-road_half / 2 - MEDIAN / 4, cy - 3.2, 0.004), (road_half - MEDIAN / 2, 0.4, 0.008), paint)
        g.box((road_half / 2 + MEDIAN / 4, cy + 3.2, 0.004), (road_half - MEDIAN / 2, 0.4, 0.008), paint)
        g.box((0, cy, -0.04), (400, 16, 0.08), asphalt)                      # 横向的路
    g.build(C_GROUND, bevel=0.0)
    # 路面箭头文字
    for s, yy in ((-1, 30.0), (1, 40.0)):
        for k in range(LANES):
            x = s * (MEDIAN / 2 + (k + 0.5) * LANE)
            t = ta.text(C_GROUND, "↑" if s < 0 else "↓", (x, yy, 0.012), (0, 0, 0), 2.2, paint, 0.0)
            t.scale = (0.8, 2.4, 1)
            t.pass_index = 0

    # 中央分隔带的灌木 + 两边人行道的行道树（银杏，秋天会变黄）
    autumn = mode in ("DUSK",)
    for y in range(-30, 420, 2):
        if any(abs(y - cy) < 6 for cy in (58.0, 190.0, 330.0)):
            continue
        fol.clump((frng.uniform(-0.3, 0.3), y + frng.uniform(-0.4, 0.4), 0.7), frng.uniform(0.7, 1.0),
                  tp.GREENS["leaf"], density=0.6, aniso=(0.8, 1.4, 0.6), flowers=0.0)
    trees = MB("Street_Trees")
    for s in (-1, 1):
        y = -18.0 + frng.uniform(0, 3)
        while y < 460:
            if not any(abs(y - cy) < 8 for cy in (58.0, 190.0, 330.0)):
                kind = "ginkgo" if frng.random() < 0.7 else "zelkova"
                cols = None if (autumn or kind != "ginkgo") else ("fresh", "yellow" if frng.random() < 0.2 else "leaf")
                tp.tree(trees, fol, (s * (road_half + 1.4), y, 0.15), frng, height=frng.uniform(9, 12),
                        crown=frng.uniform(2.4, 3.0), kind=kind, detail=0.8 if y < 120 else 0.5, colors=cols)
            y += frng.uniform(8.5, 10.5)
    trees.build(C_DET)

    # ================= 两边的楼 =================
    bl = MB("Buildings")
    signs = []
    for s in (-1, 1):
        y = -40.0
        while y < 560:
            w = brng.uniform(14, 32)
            if any(y < cy + 9 and y + w > cy - 9 for cy in (58.0, 190.0, 330.0)):
                # 路口：留出横向的路
                y = min(cy for cy in (58.0, 190.0, 330.0) if y < cy + 9) + 9.0
                continue
            d = brng.uniform(16, 26)
            floors = brng.randint(4, 8) if y < 120 else (brng.randint(6, 12) if y < 320 else brng.randint(9, 18))
            cx = s * (bx + d / 2 + brng.uniform(0.0, 1.5))
            H = tp.office(bl, (cx, y + w / 2, 0), -90 * s, brng, w=w, d=d, floors=floors,
                          lit=P["lit_windows"] * (0.5 if not night else 1.2))
            if y < 260 and brng.random() < 0.55:          # 竖招牌（袖看板）
                signs.append((s, y + brng.uniform(1.5, w - 1.5), brng.uniform(8, min(H - 4, 26))))
            y += w + brng.uniform(0.3, 2.5)
    bl_ob = bl.build(C_BLD, bevel=0.0)
    # 竖招牌 + 文字
    sg = MB("Signs")
    sign_cols = [(0.95, 0.85, 0.2), (0.85, 0.15, 0.12), (0.15, 0.35, 0.75), (0.95, 0.95, 0.92), (0.2, 0.6, 0.35)]
    names = ["歯科", "英会話", "カラオケ", "居酒屋", "不動産", "眼科", "ラーメン", "整体", "学習塾", "ホテル"]
    txt_mat = ta.plain("Sign_Text", (0.05, 0.05, 0.05), 0.5)
    txt_light = ta.plain("Sign_Text_Light", (0.98, 0.97, 0.94), 0.4, emit=(1, 1, 1), es=0.3 + 1.4 * LT)
    for s, y, z in signs:
        col = brng.choice(sign_cols)
        m = ta.plain(f"VSign_{int(col[0]*9)}{int(col[2]*9)}", col, 0.4, emit=col, es=0.2 + 1.2 * LT)
        x = s * (bx - 0.7)
        hgt = brng.uniform(3.5, 6.0)
        sg.box((x, y, z), (1.2, 0.25, hgt), m)
        name = brng.choice(names)
        light_txt = sum(col) < 1.5
        for face in (-1, 1):
            t = ta.text(C_SIGN, "\n".join(name), (x, y + face * 0.135, z), (math.radians(90), 0,
                        0 if face < 0 else math.pi), min(0.9, hgt / (len(name) + 0.5)),
                        txt_light if light_txt else txt_mat, 0.002)
    sg.build(C_SIGN)

    # ================= 远景：超高层楼群（路的尽头） =================
    bg = MB("Skyscrapers")
    towers = [ta.weathered(f"Tower_{i}", c, streaks=0.12) for i, c in enumerate(
        [(0.76, 0.79, 0.84), (0.64, 0.68, 0.74), (0.84, 0.84, 0.82), (0.55, 0.6, 0.68)])]
    tg = ta.glass_mat("Tower_Glass", (0.12, 0.22, 0.32), lit=P["lit_windows"] * 3)
    trng = random.Random(SEED + 7)
    spots = [(-60, 720, 230, 52), (10, 800, 205, 48), (85, 690, 250, 46), (150, 860, 180, 56), (-150, 900, 190, 50),
             (-20, 1000, 160, 60), (230, 760, 140, 44), (-240, 760, 120, 40), (60, 950, 175, 50)]
    for (x, y, h, wdt) in spots:
        x += trng.uniform(-10, 10)
        kind = trng.choice(("box", "box", "step", "slim"))
        if kind == "step":                                        # 上面一段一段变细
            for k, f in enumerate((1.0, 0.78, 0.56)):
                seg_h = h * (0.55, 0.3, 0.15)[k]
                z0 = h * (0, 0.55, 0.85)[k]
                bg.box((x, y, z0 + seg_h / 2), (wdt * f, wdt * 0.8 * f, seg_h), trng.choice(towers))
        elif kind == "slim":
            bg.box((x, y, h / 2), (wdt * 0.7, wdt * 0.7, h), trng.choice(towers))
            bg.box((x, y, h + 12), (wdt * 0.35, wdt * 0.35, 24), trng.choice(towers))
        else:
            bg.box((x, y, h / 2), (wdt, wdt * 0.8, h), trng.choice(towers))
        z = 6.0
        top = h if kind != "step" else h * 0.55
        while z < top - 3:                                        # 横向的窗带
            bg.box((x, y - wdt * 0.4 - 0.1 if kind != "slim" else y - wdt * 0.35 - 0.1, z),
                   ((wdt if kind != "slim" else wdt * 0.7) - 2, 0.12, 1.8), tg)
            z += 4.2
        bg.box((x, y, h + 1.5), (wdt * 0.5, wdt * 0.3, 3.0), towers[0])   # 屋顶机房
        if trng.random() < 0.5:
            bg.box((x, y, h + 10), (0.8, 0.8, 16), towers[1])              # 天线
    # 楼群前面的中层楼（填满路的尽头）
    for i in range(70):
        x = trng.uniform(-300, 300)
        y = trng.uniform(560, 700)
        if abs(x) < road_half + 4:
            continue
        hh = trng.uniform(25, 70)
        bg.box((x, y, hh / 2), (trng.uniform(20, 40), trng.uniform(15, 30), hh), trng.choice(towers))
    bg_ob = bg.build(C_BG)
    shot.no_shadow(bg_ob)

    # ================= 车 =================
    cars = MB("Cars")
    for s in (-1, 1):                        # s<0：往远处开（左侧通行）；s>0：开过来
        for k in range(LANES):
            x = s * (MEDIAN / 2 + (k + 0.5) * LANE)
            y = crng.uniform(-6, 6)
            while y < 420:
                if any(abs(y - cy) < 6 for cy in (58.0, 190.0, 330.0)):
                    y += 8
                    continue
                yaw = 0 if s < 0 else 180
                r = crng.random()
                if r < 0.07 and k > 0:
                    tp.bus(cars, (x, y, 0), yaw, crng)
                    y += 11.0
                elif r < 0.15:
                    tp.truck(cars, (x, y, 0), yaw, crng)
                    y += 6.5
                else:
                    tp.small_car(cars, (x + crng.uniform(-0.2, 0.2), y, 0), yaw + crng.uniform(-1.5, 1.5), crng)
                    y += 4.0
                y += crng.uniform(3.0, 14.0) * (1.0 if y < 120 else 1.8)
    cars.build(C_DET, bevel=0.02)

    # ================= 人行天桥 =================
    br = MB("Overpass")
    blue = tp.mat("Overpass_Blue", (0.18, 0.42, 0.62), 0.45, 0.3)
    deck = ta.weathered("Overpass_Deck", (0.55, 0.42, 0.36), streaks=0.15)
    gird = tp.mat("Overpass_Girder", (0.82, 0.83, 0.82), 0.5, 0.2)
    span = bx + 6
    br.box((0, 0, DECK_Z - 0.35), (2 * span, 3.4, 0.7), gird)               # 桥梁
    br.box((0, 0, DECK_Z + 0.01), (2 * span, 3.0, 0.04), deck)
    for s in (-1, 1):
        for px in (s * (road_half + 1.0), s * (MEDIAN / 2 - 0.4) if s > 0 else None):
            if px is None:
                continue
            br.cyl((px, 0, 0), 0.35, DECK_Z - 0.7, gird, seg=12)
    # 栏杆：前后两侧，蓝色，竖条
    for ry in (-1.55, 1.55):
        br.box((0, ry, DECK_Z + 1.15), (2 * span, 0.12, 0.08), blue)            # 扶手
        br.box((0, ry, DECK_Z + 0.08), (2 * span, 0.1, 0.12), blue)
        x = -span
        while x < span:
            br.box((x, ry, DECK_Z + 0.6), (0.035, 0.035, 1.05), blue)
            x += 0.14
        x = -span
        while x < span:
            br.box((x, ry, DECK_Z + 0.6), (0.09, 0.09, 1.15), blue)            # 柱子
            x += 2.0
        # 栏杆外侧的「歩道橋」名牌（只在前面那一侧）
    br.box((-4.0, 1.75, DECK_Z - 0.35), (4.5, 0.05, 0.5), tp.mat("Bridge_Plate", (0.92, 0.92, 0.9), 0.5))
    # 两端的楼梯（顺着人行道往下）
    for s in (-1, 1):
        x0 = s * (road_half + WALK - 1.6)
        n = int(DECK_Z / 0.16)
        for i in range(n):
            z = DECK_Z - (i + 1) * 0.16
            br.box((x0, 1.7 + 0.3 * i + 0.15, z + 0.08), (2.2, 0.32, 0.16), deck)
        br.tube((x0 - 1.15, 1.7, DECK_Z + 1.0), (x0 - 1.15, 1.7 + 0.3 * n, 1.0), 0.04, 0.04, blue, seg=6)
        br.tube((x0 + 1.15, 1.7, DECK_Z + 1.0), (x0 + 1.15, 1.7 + 0.3 * n, 1.0), 0.04, 0.04, blue, seg=6)
    br.build(C_BRIDGE, bevel=0.01)
    t = ta.text(C_SIGN, "代々木三丁目歩道橋", (-4.0, 1.78, DECK_Z - 0.35), (math.radians(90), 0, math.pi), 0.32,
                ta.plain("Plate_Text", (0.1, 0.12, 0.25), 0.5), 0.002)

    # ================= 道路指示牌、信号灯、路灯 =================
    st = MB("Street")
    steel = tp.mat("Sign_Pole", (0.6, 0.62, 0.62), 0.4, 0.6)
    sign_blue = tp.mat("RoadSign_Blue", (0.05, 0.22, 0.6), 0.4)
    sign_white = ta.plain("RoadSign_White", (0.97, 0.97, 0.97), 0.5)
    # 门形的指示牌架（跨过往远处开的车道）
    gy = 26.0
    gx0, gx1 = -road_half - 1.0, -MEDIAN / 2 - 0.3
    for gx in (gx0, gx1):
        st.cyl((gx, gy, 0), 0.22, 7.4, steel, seg=12)
    st.box(((gx0 + gx1) / 2, gy, 7.2), (gx1 - gx0, 0.3, 0.3), steel)
    st.box(((gx0 + gx1) / 2, gy, 6.5), (gx1 - gx0, 0.25, 0.25), steel)
    for cxs, w, txt, sub in ((gx0 + 4.0, 6.2, "新宿", "Shinjuku"), (gx1 - 3.6, 5.6, "中野", "Nakano")):
        st.box((cxs, gy - 0.25, 5.7), (w, 0.08, 2.6), sign_blue)
        st.box((cxs, gy - 0.30, 5.7), (w - 0.2, 0.02, 2.4), sign_blue)
        ta.text(C_SIGN, txt, (cxs - 0.7, gy - 0.32, 6.05), (math.radians(90), 0, 0), 1.45, sign_white, 0.003)
        ta.text(C_SIGN, sub, (cxs - 0.7, gy - 0.32, 4.85), (math.radians(90), 0, 0), 0.55, sign_white, 0.003)
        ax = cxs + w / 2 - 1.1                                          # 箭头 ↑：杆 + 三角
        st.box((ax, gy - 0.33, 5.35), (0.32, 0.02, 1.3), sign_white)
        o = st.mark()
        st.v += [(ax - 0.55, gy - 0.34, 5.95), (ax + 0.55, gy - 0.34, 5.95), (ax, gy - 0.34, 6.75)]
        st.f.append((o, o + 1, o + 2)); st.fm.append(st._mi(sign_white))
    # 信号灯（日本的横排三色灯）在路口前
    sig_g = tp.mat("Signal_Green_On", (0.1, 0.9, 0.7), 0.3, emit=8.0 + 10 * LT)
    sig_off = tp.mat("Signal_Off", (0.12, 0.12, 0.13), 0.4)
    sig_box = tp.mat("Signal_Box", (0.25, 0.27, 0.28), 0.5)
    for cy in (58.0, 190.0):
        for s in (-1, 1):
            px = s * (road_half + 0.8)
            py = cy - 6.0 * (-s) if s < 0 else cy + 6.0
            py = cy - 5.0 if s < 0 else cy + 5.0
            st.cyl((px, py, 0), 0.14, 6.2, steel, seg=10)
            arm = -s * 7.5
            st.tube((px, py, 6.0), (px + arm, py, 6.0), 0.08, 0.06, steel, seg=8)
            hx = px + arm * 0.8
            st.box((hx, py, 6.0), (1.3, 0.35, 0.45), sig_box)
            for k, m in enumerate((sig_g, sig_off, sig_off) if s < 0 else (sig_off, sig_off, sig_g)):
                st.cyl((hx - 0.42 + 0.42 * k, py - 0.18 * (-s if False else 1) * (1 if s < 0 else -1), 6.0), 0.15, 0.05,
                       m, seg=12, axis="Y")
    # 路灯（高的弯杆）
    lamp_m = tp.mat("StreetLamp_Head", (1.0, 0.92, 0.78), 0.3, emit=0.5 + 12 * LT)
    for s in (-1, 1):
        y = 12.0
        while y < 420:
            px = s * (road_half + 0.6)
            st.cyl((px, y, 0), 0.12, 9.5, steel, seg=10, r2=0.08)
            st.tube((px, y, 9.5), (px - s * 2.2, y, 10.0), 0.07, 0.06, steel, seg=6)
            st.box((px - s * 2.5, y, 9.9), (0.9, 0.35, 0.18), lamp_m)
            y += 32.0
    st.build(C_DET, bevel=0.01)

    shot.finish_foliage(fol)
    shot.precip(P, (-14, 14), (1.0, 60.0), zr=(0.0, 16.0))

    # ================= 灯光、太阳、天空、相机 =================
    if LT > 0.5:
        tl = bpy.data.materials.get("P_Tail_Light")
        if tl:
            b = tl.node_tree.nodes.get("Principled BSDF")
            ta.set_in(b, ("Emission Color", "Emission"), (1.0, 0.08, 0.05, 1))
            ta.set_in(b, "Emission Strength", 8.0 * LT)
        hl = bpy.data.materials.get("P_Car_Light")
        if hl:
            b = hl.node_tree.nodes.get("Principled BSDF")
            ta.set_in(b, ("Emission Color", "Emission"), (1.0, 0.95, 0.85, 1))
            ta.set_in(b, "Emission Strength", 10.0 * LT)
    # 白天：太阳在左前方（左边楼的影子横过马路）；黄昏：夕阳正好卡在马路尽头的楼群之间，逆光
    az = {"DUSK": 6.0, "MORNING": -60.0}.get(mode, -52.0)
    elev = {"DUSK": 4.5, "MORNING": 10.0, "DAY": 40.0}.get(mode)
    shot.sun_and_sky(P, mode, az=az, elev=elev)
    shot.mist(30.0, 1400.0)
    shot.camera(CAM, (-1.5, 400.0, DECK_Z + 34.0), lens=24.0)


if __name__ == "__main__":
    shot.main(build, "DAY", "tokyo_overpass")
