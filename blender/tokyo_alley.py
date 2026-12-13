"""
东京小巷 · Tokyo Alley（新海诚风格）
====================================
用脚本自动生成一条有细节的东京小巷：窗框、阳台栏杆、隔板、空调外机、
排水管、日文招牌、卷帘门、电线杆和电线、自动贩卖机、自行车、屋顶水箱和天线……
再加上新海诚式的天空（大朵积云 / 晚霞）和动漫背景式的光影与后期。

参考的做法（YouTube 上的 Blender 动漫背景教程）：
  - mclelun「Simple Blender3D settings to render anime style background art」
    强烈的太阳光 + 有颜色的阴影 + AO + Bloom，再画天空、云、光束
  - YisenCinema（铃芽之旅风格场景）：细节模型 + PBR 贴图
  - CG DASH（涩谷街景）：大量自己做的建筑 + 招牌广告

用法：
  1. 打开 Blender（4.2 或以上，支持 5.x）
  2. 新建文件 → Scripting 工作区 → 打开本文件 → ▶ Run Script
  3. 小键盘 0 看相机，F12 渲染

命令行：
  blender -b -P tokyo_alley.py -- --render out.png
  blender -b -P tokyo_alley.py -- --dusk --render out.png   # 黄昏版

注意：脚本会清空当前场景，请在新文件里运行。
"""

import bpy
import math
import os
import random
import sys
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# 可调参数
# ---------------------------------------------------------------------------
TIME_OF_DAY = "DAY"        # "DAY"：蓝天积云（天气之子 / 铃芽）  "DUSK"：晚霞（你的名字）
                           # "MORNING"：清晨薄雾  "NIGHT"：夜晚（自动贩卖机和招牌的光）
                           # "RAIN"：雨天（湿路面倒影，言叶之庭）  "SNOW"：下雪（秒速五厘米）
SEED = 11                  # 换个数字就是另一条街
ALLEY_LENGTH = 120.0
ROAD_HALF = 3.0            # 路宽一半（东京小巷 5~6 米）
ENGINE = "CYCLES"          # "CYCLES"（推荐）或 "EEVEE"
RES = (1920, 1080)
SAMPLES = 128
PAINTERLY = True           # Kuwahara 手绘笔触滤镜
KUWAHARA = 3.5             # 笔触大小（1920 宽时的像素；以前是 5，太糊）
ANIME_LOOK = False         # （实验，用户觉得太扁，默认关）学 sakura-crossing：冷色补光让阴影有颜色、树冠不自己挡光、远处的线变淡、暗紫亮暖的分色调色
                           #（--classic 关掉，回到以前的样子）
SUPERSAMPLE = 1            # 2 = 先渲染两倍大再缩小，线条和细节更干净（时间约 ×4，采样可以减半）。命令行 --ss 2
FILL = 0.16                # 冷色补光强度（相对太阳）
SHADOW_TINT = (0.36, 0.26, 0.62)   # 暗部往这个颜色抬（蓝紫）
PAPER = (1.0, 0.96, 0.88)  # 亮部往这个颜色靠（暖的纸白）
LINE_ART = True            # 动漫描边（细黑线，AnimeHallway 也有用）
LINE_MODE = "COMPOSITE"    # "COMPOSITE"：后期用法线+深度找边（快，植物自动不描边）
                           # "FREESTYLE"：Blender 的 Freestyle（植物多的时候非常慢）
DUST = True                # 空气中飘的光点
PLANTS = True              # 植物：盆栽、爬墙虎、行道树、杂草（tokyo_props.py）
CLUTTER = True             # 生活感小物件：海报、告示板、垃圾站、贴纸、路地园艺
RIM_GLOW = True            # 建筑和天空交界处的柔光（CG DASH 的 glow 层）
SUN_BEAMS = True           # 光束（CG DASH 的 light rays 层）
SKY_IMAGE = ""             # 手绘天空图片路径（例如 AnimeHallway 的 Background.jpeg）；留空用程序化天空
FONT_PATH = ""             # 日文字体路径；留空会自动在系统里找

# 时间和天气。每个预设决定：太阳、天空、雾、灯光、地面湿不湿、下雨/下雪、调色
#   lights：0 = 白天不开灯，1 = 招牌、路灯、窗户全亮
#   sky_light：天空光（环境光）强度，越低阴影越深
#   wet：路面湿的程度（积水反光），precip：降水 "rain" / "snow"
PRESETS = {
    "DAY": dict(sky="day", sun_elev=46.0, sun_az=-24.0, sun_str=6.5, sun_col=(1.0, 0.9, 0.76),
                fog_col=(0.7, 0.82, 1.0), mist=0.45, lit_windows=0.06, lights=0.0, exposure=-0.1,
                sky_light=0.55, glow_col=(1.0, 0.95, 0.85), beams=1.2,
                grade=((0.97, 0.99, 1.04), (1.0, 1.0, 1.01), (1.04, 1.01, 0.96))),
    "MORNING": dict(sky="morning", sun_elev=16.0, sun_az=-6.0, sun_str=8.0, sun_col=(1.0, 0.84, 0.66),
                    fog_col=(0.95, 0.9, 0.88), mist=0.7, lit_windows=0.05, lights=0.0, exposure=0.35,
                    sky_light=1.0, glow_col=(1.0, 0.9, 0.78), beams=0.9,
                    grade=((0.98, 1.0, 1.05), (1.0, 1.0, 1.02), (1.03, 1.01, 0.97))),
    "DUSK": dict(sky="dusk", sun_elev=11.0, sun_az=-42.0, sun_str=9.0, sun_col=(1.0, 0.58, 0.3),
                 fog_col=(1.0, 0.8, 0.7), mist=0.45, lit_windows=0.4, lights=1.0, exposure=0.0,
                 sky_light=0.6, glow_col=(1.0, 0.7, 0.45), beams=1.8,
                 grade=((0.97, 0.95, 1.06), (0.99, 1.0, 1.02), (1.08, 1.0, 0.9))),
    "NIGHT": dict(sky="night", sun_elev=38.0, sun_az=35.0, sun_str=0.12, sun_col=(0.55, 0.68, 1.0),
                  fog_col=(0.1, 0.12, 0.25), mist=0.4, lit_windows=0.55, lights=1.0, exposure=-1.1,
                  sky_light=0.4, glow_col=(1.0, 0.72, 0.45), beams=None, night=True, rim=False,
                  grade=((0.93, 0.96, 1.12), (0.97, 1.0, 1.06), (1.04, 0.98, 0.94))),
    "RAIN": dict(sky="overcast", sun_elev=55.0, sun_az=-20.0, sun_str=0.9, sun_col=(0.9, 0.95, 1.0),
                 sun_angle=35.0, fog_col=(0.72, 0.78, 0.84), mist=0.6, lit_windows=0.3, lights=0.7,
                 exposure=0.15, sky_light=1.25, glow_col=(0.9, 0.95, 1.0), beams=None, wet=1.0,
                 precip="rain", night=True,
                 grade=((0.97, 1.0, 1.03), (1.0, 1.0, 1.02), (0.98, 1.01, 1.02))),
    "SNOW": dict(sky="snow", sun_elev=55.0, sun_az=-20.0, sun_str=0.8, sun_col=(0.95, 0.97, 1.0),
                 sun_angle=35.0, fog_col=(0.86, 0.89, 0.94), mist=0.7, lit_windows=0.35, lights=0.7,
                 exposure=0.2, sky_light=1.3, glow_col=(1.0, 0.95, 0.9), beams=None, wet=0.45,
                 precip="snow", night=True,
                 grade=((0.98, 1.0, 1.04), (1.0, 1.0, 1.02), (1.0, 1.0, 1.02))),
}
MODES = tuple(PRESETS)

SHOP_NAMES = ["喫茶 さくら", "ラーメン", "居酒屋", "薬局", "クリーニング", "不動産",
              "コインランドリー", "美容室", "焼肉", "酒", "中華料理", "寿司",
              "弁当", "古本", "歯科", "整骨院", "花屋", "パン"]
VSIGN_NAMES = ["スナック", "居酒屋", "カラオケ", "ラーメン", "麻雀", "喫茶",
               "ホテル", "焼鳥", "薬", "酒"]


# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------
def set_in(node, names, value):
    if isinstance(names, str):
        names = (names,)
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def sock(sockets, *names):
    for n in names:
        if n in sockets:
            return sockets[n]
    raise KeyError(names)


def clear_scene():
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                 bpy.data.lights, bpy.data.cameras, bpy.data.collections):
        for block in list(coll):
            coll.remove(block)


