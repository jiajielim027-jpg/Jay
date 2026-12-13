"""
黄昏东京小巷 · Tokyo Dusk Alley
================================
新海诚风格（黄昏逆光、电线、晚霞）的东京小巷基础场景生成脚本。

用法：
  1. 打开 Blender（4.2 或以上，支持 5.x）
  2. 切到 "Scripting" 工作区 → 打开本文件 → 点 ▶ Run Script
  3. 按小键盘 0 进入相机视角，F12 渲染

也可以命令行渲染：
  blender -b -P tokyo_dusk_alley.py -- --render out.png

注意：脚本会清空当前场景，请在新文件里运行。
"""

import bpy
import math
import random
import sys
from mathutils import Vector

# ---------------------------------------------------------------------------
# 可调参数（改这里就能换氛围）
# ---------------------------------------------------------------------------
SEED = 7                    # 随机种子：换个数字就是另一条街
ALLEY_LENGTH = 130.0        # 小巷长度（米）
ROAD_HALF = 3.2             # 路宽一半（东京小巷大约 6 米宽）
SUN_ELEVATION = 12.0        # 太阳高度（度），越低越"黄昏"
SUN_STRENGTH = 9.0
FOG_DENSITY = 0.0007        # 空气雾浓度（体积光 / 丁达尔效应）
ENGINE = "EEVEE"            # "EEVEE"（快）或 "CYCLES"（真实）
RES = (1920, 1080)
PAINTERLY = True            # 画面"手绘感"：Kuwahara 滤镜（像水彩/厚涂）
LINE_ART = True             # 动漫线稿：Freestyle 描边
CYCLES_SAMPLES = 128

random.seed(SEED)


# ---------------------------------------------------------------------------
# 兼容性小工具（Blender 4.x / 5.x）
# ---------------------------------------------------------------------------
def sock(sockets, *names):
    for n in names:
        if n in sockets:
            return sockets[n]
    raise KeyError(names)


def set_in(node, names, value):
    if isinstance(names, str):
        names = (names,)
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return


def clear_scene():
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                 bpy.data.lights, bpy.data.cameras):
        for block in list(coll):
            coll.remove(block)


def get_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


# ---------------------------------------------------------------------------
# 几何体工具
# ---------------------------------------------------------------------------
def box(name, center, size, mat, coll):
    """以 center 为中心，size=(x,y,z) 的立方体。"""
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    v = [(cx + x * sx, cy + y * sy, cz + z * sz)
         for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
         (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def cylinder(name, base, radius, height, mat, coll, r_top=None, seg=16,
             axis="Z"):
    r_top = radius if r_top is None else r_top
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        v.append((c * radius, s * radius, 0))
        v.append((c * r_top, s * r_top, height))
    for i in range(seg):
        j = (i + 1) % seg
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f.append(tuple(2 * i for i in reversed(range(seg))))
    f.append(tuple(2 * i + 1 for i in range(seg)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = True
    me.update()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = base
    if axis == "X":
        ob.rotation_euler = (0, math.radians(90), 0)
    elif axis == "Y":
        ob.rotation_euler = (math.radians(-90), 0, 0)
    coll.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# 材质
# ---------------------------------------------------------------------------
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, color, rough=0.6, metal=0.0, emit=None, emit_str=0.0):
    m, nodes, links = new_mat(name)
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        set_in(bsdf, ("Emission Color", "Emission"), (*emit, 1))
        set_in(bsdf, "Emission Strength", emit_str)
    return m


def emissive(name, color, strength):
    m, nodes, links = new_mat(name)
    for n in list(nodes):
        nodes.remove(n)
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    links.new(em.outputs[0], out.inputs["Surface"])
    return m


def facade_material(name, palette, lit_chance=0.35, window_w=2.4,
                    floor_h=3.0, mortar=0.75):
    """
    外墙材质：用 Brick 纹理在墙面上程序化生成窗户网格。
    - 每栋楼颜色随机（Object Info > Random）
    - 部分窗户亮起暖色灯光（黄昏时的生活感）
    """
    m, nodes, links = new_mat(name)
    bsdf = nodes.get("Principled BSDF")
    out = nodes.get("Material Output")

    geo = nodes.new("ShaderNodeNewGeometry")
    sep_p = nodes.new("ShaderNodeSeparateXYZ")
    sep_n = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geo.outputs["Position"], sep_p.inputs[0])
    links.new(geo.outputs["Normal"], sep_n.inputs[0])

    absx = nodes.new("ShaderNodeMath"); absx.operation = "ABSOLUTE"
    absz = nodes.new("ShaderNodeMath"); absz.operation = "ABSOLUTE"
    links.new(sep_n.outputs["X"], absx.inputs[0])
    links.new(sep_n.outputs["Z"], absz.inputs[0])

    # u = 朝 X 的墙面用 Y 坐标，朝 Y 的墙面用 X 坐标
    mix_u = nodes.new("ShaderNodeMix"); mix_u.data_type = "FLOAT"
    links.new(absx.outputs[0], mix_u.inputs["Factor"])
    links.new(sep_p.outputs["X"], mix_u.inputs[2])
    links.new(sep_p.outputs["Y"], mix_u.inputs[3])
    comb = nodes.new("ShaderNodeCombineXYZ")
    links.new(mix_u.outputs[0], comb.inputs["X"])
    links.new(sep_p.outputs["Z"], comb.inputs["Y"])

    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.squash = 1.0
    links.new(comb.outputs[0], brick.inputs["Vector"])
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = mortar
    brick.inputs["Mortar Smooth"].default_value = 0.05
    brick.inputs["Brick Width"].default_value = window_w
    brick.inputs["Row Height"].default_value = floor_h
    brick.inputs["Color1"].default_value = (0, 0, 0, 1)
    brick.inputs["Color2"].default_value = (1, 1, 1, 1)
    brick.inputs["Mortar"].default_value = (0, 0, 0, 1)

    # 窗户遮罩 = (1 - mortar) * (1 - |normal.z|)
    inv = nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    links.new(brick.outputs[1], inv.inputs[1])
    inv_z = nodes.new("ShaderNodeMath"); inv_z.operation = "SUBTRACT"
    inv_z.inputs[0].default_value = 1.0
    links.new(absz.outputs[0], inv_z.inputs[1])
    win = nodes.new("ShaderNodeMath"); win.operation = "MULTIPLY"
    links.new(inv.outputs[0], win.inputs[0])
    links.new(inv_z.outputs[0], win.inputs[1])
    win_sharp = nodes.new("ShaderNodeMath"); win_sharp.operation = "GREATER_THAN"
    win_sharp.inputs[1].default_value = 0.5
    links.new(win.outputs[0], win_sharp.inputs[0])

    # 随机亮灯
    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(brick.outputs[0], bw.inputs[0])
    lit = nodes.new("ShaderNodeMath"); lit.operation = "GREATER_THAN"
    lit.inputs[1].default_value = 1.0 - lit_chance
    links.new(bw.outputs[0], lit.inputs[0])
    lit_mask = nodes.new("ShaderNodeMath"); lit_mask.operation = "MULTIPLY"
    links.new(lit.outputs[0], lit_mask.inputs[0])
    links.new(win_sharp.outputs[0], lit_mask.inputs[1])

    # 墙面颜色：每栋楼随机
    info = nodes.new("ShaderNodeObjectInfo")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    for i, col in enumerate(palette):
        pos = i / len(palette)
        e = els[i] if i < len(els) else els.new(pos)
        e.position = pos
        e.color = (*col, 1)
    links.new(info.outputs["Random"], ramp.inputs[0])

    # 墙面污渍（真实感）
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.6
    noise.inputs["Detail"].default_value = 8.0
    dirt = nodes.new("ShaderNodeMix"); dirt.data_type = "RGBA"
    dirt.blend_type = "MULTIPLY"
    dirt.inputs["Factor"].default_value = 0.35
    links.new(ramp.outputs[0], dirt.inputs[6])
    links.new(noise.outputs["Color"], dirt.inputs[7])

    glass = (0.04, 0.05, 0.08, 1)
    col_mix = nodes.new("ShaderNodeMix"); col_mix.data_type = "RGBA"
    links.new(win_sharp.outputs[0], col_mix.inputs["Factor"])
    links.new(dirt.outputs[2], col_mix.inputs[6])
    col_mix.inputs[7].default_value = glass
    links.new(col_mix.outputs[2], bsdf.inputs["Base Color"])

    rough = nodes.new("ShaderNodeMix"); rough.data_type = "FLOAT"
    links.new(win_sharp.outputs[0], rough.inputs["Factor"])
    rough.inputs[2].default_value = 0.85
    rough.inputs[3].default_value = 0.08
    links.new(rough.outputs[0], bsdf.inputs["Roughness"])

    # 灯光颜色：有暖黄也有荧光白
    lc = nodes.new("ShaderNodeValToRGB")
    lc.color_ramp.elements[0].color = (1.0, 0.62, 0.28, 1)
    lc.color_ramp.elements[1].color = (0.95, 0.92, 0.80, 1)
    links.new(info.outputs["Random"], lc.inputs[0])
    links.new(lc.outputs[0], sock(bsdf.inputs, "Emission Color", "Emission"))
    estr = nodes.new("ShaderNodeMath"); estr.operation = "MULTIPLY"
    estr.inputs[1].default_value = 4.0
    links.new(lit_mask.outputs[0], estr.inputs[0])
    links.new(estr.outputs[0], bsdf.inputs["Emission Strength"])
    return m


def asphalt_material():
    """湿润沥青：有积水的地方变得光滑，会倒映晚霞。"""
    m, nodes, links = new_mat("Asphalt_Wet")
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")

    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 80
    grain.inputs["Detail"].default_value = 6
    links.new(coord.outputs["Object"], grain.inputs["Vector"])
    gramp = nodes.new("ShaderNodeValToRGB")
    gramp.color_ramp.elements[0].color = (0.035, 0.035, 0.04, 1)
    gramp.color_ramp.elements[1].color = (0.11, 0.105, 0.11, 1)
    links.new(grain.outputs["Fac"], gramp.inputs[0])
    links.new(gramp.outputs[0], bsdf.inputs["Base Color"])

    puddle = nodes.new("ShaderNodeTexNoise")
    puddle.inputs["Scale"].default_value = 0.35
    puddle.inputs["Detail"].default_value = 4
    links.new(coord.outputs["Object"], puddle.inputs["Vector"])
    pr = nodes.new("ShaderNodeMapRange")
    pr.inputs["From Min"].default_value = 0.48
    pr.inputs["From Max"].default_value = 0.56
    pr.inputs["To Min"].default_value = 0.55
    pr.inputs["To Max"].default_value = 0.03
    links.new(puddle.outputs["Fac"], pr.inputs["Value"])
    links.new(pr.outputs[0], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    links.new(grain.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m


def sign_material(name, base, glow):
    """招牌：发光底色 + 程序化"文字块"。"""
    m, nodes, links = new_mat(name)
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 3.0
    brick.inputs["Mortar Size"].default_value = 0.12
    brick.inputs["Brick Width"].default_value = 0.6
    brick.inputs["Row Height"].default_value = 0.6
    brick.inputs["Color1"].default_value = (*glow, 1)
    brick.inputs["Color2"].default_value = (*base, 1)
    brick.inputs["Mortar"].default_value = (*base, 1)
    links.new(coord.outputs["Generated"], brick.inputs["Vector"])
    links.new(brick.outputs[0], bsdf.inputs["Base Color"])
    links.new(brick.outputs[0], sock(bsdf.inputs, "Emission Color", "Emission"))
    bsdf.inputs["Emission Strength"].default_value = 1.8
    bsdf.inputs["Roughness"].default_value = 0.3
    return m


# ---------------------------------------------------------------------------
# 天空：新海诚式晚霞渐变 + 太阳光晕 + 云层
# ---------------------------------------------------------------------------
def build_sky(sun_dir):
    world = bpy.data.worlds.get("ShinkaiSky") or bpy.data.worlds.new("ShinkaiSky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    for n in list(nodes):
        nodes.remove(n)

    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    links.new(bg.outputs[0], out.inputs["Surface"])

    tc = nodes.new("ShaderNodeTexCoord")
    d = nodes.new("ShaderNodeVectorMath"); d.operation = "NORMALIZE"
    links.new(tc.outputs["Generated"], d.inputs[0])
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(d.outputs[0], sep.inputs[0])

    # 高度渐变：地平线橙黄 → 粉 → 薰衣草紫 → 蓝 → 深蓝
    zr = nodes.new("ShaderNodeMapRange")
    zr.inputs["From Min"].default_value = -0.05
    zr.inputs["From Max"].default_value = 0.75
    links.new(sep.outputs["Z"], zr.inputs["Value"])
    grad = nodes.new("ShaderNodeValToRGB")
    cr = grad.color_ramp
    stops = [
        (0.00, (1.00, 0.42, 0.12)),
        (0.06, (1.00, 0.55, 0.28)),
        (0.12, (1.00, 0.38, 0.42)),
        (0.22, (0.72, 0.32, 0.78)),
        (0.38, (0.22, 0.34, 0.92)),
        (1.00, (0.03, 0.08, 0.38)),
    ]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e = cr.elements.new(p)
        e.color = (*c, 1)
    links.new(zr.outputs[0], grad.inputs[0])

    # 太阳光晕
    dot = nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    links.new(d.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = sun_dir
    dmax = nodes.new("ShaderNodeMath"); dmax.operation = "MAXIMUM"
    dmax.inputs[1].default_value = 0.0
    links.new(dot.outputs["Value"], dmax.inputs[0])
    halo = nodes.new("ShaderNodeMath"); halo.operation = "POWER"
    halo.inputs[1].default_value = 18.0
    links.new(dmax.outputs[0], halo.inputs[0])
    core = nodes.new("ShaderNodeMath"); core.operation = "POWER"
    core.inputs[1].default_value = 900.0
    links.new(dmax.outputs[0], core.inputs[0])
    core_s = nodes.new("ShaderNodeMath"); core_s.operation = "MULTIPLY"
    core_s.inputs[1].default_value = 40.0
    links.new(core.outputs[0], core_s.inputs[0])
    halo_s = nodes.new("ShaderNodeMath"); halo_s.operation = "MULTIPLY"
    halo_s.inputs[1].default_value = 2.2
    links.new(halo.outputs[0], halo_s.inputs[0])
    glow = nodes.new("ShaderNodeMath"); glow.operation = "ADD"
    links.new(core_s.outputs[0], glow.inputs[0])
    links.new(halo_s.outputs[0], glow.inputs[1])

    sky_glow = nodes.new("ShaderNodeMix"); sky_glow.data_type = "RGBA"
    sky_glow.blend_type = "ADD"
    links.new(glow.outputs[0], sky_glow.inputs["Factor"])
    links.new(grad.outputs[0], sky_glow.inputs[6])
    sky_glow.inputs[7].default_value = (1.0, 0.75, 0.45, 1)

    # 云层：把视线方向投影到高空平面上
    zc = nodes.new("ShaderNodeMath"); zc.operation = "MAXIMUM"
    zc.inputs[1].default_value = 0.03
    links.new(sep.outputs["Z"], zc.inputs[0])
    px = nodes.new("ShaderNodeMath"); px.operation = "DIVIDE"
    py = nodes.new("ShaderNodeMath"); py.operation = "DIVIDE"
    links.new(sep.outputs["X"], px.inputs[0]); links.new(zc.outputs[0], px.inputs[1])
    links.new(sep.outputs["Y"], py.inputs[0]); links.new(zc.outputs[0], py.inputs[1])
    pc = nodes.new("ShaderNodeCombineXYZ")
    links.new(px.outputs[0], pc.inputs["X"])
    links.new(py.outputs[0], pc.inputs["Y"])
    pc.inputs["Z"].default_value = 3.7
    cloud = nodes.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value = 0.35
    cloud.inputs["Detail"].default_value = 10
    set_in(cloud, "Roughness", 0.6)
    set_in(cloud, "Distortion", 0.4)
    links.new(pc.outputs[0], cloud.inputs["Vector"])
    cmask = nodes.new("ShaderNodeMapRange")
    cmask.inputs["From Min"].default_value = 0.47
    cmask.inputs["From Max"].default_value = 0.60
    links.new(cloud.outputs["Fac"], cmask.inputs["Value"])
    # 地平线附近淡出
    hfade = nodes.new("ShaderNodeMapRange")
    hfade.inputs["From Min"].default_value = 0.02
    hfade.inputs["From Max"].default_value = 0.14
    links.new(sep.outputs["Z"], hfade.inputs["Value"])
    cm = nodes.new("ShaderNodeMath"); cm.operation = "MULTIPLY"
    links.new(cmask.outputs[0], cm.inputs[0])
    links.new(hfade.outputs[0], cm.inputs[1])
    cm2 = nodes.new("ShaderNodeMath"); cm2.operation = "MULTIPLY"
    cm2.inputs[1].default_value = 0.92
    links.new(cm.outputs[0], cm2.inputs[0])

    # 云的颜色：靠近太阳是金粉色（被照亮的云底），远离太阳是紫灰
    cloud_col = nodes.new("ShaderNodeMix"); cloud_col.data_type = "RGBA"
    hl = nodes.new("ShaderNodeMath"); hl.operation = "POWER"
    hl.inputs[1].default_value = 2.5
    links.new(dmax.outputs[0], hl.inputs[0])
    links.new(hl.outputs[0], cloud_col.inputs["Factor"])
    cloud_col.inputs[6].default_value = (0.55, 0.38, 0.62, 1)
    cloud_col.inputs[7].default_value = (1.6, 0.85, 0.55, 1)

    final = nodes.new("ShaderNodeMix"); final.data_type = "RGBA"
    links.new(cm2.outputs[0], final.inputs["Factor"])
    links.new(sky_glow.outputs[2], final.inputs[6])
    links.new(cloud_col.outputs[2], final.inputs[7])
    links.new(final.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0


# ---------------------------------------------------------------------------
# 场景
# ---------------------------------------------------------------------------
def build():
    clear_scene()
    C_ROAD = get_collection("01_Road")
    C_BLD = get_collection("02_Buildings")
    C_PROP = get_collection("03_Props")
    C_WIRE = get_collection("04_Poles_Wires")
    C_BG = get_collection("05_Skyline")
    C_FX = get_collection("06_Light_FX")

    # ---- 材质 ----
    M_ASPH = asphalt_material()
    M_LINE = principled("RoadPaint_White", (0.85, 0.85, 0.82), 0.5)
    M_CONC = principled("Concrete", (0.42, 0.41, 0.40), 0.9)
    M_METAL = principled("Metal_Dark", (0.08, 0.08, 0.09), 0.4, 0.8)
    M_POLE = principled("Pole_Concrete", (0.55, 0.54, 0.52), 0.85)
    M_WIRE = principled("Wire", (0.01, 0.01, 0.01), 0.5)
    M_AC = principled("AC_Unit", (0.78, 0.78, 0.74), 0.5)
    M_RAIL = principled("Rail", (0.30, 0.31, 0.33), 0.5, 0.6)
    M_PLANT = principled("Plant", (0.05, 0.16, 0.05), 0.8)
    M_POT = principled("Pot", (0.35, 0.18, 0.10), 0.7)
    M_ORANGE = principled("Orange_Paint", (0.9, 0.35, 0.05), 0.5)
    M_MIRROR = principled("Mirror", (0.9, 0.9, 0.9), 0.02, 1.0)
    M_LAMP = emissive("Lamp_Warm", (1.0, 0.75, 0.45), 15)
    M_VEND_FRONT = emissive("Vending_Front", (0.9, 0.95, 1.0), 2.5)
    M_STORE = emissive("Store_Glass", (1.0, 0.86, 0.66), 1.6)

    M_FACADE = facade_material(
        "Facade_Residential",
        palette=[(0.78, 0.72, 0.62), (0.70, 0.70, 0.68), (0.82, 0.80, 0.74),
                 (0.55, 0.45, 0.38), (0.62, 0.64, 0.66), (0.86, 0.84, 0.80)],
        lit_chance=0.32)
    M_SKYLINE = facade_material(
        "Facade_Skyline",
        palette=[(0.30, 0.32, 0.40), (0.25, 0.27, 0.35), (0.35, 0.36, 0.42)],
        lit_chance=0.25, window_w=3.0, floor_h=3.8, mortar=0.9)

    sign_mats = [
        sign_material("Sign_Pink", (0.9, 0.2, 0.45), (1.0, 0.9, 0.95)),
        sign_material("Sign_Cyan", (0.1, 0.65, 0.85), (0.95, 1.0, 1.0)),
        sign_material("Sign_Yellow", (1.0, 0.75, 0.1), (0.2, 0.05, 0.02)),
        sign_material("Sign_Red", (0.85, 0.08, 0.06), (1.0, 0.95, 0.85)),
        sign_material("Sign_White", (0.95, 0.95, 0.9), (0.1, 0.15, 0.4)),
    ]
    vend_body = [principled("Vend_Red", (0.75, 0.05, 0.05), 0.35),
                 principled("Vend_Blue", (0.05, 0.20, 0.65), 0.35),
                 principled("Vend_White", (0.85, 0.85, 0.85), 0.35)]
    drink_mats = [emissive(f"Drink_{i}", c, 3) for i, c in enumerate(
        [(1, .2, .2), (.2, .5, 1), (1, .8, .2), (.3, .9, .4), (1, 1, 1), (.9, .4, .1)])]

    # ---- 道路 ----
    L = ALLEY_LENGTH
    box("Road", (0, L / 2 - 10, -0.05), (ROAD_HALF * 2, L + 20, 0.1), M_ASPH, C_ROAD)
    for sx in (-1, 1):
        box(f"SideLine_{sx}", (sx * (ROAD_HALF - 0.45), L / 2 - 10, 0.004),
            (0.15, L + 20, 0.01), M_LINE, C_ROAD)
    # 十字路口
    CROSS_Y, CROSS_W = 42.0, 9.0
    box("CrossRoad", (0, CROSS_Y, -0.049), (200, CROSS_W, 0.1), M_ASPH, C_ROAD)
    box("StopLine", (0, CROSS_Y - CROSS_W / 2 - 3.2, 0.005), (ROAD_HALF * 2 - 1, 0.4, 0.01), M_LINE, C_ROAD)
    # 斑马线
    x = -ROAD_HALF + 0.5
    while x < ROAD_HALF - 0.4:
        box("Crosswalk", (x, CROSS_Y - CROSS_W / 2 - 1.5, 0.005), (0.45, 2.5, 0.01), M_LINE, C_ROAD)
        x += 0.9
    # 窨井盖
    for y in (6, 21, 33, 60, 85):
        cylinder("Manhole", (random.uniform(-1, 1), y, 0.0), 0.32, 0.012, M_METAL, C_ROAD, seg=24)

    # ---- 两侧建筑 ----
    def building_row(side):
        y = -8.0
        idx = 0
        while y < L:
            if CROSS_Y - CROSS_W / 2 - 0.5 < y < CROSS_Y + CROSS_W / 2:
                y = CROSS_Y + CROSS_W / 2 + 0.3
                continue
            w = random.uniform(5, 10)
            depth = random.uniform(8, 13)
            # 越远越高，形成纵深感
            far = min(1.0, max(0.0, (y - 10) / 80))
            h = random.uniform(6.5, 12) + far * random.uniform(2, 10)
            gap = random.uniform(0.15, 0.8)
            inner = ROAD_HALF + random.uniform(0.0, 0.6)
            cx = side * (inner + depth / 2)
            cy = y + w / 2
            b = box(f"Bld_{'L' if side < 0 else 'R'}_{idx:02d}", (cx, cy, h / 2),
                    (depth, w, h), M_FACADE, C_BLD)
            face_x = side * inner  # 朝向小巷的墙面

            # 屋顶护栏 / 水箱
            box("RoofParapet", (cx, cy, h + 0.45), (depth, w, 0.9), M_CONC, C_BLD).display_type = "TEXTURED"
            if random.random() < 0.4:
                cylinder("WaterTank", (cx + random.uniform(-2, 2), cy, h + 0.9), 0.9, 1.6, M_AC, C_PROP)

            kind = random.random()
            if kind < 0.45 or cy < 8:   # 镜头最近处不放商铺，避免大块发光挡画面
                # 住宅：阳台 + 栏杆 + 空调外机 + 晾衣服
                floors = int(h // 3)
                for f in range(1, floors):
                    z = f * 3.0
                    box("Balcony", (face_x - side * 0.5, cy, z), (1.0, w * 0.85, 0.15), M_CONC, C_BLD)
                    box("Railing", (face_x - side * 0.98, cy, z + 0.55), (0.04, w * 0.85, 1.0), M_RAIL, C_BLD)
                    if random.random() < 0.7:
                        box("AC", (face_x - side * 0.4, cy + random.uniform(-w / 3, w / 3), z + 0.38),
                            (0.3, 0.8, 0.6), M_AC, C_PROP)
                    if random.random() < 0.3:
                        cloth = principled("Laundry", (random.random(), random.random(), random.random()), 0.9)
                        for k in range(random.randint(2, 4)):
                            box("Laundry", (face_x - side * 0.75, cy - w / 4 + k * 0.6, z + 1.3),
                                (0.02, 0.45, 0.65), cloth, C_PROP)
            else:
                # 商铺：一楼发光店面 + 雨棚 + 竖招牌
                box("ShopFront", (face_x - side * 0.02, cy, 1.3), (0.05, w * 0.55, 2.0), M_STORE, C_BLD)
                box("Awning", (face_x - side * 0.6, cy, 2.9), (1.2, w * 0.9, 0.12),
                    random.choice(sign_mats), C_PROP)
                if random.random() < 0.8:
                    sh = random.uniform(2.5, min(7, h - 3))
                    s = box("VSign", (face_x - side * 0.55, cy + random.uniform(-w / 3, w / 3), 3.6 + sh / 2),
                            (0.9, 0.18, sh), random.choice(sign_mats), C_PROP)
                    box("SignBracket", (face_x - side * 0.1, s.location.y, 3.6 + sh / 2),
                        (0.2, 0.08, sh * 0.8), M_METAL, C_PROP)
                for _ in range(random.randint(0, 2)):
                    box("AC", (face_x - side * 0.2, cy + random.uniform(-w / 3, w / 3),
                               random.uniform(4, h - 1)), (0.35, 0.8, 0.6), M_AC, C_PROP)

            # 门口盆栽
            if random.random() < 0.35:
                for k in range(random.randint(1, 3)):
                    px, py = face_x - side * 0.3, cy + w / 2 - 0.5 - k * 0.5
                    cylinder("Pot", (px, py, 0), 0.16, 0.35, M_POT, C_PROP, r_top=0.2)
                    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.28, subdivisions=2,
                                                          location=(px, py, 0.6))
                    pl = bpy.context.active_object
                    pl.data.materials.append(M_PLANT)
                    for c in pl.users_collection:
                        c.objects.unlink(pl)
                    C_PROP.objects.link(pl)
            y += w + gap
            idx += 1

    building_row(-1)
    building_row(1)

    # 倒角：动漫背景里建筑边缘会有一条细细的高光，倒角让边缘接到光
    for ob in list(C_BLD.objects) + list(C_PROP.objects):
        if ob.type == "MESH" and ob.name.startswith(("Bld", "VSign", "Vending", "Balcony", "RoofParapet", "Awning", "AC")):
            mod = ob.modifiers.new("Bevel", "BEVEL")
            mod.width = 0.04 if not ob.name.startswith("Bld") else 0.08
            mod.segments = 2
            mod.limit_method = "ANGLE"

    # ---- 自动贩卖机（右侧近景）----
    vx = ROAD_HALF - 0.05
    for i in range(3):
        vy = 4.0 + i * 1.05
        body = random.choice(vend_body)
        box("Vending", (vx - 0.4, vy, 0.92), (0.8, 1.0, 1.83), body, C_PROP)
        box("VendPanel", (vx - 0.81, vy, 1.25), (0.02, 0.85, 0.9), M_VEND_FRONT, C_PROP)
        for r in range(3):
            for c in range(6):
                box("Drink", (vx - 0.83, vy - 0.35 + c * 0.14, 1.0 + r * 0.25),
                    (0.03, 0.08, 0.16), random.choice(drink_mats), C_PROP)
        box("VendSlot", (vx - 0.82, vy, 0.35), (0.03, 0.6, 0.2), M_METAL, C_PROP)

    # ---- 路口反光镜 ----
    mx, my = -ROAD_HALF + 0.3, CROSS_Y - CROSS_W / 2 - 0.4
    cylinder("MirrorPole", (mx, my, 0), 0.04, 3.0, M_ORANGE, C_PROP)
    m = cylinder("CurveMirror", (mx + 0.15, my, 2.8), 0.4, 0.05, M_MIRROR, C_PROP, seg=24, axis="Y")
    m.rotation_euler = (math.radians(-90), 0, math.radians(30))
    cylinder("MirrorRim", (mx + 0.15, my - 0.03, 2.8), 0.43, 0.04, M_ORANGE, C_PROP, seg=24, axis="Y").rotation_euler = (math.radians(-90), 0, math.radians(30))

    # ---- 电线杆 + 电线（新海诚灵魂）----
    pole_x = -ROAD_HALF + 0.35
    poles = []
    y = 1.0
    while y < L:
        if CROSS_Y - CROSS_W / 2 < y < CROSS_Y + CROSS_W / 2:
            y += 4
            continue
        poles.append(y)
        y += random.uniform(13, 17)

    arm_offsets = [(-0.75, 9.6), (-0.3, 9.6), (0.3, 9.6), (0.75, 9.6),
                   (-0.6, 10.4), (0.0, 10.4), (0.6, 10.4)]
    for py in poles:
        cylinder("Pole", (pole_x, py, 0), 0.19, 11.0, M_POLE, C_WIRE, r_top=0.13)
        box("CrossArm", (pole_x, py, 9.55), (1.8, 0.1, 0.1), M_METAL, C_WIRE)
        box("CrossArm", (pole_x, py, 10.35), (1.5, 0.1, 0.1), M_METAL, C_WIRE)
        for ox, oz in arm_offsets:
            cylinder("Insulator", (pole_x + ox, py, oz + 0.05), 0.04, 0.12, M_AC, C_WIRE)
        if random.random() < 0.55:
            cylinder("Transformer", (pole_x + 0.45, py, 7.2), 0.32, 1.0, M_AC, C_WIRE)
            cylinder("Transformer", (pole_x - 0.45, py, 7.2), 0.32, 1.0, M_AC, C_WIRE)
        # 路灯
        box("LampArm", (pole_x + 0.6, py, 5.2), (1.2, 0.06, 0.06), M_METAL, C_WIRE)
        box("LampHead", (pole_x + 1.2, py, 5.12), (0.4, 0.18, 0.08), M_LAMP, C_WIRE)
        ld = bpy.data.lights.new("StreetLamp", "POINT")
        ld.energy = 120
        ld.color = (1.0, 0.72, 0.45)
        ld.shadow_soft_size = 0.2
        lo = bpy.data.objects.new("StreetLamp", ld)
        lo.location = (pole_x + 1.2, py, 4.95)
        C_FX.objects.link(lo)
        # 小广告牌
        if random.random() < 0.6:
            box("PoleAd", (pole_x + 0.2, py, 2.4), (0.04, 0.35, 1.2),
                random.choice(sign_mats), C_WIRE)

    wire_curve = bpy.data.curves.new("Wires", "CURVE")
    wire_curve.dimensions = "3D"
    wire_curve.bevel_depth = 0.012
    wire_curve.bevel_resolution = 1

    def add_wire(p0, p1, sag, n=24):
        sp = wire_curve.splines.new("POLY")
        sp.points.add(n - 1)
        for i in range(n):
            t = i / (n - 1)
            p = p0.lerp(p1, t)
            p.z -= sag * 4 * t * (1 - t)
            sp.points[i].co = (p.x, p.y, p.z, 1)

    for a, b in zip(poles, poles[1:]):
        for ox, oz in arm_offsets:
            add_wire(Vector((pole_x + ox, a, oz)), Vector((pole_x + ox, b, oz)),
                     random.uniform(0.35, 0.8))
        # 通讯线（更低更粗）
        add_wire(Vector((pole_x + 0.2, a, 6.3)), Vector((pole_x + 0.2, b, 6.3)), 0.5)
        add_wire(Vector((pole_x - 0.2, a, 6.0)), Vector((pole_x - 0.2, b, 6.0)), 0.6)
    # 引入线：从电线杆斜拉到对面房子
    for py in poles:
        for _ in range(random.randint(1, 3)):
            add_wire(Vector((pole_x + 0.3, py, random.uniform(6.0, 9.5))),
                     Vector((ROAD_HALF + 0.1, py + random.uniform(-6, 6), random.uniform(4, 7))),
                     random.uniform(0.2, 0.5), n=16)
    # 横穿十字路口的电线
    for i in range(5):
        add_wire(Vector((pole_x + random.uniform(-0.7, 0.7), poles[1] if len(poles) > 1 else 15, 9.6 + (i % 2) * 0.8)),
                 Vector((pole_x + random.uniform(-0.7, 0.7), CROSS_Y + CROSS_W / 2 + 3, 9.6 + (i % 2) * 0.8)),
                 0.9)
    wire_ob = bpy.data.objects.new("Wires", wire_curve)
    wire_curve.materials.append(M_WIRE)
    C_WIRE.objects.link(wire_ob)

    # ---- 远景高楼（新宿式天际线）----
    for i in range(40):
        bx = random.choice([-1, 1]) * random.uniform(30, 110)
        by = random.uniform(170, 420)
        bw = random.uniform(14, 40)
        bh = random.uniform(40, 190) * (1.0 if abs(bx) > 12 else 1.2)
        box(f"Tower_{i:02d}", (bx, by, bh / 2), (bw, bw * random.uniform(0.7, 1.3), bh),
            M_SKYLINE, C_BG)
        if random.random() < 0.4:  # 屋顶航空障碍灯
            box("AviationLight", (bx, by, bh + 0.5), (0.8, 0.8, 0.8),
                emissive("Aviation_Red", (1, 0.05, 0.02), 40), C_BG)
    # 中景屋顶
    for i in range(60):
        bx = random.choice([-1, 1]) * random.uniform(18, 70)
        by = random.uniform(-5, 160)
        bh = random.uniform(6, 30)
        box(f"MidBld_{i:02d}", (bx, by, bh / 2), (random.uniform(8, 18), random.uniform(8, 18), bh),
            M_FACADE, C_BG)

    # 远景/中景不挡夕阳（动漫背景的光是"为画面服务"的，不必完全物理正确）
    for ob in C_BG.objects:
        try:
            ob.visible_shadow = False
        except AttributeError:
            ob.cycles_visibility.shadow = False

    # ---- 体积雾（丁达尔光）----
    vol = box("Atmosphere", (0, 180, 60), (400, 420, 140), None, C_FX)
    vm, vn, vl = new_mat("Atmosphere_Volume")
    vn.remove(vn.get("Principled BSDF"))
    pv = vn.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (1.0, 0.85, 0.75, 1)
    pv.inputs["Density"].default_value = FOG_DENSITY
    set_in(pv, "Anisotropy", 0.65)
    vl.new(pv.outputs[0], vn.get("Material Output").inputs["Volume"])
    vol.data.materials.append(vm)
    vol.hide_select = True

    # ---- 太阳（逆光）----
    e = math.radians(SUN_ELEVATION)
    az = math.radians(22)  # 从右前方斜射：左边墙面上半部被夕阳照亮，下半部是蓝色阴影
    sun_dir = Vector((math.sin(az) * math.cos(e), math.cos(az) * math.cos(e), math.sin(e)))
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = SUN_STRENGTH
    sd.color = (1.0, 0.62, 0.38)
    sd.angle = math.radians(1.5)
    so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    C_FX.objects.link(so)

    build_sky(tuple(sun_dir))

    # ---- 相机：低机位、略微仰视，看向夕阳 ----
    cd = bpy.data.cameras.new("Camera")
    cd.lens = 20
    cd.sensor_width = 36
    cam = bpy.data.objects.new("Camera", cd)
    cam.location = (0.9, -6.0, 1.45)
    target = Vector((-0.4, 60.0, 16.0))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


# ---------------------------------------------------------------------------
# 渲染 / 色彩 / 后期
# ---------------------------------------------------------------------------
def setup_render(engine):
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y = RES
    r.resolution_percentage = 100

    if engine == "CYCLES":
        r.engine = "CYCLES"
        sc.cycles.samples = CYCLES_SAMPLES
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.cycles.volume_bounces = 1
        sc.cycles.volume_step_rate = 4.0
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                r.engine = name
                break
            except TypeError:
                continue
        ee = sc.eevee
        for attr, val in (("use_raytracing", True), ("use_shadows", True),
                          ("use_volumetric_shadows", True), ("volumetric_tile_size", "4"),
                          ("volumetric_end", 450.0), ("taa_render_samples", 64),
                          ("use_gtao", True), ("use_bloom", True)):
            try:
                setattr(ee, attr, val)
            except (AttributeError, TypeError):
                pass

    vs = sc.view_settings
    try:
        vs.view_transform = "AgX"
        for look in ("AgX - Punchy", "Punchy"):
            try:
                vs.look = look
                break
            except TypeError:
                pass
    except TypeError:
        vs.view_transform = "Filmic"
    vs.exposure = -0.2

    if LINE_ART:
        setup_line_art(sc)
    setup_compositor(sc)


def setup_line_art(sc):
    """Freestyle 描边：细的深蓝紫线条，不用纯黑，比较像动画背景。"""
    try:
        sc.render.use_freestyle = True
        sc.render.line_thickness_mode = "RELATIVE"
        sc.render.line_thickness = 0.8
        vl = bpy.context.view_layer
        vl.use_freestyle = True
        fs = vl.freestyle_settings
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Lines")
        ls.select_by_visibility = True
        ls.select_silhouette = True
        ls.select_border = True
        ls.select_crease = True
        fs.crease_angle = math.radians(120)
        lst = ls.linestyle
        lst.color = (0.12, 0.08, 0.16)
        lst.thickness = 1.2
        lst.alpha = 0.75
    except Exception as ex:
        print("[tokyo_dusk_alley] line art skipped:", ex)


def setup_compositor(sc):
    """辉光（Bloom）+ 新海诚式调色：亮部暖、暗部偏青蓝。"""
    try:
        if hasattr(sc, "compositing_node_group"):          # Blender 5.x
            tree = bpy.data.node_groups.new("ShinkaiGrade", "CompositorNodeTree")
            sc.compositing_node_group = tree
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput")
        else:                                              # Blender 4.x
            sc.use_nodes = True
            tree = sc.node_tree
            for n in list(tree.nodes):
                tree.nodes.remove(n)
            out = tree.nodes.new("CompositorNodeComposite")
        nodes, links = tree.nodes, tree.links

        rl = nodes.new("CompositorNodeRLayers")

        glare = nodes.new("CompositorNodeGlare")
        if "Type" in glare.inputs:
            glare.inputs["Type"].default_value = "Bloom"
            set_in(glare, "Quality", "High")
            set_in(glare, "Threshold", 0.9)
            set_in(glare, "Strength", 0.6)
            set_in(glare, "Size", 0.7)
        else:
            try:
                glare.glare_type = "BLOOM"
            except TypeError:
                glare.glare_type = "FOG_GLOW"
            glare.quality = "HIGH"
            glare.threshold = 0.9
            try:
                glare.size = 8
                glare.mix = -0.4
            except AttributeError:
                pass
        links.new(rl.outputs["Image"], glare.inputs["Image"])

        cb = nodes.new("CompositorNodeColorBalance")
        lift, gamma, gain = (0.96, 0.98, 1.06), (0.98, 1.0, 1.03), (1.06, 1.0, 0.94)
        if not hasattr(cb, "lift"):                        # Blender 5.x：参数变成了输入接口
            vals = {"Lift": lift, "Gamma": gamma, "Gain": gain}
            for s in cb.inputs:
                if s.name in vals and s.bl_idname == "NodeSocketColor":
                    s.default_value = (*vals[s.name], 1)
        else:
            cb.lift, cb.gamma, cb.gain = lift, gamma, gain
        last = glare.outputs[0]
        if PAINTERLY:
            # Kuwahara（各向异性）= 把写实渲染变成手绘笔触感
            kw = nodes.new("CompositorNodeKuwahara")
            size = max(3.0, sc.render.resolution_x / 260.0)
            if "Type" in kw.inputs:
                kw.inputs["Type"].default_value = "Anisotropic"
                set_in(kw, "Size", size)
                set_in(kw, "Sharpness", 0.8)
                set_in(kw, "Eccentricity", 0.9)
            else:
                kw.variation = "ANISOTROPIC"
                kw.size = int(size)
                kw.sharpness, kw.eccentricity = 0.8, 0.9
            links.new(last, kw.inputs["Image"])
            last = kw.outputs[0]
        links.new(last, sock(cb.inputs, "Image"))

        hs = nodes.new("CompositorNodeHueSat")
        set_in(hs, "Saturation", 1.15)
        links.new(cb.outputs[0], sock(hs.inputs, "Image"))
        links.new(hs.outputs[0], out.inputs[0])
    except Exception as ex:  # 后期失败不影响场景本身
        print("[tokyo_dusk_alley] compositor skipped:", ex)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    engine = ENGINE
    if "--use-cycles" in argv:
        engine = "CYCLES"
    if "--preview" in argv:            # 快速小图测试
        RES = (960, 540)
        CYCLES_SAMPLES = 24
    build()
    setup_render(engine)
    if "--render" in argv:
        i = argv.index("--render")
        path = argv[i + 1] if i + 1 < len(argv) else "//tokyo_dusk_alley.png"
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("[tokyo_dusk_alley] saved:", path)
    else:
        print("[tokyo_dusk_alley] scene built. Press Numpad 0 for camera, F12 to render.")