def get_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def find_font():
    here = ""
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        pass
    cands = [p for p in (FONT_PATH, os.environ.get("TOKYO_FONT", "")) if p]
    for d in (os.path.join(here, "fonts"), here):
        if d and os.path.isdir(d):
            cands += [os.path.join(d, f) for f in sorted(os.listdir(d))
                      if f.lower().endswith((".ttf", ".otf", ".ttc"))]
    cands += [
        "C:/Windows/Fonts/YuGothB.ttc", "C:/Windows/Fonts/meiryob.ttc",
        "C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/msgothic.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    ]
    for p in cands:
        if os.path.isfile(p):
            try:
                return bpy.data.fonts.load(p, check_existing=True)
            except Exception:
                continue
    print("[tokyo_alley] 没找到日文字体，招牌文字会显示成方块。请设置 FONT_PATH。")
    return None


# ---------------------------------------------------------------------------
# 物件库（tokyo_props.py，要和本文件放在同一个文件夹）
# ---------------------------------------------------------------------------
def _import_props():
    import importlib
    dirs = []
    try:
        dirs.append(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        pass
    for t in bpy.data.texts:                       # 在 Blender 文本编辑器里运行时
        if t.filepath:
            dirs.append(os.path.dirname(bpy.path.abspath(t.filepath)))
    for d in dirs:
        if os.path.isfile(os.path.join(d, "tokyo_props.py")) and d not in sys.path:
            sys.path.insert(0, d)
    import tokyo_props
    return importlib.reload(tokyo_props)


tp = _import_props()
MB = tp.MB


# ---------------------------------------------------------------------------
# 材质
# ---------------------------------------------------------------------------
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt.nodes, nt.links, nt.nodes.get("Principled BSDF")


def plain(name, color, rough=0.6, metal=0.0, emit=None, es=0.0):
    m, n, l, b = new_mat(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        set_in(b, ("Emission Color", "Emission"), (*emit, 1))
        set_in(b, "Emission Strength", es)
    m.diffuse_color = (*color, 1)
    return m


def emissive(name, color, strength):
    m, n, l, b = new_mat(name)
    n.remove(b)
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    l.new(em.outputs[0], n.get("Material Output").inputs["Surface"])
    return m


def _gray_to_color(n, l, value):
    cm = n.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        l.new(value, cm.inputs[k])
    return cm.outputs[0]


def _multiply(n, l, a, b):
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    l.new(a, mx.inputs[6]); l.new(b, mx.inputs[7])
    return mx.outputs[2]


def weathered(name, color, rough=0.8, tiles=None, streaks=0.25):
    """
    外墙：底色 + 小瓷砖缝（日本楼很多是瓷砖外墙）+ 竖向雨水污渍 + 大块色差。
    墙不再是一块纯色，这是"细节感"的重要来源。
    """
    m, n, l, b = new_mat(name)
    tc = n.new("ShaderNodeTexCoord")
    col = n.new("ShaderNodeRGB"); col.outputs[0].default_value = (*color, 1)
    cur = col.outputs[0]
    # 墙面 UV：朝 X 的墙用 (y, z)，朝 Y 的墙用 (x, z)，瓷砖才会贴对方向
    geo = n.new("ShaderNodeNewGeometry")
    sp = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sp.inputs[0])
    sn = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Normal"], sn.inputs[0])
    ax = n.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; l.new(sn.outputs["X"], ax.inputs[0])
    mu = n.new("ShaderNodeMix"); mu.data_type = "FLOAT"
    l.new(ax.outputs[0], mu.inputs["Factor"]); l.new(sp.outputs["X"], mu.inputs[2]); l.new(sp.outputs["Y"], mu.inputs[3])
    uvw = n.new("ShaderNodeCombineXYZ")
    l.new(mu.outputs[0], uvw.inputs["X"]); l.new(sp.outputs["Z"], uvw.inputs["Y"])
    wall_uv = uvw.outputs[0]
    if tiles:
        br = n.new("ShaderNodeTexBrick")
        br.offset = 0.5 if tiles[2] else 0.0
        l.new(wall_uv, br.inputs["Vector"])
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = tiles[0]
        br.inputs["Row Height"].default_value = tiles[1]
        br.inputs["Mortar Size"].default_value = 0.006
        br.inputs["Color1"].default_value = (1, 1, 1, 1)
        br.inputs["Color2"].default_value = (0.9, 0.9, 0.9, 1)
        br.inputs["Mortar"].default_value = (0.75, 0.75, 0.75, 1)
        cur = _multiply(n, l, cur, br.outputs[0])
    # 雨水污渍：Z 方向拉长的噪波
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.9, 0.08, 1.0)      # (横, 竖) 竖向拉长 = 雨水流下的痕迹
    l.new(wall_uv, mp.inputs["Vector"])
    st = n.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 3.0
    st.inputs["Detail"].default_value = 6
    l.new(mp.outputs[0], st.inputs["Vector"])
    sr = n.new("ShaderNodeMapRange")
    sr.inputs["From Min"].default_value = 0.45; sr.inputs["From Max"].default_value = 0.75
    sr.inputs["To Min"].default_value = 1.0; sr.inputs["To Max"].default_value = 1.0 - streaks
    l.new(st.outputs["Fac"], sr.inputs["Value"])
    # 大块色差
    big = n.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.25
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    br2 = n.new("ShaderNodeMapRange")
    br2.inputs["To Min"].default_value = 0.85; br2.inputs["To Max"].default_value = 1.08
    l.new(big.outputs["Fac"], br2.inputs["Value"])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    l.new(sr.outputs[0], mul.inputs[0]); l.new(br2.outputs[0], mul.inputs[1])
    cur = _multiply(n, l, cur, _gray_to_color(n, l, mul.outputs[0]))
    l.new(cur, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*color, 1)
    return m


def glass_mat(name, tint, lit=0.0, lit_col=(1.0, 0.75, 0.45)):
    m, n, l, b = new_mat(name)
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Metallic"].default_value = 0.6
    set_in(b, ("Specular IOR Level", "Specular"), 0.8)
    if lit > 0:
        set_in(b, ("Emission Color", "Emission"), (*lit_col, 1))
        set_in(b, "Emission Strength", lit)
        b.inputs["Metallic"].default_value = 0.1
    return m


def asphalt_material(wet=0.0):
    """沥青：颗粒 + 裂缝 + 补丁 + 积水（光滑的地方倒映天空）。"""
    m, n, l, b = new_mat("Asphalt")
    tc = n.new("ShaderNodeTexCoord")
    grain = n.new("ShaderNodeTexNoise"); grain.inputs["Scale"].default_value = 60
    grain.inputs["Detail"].default_value = 8
    l.new(tc.outputs["Object"], grain.inputs["Vector"])
    gr = n.new("ShaderNodeValToRGB")
    dk = 1.0 - 0.45 * wet                     # 湿的路面更暗
    gr.color_ramp.elements[0].color = (0.05 * dk, 0.05 * dk, 0.055 * dk, 1)
    gr.color_ramp.elements[1].color = (0.16 * dk, 0.155 * dk, 0.16 * dk, 1)
    l.new(grain.outputs["Fac"], gr.inputs[0])
    # 裂缝：扭曲过的 Voronoi 边缘
    dist = n.new("ShaderNodeTexNoise"); dist.inputs["Scale"].default_value = 2.0
    l.new(tc.outputs["Object"], dist.inputs["Vector"])
    vadd = n.new("ShaderNodeVectorMath"); vadd.operation = "ADD"
    l.new(tc.outputs["Object"], vadd.inputs[0]); l.new(dist.outputs["Color"], vadd.inputs[1])
    vor = n.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 0.8
    l.new(vadd.outputs[0], vor.inputs["Vector"])
    crack = n.new("ShaderNodeMapRange")
    crack.inputs["From Min"].default_value = 0.0; crack.inputs["From Max"].default_value = 0.02
    crack.inputs["To Min"].default_value = 0.35; crack.inputs["To Max"].default_value = 1.0
    l.new(vor.outputs["Distance"], crack.inputs["Value"])
    # 补丁
    patch = n.new("ShaderNodeTexVoronoi"); patch.inputs["Scale"].default_value = 0.12
    l.new(tc.outputs["Object"], patch.inputs["Vector"])
    pr = n.new("ShaderNodeMapRange")
    pr.inputs["From Min"].default_value = 0.6; pr.inputs["From Max"].default_value = 0.62
    pr.inputs["To Min"].default_value = 1.0; pr.inputs["To Max"].default_value = 0.7
    l.new(patch.outputs["Distance"], pr.inputs["Value"])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    l.new(crack.outputs[0], mul.inputs[0]); l.new(pr.outputs[0], mul.inputs[1])
    l.new(_multiply(n, l, gr.outputs[0], _gray_to_color(n, l, mul.outputs[0])), b.inputs["Base Color"])
    # 积水
    pd = n.new("ShaderNodeTexNoise"); pd.inputs["Scale"].default_value = 0.3
    pd.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], pd.inputs["Vector"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.53 - 0.1 * wet; rr.inputs["From Max"].default_value = 0.6 - 0.1 * wet
    rr.inputs["To Min"].default_value = 0.7 - 0.5 * wet; rr.inputs["To Max"].default_value = 0.03 - 0.02 * wet
    l.new(pd.outputs["Fac"], rr.inputs["Value"])
    l.new(rr.outputs[0], b.inputs["Roughness"])
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.2
    l.new(grain.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs[0], b.inputs["Normal"])
    return m


def shutter_mat():
    """卷帘门：波纹金属。"""
    m, n, l, b = new_mat("Shutter")
    tc = n.new("ShaderNodeTexCoord")
    wv = n.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 18
    l.new(tc.outputs["Object"], wv.inputs["Vector"])
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
    l.new(wv.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Base Color"].default_value = (0.55, 0.57, 0.58, 1)
    b.inputs["Metallic"].default_value = 0.7
    b.inputs["Roughness"].default_value = 0.45
    return m


# ---------------------------------------------------------------------------
# 天空：渐变 + 太阳 + 两层云（高空积云 + 地平线耸起的云团）
# ---------------------------------------------------------------------------
SKY_STYLES = {
    # base：从地平线到天顶的颜色；lit/shade：云的亮面/暗面；halo：太阳周围的光晕
    # cloud：云的覆盖范围（噪波阈值，越小云越多）；tower：地平线大积云的强度
    "day": dict(base=[(0.0, (0.80, 0.90, 1.00)), (0.10, (0.55, 0.78, 1.0)), (0.35, (0.18, 0.48, 0.98)),
                      (1.0, (0.04, 0.20, 0.75))],
                lit=(1.25, 1.22, 1.18), shade=(0.50, 0.62, 0.85), sun=(1.0, 0.95, 0.85), halo=0.5,
                cloud=(0.46, 0.56), tower=0.97, disk=1.0, stars=0.0),
    "dusk": dict(base=[(0.0, (1.0, 0.42, 0.12)), (0.06, (1.0, 0.55, 0.28)), (0.12, (1.0, 0.38, 0.42)),
                       (0.22, (0.72, 0.32, 0.78)), (0.38, (0.22, 0.34, 0.92)), (1.0, (0.03, 0.08, 0.38))],
                 lit=(1.6, 0.8, 0.5), shade=(0.45, 0.30, 0.55), sun=(1.0, 0.7, 0.4), halo=1.2,
                 cloud=(0.46, 0.56), tower=0.97, disk=1.0, stars=0.0),
    "morning": dict(base=[(0.0, (1.0, 0.9, 0.78)), (0.08, (0.9, 0.88, 0.9)), (0.2, (0.66, 0.8, 0.98)),
                          (0.45, (0.38, 0.6, 0.95)), (1.0, (0.2, 0.42, 0.88))],
                    lit=(1.3, 1.18, 1.05), shade=(0.66, 0.7, 0.86), sun=(1.0, 0.9, 0.75), halo=0.9,
                    cloud=(0.5, 0.6), tower=0.6, disk=1.0, stars=0.0),
    "night": dict(base=[(0.0, (0.34, 0.22, 0.28)), (0.05, (0.2, 0.15, 0.3)), (0.15, (0.07, 0.08, 0.22)),
                        (0.4, (0.025, 0.04, 0.13)), (1.0, (0.008, 0.012, 0.05))],
                  lit=(0.32, 0.34, 0.5), shade=(0.07, 0.07, 0.14), sun=(0.7, 0.8, 1.0), halo=0.12,
                  cloud=(0.5, 0.62), tower=0.6, disk=0.2, stars=1.0),
    "overcast": dict(base=[(0.0, (0.8, 0.82, 0.84)), (0.3, (0.66, 0.7, 0.76)), (1.0, (0.5, 0.55, 0.64))],
                     lit=(0.92, 0.94, 0.97), shade=(0.5, 0.54, 0.62), sun=(0.9, 0.9, 0.9), halo=0.0,
                     cloud=(0.28, 0.5), tower=0.0, disk=0.0, stars=0.0),
    "snow": dict(base=[(0.0, (0.9, 0.91, 0.93)), (0.3, (0.8, 0.82, 0.86)), (1.0, (0.65, 0.69, 0.76))],
                 lit=(1.0, 1.0, 1.02), shade=(0.66, 0.69, 0.76), sun=(0.95, 0.95, 0.95), halo=0.0,
                 cloud=(0.28, 0.5), tower=0.0, disk=0.0, stars=0.0),
}


def build_sky(sun_dir, mode):
    P = PRESETS[mode]
    S = SKY_STYLES[P["sky"]]
    world = bpy.data.worlds.get("AnimeSky") or bpy.data.worlds.new("AnimeSky")
    bpy.context.scene.world = world
    world.use_nodes = True
    n, l = world.node_tree.nodes, world.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputWorld")
    bg = n.new("ShaderNodeBackground")
    l.new(bg.outputs[0], out.inputs["Surface"])

    def M(op, a, b=None):
        m = n.new("ShaderNodeMath"); m.operation = op
        for i, s in enumerate((a, b)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                m.inputs[i].default_value = s
            else:
                l.new(s, m.inputs[i])
        return m.outputs[0]

    def MR(v, a, b, c=0.0, d=1.0):
        m = n.new("ShaderNodeMapRange")
        m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a, b
        m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = c, d
        l.new(v, m.inputs["Value"])
        return m.outputs[0]

    def RAMP(v, stops):
        r = n.new("ShaderNodeValToRGB")
        cr = r.color_ramp
        cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
        cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            cr.elements.new(p).color = (*c, 1)
        l.new(v, r.inputs[0])
        return r.outputs[0]

    def MIX(fac, a, b, blend="MIX"):
        m = n.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend
        for idx, s in ((0, fac), (6, a), (7, b)):
            if isinstance(s, (int, float)):
                m.inputs[idx].default_value = s
            elif isinstance(s, tuple):
                m.inputs[idx].default_value = (*s, 1)
            else:
                l.new(s, m.inputs[idx])
        return m.outputs[2]

    tc = n.new("ShaderNodeTexCoord")
    dn = n.new("ShaderNodeVectorMath"); dn.operation = "NORMALIZE"
    l.new(tc.outputs["Generated"], dn.inputs[0])
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(dn.outputs[0], sep.inputs[0])
    X, Y, Z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]

    base = RAMP(MR(Z, -0.05, 0.85), S["base"])
    lit_c, shade_c, sun_c = S["lit"], S["shade"], S["sun"]
    halo_k = S["halo"]

    dot = n.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    l.new(dn.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = sun_dir
    dmax = M("MAXIMUM", dot.outputs["Value"], 0.0)
    glow = M("ADD", M("MULTIPLY", M("POWER", dmax, 30000.0), 40.0 * S["disk"]),
             M("MULTIPLY", M("POWER", dmax, 20.0), halo_k))
    sky = MIX(glow, base, sun_c, "ADD")
    if S["stars"] > 0:                                   # 星星：很小的 Voronoi 点
        vs = n.new("ShaderNodeTexVoronoi"); vs.inputs["Scale"].default_value = 260.0
        set_in(vs, "Randomness", 1.0)
        l.new(dn.outputs[0], vs.inputs["Vector"])
        star = M("MULTIPLY", MR(vs.outputs["Distance"], 0.06, 0.0), MR(Z, 0.05, 0.3))
        twk = n.new("ShaderNodeTexNoise"); twk.inputs["Scale"].default_value = 40.0
        l.new(dn.outputs[0], twk.inputs["Vector"])
        star = M("MULTIPLY", star, MR(twk.outputs["Fac"], 0.5, 0.7, 0.0, 2.5 * S["stars"]))
        sky = MIX(star, sky, (0.9, 0.95, 1.0), "ADD")

    # 高空积云：投影到平面；用"往太阳方向偏移采样的差"做明暗
    zc = M("MAXIMUM", Z, 0.035)
    px, py = M("DIVIDE", X, zc), M("DIVIDE", Y, zc)

    drift = n.new("ShaderNodeValue"); drift.name = "CloudDrift"     # 动画用：云往 +X 飘（静帧是 0）
    drift.outputs[0].default_value = 0.0

    def raw_density(ox, oy):
        c = n.new("ShaderNodeCombineXYZ")
        l.new(M("ADD", M("ADD", px, ox), drift.outputs[0]), c.inputs["X"]); l.new(M("ADD", py, oy), c.inputs["Y"])
        c.inputs["Z"].default_value = 1.3
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.22
        nz.inputs["Detail"].default_value = 7
        set_in(nz, "Roughness", 0.55); set_in(nz, "Distortion", 0.15)
        l.new(c.outputs[0], nz.inputs["Vector"])
        if not ANIME_LOOK:
            return nz.outputs["Fac"]
        # 新海诚的天空：一群一群的积云，中间是干净的蓝天 → 大尺度的「覆盖」噪波把云分成几团；
        # 再加一层细噪波让边缘一粒一粒地鼓起来（棉花糖一样的轮廓）
        cv = n.new("ShaderNodeTexNoise"); cv.inputs["Scale"].default_value = 0.065
        cv.inputs["Detail"].default_value = 2
        l.new(c.outputs[0], cv.inputs["Vector"])
        fine = n.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 1.1
        fine.inputs["Detail"].default_value = 4; set_in(fine, "Roughness", 0.6)
        l.new(c.outputs[0], fine.inputs["Vector"])
        v = M("ADD", M("MULTIPLY", nz.outputs["Fac"], 0.8), M("MULTIPLY", fine.outputs["Fac"], 0.2))
        return M("ADD", v, M("MULTIPLY", M("SUBTRACT", cv.outputs["Fac"], 0.5), 0.55))

    c0, c1 = S["cloud"]
    sxy = Vector((sun_dir[0], sun_dir[1])).normalized() * 0.18
    r0 = raw_density(0.0, 0.0)
    if ANIME_LOOK:
        dens = MR(r0, c0 + 0.03, c0 + 0.055)                 # 清楚的轮廓（以前 0.1 宽，边缘糊）
        soft = MR(r0, c0 + 0.03, c1 + 0.12)                  # 光照用柔和的厚度
        light = MR(M("SUBTRACT", soft, MR(raw_density(sxy.x, sxy.y), c0 + 0.03, c1 + 0.12)), -0.06, 0.18)
        rim = MR(soft, 0.0, 0.25, 1.0, 0.0)
        light = M("MINIMUM", M("ADD", light, M("MULTIPLY", rim, 0.75)), 1.0)
        light = M("MULTIPLY", light, MR(soft, 0.3, 1.0, 1.0, 0.75))    # 厚的地方稍微暗一点（云底）
    else:
        dens = MR(r0, c0, c1)
        light = MR(M("SUBTRACT", dens, MR(raw_density(sxy.x, sxy.y), c0, c1)), -0.05, 0.25)
        rim = MR(dens, 0.0, 0.35, 1.0, 0.0)
        light = M("MINIMUM", M("ADD", light, M("MULTIPLY", rim, 0.6)), 1.0)
    mask = M("MULTIPLY", M("MULTIPLY", dens, MR(Z, 0.0, 0.08)), MR(Z, 0.15, 0.55, 1.0, 0.55))
    ccol = MIX(M("MULTIPLY", glow, 0.4), MIX(light, shade_c, lit_c), sun_c, "ADD")
    sky = MIX(mask, sky, ccol)

    # 地平线耸起的大积云
    cc = n.new("ShaderNodeCombineXYZ")
    l.new(M("ADD", M("MULTIPLY", M("ARCTAN2", X, Y), 2.2), M("MULTIPLY", drift.outputs[0], 0.15)), cc.inputs["X"])
    cc.inputs["Y"].default_value = 3.1
    cc.inputs["Z"].default_value = 7.7
    tn = n.new("ShaderNodeTexNoise"); tn.inputs["Scale"].default_value = 1.2
    tn.inputs["Detail"].default_value = 2; set_in(tn, "Roughness", 0.5)
    l.new(cc.outputs[0], tn.inputs["Vector"])
    top = MR(tn.outputs["Fac"], 0.35, 0.7, 0.03, 0.36 if ANIME_LOOK else 0.24)   # 动漫版：积雨云更高
    # 云团边缘再加一点细碎的起伏
    cc2 = n.new("ShaderNodeCombineXYZ")
    l.new(M("MULTIPLY", M("ARCTAN2", X, Y), 9.0), cc2.inputs["X"])
    l.new(M("MULTIPLY", Z, 9.0), cc2.inputs["Y"])
    tn2 = n.new("ShaderNodeTexNoise"); tn2.inputs["Scale"].default_value = 1.6
    tn2.inputs["Detail"].default_value = 2
    l.new(cc2.outputs[0], tn2.inputs["Vector"])
    top = M("ADD", top, M("MULTIPLY", M("SUBTRACT", tn2.outputs["Fac"], 0.5), 0.05))
    tmask = M("MULTIPLY", MR(M("SUBTRACT", top, Z), 0.0, 0.015), MR(Z, -0.01, 0.015))
    tl = M("ADD", MR(Z, 0.0, 0.25, 0.2, 0.9), M("MULTIPLY", MR(M("SUBTRACT", top, Z), 0.0, 0.05, 1.0, 0.0), 0.5))
    tcol = MIX(M("MULTIPLY", glow, 0.5), MIX(M("MINIMUM", tl, 1.0), shade_c, lit_c), sun_c, "ADD")
    sky = MIX(M("MULTIPLY", tmask, S["tower"]), sky, tcol)

    # 天光（环境光）调暗一点，阴影才会深，跟太阳光形成强对比（像 Evening Classroom）
    k = P["sky_light"]
    sky_cam = sky
    sky = MIX(1.0, sky, (k, k, k), "MULTIPLY")
    lp = n.new("ShaderNodeLightPath")
    # 手绘天空：镜头直接看到的是图片，光照/反射仍用程序化天空
    img_path = SKY_IMAGE or os.environ.get("TOKYO_SKY", "")
    if img_path and os.path.isfile(img_path):
        tex = n.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img_path, check_existing=True)
        tex.extension = "EXTEND"
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
        l.new(tc.outputs["Window"], mp.inputs["Vector"])
        l.new(mp.outputs[0], tex.inputs["Vector"])
        sky_cam = tex.outputs["Color"]
    sky = MIX(lp.outputs["Is Camera Ray"], sky, sky_cam)
    l.new(sky, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0


def precip_particles(pr, precip, rng, xr, yr, zr=(0.0, 14.0), scale=1.0):
    """雨丝（细长半透明的线 + 地上的水花）或雪花，加到 MeshBuilder pr 里。xr/yr：范围"""
    if precip == "rain":
        rm = new_mat("Rain_Streak")[0]
        nt = rm.node_tree; nn, ll = nt.nodes, nt.links
        for x_ in list(nn):
            nn.remove(x_)
        o_ = nn.new("ShaderNodeOutputMaterial")
        tr_ = nn.new("ShaderNodeBsdfTransparent")
        em_ = nn.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = 0.9
        em_.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1)
        mx_ = nn.new("ShaderNodeMixShader"); mx_.inputs[0].default_value = 0.35
        ll.new(tr_.outputs[0], mx_.inputs[1]); ll.new(em_.outputs[0], mx_.inputs[2])
        ll.new(mx_.outputs[0], o_.inputs["Surface"])
        tilt = Matrix.Rotation(math.radians(8), 3, "X") @ Matrix.Rotation(math.radians(-5), 3, "Y")
        y0 = yr[0]
        for _ in range(int(7000 * scale)):
            yy = rng.uniform(*yr)
            d = max(0.0, yy - y0)
            ln = rng.uniform(0.35, 0.8) * (1 + d / 40)        # 远处的雨丝长一点（看得到）
            th = 0.004 * (1 + d / 30)
            pr.obox((rng.uniform(*xr), yy, rng.uniform(*zr)), (th, th, ln), rm, tilt)
        sp_m = emissive("Splash", (0.85, 0.9, 1.0), 0.6)    # 地上的水花（小小的白圈）
        for _ in range(int(500 * scale)):
            pr.cyl((rng.uniform(*xr), rng.uniform(yr[0] + 1.5, yr[0] + 28), 0.005), rng.uniform(0.03, 0.08), 0.004,
                   sp_m, seg=10)
    else:
        # 雪花：圆的（方块会被 Kuwahara 放大成小方格），半透明，离镜头太近的不放
        fm = new_mat("Snow_Flake")[0]
        nt = fm.node_tree; nn, ll = nt.nodes, nt.links
        for x_ in list(nn):
            nn.remove(x_)
        o_ = nn.new("ShaderNodeOutputMaterial")
        tr_ = nn.new("ShaderNodeBsdfTransparent")
        em_ = nn.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = 1.1
        em_.inputs["Color"].default_value = (0.95, 0.97, 1.0, 1)
        lw_ = nn.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.6
        mx_ = nn.new("ShaderNodeMixShader")            # 边缘透明 → 看起来是软软的圆点
        ll.new(lw_.outputs["Facing"], mx_.inputs[0])
        ll.new(em_.outputs[0], mx_.inputs[1]); ll.new(tr_.outputs[0], mx_.inputs[2])
        ll.new(mx_.outputs[0], o_.inputs["Surface"])
        y0 = yr[0]
        for _ in range(int(4500 * scale)):
            yy = rng.uniform(y0 + 2.5, yr[1])
            d = yy - y0
            sz = rng.uniform(0.008, 0.018) * (1 + d / 18)
            pr.sphere((rng.uniform(*xr), yy, rng.uniform(zr[0], min(zr[1], 12.0))), sz, fm, seg=6, rings=4)


# ---------------------------------------------------------------------------
# 文字
# ---------------------------------------------------------------------------
FONT = None


def text(coll, body, loc, rot, size, mat, extrude=0.01):
    cu = bpy.data.curves.new("Txt", "FONT")
    cu.body = body
    if FONT:
        cu.font = FONT
    cu.size = size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = extrude
    cu.materials.append(mat)
    ob = bpy.data.objects.new("Txt_" + body.replace("\n", "")[:6], cu)
    ob.location, ob.rotation_euler = loc, rot
    ob.pass_index = 2                  # 文字：不描边、不经过 Kuwahara（不然远处的字会糊掉）
    coll.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# 场景
# ---------------------------------------------------------------------------
def build(mode):
    global FONT
    P = PRESETS[mode]
    clear_scene()
    random.seed(SEED)
    FONT = find_font()

    C_ROAD = get_collection("01_Road")
    C_BLD = get_collection("02_Buildings")
    C_DET = get_collection("03_Details")
    C_SIGN = get_collection("04_Signs")
    C_WIRE = get_collection("05_Poles_Wires")
    C_BG = get_collection("06_Background")
    C_FX = get_collection("07_Light")
    C_FOL = get_collection("08_Foliage")      # 植物不描边（见 setup_line_art）

    # 新加的植物和小物件用自己的随机数，不影响原来街道的随机结果（街道还是同一条）
    prng = random.Random(SEED * 104729 + 3)
    fol = tp.Foliage("Foliage", prng)
    fol_far = tp.Foliage("Foliage_Far", prng)
    CAM_POS = (0.6, -4.0, 1.5)
    fol.set_lod(CAM_POS, 7.0)
    fol_far.set_lod(CAM_POS, 7.0)
    if P.get("precip") == "snow":        # 雪天：树上和盆栽上有积雪
        fol.snow = fol_far.snow = 0.8

    LT = P["lights"]                      # 0 白天 ~ 1 全部开灯
    day = LT < 0.5
    night = P.get("night", False)         # 夜晚/雨天/雪天：贩卖机和店面的光会照亮周围
    walls = [
        weathered("Wall_TileBeige", (0.80, 0.72, 0.60), tiles=(0.23, 0.07, True)),
        weathered("Wall_TileBrown", (0.52, 0.38, 0.30), tiles=(0.23, 0.07, True)),
        weathered("Wall_TileWhite", (0.86, 0.85, 0.82), tiles=(0.10, 0.10, False)),
        weathered("Wall_Concrete", (0.62, 0.62, 0.60), streaks=0.5),
        weathered("Wall_PaintCream", (0.88, 0.84, 0.72)),
        weathered("Wall_PaintBlueGrey", (0.58, 0.64, 0.68)),
        weathered("Wall_PaintPink", (0.86, 0.72, 0.68)),
    ]
    M = dict(
        asphalt=asphalt_material(P.get("wet", 0.0)),
        paint=plain("RoadPaint", (0.9, 0.9, 0.86), 0.5),
        gutter=weathered("Gutter_Cover", (0.45, 0.45, 0.44), streaks=0.2),
        frame=plain("Window_Frame_Alu", (0.62, 0.63, 0.64), 0.35, 0.8),
        frame_dark=plain("Window_Frame_Dark", (0.12, 0.12, 0.13), 0.4, 0.6),
        sill=plain("Sill", (0.72, 0.72, 0.70), 0.6),
        slab=weathered("Balcony_Slab", (0.75, 0.74, 0.70), streaks=0.5),
        rail=plain("Rail_Metal", (0.30, 0.31, 0.32), 0.45, 0.7),
        rail_white=plain("Rail_White", (0.85, 0.85, 0.82), 0.4, 0.3),
        frosted=plain("Frosted_Panel", (0.72, 0.78, 0.82), 0.3),
        partition=plain("Fire_Partition", (0.88, 0.88, 0.85), 0.6),
        ac=plain("AC_Unit", (0.82, 0.82, 0.78), 0.45),
        ac_fan=plain("AC_Fan", (0.15, 0.15, 0.16), 0.6),
        pipe=plain("Pipe_PVC", (0.70, 0.70, 0.67), 0.5),
        pipe_dark=plain("Pipe_Dark", (0.25, 0.26, 0.27), 0.5, 0.5),
        metal=plain("Metal_Dark", (0.10, 0.10, 0.11), 0.4, 0.8),
        steel=plain("Steel", (0.5, 0.5, 0.52), 0.35, 0.9),
        tank=plain("Water_Tank", (0.78, 0.80, 0.82), 0.4, 0.2),
        shutter=shutter_mat(),
        door=plain("Door_Steel", (0.35, 0.40, 0.45), 0.45, 0.4),
        pole=weathered("Pole_Concrete", (0.62, 0.61, 0.58), streaks=0.4),
        wire=plain("Wire", (0.02, 0.02, 0.02), 0.5),
        transformer=plain("Transformer", (0.60, 0.62, 0.64), 0.4, 0.3),
        lamp=emissive("Lamp", (1.0, 0.85, 0.65), 2 + 10 * LT),
        orange=plain("Orange", (0.95, 0.38, 0.05), 0.5),
        mirror=plain("Mirror", (0.9, 0.9, 0.9), 0.02, 1.0),
        red=plain("Sign_Red", (0.8, 0.05, 0.05), 0.4),
        white=plain("White", (0.92, 0.92, 0.9), 0.4),
        leaf=plain("Leaf", (0.12, 0.30, 0.08), 0.8),
        leaf2=plain("Leaf2", (0.22, 0.42, 0.10), 0.8),
        pot=plain("Pot", (0.45, 0.22, 0.12), 0.7),
        bark=plain("Bark", (0.25, 0.18, 0.12), 0.9),
        tire=plain("Tire", (0.03, 0.03, 0.03), 0.8),
        store=emissive("Store_Interior", (1.0, 0.95, 0.85), 1.5 + 0.7 * LT),
        vend_panel=emissive("Vending_Panel", (0.92, 0.96, 1.0), 2.5),
    )
    glass = {
        "dark": glass_mat("Glass_Dark", (0.08, 0.12, 0.18)),
        "blue": glass_mat("Glass_Blue", (0.12, 0.22, 0.32)),
        "curtainA": plain("Curtain_Cream", (0.85, 0.80, 0.65), 0.6),
        "curtainB": plain("Curtain_Blue", (0.45, 0.55, 0.70), 0.6),
        "lit": glass_mat("Glass_Lit", (0.2, 0.15, 0.1), lit=1.6),
        "lit_white": glass_mat("Glass_LitWhite", (0.2, 0.2, 0.2), lit=1.2, lit_col=(0.9, 0.95, 1.0)),
    }
    cloth = [plain(f"Cloth_{i}", c, 0.9) for i, c in enumerate(
        [(0.9, 0.9, 0.88), (0.3, 0.45, 0.75), (0.85, 0.5, 0.5), (0.95, 0.85, 0.4), (0.4, 0.6, 0.4)])]
    board_cols = [(0.85, 0.1, 0.08), (0.05, 0.3, 0.65), (0.95, 0.75, 0.1), (0.1, 0.45, 0.25),
                  (0.95, 0.95, 0.92), (0.15, 0.12, 0.12), (0.9, 0.45, 0.55)]
    boards = [plain(f"Board_{i}", c, 0.4, emit=c, es=0.3 + 0.9 * LT) for i, c in enumerate(board_cols)]
    light_boards = {"Board_2", "Board_4"}
    t_light = plain("Text_Light", (0.98, 0.97, 0.94), 0.4, emit=(1, 1, 1), es=0.3 + 1.4 * LT)   # 太亮会被 Glow 糊掉
    t_dark = plain("Text_Dark", (0.08, 0.06, 0.06), 0.5)

    # 窗户用独立的随机数：白天/黄昏亮灯数量不同，但不能影响街道本身的随机结果，
    # 否则两个版本会变成两条不同的街
    win_rng = random.Random(SEED * 7919 + 1)

    def window_glass():
        r, r2 = win_rng.random(), win_rng.random()
        if r < P["lit_windows"]:
            return glass["lit"] if r2 < 0.6 else glass["lit_white"]
        if r < P["lit_windows"] + 0.25:
            return glass["curtainA"] if r2 < 0.5 else glass["curtainB"]
        return glass["dark"] if r2 < 0.5 else glass["blue"]

    L, RH = ALLEY_LENGTH, ROAD_HALF
    CROSS_Y, CROSS_W = 46.0, 8.0
    C0, C1 = CROSS_Y - CROSS_W / 2, CROSS_Y + CROSS_W / 2

    # ================= 道路 =================
    road = MB("Road")
    road.box((0, L / 2 - 10, -0.05), (RH * 2, L + 20, 0.1), M["asphalt"])
    road.box((0, CROSS_Y, -0.049), (240, CROSS_W, 0.1), M["asphalt"])
    for sx in (-1, 1):
        road.box((sx * (RH - 0.55), L / 2 - 10, 0.003), (0.15, L + 20, 0.008), M["paint"])
    road.box((0, C0 - 3.0, 0.003), (RH * 2 - 1.2, 0.45, 0.008), M["paint"])
    x = -RH + 0.6
    while x < RH - 0.5:
        road.box((x, C0 - 1.3, 0.003), (0.45, 2.2, 0.008), M["paint"])
        x += 0.9
    for sx in (-1, 1):                     # 侧沟盖板
        y = -10.0
        while y < L:
            if not (C0 < y < C1):
                road.box((sx * (RH - 0.2), y + 0.25, 0.02), (0.4, 0.48, 0.05), M["gutter"])
            y += 0.5
    for y in (8, 24, 37, 62, 88):
        road.cyl((random.uniform(-1, 1), y, 0.0), 0.32, 0.012, M["metal"], seg=20)
    road.build(C_ROAD)
    text(C_ROAD, "止まれ", (0, C0 - 6.0, 0.012), (0, 0, 0), 1.6, M["paint"], 0.0).scale = (0.9, 2.6, 1)

    # ================= 建筑 =================
    def building(side, y0, w, depth, floors, kind, idx):
        inner = RH + random.uniform(0.0, 0.5)
        fx = side * inner
        g_h = 3.4 if kind == "shop" else 3.0
        H = g_h + (floors - 1) * 2.9
        wall = random.choice(walls)
        tag = f"{'L' if side < 0 else 'R'}_{idx:02d}"
        mb, det = MB("Bld_" + tag), MB("Det_" + tag)
        cy = y0 + w / 2

        def X(d):          # d>0 往楼里，d<0 往路上
            return fx + side * d

        mb.box((X(depth / 2), cy, H / 2), (depth, w, H), wall)
        for (dx, dy, sx, sy) in ((0, -w / 2 + 0.1, depth, 0.2), (0, w / 2 - 0.1, depth, 0.2),
                                 (-depth / 2 + 0.1, 0, 0.2, w), (depth / 2 - 0.1, 0, 0.2, w)):
            mb.box((X(depth / 2 + dx), cy + dy, H + 0.5), (sx, sy, 1.0), wall)   # 女儿墙
        mb.box((X(0.0), cy, H + 1.02), (0.32, w + 0.04, 0.06), M["sill"])      # 压顶
        for f in range(1, floors):                                              # 楼层线
            mb.box((X(-0.04), cy, g_h + (f - 1) * 2.9), (0.1, w, 0.12), M["sill"])

        balcony = kind == "apartment" and random.random() < 0.8
        rail_type = random.choice(("bars", "panel", "frosted"))
        ncol = max(1, int((w - 0.6) / (2.6 if balcony else 2.0)))
        colw = (w - 0.6) / ncol

        for f in range(floors):
            z0 = 0 if f == 0 else g_h + (f - 1) * 2.9
            if f == 0 and kind == "shop":
                continue
            for c in range(ncol):
                uy = y0 + 0.3 + colw * (c + 0.5)
                if f == 0 and c == 0:
                    continue                          # 一楼留给门
                if balcony and f > 0:
                    ww, wh, wz = min(colw - 0.5, 1.8), 2.0, z0 + 0.15
                else:
                    ww, wh, wz = min(colw - 0.5, 1.5), 1.25, z0 + 0.9
                mb.box((X(-0.02), uy, wz + wh / 2), (0.04, ww, wh), window_glass())
                fr = M["frame"] if random.random() < 0.8 else M["frame_dark"]
                t = 0.06
                for (oy, oz, sy, sz) in ((0, wh / 2, ww + t, t), (0, -wh / 2, ww + t, t),
                                         (-ww / 2, 0, t, wh), (ww / 2, 0, t, wh), (0, 0, 0.035, wh)):
                    mb.box((X(-0.05), uy + oy, wz + wh / 2 + oz), (0.07, sy, sz), fr)
                if not balcony or f == 0:
                    mb.box((X(-0.1), uy, wz - 0.05), (0.2, ww + 0.2, 0.05), M["sill"])
                    if random.random() < 0.35:        # 面格子（窗户铁格栅）
                        for k in range(5):
                            det.box((X(-0.16), uy - ww / 2 + ww * (k + 0.5) / 5, wz + wh / 2),
                                    (0.02, 0.02, wh), M["steel"])
                    if random.random() < 0.25:        # 挂墙空调外机
                        acz, acy = wz + wh + 0.3, uy + ww / 2 + 0.55
                        det.box((X(-0.2), acy, acz), (0.3, 0.75, 0.55), M["ac"])
                        det.cyl((X(-0.355), acy, acz), 0.2, 0.01, M["ac_fan"], axis="X", seg=14)
                        det.box((X(-0.22), acy, acz - 0.31), (0.4, 0.65, 0.04), M["steel"])
                        det.cyl((X(-0.05), acy - 0.2, acz - 0.3), 0.025, 0.6, M["pipe"], seg=6)
            if balcony and f > 0:
                bd = 1.1
                det.box((X(-bd / 2), cy, z0 + 0.07), (bd, w - 0.1, 0.14), M["slab"])
                if rail_type == "bars":
                    det.box((X(-bd + 0.03), cy, z0 + 1.1), (0.05, w - 0.1, 0.05), M["rail"])
                    det.box((X(-bd + 0.03), cy, z0 + 0.25), (0.04, w - 0.1, 0.04), M["rail"])
                    yb = y0 + 0.1
                    while yb < y0 + w - 0.1:
                        det.box((X(-bd + 0.03), yb, z0 + 0.67), (0.025, 0.025, 0.85), M["rail"])
                        yb += 0.12
                elif rail_type == "panel":
                    det.box((X(-bd + 0.05), cy, z0 + 0.6), (0.1, w - 0.1, 0.95), wall)
                    det.box((X(-bd + 0.05), cy, z0 + 1.1), (0.14, w - 0.08, 0.06), M["sill"])
                else:
                    det.box((X(-bd + 0.03), cy, z0 + 0.65), (0.02, w - 0.1, 0.8), M["frosted"])
                    det.box((X(-bd + 0.03), cy, z0 + 1.1), (0.05, w - 0.1, 0.05), M["rail_white"])
                    det.box((X(-bd + 0.03), cy, z0 + 0.22), (0.05, w - 0.1, 0.05), M["rail_white"])
                for c in range(1, ncol):              # 阳台隔板
                    det.box((X(-bd / 2), y0 + 0.3 + colw * c, z0 + 1.1), (bd - 0.05, 0.03, 1.9), M["partition"])
                for c in range(ncol):
                    uy = y0 + 0.3 + colw * (c + 0.5)
                    if random.random() < 0.75:        # 空调外机
                        ax = uy + colw / 2 - 0.55
                        det.box((X(-0.5), ax, z0 + 0.42), (0.3, 0.8, 0.56), M["ac"])
                        det.cyl((X(-0.66), ax, z0 + 0.42), 0.19, 0.01, M["ac_fan"], axis="X", seg=14)
                        det.cyl((X(-0.4), ax - 0.3, z0 + 0.7), 0.03, 1.0, M["pipe"])
                    if random.random() < 0.4:         # 晾衣服
                        det.box((X(-0.8), uy, z0 + 2.2), (0.03, colw - 0.3, 0.03), M["steel"])
                        for k in range(random.randint(2, 5)):
                            det.box((X(-0.8), uy - colw / 3 + k * 0.4, z0 + 1.85),
                                    (0.02, 0.32, random.uniform(0.45, 0.75)), random.choice(cloth))
                    if random.random() < 0.3:         # 盆栽
                        if PLANTS:
                            for k in range(prng.randint(1, 3)):
                                tp.potted_plant(det, fol, (X(-0.85), uy + 0.2 + k * 0.35, z0 + 0.14), prng,
                                                scale=prng.uniform(0.8, 1.2))
                            if prng.random() < 0.5:   # 从栏杆垂下来
                                tp.hanging_plant(fol, (X(-bd - 0.05), uy + 0.4, z0 + 1.15), (-side, 0, 0),
                                                 prng.uniform(0.6, 1.6), prng)
                        else:
                            det.cyl((X(-0.85), uy + 0.4, z0 + 0.14), 0.13, 0.25, M["pot"], seg=8)
                            det.box((X(-0.85), uy + 0.4, z0 + 0.6), (0.35, 0.35, 0.4), M["leaf"])

        if kind == "shop":
            sf = w - 0.6
            if random.random() < 0.3:                 # 卷帘门
                mb.box((X(-0.03), cy, 1.4), (0.05, sf, 2.8), M["shutter"])
                mb.box((X(-0.15), cy, 2.95), (0.3, sf + 0.1, 0.3), M["steel"])
            else:
                mb.box((X(0.15), cy, 1.4), (0.05, sf, 2.8), M["store"])
                if night:                             # 店里的光洒到路上
                    al = bpy.data.lights.new("ShopLight", "AREA"); al.shape = "RECTANGLE"
                    al.size, al.size_y = sf, 2.4
                    # 每家店的灯不一样：暖黄、橘色、便利店那种白光（用 win_rng，不改变街道）
                    al.energy = win_rng.uniform(40, 120) * LT
                    al.color = win_rng.choice(((1.0, 0.85, 0.62), (1.0, 0.7, 0.45), (0.92, 0.96, 1.0), (1.0, 0.9, 0.75)))
                    ao_ = bpy.data.objects.new("ShopLight", al)
                    ao_.location = (X(-0.2), cy, 1.5)
                    ao_.rotation_euler = (0, math.radians(90) * side, 0)
                    C_FX.objects.link(ao_)
                    sp_ = bpy.data.lights.new("ShopPool", "SPOT")    # 店门口地上的一圈光
                    sp_.energy = win_rng.uniform(80, 200) * LT; sp_.spot_size = math.radians(80)
                    sp_.spot_blend = 0.8; sp_.color = al.color
                    so_ = bpy.data.objects.new("ShopPool", sp_)
                    so_.location = (X(-0.7), cy, 2.75)
                    C_FX.objects.link(so_)
                nm = max(2, int(sf / 1.2))
                for k in range(nm + 1):
                    mb.box((X(-0.03), y0 + 0.3 + sf * k / nm, 1.4), (0.08, 0.06, 2.8), M["frame_dark"])
                mb.box((X(-0.03), cy, 2.1), (0.08, sf, 0.06), M["frame_dark"])
                mb.box((X(-0.03), cy, 0.1), (0.1, sf, 0.2), M["frame_dark"])
            if PLANTS and prng.random() < 0.5:        # 店门口的盆栽
                for k in range(prng.randint(1, 3)):
                    tp.potted_plant(det, fol, (X(-0.3), y0 + 0.5 + k * 0.45 + (w - 1.6) * (prng.random() < 0.5), 0),
                                    prng, scale=prng.uniform(0.9, 1.4))
            if CLUTTER and prng.random() < 0.6:       # 店门旁边贴的海报
                py = y0 + 0.32
                for k in range(prng.randint(1, 3)):
                    pw_, ph_ = prng.uniform(0.4, 0.55), prng.uniform(0.55, 0.75)
                    tp.poster(det, (X(-0.09), py if side < 0 else py + pw_, 1.0 + prng.uniform(0, 0.4)),
                              (0, side * -1 * pw_ if side > 0 else pw_, 0), (0, 0, ph_), prng)
                    py += pw_ + 0.05
            bm = random.choice(boards)
            sh = 0.75
            det.box((X(-0.12), cy, 3.0 + sh / 2), (0.2, sf, sh), bm)
            name = random.choice(SHOP_NAMES)
            text(C_SIGN, name, (X(-0.23), cy, 3.0 + sh / 2),
                 (math.radians(90), 0, -side * math.radians(90)),
                 min(0.62, sf / (len(name) * 0.95 + 0.6)), t_dark if bm.name in light_boards else t_light)
            if random.random() < 0.5:                 # 雨棚
                ac = random.choice(boards)
                det.box((X(-0.55), cy, 2.82), (1.1, sf, 0.05), ac)
                det.box((X(-1.08), cy, 2.65), (0.04, sf, 0.35), ac)
            if random.random() < 0.75 and H > 7:      # 竖招牌
                vn = random.choice(VSIGN_NAMES)
                vh = 0.72 * len(vn) + 0.4
                vz = min(H - vh / 2 - 0.5, 3.8 + vh / 2 + random.uniform(0, 2))
                vy = cy + random.uniform(-w / 3, w / 3)
                vb = random.choice(boards)
                det.box((X(-0.65), vy, vz), (0.9, 0.22, vh), vb)
                for zz in (vz + vh / 2 - 0.2, vz - vh / 2 + 0.2):
                    det.box((X(-0.12), vy, zz), (0.25, 0.06, 0.06), M["steel"])
                text(C_SIGN, "\n".join(vn), (X(-0.65), vy - 0.115, vz), (math.radians(90), 0, 0), 0.68,
                     t_dark if vb.name in light_boards else t_light)
        else:
            det.box((X(-0.03), y0 + 0.9, 1.05), (0.06, 0.9, 2.1), M["door"])      # 铁门
            det.box((X(-0.1), y0 + 0.9, 2.35), (0.12, 0.2, 0.12), M["lamp"])      # 门灯
            det.box((X(-0.08), y0 + 1.7, 1.1), (0.15, 0.35, 0.3), M["steel"])     # 信箱
            if PLANTS and prng.random() < 0.65 and w > 4.5:                       # 路地园艺
                tp.pot_cluster(det, fol, (X(0.0), y0 + 2.1, 0.0), (0, 1, 0), (-side, 0, 0), prng,
                               length=min(2.4, w - 3.2), rows=prng.choice((1, 2)))

        for py in ((y0 + 0.15, y0 + w - 0.15) if random.random() < 0.6 else (y0 + 0.15,)):
            det.cyl((X(-0.08), py, 0), 0.05, H + 0.9, M["pipe"] if random.random() < 0.7 else M["pipe_dark"], seg=8)
            for zz in range(1, int(H / 2) + 1):
                det.box((X(-0.04), py, zz * 2.0), (0.08, 0.12, 0.04), M["steel"])
        if random.random() < 0.6:                     # 电表/燃气表
            det.box((X(-0.1), y0 + w - 0.6, 1.5), (0.2, 0.4, 0.55), M["ac"])
            det.cyl((X(-0.12), y0 + w - 0.6, 0.0), 0.02, 1.25, M["pipe_dark"], seg=6)

        rx = X(depth / 2)                             # 屋顶设备
        if random.random() < 0.55:
            tx, ty = rx + random.uniform(-1.5, 1.5), cy + random.uniform(-w / 4, w / 4)
            for lx in (-0.6, 0.6):
                for ly in (-0.6, 0.6):
                    det.box((tx + lx, ty + ly, H + 0.6), (0.08, 0.08, 1.2), M["steel"])
            det.box((tx, ty, H + 1.25), (1.5, 1.5, 0.08), M["steel"])
            det.cyl((tx, ty, H + 1.3), 0.75, 1.5, M["tank"], seg=16)
        if random.random() < 0.6:
            ax, ay = rx + random.uniform(-2, 2), cy + random.uniform(-w / 3, w / 3)
            det.cyl((ax, ay, H), 0.03, 3.2, M["steel"], seg=6)
            for k in range(4):
                det.box((ax, ay, H + 2.2 + k * 0.25), (1.2 - k * 0.2, 0.02, 0.02), M["steel"])
        for _ in range(random.randint(0, 3)):
            det.box((rx + random.uniform(-2.5, 2.5), cy + random.uniform(-w / 3, w / 3), H + 0.3),
                    (0.8, 0.3, 0.6), M["ac"])
        if random.random() < 0.3 and floors >= 4:
            det.box((rx, cy, H + 1.2), (2.5, min(3.0, w * 0.5), 2.4), wall)

        if PLANTS:
            if prng.random() < 0.22 and kind == "apartment":       # 爬墙虎
                iw = min(w - 0.4, prng.uniform(2.0, 4.5))
                iy = y0 + prng.uniform(0.2, max(0.2, w - iw - 0.2))
                tp.ivy_wall(fol, (X(-0.02), iy if side < 0 else iy + iw, 0.0), (0, 1 if side < 0 else -1, 0),
                            (-side, 0, 0), iw, min(H * 0.8, prng.uniform(3.0, 8.0)), prng)
            tp.weeds(fol, (X(-0.05), y0 + 0.1, 0.0), (X(-0.05), y0 + w - 0.1, 0.0), prng, density=0.6)
        fronts.append(dict(side=side, y0=y0, w=w, fx=fx, kind=kind, H=H))
        mb.build(C_BLD, bevel=0.03)
        det.build(C_DET)

    fronts = []

    def row(side):
        y, idx = -12.0, 0
        while y < L:
            if C0 - 0.3 <= y < C1:
                y = C1 + 0.4
                continue
            w = random.uniform(5.5, 10.0)
            if y < C0 - 0.3 < y + w:
                w = C0 - 0.3 - y
                if w < 3.5:
                    y = C1 + 0.4
                    continue
            far = min(1.0, max(0.0, (y - 10) / 90))
            floors = random.randint(3, 5) + int(far * random.randint(0, 5))
            building(side, y, w, random.uniform(9, 14), floors,
                     "shop" if random.random() < 0.5 else "apartment", idx)
            y += w + random.uniform(0.2, 0.7)
            idx += 1

    row(-1)
    row(1)

    # ================= 镜头前的植物（设计过的，不靠随机）=================
    # 新海诚的画面里，离镜头近的地方一定有「生活」：门口一排盆栽、墙上的爬墙虎、
    # 店门口的大盆观叶植物。远处随机就好，近处要安排。
    if PLANTS:
        hero = MB("Hero_Plants")
        for fr in fronts:
            ys, ye = max(fr["y0"] + 0.3, 0.3), min(fr["y0"] + fr["w"] - 0.3, 16.0)   # 镜头看得到的那一段
            if ye - ys < 1.2:
                continue
            sd_, fx_ = fr["side"], fr["fx"]
            out_ = (-sd_, 0, 0)
            if fr["kind"] == "shop":
                y_ = ys + 0.1
                for k in range(prng.randint(3, 5)):
                    if y_ > ye:
                        break
                    tp.potted_plant(hero, fol, (fx_ - sd_ * 0.4, y_, 0), prng,
                                    kind=prng.choice(("tall", "bush", "flower", "box")), scale=prng.uniform(1.1, 1.6))
                    y_ += prng.uniform(0.45, 0.7)
            else:
                iw = min(ye - ys, prng.uniform(2.5, 4.5))
                tp.ivy_wall(fol, (fx_ - sd_ * 0.02, ye, 0.0), (0, -1, 0), out_, iw,
                            min(fr["H"] * 0.7, prng.uniform(4.0, 7.0)), prng, coverage=1.0)
                ps = max(ys, fr["y0"] + 2.1)
                if ye - iw - ps > 0.8:
                    tp.pot_cluster(hero, fol, (fx_, ps, 0.0), (0, 1, 0), out_, prng, length=ye - iw - ps, rows=2)
        # 左前方一棵细细的庭院树（シマトネリコ），叶子挡住画面左上角 = 前景框
        tp.tree(hero, fol, (-RH - 0.1, -1.2, 0), prng, height=6.5, crown=1.9, kind="zelkova", detail=1.0)
        hero.build(C_DET, bevel=0.005)

    # ================= 街道细节 =================
    st = MB("Street_Details")
    vx = RH - 0.05
    vend = [plain("Vend_Red", (0.78, 0.06, 0.06), 0.35), plain("Vend_Blue", (0.06, 0.22, 0.68), 0.35),
            plain("Vend_White", (0.88, 0.88, 0.88), 0.35)]
    drinks = [plain(f"Drink_{i}", c, 0.3, emit=c, es=0.6) for i, c in enumerate(
        [(1, .2, .2), (.2, .5, 1), (1, .8, .2), (.3, .8, .4), (1, 1, 1), (.9, .4, .1), (.5, .3, .2)])]
    for i in range(3):                                 # 自动贩卖机
        vy = 5.0 + i * 1.05
        st.box((vx - 0.42, vy, 0.92), (0.8, 1.0, 1.83), vend[i % 3])
        st.box((vx - 0.83, vy, 1.3), (0.02, 0.9, 0.85), M["vend_panel"])
        for r in range(3):
            for c in range(7):
                st.box((vx - 0.85, vy - 0.38 + c * 0.125, 1.0 + r * 0.28), (0.04, 0.075, 0.17), random.choice(drinks))
                st.box((vx - 0.85, vy - 0.38 + c * 0.125, 0.9 + r * 0.28), (0.04, 0.04, 0.025), M["white"])
        st.box((vx - 0.84, vy + 0.3, 0.75), (0.04, 0.2, 0.25), M["steel"])
        st.box((vx - 0.84, vy, 0.3), (0.05, 0.65, 0.22), M["metal"])
        if night:                                       # 夜里贩卖机是一盏灯（新海诚最爱的画面之一）
            vl_ = bpy.data.lights.new("VendLight", "AREA"); vl_.size = 0.9
            vl_.energy = 90 * LT; vl_.color = (0.85, 0.93, 1.0)
            vo_ = bpy.data.objects.new("VendLight", vl_)
            vo_.location = (vx - 0.95, vy, 1.2)
            vo_.rotation_euler = (0, math.radians(90), 0)
            C_FX.objects.link(vo_)
    for k, cc in enumerate(((0.1, 0.35, 0.8), (0.95, 0.8, 0.1))):   # 回收箱
        st.cyl((vx - 0.45, 8.3 + k * 0.6, 0), 0.25, 0.85, plain(f"Bin_{k}", cc, 0.4), seg=14)

    def bicycle(x, y):
        for dy in (-0.52, 0.52):
            st.cyl((x - 0.02, y + dy, 0.34), 0.34, 0.04, M["tire"], seg=20, axis="X")
            st.cyl((x - 0.015, y + dy, 0.34), 0.29, 0.03, M["steel"], seg=20, axis="X")
        st.box((x, y, 0.55), (0.04, 0.95, 0.04), M["steel"])
        st.box((x, y - 0.15, 0.62), (0.04, 0.04, 0.5), M["steel"])
        st.box((x, y - 0.2, 0.9), (0.12, 0.25, 0.06), M["tire"])
        st.box((x, y + 0.48, 0.95), (0.55, 0.04, 0.04), M["steel"])
        st.box((x, y + 0.6, 0.85), (0.3, 0.25, 0.2), M["steel"])
    if CLUTTER:                                        # ママチャリ，停得不太整齐
        for k in range(3):
            tp.mamachari(st, (-RH + 0.75, 14 + k * 0.6, 0), prng.uniform(-6, 6), prng)
        tp.mamachari(st, (RH - 0.7, 22, 0), 180 + prng.uniform(-8, 8), prng)
    else:
        for k in range(3):
            bicycle(-RH + 0.75, 14 + k * 0.55)
        bicycle(RH - 0.7, 22)
    for y in (30, 30.6):                               # 三角锥
        st.cyl((RH - 0.6, y, 0), 0.18, 0.7, M["orange"], r2=0.03, seg=12)
        st.box((RH - 0.6, y, 0.02), (0.38, 0.38, 0.04), M["orange"])
    for (x, y) in ((-RH + 0.4, 3.0), (-RH + 0.4, 3.5), (RH - 0.35, 27), (-RH + 0.4, 33)):
        if PLANTS:
            tp.potted_plant(st, fol, (x, y, 0), prng, kind=prng.choice(("bush", "flower", "tall")), scale=1.5)
        else:
            st.cyl((x, y, 0), 0.17, 0.36, M["pot"], r2=0.2, seg=10)
            st.box((x, y, 0.62), (0.45, 0.45, 0.5), random.choice((M["leaf"], M["leaf2"])))
    if CLUTTER:
        tp.notice_board(st, (-RH + 0.25, 9.0, 0), (1, 0, 0), prng)          # 町内会告示板
        tp.garbage_station(st, (RH - 0.15, 18.0, 0), (-1, 0, 0), prng)     # 垃圾站
    st.build(C_DET, bevel=0.01)

    sg = MB("Road_Signs")                               # 反光镜 + 停止 + 限速
    mx, my = -RH + 0.3, C0 - 0.5
    mg = MB("Mirror_Glass")
    tp.convex_mirror(sg, mg, (mx, my, 0), (0.45, -1, 0), height=2.8, r=0.42)   # 凸面镜（朝向路口和镜头）
    mob = mg.build(C_DET, smooth=True)
    mob.pass_index = 2
    sx_, sy_ = RH - 0.3, C0 - 0.6
    sg.cyl((sx_, sy_, 0), 0.03, 2.6, M["steel"], seg=8)
    sg.box((sx_, sy_ - 0.04, 2.25), (0.75, 0.03, 0.65), M["red"])
    sg.cyl((sx_, sy_ - 0.06, 1.6), 0.31, 0.02, M["red"], seg=24, axis="Y")
    sg.cyl((sx_, sy_ - 0.08, 1.6), 0.25, 0.02, M["white"], seg=24, axis="Y")
    sg.build(C_DET)
    text(C_SIGN, "止まれ", (sx_, sy_ - 0.06, 2.25), (math.radians(90), 0, 0), 0.2, M["white"], 0.002)
    text(C_SIGN, "30", (sx_, sy_ - 0.095, 1.6), (math.radians(90), 0, 0), 0.26,
         plain("Blue_Text", (0.05, 0.15, 0.6), 0.4), 0.002)

    # ================= 电线杆 + 电线 =================
    pw = MB("Poles")
    pole_x = -RH + 0.3
    poles, y = [], 2.0
    while y < L:
        if C0 - 1 < y < C1 + 1:
            y += 3
            continue
        poles.append(y)
        y += random.uniform(14, 18)
    arms = [(-0.8, 10.2), (-0.3, 10.2), (0.3, 10.2), (0.8, 10.2), (-0.6, 11.0), (0.0, 11.0), (0.6, 11.0)]
    for py in poles:
        pw.cyl((pole_x, py, 0), 0.2, 12.0, M["pole"], r2=0.13, seg=14)
        pw.box((pole_x, py, 10.15), (1.9, 0.1, 0.1), M["steel"])
        pw.box((pole_x, py, 10.95), (1.5, 0.1, 0.1), M["steel"])
        for ox in (-0.3, 0.3):
            pw.box((pole_x + ox, py, 9.9), (0.05, 0.05, 0.6), M["steel"])
        for ox, oz in arms:
            pw.cyl((pole_x + ox, py, oz + 0.05), 0.045, 0.14, M["white"], seg=8)
        if random.random() < 0.6:                       # 变压器
            pw.cyl((pole_x + 0.48, py, 7.4), 0.33, 1.0, M["transformer"], seg=14)
            pw.cyl((pole_x - 0.48, py, 7.4), 0.33, 1.0, M["transformer"], seg=14)
            pw.box((pole_x, py, 7.35), (1.4, 0.12, 0.1), M["steel"])
        pw.box((pole_x + 0.15, py, 6.6), (0.25, 0.35, 0.45), M["transformer"])
        for k in range(10):                             # 脚踏钉
            pw.box((pole_x, py + (0.22 if k % 2 else -0.22), 2.5 + k * 0.45), (0.03, 0.18, 0.03), M["steel"])
        pw.box((pole_x + 0.21, py, 2.0), (0.02, 0.28, 0.7), random.choice(boards))
        pw.box((pole_x + 0.2, py, 1.4), (0.02, 0.25, 0.12), M["white"])
        if CLUTTER:                                     # 小贴纸、小广告
            tp.stickers(pw, (pole_x + 0.19, py - 0.12, 0.8), (0, 0.24, 0), (0, 0, 1.6), prng, count=prng.randint(3, 7))
        if PLANTS:
            tp.weeds(fol, (pole_x - 0.1, py - 0.25, 0), (pole_x + 0.1, py + 0.25, 0), prng, density=4)
        pw.box((pole_x + 0.6, py, 5.5), (1.2, 0.05, 0.05), M["steel"])   # 路灯
        pw.box((pole_x + 1.2, py, 5.42), (0.45, 0.18, 0.08), M["lamp"])
        if not day:
            ld = bpy.data.lights.new("StreetLamp", "POINT"); ld.energy = 120 * LT
            ld.color = (1.0, 0.75, 0.5); ld.shadow_soft_size = 0.2
            lo = bpy.data.objects.new("StreetLamp", ld); lo.location = (pole_x + 1.2, py, 5.25)
            C_FX.objects.link(lo)
    pw.build(C_WIRE)

    wc = bpy.data.curves.new("Wires", "CURVE")
    wc.dimensions = "3D"; wc.bevel_depth = 0.013; wc.bevel_resolution = 1

    def wire(p0, p1, sag, n=28):
        sp = wc.splines.new("POLY"); sp.points.add(n - 1)
        for i in range(n):
            t = i / (n - 1)
            p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
            sp.points[i].co = (p.x, p.y, p.z, 1)

    for a, b in zip(poles, poles[1:]):
        for ox, oz in arms:
            wire(Vector((pole_x + ox, a, oz)), Vector((pole_x + ox, b, oz)), random.uniform(0.35, 0.8))
        for k, (ox, oz) in enumerate(((0.2, 6.9), (-0.2, 6.6), (0.25, 6.3))):
            wire(Vector((pole_x + ox, a, oz)), Vector((pole_x + ox, b, oz)), 0.5 + 0.1 * k)
    for py in poles:                                     # 引入线
        for _ in range(random.randint(2, 4)):
            wire(Vector((pole_x + 0.3, py, random.uniform(6.2, 10.0))),
                 Vector((RH + 0.05, py + random.uniform(-7, 7), random.uniform(3.5, 7.0))),
                 random.uniform(0.15, 0.45), 18)
        for _ in range(random.randint(0, 2)):
            wire(Vector((pole_x - 0.3, py, random.uniform(6.2, 9.0))),
                 Vector((-RH - 0.05, py + random.uniform(-5, 5), random.uniform(3.5, 6.0))),
                 random.uniform(0.1, 0.3), 12)
    before = [p for p in poles if p < CROSS_Y]
    after = [p for p in poles if p > CROSS_Y]
    if before and after:
        pa, pb = max(before), min(after)
        for ox, oz in arms[:5]:
            wire(Vector((pole_x + ox, pa, oz)), Vector((pole_x + ox, pb, oz)), 0.9)
        for k in range(4):
            wire(Vector((pole_x + 0.3, pa, 9.8 + k * 0.2)), Vector((-60, CROSS_Y + random.uniform(-2, 2), 9.5)), 1.5)
            wire(Vector((pole_x + 0.3, pb, 9.6 + k * 0.2)), Vector((60, CROSS_Y + random.uniform(-2, 2), 9.5)), 1.5)
    wo = bpy.data.objects.new("Wires", wc); wc.materials.append(M["wire"]); C_WIRE.objects.link(wo)

    # ================= 远景 =================
    bgm = MB("Skyline")
    sky_walls = [weathered(f"Tower_{i}", c, streaks=0.2) for i, c in enumerate(
        [(0.72, 0.75, 0.80), (0.62, 0.66, 0.72), (0.80, 0.80, 0.78), (0.55, 0.60, 0.66)])]
    tg = [glass["blue"], glass["dark"]]

    def tg_pick():                       # 夜里高楼的窗户有一部分亮着（不影响街道的随机结果）
        g_ = random.choice(tg)
        if P["sky"] == "night" and win_rng.random() < 0.3:
            return glass["lit"] if win_rng.random() < 0.4 else glass["lit_white"]
        return g_
    aviation = emissive("Aviation", (1, 0.05, 0.02), 30)
    for i in range(45):
        bx = random.choice([-1, 1]) * random.uniform(25, 120)
        by = random.uniform(150, 420)
        bw = random.uniform(15, 40); bdp = bw * random.uniform(0.7, 1.3)
        bh = random.uniform(40, 200)
        wm = random.choice(sky_walls)
        bgm.box((bx, by, bh / 2), (bw, bdp, bh), wm)
        z = 4.0
        while z < bh - 3:                               # 玻璃横带
            bgm.box((bx, by - bdp / 2 - 0.05, z), (bw - 1.5, 0.1, 1.6), tg_pick())
            bgm.box((bx + (bw / 2 + 0.05) * (1 if bx < 0 else -1), by, z), (0.1, bdp - 1.5, 1.6), tg_pick())
            z += 3.8
        bgm.box((bx, by, bh + 1.5), (bw * 0.4, bdp * 0.4, 3), wm)
        if random.random() < 0.5:
            bgm.box((bx, by, bh + 3.5), (0.6, 0.6, 0.6), aviation)
    for i in range(80):                                 # 中景屋顶海
        bx = random.choice([-1, 1]) * random.uniform(20, 90)
        by = random.uniform(-10, 160)
        bh = random.uniform(6, 26); s1, s2 = random.uniform(7, 16), random.uniform(7, 16)
        bgm.box((bx, by, bh / 2), (s1, s2, bh), random.choice(walls))
        z = 1.2
        while z < bh - 1.5:
            bgm.box((bx + (s1 / 2 + 0.03) * (1 if bx < 0 else -1), by, z + 0.6), (0.06, s2 * 0.8, 1.1), tg_pick())
            z += 2.9
    bg_ob = bgm.build(C_BG)
    try:
        bg_ob.visible_shadow = False   # 远景不挡太阳（光是为画面服务的）
    except AttributeError:
        pass

    tr = MB("Trees")
    if PLANTS:                                          # 楼缝里露出来的行道树、院子里的树
        for (x, y, kind, h) in ((-14, 30, "zelkova", 9), (12, 55, "zelkova", 10), (-11, 70, "round", 8),
                                (15, 25, "zelkova", 9), (-18, 95, "ginkgo", 12), (10, 100, "zelkova", 11),
                                (-7.0, CROSS_Y + 0.5, "zelkova", 14), (8.0, CROSS_Y - 0.5, "sakura", 8)):
            tp.tree(tr, fol_far, (x, y, 0), prng, height=h, crown=h * 0.38, kind=kind, detail=0.7)
    for (x, y) in (() if PLANTS else ((-14, 30), (12, 55), (-11, 70), (15, 25), (-18, 95), (10, 100))):
        tr.cyl((x, y, 0), 0.25, 4.0, M["bark"], seg=8)
        for _ in range(9):
            s = random.uniform(1.4, 2.6)
            tr.box((x + random.uniform(-1.5, 1.5), y + random.uniform(-1.5, 1.5), 4.0 + random.uniform(0, 3)),
                   (s, s, s * 0.8), random.choice((M["leaf"], M["leaf2"])))
    t_ob = tr.build(C_BG)
    if t_ob and not PLANTS:
        sub = t_ob.modifiers.new("Soft", "SUBSURF"); sub.levels = 2; sub.render_levels = 2

    near_ob = fol.build(C_FOL)
    far_ob = fol_far.build(C_FOL)
    for ob in (near_ob, far_ob):       # pass_index=1：后期描边时跳过植物
        if ob:
            ob.pass_index = 1
    if far_ob:                         # 远处的树不挡巷子里的太阳
        try:
            far_ob.visible_shadow = False
        except AttributeError:
            pass

    # ================= 空气中的灰尘光点（CG DASH 的 particles）=================
    if DUST:
        du = MB("Dust")
        dust_m = emissive("Dust", (1.0, 0.9, 0.7) if day else (1.0, 0.75, 0.45), 1.5)
        for _ in range(0 if P.get("precip") else (220 if day else 400)):
            sz = random.uniform(0.006, 0.016)
            du.box((random.uniform(-RH, RH), random.uniform(-1, 30), random.uniform(0.3, 7)), (sz, sz, sz), dust_m)
        d_ob = du.build(C_FX)
        try:
            d_ob.visible_shadow = False
        except AttributeError:
            pass

    # ================= 雨 / 雪 =================
    precip = P.get("precip")
    if precip:
        pr = MB("Rain" if precip == "rain" else "Snow")
        prng2 = random.Random(SEED * 31 + 7)
        precip_particles(pr, precip, prng2, (-RH - 0.5, RH + 0.5), (-2.5, 35.0))
        if precip == "snow":
            # 积雪：路边、屋顶、阳台、招牌顶上、电线杆变压器……先做路边和屋顶
            snow = plain("Snow", (0.92, 0.94, 0.98), 0.6)
            for sx in (-1, 1):
                y_ = -10.0
                while y_ < L:
                    if not (C0 < y_ < C1):
                        wdt = prng2.uniform(0.5, 1.1)
                        pr.box((sx * (RH - wdt / 2 + 0.05), y_ + 0.6, 0.03), (wdt, 1.3, prng2.uniform(0.04, 0.09)), snow)
                    y_ += 1.2
            for fr in fronts:
                d_ = 10.0
                pr.box((fr["fx"] + fr["side"] * d_ / 2, fr["y0"] + fr["w"] / 2, fr["H"] + 1.06),
                       (d_, fr["w"], 0.1), snow)
        p_ob = pr.build(C_FX)
        p_ob.pass_index = 1                  # 雨雪不描边
        try:
            p_ob.visible_shadow = False
        except AttributeError:
            pass
    # 空气透视：用 Mist pass 在后期里把远处变淡（比体积雾快很多，也是 CG DASH 的做法）

    # ================= 太阳 + 天空 =================
    e, az = math.radians(P["sun_elev"]), math.radians(P["sun_az"])
    sun_dir = Vector((math.sin(az) * math.cos(e), math.cos(az) * math.cos(e), math.sin(e)))
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy, sd.color, sd.angle = P["sun_str"], P["sun_col"], math.radians(P.get("sun_angle", 6.0))   # 稍软的阴影边
    so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    C_FX.objects.link(so)
    build_sky(tuple(sun_dir), mode)
    ms = bpy.context.scene.world.mist_settings
    ms.start, ms.depth, ms.falloff = 6.0, 260.0, "QUADRATIC"

    # ================= 相机 =================
    cd = bpy.data.cameras.new("Camera"); cd.lens = 18; cd.sensor_width = 36
    cam = bpy.data.objects.new("Camera", cd)
    cam.location = CAM_POS
    target = Vector((-0.2, 60.0, 21.0))          # 微微仰视，让天空占更多画面
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam


# ---------------------------------------------------------------------------
# 渲染与后期
# ---------------------------------------------------------------------------
def setup_render(engine, mode):
    P = PRESETS[mode]
    sc = bpy.context.scene
    r = sc.render
    ss = max(1, int(SUPERSAMPLE))
    r.resolution_x, r.resolution_y = RES[0] * ss, RES[1] * ss
    r.resolution_percentage = 100
    sc["tokyo_out_res"] = list(RES)
    if ANIME_LOOK:
        anime_light_rig(P)
    if engine == "CYCLES":
        r.engine = "CYCLES"
        sc.cycles.samples = SAMPLES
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
        for attr, val in (("use_raytracing", True), ("use_shadows", True),
                          ("use_volumetric_shadows", True), ("volumetric_end", 450.0),
                          ("taa_render_samples", 64), ("use_gtao", True)):
            try:
                setattr(sc.eevee, attr, val)
            except (AttributeError, TypeError):
                pass
    # 跟 AnimeHallway 一样用 Standard + 高对比，颜色比 AgX/Filmic 更饱和、更"动漫"
    vs = sc.view_settings
    vs.view_transform = "Standard"
    look_ok = False
    for look in ("Medium High Contrast", "Standard - Medium High Contrast"):
        try:
            vs.look = look
            look_ok = True
            break
        except TypeError:
            pass
    vs.exposure = P["exposure"]
    # 分层渲染：天空透明（Alpha）、Mist（深度雾）、Env（天空本身），在合成里重新叠起来
    r.film_transparent = True
    vl = bpy.context.view_layer
    vl.use_pass_mist = True
    vl.use_pass_environment = True
    if LINE_ART and LINE_MODE == "FREESTYLE":
        setup_line_art(sc)
    if LINE_ART and LINE_MODE == "COMPOSITE":
        vl.use_pass_normal = True
        vl.use_pass_z = True
        vl.use_pass_object_index = True
    setup_compositor(sc, mode, add_contrast=not look_ok)


def anime_light_rig(P):
    """
    sakura-crossing 的「动漫光」，用 Cycles 的灯光链接做：
      1. 树冠不接收自己（和别的树冠）的阴影：太阳分成两盏，
         一盏照除了树冠以外的东西（树冠照样在地上投下斑驳的影子），
         另一盏只照树冠，而且树冠不挡它（房子、电线杆还是会挡）。
         这样树冠是一整块明亮的颜色，形状只靠叶团法线的明暗，不会出现一块块灰紫色。
      2. 从太阳对面加一盏冷色、不投影的补光：阴影是有颜色的蓝紫，而不是变黑。
    """
    suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"
            and o.name.startswith("Sun") and not o.name.startswith("Sun_Foliage")]
    fol = [o for o in bpy.data.objects if o.name.startswith("Foliage") and o.type == "MESH"]
    if suns and fol:
        excl = bpy.data.collections.get("LL_Foliage_Excl") or bpy.data.collections.new("LL_Foliage_Excl")
        incl = bpy.data.collections.get("LL_Foliage_Incl") or bpy.data.collections.new("LL_Foliage_Incl")
        for c, state in ((excl, "EXCLUDE"), (incl, "INCLUDE")):
            for o in fol:
                if o.name not in c.objects:
                    c.objects.link(o)
            for co in c.collection_objects:
                co.light_linking.link_state = state
        for s in suns:
            s.light_linking.receiver_collection = excl
            s2 = s.copy()
            s2.name = "Sun_Foliage"
            for c in s.users_collection:
                c.objects.link(s2)
            s2.light_linking.receiver_collection = incl
            s2.light_linking.blocker_collection = excl
    if P.get("night") or not suns:
        return
    s = suns[0]
    to_sun = (s.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()
    fdir = Vector((-to_sun.x, -to_sun.y, 0.0))
    if fdir.length < 1e-3:
        fdir = Vector((0, -1, 0))
    fdir = fdir.normalized() * math.cos(math.radians(35)) + Vector((0, 0, math.sin(math.radians(35))))
    fd = bpy.data.lights.new("Fill", "SUN")
    fd.energy = s.data.energy * FILL
    fd.color = (0.62, 0.64, 1.0)
    fd.angle = math.radians(60)
    fd.use_shadow = False
    fo = bpy.data.objects.new("Fill", fd)
    fo.rotation_euler = (-fdir).to_track_quat("-Z", "Y").to_euler()
    for c in s.users_collection:
        c.objects.link(fo)


def apply_cli(argv):
    """各脚本共用的命令行：--preview --res WxH --samples N --ss 2 --classic"""
    global RES, SAMPLES, SUPERSAMPLE, ANIME_LOOK
    if "--preview" in argv:
        RES, SAMPLES = (960, 540), 24
    if "--res" in argv:
        w, h = argv[argv.index("--res") + 1].lower().split("x")
        RES = (int(w), int(h))
    if "--samples" in argv:
        SAMPLES = int(argv[argv.index("--samples") + 1])
    if "--ss" in argv:
        SUPERSAMPLE = int(argv[argv.index("--ss") + 1])
    if "--classic" in argv:
        ANIME_LOOK = False
    if "--flat" in argv:              # 实验中的「sakura-crossing 风格」：冷色补光、树冠不挡光
        ANIME_LOOK = True


def downscale(path):
    """超采样（SUPERSAMPLE>1）渲染出来的图缩回目标大小（Box 滤波 = 每 2x2 像素取平均）"""
    sc = bpy.context.scene
    w, h = sc.get("tokyo_out_res", (sc.render.resolution_x, sc.render.resolution_y))
    if (w, h) == (sc.render.resolution_x, sc.render.resolution_y) or not os.path.isfile(path):
        return
    im = bpy.data.images.load(path)
    im.scale(int(w), int(h))
    im.filepath_raw = path
    im.save()
    bpy.data.images.remove(im)


def render_still(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    downscale(bpy.path.abspath(path))


def setup_line_art(sc):
    """
    动漫描边。AnimeHallway 用的是 Grease Pencil 的 Line Art；
    这里用 Freestyle（CPU 也能渲染，Cycles/EEVEE 都支持），效果接近。
    """
    r = sc.render
    r.use_freestyle = True
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = max(0.6, r.resolution_x / 1920.0 * 1.1)
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(135)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Lines")
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_contour = True
    ls.select_external_contour = True
    fol = bpy.data.collections.get("08_Foliage")
    if fol:                                    # 植物不描边，不然每片叶子都是黑线
        ls.select_by_collection = True
        ls.collection = fol
        ls.collection_negation = "EXCLUSIVE"
    ls.linestyle.color = (0.06, 0.05, 0.07)
    ls.linestyle.alpha = 0.85
    ls.linestyle.thickness = 1.0


def setup_compositor(sc, mode, add_contrast=False):
    """
    分层合成（CG DASH 的 Premiere 做法 + AnimeHallway 的 Blender 后期链）：
      1. 天空层：程序化天空（Env pass）或手绘天空图片 SKY_IMAGE
      2. 建筑层：透明背景的渲染结果，叠在天空上
      3. Mist 层：远处的建筑染上空气的颜色（空气透视）
      4. Glow 层：建筑轮廓和天空交界处的柔光
      5. 光束：从太阳方向射出的 Sun Beams
      6. 调色 → Kuwahara → Fog Glow(阈值0) → 曝光 → 正片叠底 40% → 锐化
    """
    P = PRESETS[mode]
    try:
        if hasattr(sc, "compositing_node_group"):          # Blender 5.x
            tree = bpy.data.node_groups.new("AnimeGrade", "CompositorNodeTree")
            sc.compositing_node_group = tree
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = tree.nodes.new("NodeGroupOutput")
        else:                                              # Blender 4.x
            sc.use_nodes = True
            tree = sc.node_tree
            for x in list(tree.nodes):
                tree.nodes.remove(x)
            out = tree.nodes.new("CompositorNodeComposite")
        n, l = tree.nodes, tree.links

        def link(a, b):
            if isinstance(a, (int, float)):
                b.default_value = a
            elif isinstance(a, tuple):
                b.default_value = (*a, 1) if len(a) == 3 else a
            else:
                l.new(a, b)

        def cmath(op, a, b=0.0):
            try:
                m = n.new("ShaderNodeMath")
            except RuntimeError:
                m = n.new("CompositorNodeMath")
            m.operation = op
            link(a, m.inputs[0]); link(b, m.inputs[1])
            return m.outputs[0]

        def cmix(blend, fac, a, b):
            try:
                m = n.new("ShaderNodeMix"); m.data_type = "RGBA"
                fi, ai, bi, o = m.inputs[0], m.inputs[6], m.inputs[7], m.outputs[2]
            except RuntimeError:
                m = n.new("CompositorNodeMixRGB")
                fi, ai, bi, o = m.inputs[0], m.inputs[1], m.inputs[2], m.outputs[0]
            m.blend_type = blend
            link(fac, fi); link(a, ai); link(b, bi)
            return o

        def node_in(node, *names):
            return sock(node.inputs, *names)

        def set_menu(node, name, value, attr=None, attr_value=None):
            if name in node.inputs:
                node.inputs[name].default_value = value
            elif attr:
                setattr(node, attr, attr_value)

        rl = n.new("CompositorNodeRLayers")
        img, alpha = rl.outputs["Image"], rl.outputs["Alpha"]

        # 1. 天空层
        sky = rl.outputs.get("Env") or rl.outputs.get("Environment")
        sky_path = SKY_IMAGE or os.environ.get("TOKYO_SKY", "")
        if sky_path and os.path.isfile(sky_path):
            im = n.new("CompositorNodeImage")
            im.image = bpy.data.images.load(sky_path, check_existing=True)
            sc_ = n.new("CompositorNodeScale")
            set_menu(sc_, "Type", "Render Size", "space", "RENDER_SIZE")
            set_menu(sc_, "Frame Type", "Crop", "frame_method", "CROP")
            l.new(im.outputs["Image"], sc_.inputs["Image"])
            sky = sc_.outputs[0]

        line_fac = None
        # 1.5 描边（法线变化大的地方 = 折角，深度跳变的地方 = 轮廓），植物不描
        if LINE_ART and LINE_MODE == "COMPOSITE" and rl.outputs.get("Normal") is not None:
            def sobel(src):
                f = n.new("CompositorNodeFilter")
                set_menu(f, "Type", "Sobel", "filter_type", "SOBEL")
                set_in(f, ("Factor", "Fac"), 1.0)
                l.new(src, f.inputs["Image"])
                bw = n.new("CompositorNodeRGBToBW")
                l.new(f.outputs[0], bw.inputs[0])
                return bw.outputs[0]

            def smooth_step(v, lo, hi):      # (v-lo)/(hi-lo) 夹在 0~1
                return cmath("MINIMUM", cmath("MAXIMUM", cmath("MULTIPLY", cmath("SUBTRACT", v, lo),
                                                               1.0 / (hi - lo)), 0.0), 1.0)
            e_n = smooth_step(sobel(rl.outputs["Normal"]), 0.55, 1.1)
            logd = cmath("LOGARITHM", cmath("MAXIMUM", rl.outputs["Depth"], 0.1), 2.718)
            e_d = smooth_step(sobel(logd), 0.12, 0.3)
            edge_ = cmath("MAXIMUM", e_n, e_d)
            thin = n.new("CompositorNodeDilateErode")    # Sobel 线有 3 像素粗，收细一点
            if "Size" in thin.inputs:
                thin.inputs["Size"].default_value = -1
                set_menu(thin, "Type", "Distance")
            else:
                thin.mode = "DISTANCE"; thin.distance = -1
            l.new(edge_, thin.inputs[0])
            edge_ = cmath("MAXIMUM", thin.outputs[0], cmath("MULTIPLY", edge_, 0.35))
            idm = n.new("CompositorNodeIDMask")
            if "Index" in idm.inputs:
                idm.inputs["Index"].default_value = 1
            else:
                idm.index = 1
            l.new(rl.outputs.get("IndexOB") or rl.outputs["Object Index"], idm.inputs[0])
            idm2 = n.new("CompositorNodeIDMask")            # 2 = 文字
            if "Index" in idm2.inputs:
                idm2.inputs["Index"].default_value = 2
            else:
                idm2.index = 2
            l.new(rl.outputs.get("IndexOB") or rl.outputs["Object Index"], idm2.inputs[0])
            dil = n.new("CompositorNodeDilateErode")
            if "Size" in dil.inputs:
                dil.inputs["Size"].default_value = 2
            else:
                dil.distance = 2
            l.new(cmath("MAXIMUM", idm.outputs[0], idm2.outputs[0]), dil.inputs[0])
            edge_ = cmath("MULTIPLY", edge_, cmath("SUBTRACT", 1.0, dil.outputs[0]))
            if ANIME_LOOK:      # 30 米内线最清楚，250 米外没有线：远景保持安静
                fade = cmath("MINIMUM", cmath("MAXIMUM", cmath("MULTIPLY", cmath("SUBTRACT", 5.52, logd),
                                                                1.0 / 2.12), 0.0), 1.0)
                edge_ = cmath("MULTIPLY", edge_, fade)
            line_fac = cmath("MULTIPLY", edge_, 0.8)
        else:
            line_fac = None

        # 2. 建筑层叠在天空上
        ao = n.new("CompositorNodeAlphaOver")
        l.new(sky, node_in(ao, "Background", 1)) if "Background" in ao.inputs else l.new(sky, ao.inputs[1])
        l.new(img, node_in(ao, "Foreground")) if "Foreground" in ao.inputs else l.new(img, ao.inputs[2])
        last = ao.outputs[0]
        if line_fac is not None:
            last = cmix("MIX", line_fac, last, (0.07, 0.06, 0.08))

        # 3. Mist：远处染成空气色（只作用在建筑上，天空不动）
        mist = rl.outputs.get("Mist")
        if mist is not None:
            haze = cmath("MULTIPLY", cmath("MULTIPLY", mist, alpha), P.get("mist", 0.45))
            last = cmix("MIX", haze, last, P["fog_col"])

        # 4. Glow：轮廓边缘 → 模糊 → 叠加（滤色）
        if RIM_GLOW and P.get("rim", True):
            edge = n.new("CompositorNodeFilter")
            set_menu(edge, "Type", "Sobel", "filter_type", "SOBEL")
            set_in(edge, ("Factor", "Fac"), 1.0)
            l.new(alpha, edge.inputs["Image"])
            bl = n.new("CompositorNodeBlur")
            px = max(6, int(sc.render.resolution_x / 70))
            if "Size" in bl.inputs:
                try:
                    bl.inputs["Size"].default_value = (px, px)
                except TypeError:
                    bl.inputs["Size"].default_value = px
                set_menu(bl, "Type", "Gaussian")
            else:
                bl.size_x = bl.size_y = px
                bl.filter_type = "GAUSS"
            l.new(cmath("MINIMUM", edge.outputs[0], 1.0), bl.inputs["Image"])
            glow_col = P["glow_col"]
            g = cmix("MULTIPLY", 1.0, bl.outputs[0], glow_col)
            last = cmix("SCREEN", 0.35, last, g)

        # 5. 光束
        if SUN_BEAMS and P.get("beams"):
            pos = sun_screen_position(sc)
            if pos:
                sb = n.new("CompositorNodeGlare")
                if "Type" in sb.inputs:
                    sb.inputs["Type"].default_value = "Sun Beams"
                    set_in(sb, "Sun Position", pos)
                    set_in(sb, "Threshold", P["beams"])
                    set_in(sb, "Strength", 0.3)
                    set_in(sb, "Size", 0.45)
                else:
                    sb.glare_type = "SUN_BEAMS"
                    try:
                        sb.source = pos
                    except AttributeError:
                        pass
                    sb.threshold = 0.9
                l.new(last, sb.inputs["Image"])
                last = sb.outputs[0]

        if add_contrast:
            bc = n.new("CompositorNodeBrightContrast")
            set_in(bc, "Contrast", 12.0)
            l.new(last, bc.inputs["Image"]); last = bc.outputs[0]

        # 6. 调色
        cb = n.new("CompositorNodeColorBalance")
        lift, gamma, gain = P["grade"]
        if not hasattr(cb, "lift"):
            vals = {"Lift": lift, "Gamma": gamma, "Gain": gain}
            for s_ in cb.inputs:
                if s_.name in vals and s_.bl_idname == "NodeSocketColor":
                    s_.default_value = (*vals[s_.name], 1)
        else:
            cb.lift, cb.gamma, cb.gain = lift, gamma, gain
        l.new(last, sock(cb.inputs, "Image"))
        graded = last = cb.outputs[0]

        tm = None
        if PAINTERLY:
            kw = n.new("CompositorNodeKuwahara")
            size = max(2.0, (KUWAHARA if ANIME_LOOK else 5.0) * sc.render.resolution_x / 1920.0)
            if "Type" in kw.inputs:
                kw.inputs["Type"].default_value = "Anisotropic"
                set_in(kw, "Size", size); set_in(kw, "Uniformity", 10)
                set_in(kw, "Sharpness", 1.0); set_in(kw, "Eccentricity", 2.0)
            else:
                kw.variation = "ANISOTROPIC"; kw.size = int(size); kw.uniformity = 10
                kw.sharpness, kw.eccentricity = 1.0, 2.0
            l.new(last, kw.inputs["Image"]); last = kw.outputs[0]
            # 文字（pass_index=2）用没经过 Kuwahara 的画面，保持清楚
            ob_idx = rl.outputs.get("IndexOB") or rl.outputs.get("Object Index")
            if ob_idx is not None and bpy.context.view_layer.use_pass_object_index:
                tm = n.new("CompositorNodeIDMask")
                if "Index" in tm.inputs:
                    tm.inputs["Index"].default_value = 2
                    set_in(tm, "Anti-Alias", True)
                else:
                    tm.index = 2; tm.use_antialiasing = True
                l.new(ob_idx, tm.inputs[0])
                last = cmix("MIX", tm.outputs[0], last, graded)

        pre_glow = last
        glare = n.new("CompositorNodeGlare")
        if "Type" in glare.inputs:
            glare.inputs["Type"].default_value = "Fog Glow"
            set_in(glare, "Quality", "Medium"); set_in(glare, "Threshold", 0.0)
            set_in(glare, "Strength", 1.0); set_in(glare, "Size", 1.0)
        else:
            glare.glare_type = "FOG_GLOW"; glare.quality = "MEDIUM"
            glare.threshold = 0.0; glare.size = 9
        l.new(last, glare.inputs["Image"]); last = glare.outputs[0]
        if tm is not None:
            # 文字本身用发光前的画面（字的周围保留光晕），夜晚的招牌字才不会糊成一团
            last = cmix("MIX", tm.outputs[0], last, cmix("MIX", 0.7, last, pre_glow))

        ex = n.new("CompositorNodeExposure")
        set_in(ex, "Exposure", -0.3)
        l.new(last, ex.inputs["Image"]); last = ex.outputs[0]
        last = cmix("MULTIPLY", 0.4, last, graded)

        flt = n.new("CompositorNodeFilter")
        set_menu(flt, "Type", "Box Sharpen", "filter_type", "SHARPEN")
        set_in(flt, ("Factor", "Fac"), 0.1)
        l.new(last, flt.inputs["Image"]); last = flt.outputs[0]

        if ANIME_LOOK:
            # 分色调色：暗部往蓝紫抬（黑色变成有颜色的暗），亮部往暖白靠
            bw = n.new("CompositorNodeRGBToBW")
            l.new(last, bw.inputs[0])
            lum = bw.outputs[0]
            dark = cmath("MAXIMUM", cmath("SUBTRACT", 1.0, cmath("MULTIPLY", lum, 1.0 / 0.45)), 0.0)
            last = cmix("ADD", cmath("MULTIPLY", cmath("MULTIPLY", dark, dark), P.get("tint_k", 0.10)),
                        last, P.get("shadow_tint", SHADOW_TINT))
            hi = cmath("MINIMUM", cmath("MAXIMUM", cmath("MULTIPLY", cmath("SUBTRACT", lum, 0.6), 2.5), 0.0), 1.0)
            last = cmix("MIX", cmath("MULTIPLY", hi, 0.12), last, PAPER)
        hs = n.new("CompositorNodeHueSat")
        set_in(hs, "Saturation", 1.16 if ANIME_LOOK else 1.08)
        l.new(last, sock(hs.inputs, "Image"))
        l.new(hs.outputs[0], out.inputs[0])
    except Exception as ex_:
        import traceback
        traceback.print_exc()
        print("[tokyo_alley] compositor skipped:", ex_)


def sun_screen_position(sc):
    """太阳在画面上的位置（0~1），用来决定光束从哪里射出来。"""
    from bpy_extras.object_utils import world_to_camera_view
    sun, cam = bpy.data.objects.get("Sun"), sc.camera
    if not sun or not cam:
        return None
    bpy.context.view_layer.update()
    d = -(sun.matrix_world.to_3x3() @ Vector((0, 0, -1)))
    p = world_to_camera_view(sc, cam, cam.matrix_world.translation + d * 1000.0)
    if p.z <= 0:
        return None
    return (min(1.4, max(-0.4, p.x)), min(1.4, max(-0.4, p.y)))


# ---------------------------------------------------------------------------
def main(argv):
    global RES, SAMPLES
    mode = TIME_OF_DAY
    for m in MODES:
        if "--" + m.lower() in argv:
            mode = m
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1].upper()
    engine = "EEVEE" if "--eevee" in argv else ENGINE
    apply_cli(argv)
    build(mode)
    setup_render(engine, mode)
    if "--render" in argv:
        i = argv.index("--render")
        path = argv[i + 1] if i + 1 < len(argv) else "//tokyo_alley.png"
        render_still(path)
        print("[tokyo_alley] saved:", path)
    else:
        print("[tokyo_alley] 完成！小键盘 0 看相机，F12 渲染。")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
