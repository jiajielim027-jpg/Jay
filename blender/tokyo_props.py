"""
东京物件库 · Tokyo Props
========================
给 tokyo_alley.py 和以后的场景共用的「东京街头物件」和「植物」。

植物的做法（参考网上的动漫树教程：Ghibli tree / anime foliage pipeline）：
  - 叶子是很多小多边形（叶片卡），一团一团地堆成「叶团」
  - 关键技巧：把叶子的法线换成「叶团球体」的法线（normal transfer）。
    这样光照不会被每片叶子的角度打碎成噪点，而是像手绘一样：
    一团叶子有清楚的亮面、暗面、明暗交界线 —— 新海诚背景里的树就是这种画法
  - 大树再多一层：先分成几个「大体块」，每个体块由很多叶团组成，
    法线在叶团和体块之间混合，于是有大的明暗关系，边缘又有小的起伏
  - 顶点颜色：叶团下半部分暗、上半部分亮，加上随机色差
  - 叶子不加描边（Freestyle 会把每片叶子都描出来，变成黑色噪点）

用法（在别的脚本里）：
    import tokyo_props as tp
    fol = tp.Foliage("Plants", random.Random(1))
    tp.potted_plant(mb, fol, (x, y, 0), rng)
    fol.build(collection)
"""

import bpy
import math
import random
from mathutils import Vector, Matrix

Z = Vector((0, 0, 1))


# ---------------------------------------------------------------------------
# MeshBuilder：把很多小零件合成一个物体（快很多）
# ---------------------------------------------------------------------------
class MB:
    def __init__(self, name):
        self.name, self.v, self.f, self.fm, self.mats = name, [], [], [], []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def mark(self):
        """记住当前顶点数，之后可以用 transform() 只变换后面加的零件。"""
        return len(self.v)

    def transform(self, start, matrix):
        """把 start 之后加的顶点整体变换（旋转、倾斜……让物件不那么整齐）。"""
        for i in range(start, len(self.v)):
            self.v[i] = tuple(matrix @ Vector(self.v[i]))

    def box(self, c, s, mat):
        cx, cy, cz = c
        sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
        o = len(self.v)
        self.v += [(cx + x * sx, cy + y * sy, cz + z * sz)
                   for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        mi = self._mi(mat)
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                  (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self.f.append(tuple(o + i for i in q))
            self.fm.append(mi)

    def obox(self, c, s, mat, rot):
        """旋转过的盒子。rot 是 3x3 矩阵（或 Euler / Quaternion）。"""
        o = self.mark()
        self.box((0, 0, 0), s, mat)
        m = Matrix.Translation(Vector(c)) @ _mat4(rot)
        self.transform(o, m)

    def cyl(self, base, r, h, mat, seg=10, axis="Z", r2=None):
        r2 = r if r2 is None else r2
        bx, by, bz = base
        o = len(self.v)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c, s = math.cos(a), math.sin(a)
            for rr, hh in ((r, 0), (r2, h)):
                if axis == "Z":
                    self.v.append((bx + c * rr, by + s * rr, bz + hh))
                elif axis == "X":
                    self.v.append((bx + hh, by + c * rr, bz + s * rr))
                else:
                    self.v.append((bx + c * rr, by + hh, bz + s * rr))
        mi = self._mi(mat)
        for i in range(seg):
            j = (i + 1) % seg
            self.f.append((o + 2 * i, o + 2 * j, o + 2 * j + 1, o + 2 * i + 1))
            self.fm.append(mi)
        self.f.append(tuple(o + 2 * i for i in reversed(range(seg)))); self.fm.append(mi)
        self.f.append(tuple(o + 2 * i + 1 for i in range(seg))); self.fm.append(mi)

    def tube(self, p0, p1, r0, r1, mat, seg=8):
        """任意方向的圆柱（树枝、斜撑……）。"""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-6:
            return
        o = self.mark()
        self.cyl((0, 0, 0), r0, d.length, mat, seg=seg, r2=r1)
        q = d.normalized().to_track_quat("Z", "Y")
        self.transform(o, Matrix.Translation(p0) @ q.to_matrix().to_4x4())

    def sphere(self, c, r, mat, seg=8, rings=5, scale=(1, 1, 1)):
        cx, cy, cz = c
        o = len(self.v)
        self.v.append((cx, cy, cz - r * scale[2]))
        for j in range(1, rings):
            t = math.pi * j / rings - math.pi / 2
            for i in range(seg):
                a = 2 * math.pi * i / seg
                self.v.append((cx + math.cos(a) * math.cos(t) * r * scale[0],
                               cy + math.sin(a) * math.cos(t) * r * scale[1],
                               cz + math.sin(t) * r * scale[2]))
        self.v.append((cx, cy, cz + r * scale[2]))
        mi = self._mi(mat)
        top = len(self.v) - 1
        for i in range(seg):
            j = (i + 1) % seg
            self.f.append((o, o + 1 + j, o + 1 + i)); self.fm.append(mi)
        for k in range(rings - 2):
            a0 = o + 1 + k * seg
            a1 = a0 + seg
            for i in range(seg):
                j = (i + 1) % seg
                self.f.append((a0 + i, a0 + j, a1 + j, a1 + i)); self.fm.append(mi)
        last = o + 1 + (rings - 2) * seg
        for i in range(seg):
            j = (i + 1) % seg
            self.f.append((last + i, last + j, top)); self.fm.append(mi)

    def panel(self, origin, u, v, mat, thick=0.01):
        """有厚度的平板：origin 是左下角，u 是横边，v 是竖边（海报、招牌、告示……）。"""
        origin, u, v = Vector(origin), Vector(u), Vector(v)
        n = u.cross(v).normalized() * thick
        o = len(self.v)
        for p in (origin, origin + u, origin + u + v, origin + v):
            self.v.append(tuple(p))
        for p in (origin, origin + u, origin + u + v, origin + v):
            self.v.append(tuple(p - n))
        mi = self._mi(mat)
        for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            self.f.append(tuple(o + i for i in q)); self.fm.append(mi)

    def build(self, coll, bevel=0.0, smooth=False):
        if not self.v:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set("material_index", self.fm)
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        for m in self.mats:
            me.materials.append(m)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        if bevel > 0:
            mod = ob.modifiers.new("Bevel", "BEVEL")
            mod.width = bevel
            mod.segments = 1
            mod.limit_method = "ANGLE"
        return ob


def _mat4(rot):
    if hasattr(rot, "to_matrix"):
        rot = rot.to_matrix()
    m = Matrix(rot)
    return m.to_4x4() if len(m) == 3 else m


def rot_z(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Z")


def basis(n, hint=None):
    """以 n 为法线的正交基 (u, w, n)。"""
    n = Vector(n).normalized()
    hint = Vector(hint) if hint is not None else (Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0)))
    u = hint.cross(n)
    if u.length < 1e-6:
        u = Vector((1, 0, 0)).cross(n)
    u.normalize()
    return u, n.cross(u), n


# ---------------------------------------------------------------------------
# 材质（名字都以 P_ 开头，同名就重复使用）
# ---------------------------------------------------------------------------
def mat(name, color, rough=0.6, metal=0.0, emit=0.0):
    name = "P_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*color, 1)
                break
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*color, 1)
    return m


def foliage_material(name="Foliage", translucency=0.35, sheen=0.25):
    """
    叶子材质：颜色来自顶点颜色 Col。
    漫反射 + 透光（逆光时叶子会发亮，新海诚的树经常这样）+ 一点边缘亮光。
    """
    name = "P_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    ca = n.new("ShaderNodeVertexColor"); ca.layer_name = "Col"
    dif = n.new("ShaderNodeBsdfDiffuse")
    l.new(ca.outputs["Color"], dif.inputs["Color"])
    hs = n.new("ShaderNodeHueSaturation")          # 透光的颜色：更亮、偏黄
    hs.inputs["Hue"].default_value = 0.46
    hs.inputs["Saturation"].default_value = 1.15
    hs.inputs["Value"].default_value = 1.7
    l.new(ca.outputs["Color"], hs.inputs["Color"])
    tr = n.new("ShaderNodeBsdfTranslucent")
    l.new(hs.outputs[0], tr.inputs["Color"])
    mix = n.new("ShaderNodeMixShader"); mix.inputs[0].default_value = translucency
    l.new(dif.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
    # 边缘亮光：叶团边缘稍微亮一点（手绘树常见的「空气光」）
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    em = n.new("ShaderNodeEmission")
    l.new(hs.outputs[0], em.inputs["Color"])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = sheen
    l.new(lw.outputs["Facing"], mul.inputs[0])
    l.new(mul.outputs[0], em.inputs["Strength"])
    add = n.new("ShaderNodeAddShader")
    l.new(mix.outputs[0], add.inputs[0]); l.new(em.outputs[0], add.inputs[1])
    l.new(add.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.2, 0.4, 0.15, 1)
    return m


# ---------------------------------------------------------------------------
# Foliage：叶片 + 叶团法线
# ---------------------------------------------------------------------------
# 逆时针排列（这样面的朝向 = 叶片朝向，背面不会变黑）
LEAF_SHAPE = [(0.0, 0.0), (0.28, -0.24), (0.68, -0.2), (1.0, 0.0), (0.68, 0.2), (0.28, 0.24)]
BLADE_SHAPE = [(0.0, -0.5), (0.5, -0.38), (1.0, 0.0), (0.5, 0.38), (0.0, 0.5)]

GREENS = {
    "deep": (0.06, 0.17, 0.05),
    "leaf": (0.12, 0.30, 0.07),
    "fresh": (0.26, 0.48, 0.10),
    "yellow": (0.42, 0.55, 0.12),
    "blue": (0.07, 0.22, 0.14),
    "ivy": (0.08, 0.24, 0.06),
    "sakura": (0.95, 0.62, 0.70),
    "sakura_w": (0.98, 0.84, 0.86),
    "autumn": (0.80, 0.35, 0.06),
    "ginkgo": (0.95, 0.75, 0.10),
}
FLOWERS = [(0.95, 0.25, 0.35), (0.98, 0.85, 0.2), (0.98, 0.97, 0.95),
           (0.85, 0.4, 0.75), (0.95, 0.5, 0.15), (0.4, 0.45, 0.95)]


def _jitter(col, rng, amount=0.12):
    k = 1.0 + rng.uniform(-amount, amount)
    h = rng.uniform(-amount, amount) * 0.5
    return (max(0, col[0] * k * (1 + h)), max(0, col[1] * k), max(0, col[2] * k * (1 - h)))


class Foliage:
    def __init__(self, name, rng=None):
        self.name = name
        self.rng = rng or random.Random(0)
        self.v, self.f, self.n, self.c = [], [], [], []
        self.cam, self.near = None, 8.0
        self.snow = 0.0          # 0~1：叶团朝上的部分盖上白雪

    def set_lod(self, cam_pos, near=8.0):
        """离相机越远叶子越大、越少（看不出来，但快很多）。"""
        self.cam, self.near = Vector(cam_pos), near

    def _lod(self, p):
        if self.cam is None:
            return 1.0
        return max(1.0, (Vector(p) - self.cam).length / self.near) ** 0.6

    # 一片叶子：p 是叶片中心，n 是叶片朝向，nrm_fn 给每个顶点算法线
    def _poly(self, pts, p, u, w, size, color, nrm_fn, length=1.0):
        o = len(self.v)
        for (x, y) in pts:
            q = p + u * ((x - 0.5) * size * length) + w * (y * size)
            self.v.append(tuple(q))
            self.n.append(tuple(nrm_fn(q)))
            self.c.append(color)
        self.f.append(tuple(range(o, o + len(pts))))

    def clump(self, center, radius, color, leaf=None, density=1.0, aniso=(1, 1, 0.8),
              ncenter=None, nmix=0.0, up=0.25, shell=0.3, flat_bottom=0.55, flowers=0.0,
              flower_cols=None, shade=0.35, out_bias=1.0, normal_dir=None, nd_mix=0.0):
        """
        一团叶子。
        ncenter/nmix：大体块的中心（法线往大体块的方向混合）
        normal_dir/nd_mix：法线往某个固定方向混合（墙上的爬墙虎用墙的法线）
        shade：下半部分变暗的程度
        """
        rng = self.rng
        c = Vector(center)
        leaf = (leaf or max(0.05, radius * 0.28)) * self._lod(c)
        leaf = min(leaf, radius * 0.7)
        ax = Vector(aniso)
        area = 4 * math.pi * radius * radius * (ax.x + ax.y + ax.z) / 3
        count = max(6, int(density * 1.6 * area / (0.32 * leaf * leaf)))
        nc = Vector(ncenter) if ncenter is not None else c
        ndir = Vector(normal_dir).normalized() if normal_dir is not None else None
        bottom, top = c.z - radius * ax.z, c.z + radius * ax.z

        def nrm(q):
            a = (q - c)
            a = Vector((a.x / ax.x, a.y / ax.y, a.z / ax.z))
            if a.length < 1e-6:
                a = Vector((0, 0, 1))
            a.normalize()
            if nmix > 0:
                b = (q - nc)
                if b.length > 1e-6:
                    a = a.lerp(b.normalized(), nmix)
            if ndir is not None:
                a = a.lerp(ndir, nd_mix)
            a = a + Z * up
            return a.normalized()

        for _ in range(count):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
            if d.length < 1e-6:
                continue
            d.normalize()
            if d.z < 0:
                d.z *= flat_bottom
            r = radius * (1.0 - shell * rng.random() ** 1.5)
            p = c + Vector((d.x * ax.x, d.y * ax.y, d.z * ax.z)) * r
            n = (d * out_bias + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.7)
            if n.length < 1e-6:
                n = d.copy()
            n.normalize()
            if n.dot(d) < 0.15:
                n = (n + d).normalized()
            u, w, n = basis(n, Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))))
            t = (p.z - bottom) / max(1e-6, top - bottom)
            k = (1.0 - shade) + shade * min(1.0, max(0.0, t))
            col = _jitter(color, rng)
            col = (col[0] * k, col[1] * k, col[2] * k, 1.0)
            if self.snow > 0 and d.z > 0.35:              # 积雪：叶团上面变白
                a = min(1.0, (d.z - 0.35) * 2.5) * self.snow
                if int(abs(p.x * 1000 + p.y * 7919 + p.z * 104729)) % 100 < 85:   # 不用 rng，雪天和别的天气是同一条街
                    col = (col[0] + (0.9 - col[0]) * a, col[1] + (0.92 - col[1]) * a,
                           col[2] + (0.96 - col[2]) * a, 1.0)
            s = leaf * rng.uniform(0.75, 1.25)
            self._poly(LEAF_SHAPE, p, u, w, s, col, nrm)
        if flowers > 0:
            fc = flower_cols or FLOWERS
            fcol = rng.choice(fc)
            for _ in range(int(count * flowers)):
                d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) + 0.3)).normalized()
                p = c + Vector((d.x * ax.x, d.y * ax.y, d.z * ax.z)) * radius * 1.02
                u, w, n = basis(d)
                col = (*_jitter(fcol, rng, 0.06), 1.0)
                s = leaf * rng.uniform(0.5, 0.8)
                self._poly(LEAF_SHAPE, p, u, w, s, col, lambda q: (q - c).normalized())
        return count

    def blades(self, base, count, height, color, width=0.035, spread=0.35, lean=0.5, shade=0.45):
        """细长叶子（草、杂草、虎尾兰、葱……）从 base 点往上长。"""
        rng = self.rng
        b = Vector(base)
        f = self._lod(b)
        count, width = max(2, int(count / f)), width * f
        for _ in range(count):
            a = rng.uniform(0, 2 * math.pi)
            off = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0, spread * 0.3)
            h = height * rng.uniform(0.55, 1.1)
            dirv = (Vector((math.cos(a) * lean * rng.uniform(0.2, 1), math.sin(a) * lean * rng.uniform(0.2, 1), 1))).normalized()
            p0 = b + off
            u = dirv
            w = Vector((math.sin(a), -math.cos(a), 0))     # u×w 朝外
            col = _jitter(color, rng, 0.15)
            o = len(self.v)
            pts = []
            for (x, y) in BLADE_SHAPE:
                q = p0 + u * (x * h) + w * (y * width)
                pts.append(q)
            for q in pts:
                t = (q.z - b.z) / max(1e-6, h)
                k = (1 - shade) + shade * min(1, max(0, t))
                self.v.append(tuple(q))
                nn = (Vector((math.cos(a), math.sin(a), 0)) * 0.6 + Z).normalized()
                self.n.append(tuple(nn))
                self.c.append((col[0] * k, col[1] * k, col[2] * k, 1.0))
            self.f.append(tuple(range(o, o + len(pts))))

    def build(self, coll, material=None, shadow=True):
        if not self.v:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.update()
        try:
            me.normals_split_custom_set_from_vertices(self.n)
        except Exception as ex:
            print("[tokyo_props] custom normals failed:", ex)
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        flat = []
        for c in self.c:
            flat.extend(c)
        ca.data.foreach_set("color", flat)
        me.materials.append(material or foliage_material())
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        if not shadow:
            try:
                ob.visible_shadow = False
            except AttributeError:
                pass
        return ob


# ---------------------------------------------------------------------------
# 植物
# ---------------------------------------------------------------------------
def _pot_mats():
    return {
        "terracotta": mat("Pot_Terracotta", (0.55, 0.25, 0.13), 0.8),
        "black": mat("Pot_Black", (0.05, 0.05, 0.05), 0.5),
        "blue": mat("Pot_Blue", (0.15, 0.3, 0.55), 0.4),
        "white": mat("Pot_White", (0.85, 0.85, 0.82), 0.5),
        "green": mat("Pot_Green", (0.2, 0.35, 0.22), 0.5),
        "styro": mat("Styrofoam", (0.93, 0.93, 0.9), 0.9),
        "soil": mat("Soil", (0.12, 0.08, 0.05), 1.0),
    }


def potted_plant(mb, fol, pos, rng, kind=None, scale=1.0):
    """
    一盆植物。kind: bush / flower / tall / blades / bonsai / box（发泡箱种菜）/ None=随机
    返回大概高度。
    """
    P = _pot_mats()
    x, y, z = pos
    kind = kind or rng.choice(("bush", "bush", "flower", "flower", "tall", "blades", "box", "bonsai"))
    s = scale * rng.uniform(0.8, 1.2)
    if kind == "box":                                   # 发泡箱（东京下町很常见）
        w, d, h = 0.55 * s, 0.38 * s, 0.25 * s
        mb.obox((x, y, z + h / 2), (d, w, h), P["styro"], rot_z(rng.uniform(-8, 8)))
        mb.box((x, y, z + h - 0.02), (d - 0.04, w - 0.04, 0.02), P["soil"])
        for k in range(3):
            fol.blades((x, y - w / 3 + k * w / 3, z + h), rng.randint(5, 9), 0.35 * s,
                       GREENS[rng.choice(("fresh", "leaf"))], width=0.03, lean=0.35)
        return h + 0.35 * s
    pot = rng.choice(("terracotta", "terracotta", "black", "blue", "white", "green"))
    r = (0.12 if kind != "tall" else 0.17) * s
    ph = r * rng.uniform(1.2, 1.7)
    mb.cyl((x, y, z), r * 0.75, ph, P[pot], seg=10, r2=r)
    mb.cyl((x, y, z + ph - 0.01), r * 1.05, 0.04, P[pot], seg=10)
    mb.cyl((x, y, z + ph - 0.03), r * 0.95, 0.025, P["soil"], seg=10)
    top = z + ph
    g = GREENS[rng.choice(("leaf", "fresh", "deep", "blue"))]
    if kind in ("bush", "flower"):
        n = rng.randint(2, 4)
        rr = r * rng.uniform(1.4, 2.0)
        for i in range(n):
            a = rng.uniform(0, 2 * math.pi)
            off = Vector((math.cos(a), math.sin(a), 0)) * rr * 0.45
            c = Vector((x, y, top + rr * 0.7)) + off + Vector((0, 0, rng.uniform(0, rr * 0.5)))
            fol.clump(c, rr * rng.uniform(0.6, 0.85), g, leaf=0.045 * s, ncenter=(x, y, top + rr * 0.8),
                      nmix=0.5, flowers=0.35 if kind == "flower" else 0.0)
        return ph + rr * 1.8
    if kind == "tall":                                  # 观叶植物：几根细干散开，叶团连成不规则的一片
        h = rng.uniform(0.9, 1.5) * s
        stem = mat("Stem", (0.3, 0.22, 0.12), 0.9)
        crown_c = Vector((x, y, top + h * 0.78))
        for i in range(rng.randint(3, 5)):
            a = rng.uniform(0, 2 * math.pi)
            lean = rng.uniform(0.08, 0.3) * h
            tip = Vector((x + math.cos(a) * lean, y + math.sin(a) * lean, top + h * rng.uniform(0.7, 1.0)))
            mb.tube((x, y, top), tip, 0.014 * s, 0.007 * s, stem, seg=5)
            for k in range(rng.randint(2, 3)):
                c = tip + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(-0.15, 0.08))) * s
                fol.clump(c, rng.uniform(0.11, 0.19) * s, g, leaf=0.055 * s, ncenter=crown_c, nmix=0.65,
                          aniso=(1.1, 1.1, 0.7), density=0.8)
        return ph + h + 0.2
    if kind == "blades":                                # 虎尾兰 / 葱兰
        fol.blades((x, y, top), rng.randint(9, 16), rng.uniform(0.4, 0.75) * s, g, width=0.04 * s, lean=0.25)
        return ph + 0.6 * s
    # bonsai / 松：歪的干 + 扁平叶团
    stem = mat("Bark_Dark", (0.2, 0.14, 0.1), 0.9)
    p = Vector((x, y, top))
    for k in range(3):
        q = p + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0.14 * s))
        mb.tube(p, q, 0.025 * s, 0.018 * s, stem, seg=6)
        fol.clump(q + Vector((rng.uniform(-0.06, 0.06), 0, 0.04)), 0.13 * s, GREENS["deep"], leaf=0.04 * s,
                  aniso=(1.3, 1.3, 0.45))
        p = q
    return ph + 0.5 * s


def pot_cluster(mb, fol, origin, along, out, rng, length=1.6, rows=2):
    """
    路地园艺：家门口沿着墙摆一排盆栽（东京住宅区最有生活感的细节之一）。
    origin：墙脚起点，along：沿墙方向（单位向量），out：离开墙的方向（单位向量）
    """
    origin, along, out = Vector(origin), Vector(along).normalized(), Vector(out).normalized()
    shelf = rng.random() < 0.4
    if shelf:                                           # 简单花架（两层）
        wood = mat("Shelf_Wood", (0.45, 0.32, 0.2), 0.8)
        for hz in (0.35, 0.7):
            c = origin + along * (length / 2) + out * 0.18 + Z * hz
            m = Matrix((along, out, Z)).transposed()
            mb.obox(tuple(c), (length, 0.32, 0.03), wood, m)
        for t in (0.03, length - 0.03):
            for o in (0.04, 0.32):
                c = origin + along * t + out * o + Z * 0.36
                mb.box(tuple(c), (0.03, 0.03, 0.72), wood)
        t = 0.15
        while t < length - 0.1:
            for hz in (0.365, 0.715):
                if rng.random() < 0.75:
                    p = origin + along * t + out * 0.18 + Z * hz
                    potted_plant(mb, fol, tuple(p), rng, kind=rng.choice(("bush", "flower", "blades")), scale=0.6)
            t += rng.uniform(0.25, 0.4)
    t = 0.1
    while t < length:
        for r in range(rows if not shelf else 1):
            if rng.random() < 0.8:
                p = origin + along * t + out * (0.2 + r * 0.32 + (0.4 if shelf else 0)) + along * rng.uniform(-0.05, 0.05)
                potted_plant(mb, fol, tuple(p), rng, scale=rng.uniform(0.7, 1.15))
        t += rng.uniform(0.28, 0.45)


def ivy_wall(fol, origin, along, normal, width, height, rng, coverage=1.0, color=None, leaf=0.075):
    """
    爬墙虎：一大片贴在墙上的叶子。轮廓高低起伏（像真的爬墙虎一样从墙脚长上去），
    叶团扁平、法线偏向墙外，顶部边缘有几条往上探的藤。
    origin：墙面左下角（在墙面上），along：墙面横方向，normal：墙面朝外方向
    """
    origin, along, normal = Vector(origin), Vector(along).normalized(), Vector(normal).normalized()
    color = color or GREENS["ivy"]
    k = max(3, int(width / 0.7))
    ctrl = [rng.uniform(0.2, 1.0) * height * coverage for _ in range(k + 1)]

    def hgt(t):
        x = t / width * k
        i = min(k - 1, int(x))
        f = x - i
        f = 0.5 - 0.5 * math.cos(math.pi * f)
        return ctrl[i] * (1 - f) + ctrl[i + 1] * f

    aniso = _aniso_for(normal, 0.35)
    step = 0.24
    t = step * 0.5
    while t < width:
        H = hgt(t)
        z = 0.1
        while z < H:
            r = rng.uniform(0.17, 0.27) * (1.0 - 0.3 * z / max(H, 0.1))
            c = origin + along * (t + rng.uniform(-0.08, 0.08)) + Z * (z + rng.uniform(-0.06, 0.06)) + normal * (r * 0.28)
            col = color if rng.random() < 0.8 else GREENS["leaf"]
            fol.clump(c, r, col, leaf=leaf, aniso=aniso, normal_dir=normal, nd_mix=0.5,
                      up=0.15, shade=0.25, density=0.45, shell=0.2)
            z += step * rng.uniform(0.85, 1.15)
        if rng.random() < 0.35:                        # 往上探的藤
            p = origin + along * t + Z * H
            for j in range(rng.randint(2, 5)):
                p = p + Z * 0.16 + along * rng.uniform(-0.08, 0.08)
                fol.clump(p + normal * 0.03, 0.09, color, leaf=leaf * 0.8, aniso=aniso, normal_dir=normal,
                          nd_mix=0.5, density=0.6)
        t += step


def _aniso_for(normal, flat):
    n = Vector(normal)
    return (1 - (1 - flat) * abs(n.x), 1 - (1 - flat) * abs(n.y), 1 - (1 - flat) * abs(n.z))


def hanging_plant(fol, top, normal, length, rng, color=None):
    """从阳台栏杆垂下来的植物（垂吊）。"""
    top, normal = Vector(top), Vector(normal).normalized()
    color = color or GREENS[rng.choice(("leaf", "fresh", "ivy"))]
    for k in range(int(length / 0.18) + 1):
        c = top - Z * (k * 0.18) + normal * (0.05 + 0.03 * math.sin(k)) + Vector((rng.uniform(-0.05, 0.05),) * 2 + (0,))
        r = 0.2 * (1.0 - 0.5 * k * 0.18 / max(length, 0.1))
        fol.clump(c, r, color, leaf=0.05, aniso=(1, 1, 1.2), normal_dir=normal, nd_mix=0.3, density=0.8)


def weeds(fol, p0, p1, rng, density=1.0, height=0.25):
    """墙脚、电线杆脚的杂草。"""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    n = int(L * 1.2 * density)
    for _ in range(n):
        p = p0.lerp(p1, rng.random())
        g = GREENS[rng.choice(("fresh", "yellow", "leaf"))]
        if rng.random() < 0.5:
            fol.blades(tuple(p), rng.randint(4, 10), height * rng.uniform(0.5, 1.2), g, width=0.02, lean=0.7)
        else:
            fol.clump(p + Z * 0.06, rng.uniform(0.06, 0.12), g, leaf=0.035, aniso=(1.3, 1.3, 0.6), density=0.7)


def hedge(fol, p0, p1, height, depth, rng, color=None):
    """生垣（矮树篱）。"""
    p0, p1 = Vector(p0), Vector(p1)
    color = color or GREENS["deep"]
    L = (p1 - p0).length
    d = (p1 - p0).normalized()
    t = 0
    while t < L:
        c = p0 + d * t + Z * (height * 0.55)
        fol.clump(c, rng.uniform(0.85, 1.0) * height * 0.5, color, leaf=0.06,
                  aniso=(depth / height + 0.2, depth / height + 0.2, 1.0), ncenter=c - Z * height, nmix=0.3)
        t += height * 0.35


def tree(mb, fol, base, rng, height=6.0, crown=2.6, kind="zelkova", detail=1.0, lean=None, colors=None):
    """
    行道树 / 院子里的树。kind: zelkova（榉树，东京行道树）/ sakura / round（常绿圆树）/ pine（松）/ ginkgo
    先长树干和几根大枝，枝头是「大体块」，体块由很多叶团组成。
    """
    base = Vector(base)
    bark = mat("Bark", (0.24, 0.19, 0.15), 0.9)
    colors = {
        "zelkova": ("leaf", "fresh"), "round": ("deep", "blue"), "pine": ("deep", "blue"),
        "sakura": ("sakura", "sakura_w"), "ginkgo": ("ginkgo", "yellow"),
    }[kind] if colors is None else colors
    trunk_h = height * (0.45 if kind != "pine" else 0.9)       # 松：树干一直长到顶，叶团挂在横枝上
    rl = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1)).normalized()
    lean = rl if lean is None else Vector(lean).normalized()     # lean：指定树干倾斜（見越しの松：探出墙外）
    top = base + lean * trunk_h
    r0 = 0.12 + height * 0.025
    mb.tube(base, top, r0, r0 * 0.7, bark, seg=10)
    mb.cyl(tuple(base - Z * 0.05), r0 * 1.5, 0.25, bark, seg=10, r2=r0)      # 根部
    n_mass = {"zelkova": 5, "sakura": 6, "round": 3, "pine": 4, "ginkgo": 3}[kind]
    masses = []
    for i in range(n_mass):
        a = 2 * math.pi * i / n_mass + rng.uniform(-0.4, 0.4)
        if kind == "pine":
            hz = height * 0.4 + height * 0.55 * i / max(1, n_mass - 1)
            out = crown * rng.uniform(0.5, 1.0)
            mc = base + lean * (min(hz, trunk_h * lean.z) / lean.z) + Vector((math.cos(a) * out, math.sin(a) * out, 0))
            mc.z = base.z + hz
            mr = crown * 0.45
            aniso = (1.4, 1.4, 0.4)
        else:
            spread = crown * (0.55 if kind != "ginkgo" else 0.3)
            up = rng.uniform(0.4, 1.0) * (height - trunk_h) * (0.9 if kind != "ginkgo" else 1.2)
            mc = top + Vector((math.cos(a) * spread, math.sin(a) * spread, up * 0.6))
            mr = crown * rng.uniform(0.5, 0.7)
            aniso = (1.0, 1.0, 0.75 if kind != "ginkgo" else 1.3)
        if kind == "pine":                  # 横枝从树干上同样高度的地方伸出去，接到叶团底下
            t = min(trunk_h, (mc.z - base.z - mr * 0.1) / max(lean.z, 0.5))
            start = base + lean * t
            end = mc - Z * mr * 0.15
            mb.tube(start, start.lerp(end, 0.5) + Z * 0.15, r0 * 0.45, r0 * 0.3, bark, seg=6)
            mb.tube(start.lerp(end, 0.5) + Z * 0.15, end, r0 * 0.3, r0 * 0.15, bark, seg=6)
        else:
            branch_end = mc - Z * mr * 0.3
            mb.tube(top, branch_end, r0 * 0.55, r0 * 0.2, bark, seg=7)
        masses.append((mc, mr, aniso))
    if kind != "pine":
        masses.append((top + Z * (height - trunk_h) * 0.75, crown * 0.75, (1, 1, 0.8)))
    for mc, mr, aniso in masses:
        n_cl = int((8 + mr * 4) * detail)
        for _ in range(n_cl):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.8)).normalized()
            if d.z < 0:
                d.z *= 0.5
            c = mc + Vector((d.x * aniso[0], d.y * aniso[1], d.z * aniso[2])) * mr * rng.uniform(0.55, 0.85)
            col = GREENS[rng.choice(colors)]
            fol.clump(c, mr * rng.uniform(0.34, 0.48), col, leaf=max(0.07, mr * 0.085) / max(0.5, detail),
                      ncenter=mc, nmix=0.62, aniso=(1, 1, 0.75), density=0.45 * detail, shade=0.45)
    return top


# ---------------------------------------------------------------------------
# 东京街头物件
# ---------------------------------------------------------------------------
POSTER_COLS = [(0.95, 0.92, 0.85), (0.98, 0.98, 0.96), (0.95, 0.85, 0.2), (0.85, 0.15, 0.12),
               (0.15, 0.35, 0.7), (0.9, 0.55, 0.65), (0.2, 0.55, 0.35), (0.98, 0.6, 0.15)]
INK_COLS = [(0.08, 0.06, 0.06), (0.75, 0.08, 0.08), (0.08, 0.2, 0.55), (0.1, 0.1, 0.1)]


def poster(mb, origin, u, v, rng, layout=None):
    """
    一张海报 / 告示：底色 + 几条「文字块」+ 可能有一块「照片」。远看就像真的海报。
    origin 左下角，u 横边，v 竖边（u×v 指向看的人）。
    """
    origin, u, v = Vector(origin), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    bg = rng.choice(POSTER_COLS)
    mb.panel(origin, u, v, mat(f"Poster_{POSTER_COLS.index(bg)}", bg, 0.5), thick=0.003)
    ink = rng.choice([c for c in INK_COLS])
    ink_m = mat(f"Ink_{INK_COLS.index(ink)}", ink, 0.5)
    layout = layout or rng.choice(("text", "photo", "title"))
    lift = n * 0.002
    if layout == "photo":
        pc = rng.choice(POSTER_COLS)
        mb.panel(origin + u * 0.1 + v * 0.42 + lift, u * 0.8, v * 0.48,
                 mat(f"Photo_{POSTER_COLS.index(pc)}", (pc[0] * 0.6, pc[1] * 0.7, pc[2] * 0.8), 0.4), thick=0.002)
        rows = [(0.3, 0.6, 0.06), (0.18, 0.5, 0.04), (0.09, 0.4, 0.03)]
    elif layout == "title":
        mb.panel(origin + u * 0.08 + v * 0.75 + lift, u * 0.84, v * 0.15, ink_m, thick=0.002)
        rows = [(0.6, 0.7, 0.04), (0.5, 0.6, 0.04), (0.4, 0.75, 0.04), (0.3, 0.5, 0.04), (0.15, 0.3, 0.05)]
    else:
        rows = [(0.85 - k * 0.11, rng.uniform(0.4, 0.85), 0.045) for k in range(7)]
    for (yy, ww, hh) in rows:
        mb.panel(origin + u * 0.08 + v * yy + lift, u * ww, v * hh, ink_m, thick=0.002)


def notice_board(mb, base, facing, rng, width=1.2):
    """町内会掲示板：木框 + 小屋顶 + 贴满告示。base 是地面中心点，facing 是朝向（单位向量，水平）。"""
    base, facing = Vector(base), Vector(facing).normalized()
    side = Z.cross(facing).normalized()
    wood = mat("Board_Wood", (0.35, 0.24, 0.15), 0.8)
    green = mat("Board_Felt", (0.25, 0.32, 0.25), 0.9)
    h0, h1 = 0.9, 1.75
    for s in (-1, 1):
        mb.box(tuple(base + side * s * (width / 2 + 0.03) + Z * (h1 / 2 + 0.1)), (0.06, 0.06, h1 + 0.2), wood)
    mb.panel(base - side * (width / 2) + Z * h0, side * width, Z * (h1 - h0), green, thick=0.04)
    m = Matrix((side, facing, Z)).transposed()
    mb.obox(tuple(base + Z * (h1 + 0.08) + facing * 0.08), (width + 0.3, 0.3, 0.04), wood,
            m @ Matrix.Rotation(math.radians(-18), 3, "X"))
    x = -width / 2 + 0.05
    while x < width / 2 - 0.25:
        pw = rng.uniform(0.2, 0.32)
        ph = rng.uniform(0.28, 0.42)
        y0 = h0 + rng.uniform(0.05, (h1 - h0) - ph - 0.05)
        poster(mb, base + side * x + Z * y0 + facing * 0.006, side * pw, Z * ph, rng)
        x += pw + rng.uniform(0.03, 0.08)


def garbage_station(mb, base, facing, rng, width=1.4):
    """垃圾站：几袋垃圾 + 防乌鸦网（黄绿色）+ 告示牌。"""
    base, facing = Vector(base), Vector(facing).normalized()
    side = Z.cross(facing).normalized()
    bags = [mat("Bag_White", (0.88, 0.9, 0.92), 0.3), mat("Bag_Blue", (0.55, 0.7, 0.85), 0.3),
            mat("Bag_Yellow", (0.9, 0.85, 0.5), 0.3)]
    for _ in range(rng.randint(4, 8)):
        p = base + side * rng.uniform(-width / 2 + 0.2, width / 2 - 0.2) + facing * rng.uniform(0.15, 0.55)
        r = rng.uniform(0.18, 0.26)
        mb.sphere(tuple(p + Z * r * 0.8), r, rng.choice(bags), seg=7, rings=5,
                  scale=(1, rng.uniform(0.8, 1.1), rng.uniform(0.7, 1.0)))
    net = mat("Crow_Net", (0.55, 0.75, 0.15), 0.8)
    m = Matrix((side, facing, Z)).transposed()
    mb.obox(tuple(base + facing * 0.32 + Z * 0.47), (width, 0.7, 0.02), net, m @ Matrix.Rotation(math.radians(-10), 3, "X"))
    mb.obox(tuple(base + facing * 0.7 + Z * 0.2), (width, 0.02, 0.42), net, m @ Matrix.Rotation(math.radians(-15), 3, "X"))
    sign = base - facing * 0.02 + Z * 0.9
    mb.box(tuple(sign - Z * 0.45), (0.04, 0.04, 0.9), mat("Steel_Light", (0.6, 0.6, 0.62), 0.4, 0.6))
    poster(mb, sign - side * 0.22, side * 0.44, Z * 0.32, rng, layout="title")


def mamachari(mb, base, yaw_deg, rng, color=None):
    """ママチャリ（日本的买菜自行车）：车篮、挡泥板、支架，稍微歪一点停放。"""
    color = color or rng.choice(((0.85, 0.85, 0.82), (0.15, 0.2, 0.35), (0.6, 0.12, 0.12),
                                 (0.25, 0.35, 0.25), (0.8, 0.7, 0.5)))
    frame = mat(f"Bike_{int(color[0]*9)}{int(color[1]*9)}{int(color[2]*9)}", color, 0.35, 0.4)
    tire = mat("Tire", (0.03, 0.03, 0.03), 0.8)
    steel = mat("Steel", (0.6, 0.6, 0.62), 0.3, 0.9)
    o = mb.mark()
    for dy in (-0.52, 0.52):
        mb.cyl((-0.02, dy, 0.33), 0.33, 0.04, tire, seg=20, axis="X")
        mb.cyl((-0.015, dy, 0.33), 0.29, 0.03, steel, seg=16, axis="X")
        mb.cyl((-0.035, dy, 0.33), 0.04, 0.07, steel, seg=8, axis="X")
    mb.tube((0, -0.52, 0.33), (0, -0.05, 0.3), 0.022, 0.022, frame)        # 下管
    mb.tube((0, -0.05, 0.3), (0, 0.38, 0.85), 0.022, 0.022, frame)        # 斜管（女式低跨）
    mb.tube((0, -0.12, 0.3), (0, -0.2, 0.82), 0.022, 0.022, frame)        # 座管
    mb.tube((0, -0.2, 0.75), (0, -0.52, 0.33), 0.015, 0.015, frame)
    mb.tube((0, 0.38, 0.85), (0, 0.52, 0.33), 0.02, 0.02, frame)          # 前叉
    mb.box((0, -0.2, 0.86), (0.13, 0.26, 0.06), tire)                    # 座垫
    mb.tube((-0.28, 0.4, 0.98), (0.28, 0.4, 0.98), 0.014, 0.014, steel)  # 车把
    mb.tube((0, 0.38, 0.85), (0, 0.4, 0.98), 0.018, 0.018, steel)
    basket = mat("Basket", (0.2, 0.2, 0.22), 0.5, 0.6)
    for (bx, by, bz, sx, sy, sz) in ((0, 0.62, 0.8, 0.34, 0.01, 0.24), (0, 0.44, 0.8, 0.34, 0.01, 0.24),
                                    (-0.17, 0.53, 0.8, 0.01, 0.18, 0.24), (0.17, 0.53, 0.8, 0.01, 0.18, 0.24),
                                    (0, 0.53, 0.68, 0.34, 0.18, 0.01)):
        mb.box((bx, by, bz), (sx, sy, sz), basket)
    for dy in (-0.52, 0.52):                                             # 挡泥板
        mb.box((0, dy - 0.15 * (1 if dy < 0 else -1), 0.62), (0.08, 0.3, 0.015), frame)
    mb.box((0, -0.62, 0.66), (0.16, 0.3, 0.02), steel)                   # 后货架
    mb.tube((0.02, -0.5, 0.33), (0.08, -0.45, 0.0), 0.012, 0.012, steel)  # 支架
    tilt = Matrix.Rotation(math.radians(rng.uniform(-4, 4)), 3, "Y")
    mb.transform(o, Matrix.Translation(Vector(base)) @ (rot_z(yaw_deg) @ tilt).to_4x4())


def stickers(mb, origin, u, v, rng, count=6):
    """电线杆、墙上的小贴纸 / 小广告（会被雨淋旧的那种）。"""
    origin, u, v = Vector(origin), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    for _ in range(count):
        c = rng.choice(POSTER_COLS)
        sw, sh = rng.uniform(0.05, 0.14), rng.uniform(0.05, 0.16)
        p = origin + u * rng.uniform(0, 1 - sw / max(u.length, 1e-3)) + v * rng.uniform(0, 1 - sh / max(v.length, 1e-3))
        mb.panel(p + n * 0.003, u.normalized() * sw, v.normalized() * sh,
                 mat(f"Sticker_{POSTER_COLS.index(c)}", (c[0] * 0.9, c[1] * 0.9, c[2] * 0.88), 0.6), thick=0.001)


def block_wall(mb, p0, p1, height, rng, top_cap=True, material=None):
    """ブロック塀：住宅区的水泥砖围墙（会配合院子里的树一起用）。"""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    L = d.length
    d.normalize()
    m = Matrix((d, Z.cross(d), Z)).transposed()
    blk = material or mat("Block_Wall", (0.62, 0.61, 0.58), 0.9)
    mb.obox(tuple((p0 + p1) / 2 + Z * height / 2), (L, 0.15, height), blk, m)
    if top_cap:
        mb.obox(tuple((p0 + p1) / 2 + Z * (height + 0.03)), (L + 0.02, 0.19, 0.06),
                mat("Block_Cap", (0.7, 0.69, 0.66), 0.8), m)


# ---------------------------------------------------------------------------
# 条纹材质（踏切的黄黑条纹、红白条纹……）
# ---------------------------------------------------------------------------
def stripe_mat(name, c1, c2, scale=4.0, direction="DIAGONAL", rough=0.45):
    name = "P_" + name
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n.get("Principled BSDF")
    tc = n.new("ShaderNodeTexCoord")
    wv = n.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = direction
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = scale
    l.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].position = 0.5
    cr.color_ramp.elements[1].color = (*c2, 1)
    l.new(wv.outputs["Fac"], cr.inputs[0])
    l.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*c1, 1)
    return m


# ---------------------------------------------------------------------------
# 电线（曲线物体）
# ---------------------------------------------------------------------------
class Wires:
    """很多下垂的电线合成一个曲线物体。"""
    def __init__(self, name, radius=0.012):
        self.cu = bpy.data.curves.new(name, "CURVE")
        self.cu.dimensions = "3D"
        self.cu.bevel_depth = radius
        self.cu.bevel_resolution = 1
        self.name = name

    def add(self, p0, p1, sag, n=24):
        p0, p1 = Vector(p0), Vector(p1)
        sp = self.cu.splines.new("POLY"); sp.points.add(n - 1)
        for i in range(n):
            t = i / (n - 1)
            p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
            sp.points[i].co = (p.x, p.y, p.z, 1)

    def build(self, coll, material=None):
        self.cu.materials.append(material or mat("Wire", (0.02, 0.02, 0.02), 0.5))
        ob = bpy.data.objects.new(self.name, self.cu)
        coll.objects.link(ob)
        return ob


def utility_pole(mb, base, rng, arm_dir=(1, 0, 0), transformer=None, lamp=False):
    """
    电线杆：水泥杆 + 两层横担 + 绝缘子 + 变压器 + 脚踏钉 + 广告牌。
    返回挂电线的点（世界坐标）列表，给 Wires 用。
    """
    base = Vector(base)
    ax = Vector(arm_dir).normalized()
    side = Z.cross(ax).normalized()
    pole = mat("Pole_Concrete", (0.62, 0.61, 0.58), 0.8)
    steel = mat("Steel_Dark", (0.25, 0.25, 0.27), 0.4, 0.7)
    white = mat("Insulator", (0.92, 0.92, 0.9), 0.3)
    mb.cyl(tuple(base), 0.19, 12.0, pole, seg=14, r2=0.12)
    m = Matrix((ax, side, Z)).transposed()
    pts = []
    for hz, wd, offs in ((10.2, 1.9, (-0.8, -0.3, 0.3, 0.8)), (11.0, 1.5, (-0.6, 0.0, 0.6))):
        mb.obox(tuple(base + Z * hz), (wd, 0.1, 0.1), steel, m)
        for o in offs:
            p = base + ax * o + Z * (hz + 0.08)
            mb.cyl(tuple(p - Z * 0.03), 0.045, 0.14, white, seg=8)
            pts.append(p + Z * 0.1)
    if transformer if transformer is not None else rng.random() < 0.6:
        tr = mat("Transformer", (0.6, 0.62, 0.64), 0.4, 0.3)
        for s in (-1, 1):
            mb.cyl(tuple(base + ax * (0.48 * s) + Z * 7.4), 0.33, 1.0, tr, seg=14)
        mb.obox(tuple(base + Z * 7.35), (1.4, 0.12, 0.1), steel, m)
    for k in range(10):
        mb.obox(tuple(base + side * (0.22 if k % 2 else -0.22) + Z * (2.5 + k * 0.45)), (0.03, 0.18, 0.03), steel, m)
    lower = [base + ax * 0.25 + Z * 6.9, base - ax * 0.2 + Z * 6.6, base + ax * 0.25 + Z * 6.3]
    for p in lower:
        mb.obox(tuple(p), (0.12, 0.12, 0.08), steel, m)
    pts += lower
    # 电线杆广告（蓝底白字那种）
    c = rng.choice(((0.1, 0.25, 0.6), (0.85, 0.85, 0.82), (0.75, 0.1, 0.1), (0.95, 0.75, 0.1)))
    mb.panel(base - side * 0.2 + ax * 0.0 - side * 0.0 + Z * 1.7 + (-ax) * 0.17,
             side * 0.4, Z * 0.75, mat(f"PoleAd_{int(c[0]*9)}{int(c[2]*9)}", c, 0.5), thick=0.01)
    if lamp:
        lm = mat("Lamp_Glow", (1.0, 0.88, 0.7), 0.5, emit=3.0)
        mb.obox(tuple(base + ax * 0.6 + Z * 5.5), (1.2, 0.05, 0.05), steel, m)
        mb.obox(tuple(base + ax * 1.2 + Z * 5.42), (0.45, 0.18, 0.08), lm, m)
    return pts


# ---------------------------------------------------------------------------
# 住宅
# ---------------------------------------------------------------------------
WALL_COLS = [(0.88, 0.85, 0.78), (0.92, 0.92, 0.9), (0.78, 0.74, 0.66), (0.66, 0.62, 0.56),
             (0.8, 0.82, 0.84), (0.72, 0.58, 0.46), (0.86, 0.8, 0.7)]
ROOF_COLS = [(0.22, 0.24, 0.27), (0.35, 0.22, 0.16), (0.18, 0.26, 0.38), (0.4, 0.4, 0.42), (0.28, 0.3, 0.25)]


def house(mb, origin, facing, rng, w=None, d=None, floors=2, wall_mat=None):
    """
    日本独栋住宅：两层、坡屋顶、窗框、雨户箱、小阳台晒衣服、空调外机、门灯、信箱。
    origin：正面墙的中点（地面），facing：正面朝向（水平单位向量）
    返回 (宽, 深, 高)。
    """
    w = w or rng.uniform(6.5, 9.0)
    d = d or rng.uniform(7.0, 9.5)
    fh = 2.8
    H = floors * fh + 0.3
    f = Vector(facing).normalized()
    sv = Z.cross(f).normalized()                       # 正面的横方向
    o = mb.mark()
    # ---- 在局部坐标里建：正面在 x=0，朝 -x；宽度沿 y；往 +x 是房子里面 ----
    wall = wall_mat or mat(f"House_Wall_{rng.randrange(len(WALL_COLS))}", rng.choice(WALL_COLS), 0.8)
    roof_m = mat(f"Roof_{rng.randrange(len(ROOF_COLS))}", rng.choice(ROOF_COLS), 0.6)
    frame = mat("Frame_Alu", (0.6, 0.61, 0.62), 0.35, 0.8)
    glass = mat("Glass_House", (0.1, 0.14, 0.2), 0.05, 0.6)
    lit = mat("Glass_HouseLit", (1.0, 0.8, 0.55), 0.3, emit=1.2)
    dark = mat("Dark_Metal", (0.12, 0.12, 0.13), 0.4, 0.6)
    white = mat("White_Trim", (0.92, 0.92, 0.9), 0.5)
    mb.box((d / 2, 0, 0.15), (d + 0.1, w + 0.1, 0.3), mat("Foundation", (0.55, 0.55, 0.53), 0.9))
    mb.box((d / 2, 0, H / 2 + 0.15), (d, w, H - 0.3), wall)
    # 坡屋顶（屋脊沿 y 或沿 x）
    ov = 0.45
    ridge_y = rng.random() < 0.6
    rh = (d if ridge_y else w) * 0.22
    x0, x1, y0, y1 = -ov, d + ov, -w / 2 - ov, w / 2 + ov
    vb = len(mb.v)
    if ridge_y:
        mb.v += [(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H), (d / 2, y0, H + rh), (d / 2, y1, H + rh)]
        faces = [(0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (3, 2, 5), (0, 1, 2, 3)]
    else:
        mb.v += [(x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H), (x0, 0, H + rh), (x1, 0, H + rh)]
        faces = [(0, 4, 5, 1), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 1, 2, 3)]
    mi = mb._mi(roof_m)
    for fc in faces:
        mb.f.append(tuple(vb + i for i in fc)); mb.fm.append(mi)
    if ridge_y:                                         # 山墙填满
        for yy in (-w / 2, w / 2):
            vb = len(mb.v)
            mb.v += [(0, yy, H), (d, yy, H), (d / 2, yy, H + rh * 0.95)]
            mb.f.append((vb, vb + 1, vb + 2) if yy > 0 else (vb, vb + 2, vb + 1)); mb.fm.append(mb._mi(wall))
    else:
        for xx in (0, d):
            vb = len(mb.v)
            mb.v += [(xx, -w / 2, H), (xx, w / 2, H), (xx, 0, H + rh * 0.95)]
            mb.f.append((vb, vb + 2, vb + 1) if xx == 0 else (vb, vb + 1, vb + 2)); mb.fm.append(mb._mi(wall))
    mb.box((-0.1, 0, H + 0.02), (0.25, w + 0.9, 0.06), white)          # 檐口
    # 窗
    for fl in range(floors):
        z0 = 0.3 + fl * fh
        n_w = 2 if w < 8 else 3
        for k in range(n_w):
            yc = -w / 2 + w * (k + 0.5) / n_w
            if fl == 0 and k == 0:                      # 一楼左边是玄关
                mb.box((-0.03, yc, 1.1 + 0.15), (0.08, 1.0, 2.1), mat("Door_Wood", (0.42, 0.3, 0.2), 0.6))
                mb.box((-0.6, yc, 2.45), (1.2, 1.4, 0.08), white)          # 雨棚
                mb.box((-0.06, yc + 0.7, 2.0), (0.08, 0.15, 0.15), mat("Porch_Lamp", (1.0, 0.85, 0.6), 0.4, emit=2.0))
                continue
            big = fl > 0 and k == n_w - 1 and rng.random() < 0.7     # 二楼通往阳台的落地窗
            ww, wh = (1.7, 1.9) if big else (1.4, 1.1)
            wz = z0 + (0.1 if big else 0.95)
            g = lit if rng.random() < 0.08 else glass
            mb.box((-0.02, yc, wz + wh / 2), (0.04, ww, wh), g)
            t = 0.05
            for (oy, oz, sy, sz) in ((0, wh / 2, ww + t, t), (0, -wh / 2, ww + t, t), (-ww / 2, 0, t, wh),
                                     (ww / 2, 0, t, wh), (0, 0, 0.03, wh)):
                mb.box((-0.04, yc + oy, wz + wh / 2 + oz), (0.06, sy, sz), frame)
            mb.box((-0.12, yc + ww / 2 + 0.25, wz + wh + 0.15), (0.2, 0.5, 0.25), frame)   # 雨户箱
            if big:                                     # 阳台 + 晒衣服
                mb.box((-0.5, yc, z0 + 0.05), (1.0, ww + 1.0, 0.1), white)
                mb.box((-0.98, yc, z0 + 0.6), (0.04, ww + 1.0, 1.0), mat("Rail_House", (0.75, 0.75, 0.72), 0.4, 0.5))
                if rng.random() < 0.6:
                    mb.box((-0.6, yc, z0 + 2.0), (0.03, ww + 0.6, 0.03), frame)
                    for j in range(rng.randint(2, 5)):
                        c = rng.choice(((0.9, 0.9, 0.88), (0.3, 0.45, 0.75), (0.85, 0.5, 0.5), (0.95, 0.85, 0.4)))
                        mb.box((-0.6, yc - ww / 2 + 0.3 + j * 0.35, z0 + 1.65),
                               (0.02, 0.28, rng.uniform(0.4, 0.7)), mat(f"Cloth_{int(c[0]*9)}{int(c[2]*9)}", c, 0.9))
            elif fl == 0:
                mb.box((-0.08, yc, wz - 0.03), (0.12, ww + 0.1, 0.04), white)
    # 空调外机、燃气表、排水管
    ac = mat("AC_Unit_P", (0.82, 0.82, 0.78), 0.45)
    mb.box((-0.25, w / 2 - 0.6, 0.6), (0.3, 0.8, 0.56), ac)
    mb.cyl((-0.41, w / 2 - 0.6, 0.6), 0.19, 0.01, dark, seg=14, axis="X")
    mb.cyl((-0.06, -w / 2 + 0.1, 0), 0.04, H, mat("Pipe_P", (0.7, 0.7, 0.67), 0.5), seg=8)
    mb.box((-0.08, w / 2 - 0.2, 1.4), (0.15, 0.3, 0.45), mat("Meter", (0.75, 0.75, 0.72), 0.5))
    # 变换到世界
    rot = Matrix((-f, -sv, Z)).transposed()
    mb.transform(o, Matrix.Translation(Vector(origin)) @ rot.to_4x4())
    return w, d, H + rh


# ---------------------------------------------------------------------------
# 铁路：轨道、平交道（踏切）、电车线杆、电车
# ---------------------------------------------------------------------------
def track(mb, y, x0, x1, rng, gauge=1.067, road=None):
    """一条轨道（沿 X）：道砟 + 枕木 + 钢轨。road=(xa, xb) 是平交道的范围（铺板代替道砟）。"""
    ballast = mat("Ballast", (0.42, 0.4, 0.38), 1.0)
    sleeper = mat("Sleeper", (0.55, 0.54, 0.5), 0.9)
    rail = mat("Rail", (0.45, 0.42, 0.4), 0.35, 0.9)
    deck = mat("Crossing_Deck", (0.2, 0.2, 0.21), 0.8)
    L = x1 - x0
    mb.box(((x0 + x1) / 2, y, 0.08), (L, 3.2, 0.16), ballast)
    x = x0
    while x < x1:
        if not (road and road[0] - 0.3 < x < road[1] + 0.3):
            mb.box((x, y, 0.19), (0.2, 2.1, 0.08), sleeper)
        x += 0.6
    for s in (-1, 1):
        mb.box(((x0 + x1) / 2, y + s * gauge / 2, 0.29), (L, 0.07, 0.13), rail)
    if road:
        mb.box(((road[0] + road[1]) / 2, y, 0.2), (road[1] - road[0], 3.0, 0.2), deck)


def crossing_signal(mb, base, facing, rng, gate_len=4.0, lit_left=True, gate_down=True):
    """
    踏切警报机 + 遮断机：黄黑条纹的杆、×形的踏切标志、两个红灯、警报器、
    方向指示，和放下来的黄黑条纹栏杆。facing：面向来车的方向（道路方向）
    """
    base, f = Vector(base), Vector(facing).normalized()
    sv = Z.cross(f).normalized()
    stripe = stripe_mat("Crossing_Stripe", (0.95, 0.75, 0.05), (0.05, 0.05, 0.05), scale=2.2, direction="Z")
    arm_m = stripe_mat("Gate_Stripe", (0.95, 0.75, 0.05), (0.05, 0.05, 0.05), scale=1.2, direction="DIAGONAL")
    black = mat("Black_Gloss", (0.03, 0.03, 0.03), 0.3)
    red_on = mat("Signal_Red_On", (1.0, 0.08, 0.04), 0.3, emit=25.0)
    red_off = mat("Signal_Red_Off", (0.25, 0.03, 0.03), 0.3)
    white = mat("Signal_White", (0.92, 0.92, 0.9), 0.4)
    m = Matrix((sv, f, Z)).transposed()
    mb.cyl(tuple(base), 0.08, 3.6, stripe, seg=12)
    mb.cyl(tuple(base), 0.16, 0.25, mat("Concrete_Base", (0.6, 0.6, 0.58), 0.9), seg=12)
    # ×形标志
    for ang in (45, -45):
        mb.obox(tuple(base + Z * 3.25 + f * 0.1), (1.0, 0.03, 0.17),
                stripe_mat("Crossbuck", (0.95, 0.75, 0.05), (0.05, 0.05, 0.05), scale=6.0, direction="X"),
                m @ Matrix.Rotation(math.radians(ang), 3, "Y"))
    # 红灯（左右两个，交替闪）
    mb.obox(tuple(base + Z * 2.55 + f * 0.1), (1.1, 0.06, 0.1), black, m)
    for s, on in ((-1, lit_left), (1, not lit_left)):
        c = base + sv * (0.45 * s) + Z * 2.55 + f * 0.16
        mb.obox(tuple(c), (0.42, 0.04, 0.42), black, m)                        # 背板
        o = mb.mark()
        mb.cyl((0, 0, 0), 0.13, 0.05, red_on if on else red_off, seg=16)
        mb.cyl((0, 0.0, 0.05), 0.17, 0.12, black, seg=16, r2=0.17)            # 遮光罩（简化）
        mb.transform(o, Matrix.Translation(c + f * 0.02) @ (m @ Matrix.Rotation(math.radians(-90), 3, "X")).to_4x4())
    mb.obox(tuple(base + Z * 2.05 + f * 0.12), (0.5, 0.04, 0.22), white, m)     # 方向指示器
    mb.cyl(tuple(base + Z * 3.75), 0.13, 0.18, black, seg=12)                 # 警报器
    if gate_len > 0:
        gb = base + sv * 0.35
        mb.obox(tuple(gb + Z * 0.55), (0.4, 0.35, 1.1), mat("Gate_Box", (0.85, 0.85, 0.82), 0.4), m)
        if gate_down:
            mb.obox(tuple(gb + sv * (gate_len / 2) + Z * 0.95), (gate_len, 0.06, 0.06), arm_m, m)
            for k in range(int(gate_len / 0.5)):                              # 下面垂的小帘子
                mb.obox(tuple(gb + sv * (0.4 + k * 0.5) + Z * 0.8), (0.02, 0.02, 0.28), arm_m, m)
        else:
            mb.obox(tuple(gb + Z * (0.95 + gate_len / 2)), (0.06, 0.06, gate_len), arm_m, m)


def convex_mirror(mb, glass_mb, base, facing, height=2.6, r=0.4, tilt=8.0, frame_w=0.07, hood=True):
    """
    道路凸面镜（カーブミラー）：橘色细杆 + 橘色粗圆框 + 浅浅鼓起的球冠镜面 + 上方小遮檐。
    mb：杆、框、背壳、遮檐（普通物件）；glass_mb：只放镜面，要用 build(smooth=True)，
    再把物体设成 pass_index=2（不描边、不经过 Kuwahara），不然反射会变成一块块的。
    facing：镜面朝向（水平方向），tilt：向下倾的角度。
    """
    base = Vector(base)
    orange = mat("Mirror_Orange", (1.0, 0.36, 0.02), 0.35)
    back_m = mat("Mirror_Back", (0.8, 0.32, 0.05), 0.6)
    glass = mat("Mirror_Glass", (0.92, 0.94, 0.97), 0.05, 0.88)
    fh = Vector((facing[0], facing[1], 0)).normalized()
    t = math.radians(tilt)
    f = (fh * math.cos(t) - Z * math.sin(t)).normalized()
    rt = fh.cross(Z).normalized()
    up = rt.cross(f).normalized()
    center = base + Z * height + fh * 0.13
    M = Matrix.Translation(center) @ Matrix((rt, f, up)).transposed().to_4x4()   # 局部：x 右，y 前，z 上

    # 杆、抱箍、支架
    mb.cyl(tuple(base), 0.035, height + r + 0.15, orange, seg=10)
    mb.cyl(tuple(base + Z * (height + r + 0.15)), 0.04, 0.03, orange, seg=10)
    mb.box(tuple(base + Z * height + fh * 0.06), (0.09, 0.14, 0.09), orange)
    mb.cyl(tuple(base + Z * (height - 0.06)), 0.05, 0.12, orange, seg=10)

    seg = 40
    ri = r - frame_w
    def ring(i, rad):
        a = 2 * math.pi * i / seg
        return math.cos(a) * rad, math.sin(a) * rad

    # 圆框：前后有厚度的圆环（前缘比镜面边缘高一点，像真的镜框）
    o = mb.mark()
    for i in range(seg):
        cx, cz = ring(i, r)
        ix, iz = ring(i, ri)
        mb.v += [(cx, -0.03, cz), (cx, 0.055, cz), (ix, 0.055, iz), (ix, -0.03, iz)]
    mi = mb._mi(orange)
    for i in range(seg):
        j = (i + 1) % seg
        a, b = o + 4 * i, o + 4 * j
        for k in range(4):
            k2 = (k + 1) % 4
            mb.f.append((a + k, b + k, b + k2, a + k2)); mb.fm.append(mi)
    # 背壳：后面一个浅浅的圆盖
    mb.sphere((0, -0.03, 0), r * 0.97, back_m, seg=seg, rings=8, scale=(1, 0.18, 1))
    # 删掉前半个背壳（在镜面后面，看不到，但会挡住镜面的边）
    # → 简单做法：把 y>-0.03 的顶点压回 -0.03 平面
    start = len(mb.v) - (1 + 7 * seg + 1)
    for k in range(start, len(mb.v)):
        x, y, z = mb.v[k]
        if y > -0.03:
            mb.v[k] = (x, -0.03, z)
    # 遮檐：上半圈往前伸出的弧形小片
    if hood:
        hs = mb.mark()
        n = 16
        for i in range(n + 1):
            a = math.radians(15 + 150 * i / n)
            cx, cz = math.cos(a), math.sin(a)
            for rad, y in ((r + 0.005, 0.0), (r + 0.005, 0.15), (r + 0.025, 0.15), (r + 0.025, 0.0)):
                mb.v.append((cx * rad, y, cz * rad + (0.015 if y > 0.1 else 0.0)))
        for i in range(n):
            a, b = hs + 4 * i, hs + 4 * (i + 1)
            for k in range(4):
                k2 = (k + 1) % 4
                mb.f.append((a + k, a + k2, b + k2, b + k)); mb.fm.append(mi)
    mb.transform(o, M)

    # 镜面：球冠（矢高约半径的 12%），光滑着色
    s = ri * 0.12
    R = (ri * ri + s * s) / (2 * s)
    go = glass_mb.mark()
    rings = 10
    glass_mb.v.append((0, s, 0))
    for k in range(1, rings + 1):
        rho = (ri + 0.004) * k / rings
        y = math.sqrt(max(R * R - rho * rho, 0)) - (R - s)
        for i in range(seg):
            x, z = ring(i, rho)
            glass_mb.v.append((x, y, z))
    gi = glass_mb._mi(glass)
    for i in range(seg):
        j = (i + 1) % seg
        glass_mb.f.append((go, go + 1 + j, go + 1 + i)); glass_mb.fm.append(gi)
    for k in range(rings - 1):
        a0 = go + 1 + k * seg
        a1 = a0 + seg
        for i in range(seg):
            j = (i + 1) % seg
            glass_mb.f.append((a0 + i, a0 + j, a1 + j, a1 + i)); glass_mb.fm.append(gi)
    glass_mb.transform(go, M)


def catenary_pole(mb, base, span, rng):
    """电车线杆：两根钢柱 + 横梁，跨过铁轨（span 沿 Y）。返回挂接触网的高度点。"""
    base = Vector(base)
    steel = mat("Catenary_Steel", (0.5, 0.52, 0.5), 0.45, 0.7)
    for s in (0, 1):
        p = base + Vector((0, s * span, 0))
        mb.box(tuple(p + Z * 4.0), (0.3, 0.3, 8.0), steel)
        for k in range(8):                                  # 桁架感
            mb.box(tuple(p + Z * (0.5 + k)), (0.32, 0.32, 0.04), steel)
    mb.box(tuple(base + Vector((0, span / 2, 7.6))), (0.25, span + 0.3, 0.35), steel)
    mb.box(tuple(base + Vector((0, span / 2, 7.2))), (0.08, span, 0.08), steel)
    return base.z + 6.9


TRAIN_LIVERIES = {
    "sky": ((0.2, 0.6, 0.9), (0.85, 0.86, 0.88)),
    "orange": ((0.95, 0.45, 0.1), (0.85, 0.86, 0.88)),
    "green": ((0.35, 0.7, 0.3), (0.85, 0.86, 0.88)),
    "cream": ((0.75, 0.15, 0.2), (0.93, 0.9, 0.82)),
}


def train_car(mb, origin, rng, length=20.0, livery="sky", cab=None, pantograph=False, lit=True):
    """
    通勤电车的一节车厢（沿 +X）：不锈钢车身 + 色带 + 车窗 + 4 扇门 + 屋顶空调 + 转向架。
    origin：车厢前端中心（轨面高度）。cab："front"/"back"/None 驾驶室在哪头
    """
    stripe_c, body_c = TRAIN_LIVERIES[livery]
    body = mat(f"Train_Body_{livery}", body_c, 0.3, 0.75)
    stripe = mat(f"Train_Stripe_{livery}", stripe_c, 0.35, 0.2)
    win = mat("Train_Window_Lit" if lit else "Train_Window", (0.55, 0.62, 0.65) if lit else (0.06, 0.08, 0.1),
              0.05, 0.3, emit=0.8 if lit else 0.0)
    dark = mat("Train_Under", (0.08, 0.08, 0.09), 0.6, 0.4)
    roof = mat("Train_Roof", (0.4, 0.42, 0.44), 0.6, 0.3)
    door = mat(f"Train_Door_{livery}", (body_c[0] * 0.92, body_c[1] * 0.92, body_c[2] * 0.92), 0.3, 0.75)
    o = mb.mark()
    W, H0, H1 = 2.9, 1.15, 4.0
    L = length
    mb.box((L / 2, 0, (H0 + H1) / 2), (L, W, H1 - H0), body)
    mb.box((L / 2, 0, H1 + 0.08), (L - 0.4, W - 0.3, 0.18), roof)
    for side in (-1, 1):
        yy = side * (W / 2 + 0.005)
        mb.box((L / 2, yy, 1.95), (L, 0.02, 0.16), stripe)                   # 腰带
        mb.box((L / 2, yy, 3.75), (L, 0.02, 0.07), stripe)                   # 上面细带
        doors = [L * (k + 0.5) / 4 for k in range(4)]
        for dx in doors:                                                     # 门
            mb.box((dx, yy * 1.002, 2.4), (1.3, 0.025, 2.0), door)
            for s2 in (-1, 1):
                mb.box((dx + s2 * 0.32, yy * 1.004, 2.85), (0.45, 0.02, 0.85), win)
        for a, b in zip([0.3] + [d + 0.85 for d in doors], [d - 0.85 for d in doors] + [L - 0.3]):
            if b - a > 0.5:                                                  # 车窗
                mb.box(((a + b) / 2, yy * 1.004, 2.8), (b - a - 0.2, 0.02, 1.0), win)
    for k in range(2):                                                       # 屋顶空调
        mb.box((L * (0.3 + 0.4 * k), 0, H1 + 0.35), (2.6, 1.8, 0.4), roof)
    if pantograph:
        pm = mat("Pantograph", (0.25, 0.25, 0.27), 0.4, 0.7)
        px = L * 0.5
        mb.box((px, 0, H1 + 0.3), (1.2, 1.2, 0.15), pm)
        mb.tube((px - 0.5, 0, H1 + 0.35), (px + 0.2, 0, H1 + 1.4), 0.03, 0.03, pm, seg=5)
        mb.tube((px + 0.2, 0, H1 + 1.4), (px - 0.2, 0, H1 + 2.0), 0.03, 0.03, pm, seg=5)
        mb.box((px - 0.2, 0, H1 + 2.02), (0.1, 1.6, 0.05), pm)
    mb.box((L / 2, 0, 0.85), (L - 1.0, W - 0.2, 0.6), dark)                  # 车底设备
    for bx in (2.5, L - 2.5):                                                # 转向架
        mb.box((bx, 0, 0.55), (2.6, 2.2, 0.35), dark)
        for wx in (-0.95, 0.95):
            for s in (-1, 1):
                mb.cyl((bx + wx, s * 0.62, 0.43), 0.43, 0.12, dark, seg=14, axis="Y")
    if cab:
        ex = 0.0 if cab == "front" else L
        sg = -1 if cab == "front" else 1
        mb.box((ex + sg * 0.02, 0, 3.0), (0.03, W - 0.4, 1.1), win)          # 驾驶室窗
        mb.box((ex + sg * 0.03, 0, 1.95), (0.03, W, 0.16), stripe)
        hl = mat("Headlight", (1.0, 0.97, 0.9), 0.3, emit=12.0)
        for s in (-1, 1):
            mb.box((ex + sg * 0.03, s * 1.0, 1.6), (0.04, 0.35, 0.18), hl)
    else:                                                                    # 连接处
        mb.box((L + 0.3, 0, 2.4), (0.6, 1.4, 2.4), dark)
    mb.transform(o, Matrix.Translation(Vector(origin)))


def small_car(mb, base, yaw_deg, rng, color=None):
    """路边停的小车（轻自动车风格的方盒子车，原创造型）。"""
    color = color or rng.choice(((0.92, 0.92, 0.9), (0.15, 0.15, 0.17), (0.6, 0.65, 0.7),
                                 (0.75, 0.2, 0.15), (0.85, 0.8, 0.6), (0.3, 0.45, 0.6)))
    body = mat(f"Car_{int(color[0]*9)}{int(color[1]*9)}{int(color[2]*9)}", color, 0.25, 0.5)
    glass = mat("Car_Glass", (0.06, 0.08, 0.1), 0.05, 0.5)
    tire = mat("Tire", (0.03, 0.03, 0.03), 0.8)
    steel = mat("Steel", (0.6, 0.6, 0.62), 0.3, 0.9)
    o = mb.mark()
    mb.box((0, 0, 0.55), (1.45, 3.35, 0.65), body)                           # 下车身（长 3.4 宽 1.48）
    mb.box((0, -0.15, 1.2), (1.38, 2.3, 0.7), body)                          # 车厢
    mb.box((0, -0.15, 1.22), (1.4, 2.0, 0.5), glass)                         # 侧窗
    mb.obox((0, 1.02, 1.15), (1.3, 0.03, 0.62), glass, Matrix.Rotation(math.radians(-25), 3, "X"))
    for (x, y) in ((-0.62, 1.1), (0.62, 1.1), (-0.62, -1.1), (0.62, -1.1)):
        mb.cyl((x - 0.08 * (1 if x > 0 else -1), y, 0.3), 0.3, 0.16, tire, seg=14, axis="X")
        mb.cyl((x + 0.04 * (1 if x > 0 else -1) - (0.08 if x > 0 else -0.08), y, 0.3), 0.18, 0.165, steel, seg=10, axis="X")
    hl = mat("Car_Light", (0.95, 0.95, 0.9), 0.3)
    for s in (-1, 1):
        mb.box((s * 0.5, 1.68, 0.7), (0.3, 0.03, 0.15), hl)
        mb.box((s * 0.55, -1.68, 0.75), (0.2, 0.03, 0.2), mat("Tail_Light", (0.7, 0.05, 0.05), 0.3))
    mb.transform(o, Matrix.Translation(Vector(base)) @ rot_z(yaw_deg).to_4x4())


# ---------------------------------------------------------------------------
# 神社、远景街区（第四次会话：新经典镜头用）
# ---------------------------------------------------------------------------
def bent_beam(mb, x0, x1, y, z, depth, height, lift, mat_, seg=16, taper=0.0):
    """两端往上翘的横梁（鸟居的笠木）：沿 X，中间在 z，两端抬高 lift（三次曲线）。"""
    o = mb.mark()
    L = x1 - x0
    for i in range(seg + 1):
        x = x0 + L * i / seg
        t = abs((x - (x0 + x1) / 2) / (L / 2))
        zz = z + lift * t ** 3
        h = height * (1 - taper * t)
        d = depth
        mb.v += [(x, y - d / 2, zz - h / 2), (x, y + d / 2, zz - h / 2), (x, y + d / 2, zz + h / 2), (x, y - d / 2, zz + h / 2)]
    mi = mb._mi(mat_)
    for i in range(seg):
        a, b = o + 4 * i, o + 4 * (i + 1)
        for k in range(4):
            k2 = (k + 1) % 4
            mb.f.append((a + k, b + k, b + k2, a + k2)); mb.fm.append(mi)
    mb.f.append((o + 3, o + 2, o + 1, o)); mb.fm.append(mi)
    e = o + 4 * seg
    mb.f.append((e, e + 1, e + 2, e + 3)); mb.fm.append(mi)


def torii(mb, base, facing, rng, height=5.2, span=4.2, color=(0.86, 0.2, 0.05), plaque=True):
    """
    明神鸟居（朱色）：两根柱子 + 下面的贯 + 上面两层笠木（两端上翘，顶上黑色）+ 中间的额束和匾。
    base：两根柱子中间的地面点；facing：鸟居正面朝向（水平）。返回挂注连绳的两点。
    """
    red = mat("Torii_Red", color, 0.55)
    black = mat("Torii_Black", (0.04, 0.04, 0.04), 0.5)
    stone = mat("Torii_Base", (0.12, 0.12, 0.12), 0.7)
    o = mb.mark()
    hs = span / 2
    r = height * 0.045
    for s in (-1, 1):
        mb.cyl((s * hs, 0, 0), r * 1.35, 0.35, stone, seg=16, r2=r * 1.05)       # 亀腹（柱脚）
        mb.cyl((s * hs, 0, 0.3), r, height - 0.3, red, seg=16, r2=r * 0.9)
    mb.box((0, 0, height * 0.78), (span + r * 7, r * 1.4, r * 1.6), red)          # 贯
    bent_beam(mb, -hs - r * 6.5, hs + r * 6.5, 0, height + r * 0.6, r * 2.2, r * 1.3, r * 1.6, red)     # 岛木
    bent_beam(mb, -hs - r * 8.0, hs + r * 8.0, 0, height + r * 2.0, r * 2.6, r * 1.6, r * 2.6, black)   # 笠木（黑）
    mb.box((0, 0, height * 0.89), (r * 1.4, r * 1.2, height * 0.2), red)          # 额束
    if plaque:
        mb.box((0, -r * 0.7, height * 0.88), (r * 4.0, r * 0.4, r * 5.0), black)   # 匾额
        mb.box((0, -r * 0.75, height * 0.88), (r * 3.2, r * 0.4, r * 4.2), mat("Plaque_Gold", (0.75, 0.6, 0.25), 0.35, 0.8))
    f = Vector(facing).normalized()
    sv = Z.cross(f).normalized()
    rot = Matrix((sv, -f, Z)).transposed()
    M = Matrix.Translation(Vector(base)) @ rot.to_4x4()
    mb.transform(o, M)
    return (M @ Vector((-hs, 0, height * 0.7)), M @ Vector((hs, 0, height * 0.7)))


def shimenawa(mb, p0, p1, rng, sag=0.25, r=0.07, shide=4):
    """注连绳：下垂的粗草绳 + 白色的纸垂（Z 字形，用几块小板拼）。"""
    rope = mat("Shimenawa", (0.78, 0.68, 0.42), 0.9)
    paper = mat("Shide_Paper", (0.97, 0.97, 0.95), 0.6)
    p0, p1 = Vector(p0), Vector(p1)
    n = 14
    pts = []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t) - Z * (sag * 4 * t * (1 - t))
        pts.append(p)
    for a, b in zip(pts, pts[1:]):
        t = (a - p0).length / max(1e-6, (p1 - p0).length)
        rr = r * (0.55 + 0.6 * math.sin(math.pi * t))
        mb.tube(a, b, rr, rr, rope, seg=8)
    side = (p1 - p0).normalized()
    fwd = side.cross(Z).normalized()
    for k in range(shide):
        t = (k + 1) / (shide + 1)
        p = p0.lerp(p1, t) - Z * (sag * 4 * t * (1 - t) + r)
        for j in range(4):                                   # Z 字形的四段纸
            off = side * (0.06 if j % 2 else -0.06)
            mb.panel(p + off - Z * (0.12 * (j + 1)) - side * 0.05, side * 0.1, Z * 0.11, paper, thick=0.004)
        if rng.random() < 0.0:
            pass


def stone_lantern(mb, base, rng, h=1.9):
    """石灯笼（春日型的简化）：基座、竿、中台、火袋（会微微发光）、笠、宝珠。"""
    stone = mat("Lantern_Stone", (0.5, 0.5, 0.47), 0.95)
    glow = mat("Lantern_Glow", (1.0, 0.75, 0.4), 0.5, emit=0.0)
    b = Vector(base)
    k = h / 1.9
    mb.cyl(tuple(b), 0.32 * k, 0.15 * k, stone, seg=6)
    mb.cyl(tuple(b + Z * 0.15 * k), 0.12 * k, 0.75 * k, stone, seg=12)
    mb.cyl(tuple(b + Z * 0.9 * k), 0.3 * k, 0.15 * k, stone, seg=6, r2=0.24 * k)
    mb.cyl(tuple(b + Z * 1.05 * k), 0.2 * k, 0.3 * k, stone, seg=6)
    mb.box(tuple(b + Z * 1.2 * k), (0.42 * k, 0.12 * k, 0.16 * k), glow)          # 火口
    mb.box(tuple(b + Z * 1.2 * k), (0.12 * k, 0.42 * k, 0.16 * k), glow)
    mb.cyl(tuple(b + Z * 1.35 * k), 0.42 * k, 0.2 * k, stone, seg=6, r2=0.12 * k)  # 笠
    mb.sphere(tuple(b + Z * 1.68 * k), 0.09 * k, stone, seg=8, rings=5)
    mb.cyl(tuple(b + Z * 1.55 * k), 0.06 * k, 0.1 * k, stone, seg=8)


def cedar(mb, fol, base, rng, height=16.0, crown=2.4, detail=1.0):
    """杉树（神社旁边很多）：又高又直的树干，深绿色的叶团一层一层往上变细，像尖塔。"""
    base = Vector(base)
    bark = mat("Bark_Cedar", (0.3, 0.2, 0.14), 0.9)
    r0 = 0.18 + height * 0.012
    mb.tube(base - Z * 0.2, base + Z * height * 0.97, r0, r0 * 0.25, bark, seg=8)
    levels = int(7 * detail) + 4
    col = GREENS["blue"]
    for i in range(levels):
        t = (i + 0.5) / levels
        z = height * (0.3 + 0.66 * t)
        rad = crown * (1.05 - t * 0.85)
        n = max(3, int(5 * (1 - t * 0.6) * max(detail, 0.7)) + 1)
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.4, 0.4)
            off = Vector((math.cos(a), math.sin(a), 0)) * rad * rng.uniform(0.35, 0.7)
            c = base + Z * z + off
            cc = _jitter(col, rng, 0.15)
            fol.clump(c, rad * rng.uniform(0.6, 0.85), cc, leaf=max(0.1, rad * 0.14),
                      ncenter=base + Z * (z + height * 0.05), nmix=0.5, aniso=(1, 1, 0.55), density=0.45 * detail,
                      shade=0.5)


def simple_house(mb, c, yaw_deg, rng, w=None, d=None, h=None):
    """远处的房子：一个盒子 + 坡屋顶（俯视时看到的是「屋顶的海」）。"""
    w = w or rng.uniform(6.5, 9.0)
    d = d or rng.uniform(7.0, 9.5)
    h = h or rng.choice((5.8, 6.0, 6.2, 8.8))
    wall = mat(f"House_Wall_{rng.randrange(len(WALL_COLS))}", rng.choice(WALL_COLS), 0.8)
    roof_m = mat(f"Roof_Far_{rng.randrange(len(ROOF_COLS))}", rng.choice(ROOF_COLS), 0.85)
    o = mb.mark()
    mb.box((0, 0, h / 2), (w, d, h), wall)
    rh = d * 0.2
    ov = 0.4
    vb = len(mb.v)
    x0, x1, y0, y1 = -w / 2 - ov, w / 2 + ov, -d / 2 - ov, d / 2 + ov
    mb.v += [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h), (x0, 0, h + rh), (x1, 0, h + rh)]
    mi = mb._mi(roof_m)
    for fc in ((0, 4, 5, 1), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 1, 2, 3)):
        mb.f.append(tuple(vb + i for i in fc)); mb.fm.append(mi)
    mb.transform(o, Matrix.Translation(Vector(c)) @ rot_z(yaw_deg).to_4x4())


def apartment(mb, c, yaw_deg, rng, w=None, d=None, floors=None, lit=0.0):
    """公寓（マンション）：方盒子 + 每层的阳台带 + 窗。正面朝 -Y（转 yaw 之后）。"""
    w = w or rng.uniform(12, 24)
    d = d or rng.uniform(9, 14)
    floors = floors or rng.randint(3, 9)
    fh = 2.9
    H = floors * fh + 0.6
    wall = mat(f"Apt_Wall_{rng.randrange(4)}", rng.choice(((0.88, 0.86, 0.8), (0.78, 0.74, 0.68),
                                                           (0.84, 0.86, 0.88), (0.7, 0.62, 0.55))), 0.8)
    rail = mat("Apt_Rail", (0.9, 0.9, 0.88), 0.5)
    glass = mat("Apt_Glass", (0.12, 0.18, 0.26), 0.08, 0.6)
    glass_l = mat("Apt_Glass_Lit", (1.0, 0.78, 0.5), 0.3, emit=1.5)
    o = mb.mark()
    mb.box((0, 0, H / 2), (w, d, H), wall)
    mb.box((0, 0, H + 0.4), (w * 0.25, d * 0.4, 0.8), wall)              # 屋顶的楼梯间
    for fl in range(floors):
        z = 0.6 + fl * fh
        mb.box((0, -d / 2 - 0.6, z + 0.05), (w, 1.2, 0.12), rail)          # 阳台板
        mb.box((0, -d / 2 - 1.18, z + 0.6), (w, 0.06, 1.0), rail)          # 阳台栏板
        n = max(2, int(w / 4.5))
        for k in range(n):
            x = -w / 2 + w * (k + 0.5) / n
            g = glass_l if rng.random() < lit else glass
            mb.box((x, -d / 2 - 0.02, z + 1.3), (w / n * 0.7, 0.04, 1.8), g)
        mb.box((0, -d / 2 - 1.2, z + 1.6), (w * 0.9, 0.02, 0.02), rail) if rng.random() < 0.3 else None
    mb.transform(o, Matrix.Translation(Vector(c)) @ rot_z(yaw_deg).to_4x4())
    return H


def office(mb, c, yaw_deg, rng, w=None, d=None, floors=None, lit=0.0, style=None):
    """
    办公楼 / 商业楼：一层一层的窗带（style="band"）或格子窗（"grid"），一楼是店面玻璃，
    屋顶有女儿墙、空调机、水塔。正面朝 -Y（转 yaw 之后）。返回高度。
    """
    w = w or rng.uniform(14, 30)
    d = d or rng.uniform(14, 24)
    floors = floors or rng.randint(6, 14)
    style = style or rng.choice(("band", "band", "grid"))
    fh = 3.6
    H = 4.5 + (floors - 1) * fh
    cols = [(0.82, 0.8, 0.76), (0.7, 0.7, 0.7), (0.62, 0.58, 0.52), (0.86, 0.86, 0.84), (0.55, 0.6, 0.66),
            (0.76, 0.66, 0.56)]
    wall = mat(f"Office_Wall_{rng.randrange(len(cols))}", rng.choice(cols), 0.75)
    glass = mat("Office_Glass", (0.1, 0.16, 0.24), 0.06, 0.7)
    glass_l = mat("Office_Glass_Lit", (0.95, 0.9, 0.75), 0.3, emit=1.6)
    shop = mat("Shop_Glass", (0.2, 0.25, 0.3), 0.1, 0.5)
    shop_l = mat("Shop_Glass_Lit", (1.0, 0.88, 0.65), 0.3, emit=2.5)
    dark = mat("Roof_Equip", (0.55, 0.56, 0.56), 0.5)
    o = mb.mark()
    mb.box((0, 0, H / 2), (w, d, H), wall)
    mb.box((0, -d / 2 - 0.03, 2.0), (w - 1.0, 0.06, 3.2), shop_l if lit > 0.3 else shop)   # 一楼店面
    for side, (fw, nrm) in (("front", (w, (0, -1))), ("side", (d, (-1, 0)))):
        for fl in range(1, floors):
            z = 4.5 + (fl - 1) * fh
            if style == "band":
                g = glass_l if rng.random() < lit else glass
                if side == "front":
                    mb.box((0, -d / 2 - 0.04, z + 1.75), (w - 1.2, 0.08, 1.7), g)
                else:
                    mb.box((-w / 2 - 0.04, 0, z + 1.75), (0.08, d - 1.2, 1.7), g)
            else:
                n = max(2, int(fw / 2.6))
                for k in range(n):
                    t = -fw / 2 + fw * (k + 0.5) / n
                    g = glass_l if rng.random() < lit else glass
                    if side == "front":
                        mb.box((t, -d / 2 - 0.04, z + 1.8), (fw / n * 0.62, 0.08, 1.9), g)
                    else:
                        mb.box((-w / 2 - 0.04, t, z + 1.8), (0.08, fw / n * 0.62, 1.9), g)
    # 女儿墙、屋顶设备
    mb.box((0, -d / 2 + 0.1, H + 0.5), (w, 0.2, 1.0), wall)
    mb.box((-w / 2 + 0.1, 0, H + 0.5), (0.2, d, 1.0), wall)
    for k in range(rng.randint(2, 5)):
        mb.box((rng.uniform(-w / 2 + 2, w / 2 - 2), rng.uniform(-d / 2 + 2, d / 2 - 2), H + 0.6),
               (rng.uniform(1.2, 3.0), rng.uniform(1.0, 2.0), 1.2), dark)
    if rng.random() < 0.5:                                      # 水塔
        tx, ty = rng.uniform(-w / 3, w / 3), rng.uniform(-d / 3, d / 3)
        for sx in (-0.9, 0.9):
            for sy in (-0.9, 0.9):
                mb.box((tx + sx, ty + sy, H + 1.0), (0.12, 0.12, 2.0), dark)
        mb.cyl((tx, ty, H + 2.0), 1.3, 2.2, mat("Water_Tank", (0.85, 0.84, 0.8), 0.5), seg=12)
    mb.transform(o, Matrix.Translation(Vector(c)) @ rot_z(yaw_deg).to_4x4())
    return H


def bus(mb, base, yaw_deg, rng, color=None, lit=False):
    """城市公交（原创配色）：长方盒子车身、大窗、腰带色条。前进方向 +Y（转 yaw 之后）。"""
    color = color or rng.choice(((0.2, 0.5, 0.35), (0.85, 0.86, 0.84), (0.2, 0.35, 0.7)))
    body = mat("Bus_Body", (0.9, 0.9, 0.88), 0.35, 0.2)
    band = mat(f"Bus_Band_{int(color[0]*9)}{int(color[2]*9)}", color, 0.35)
    glass = mat("Bus_Glass", (0.06, 0.09, 0.12), 0.05, 0.5)
    tire = mat("Tire", (0.03, 0.03, 0.03), 0.8)
    o = mb.mark()
    L, W, Hh = 10.5, 2.5, 3.1
    mb.box((0, 0, 0.35 + Hh / 2), (W, L, Hh), body)
    mb.box((0, 0, 1.05), (W + 0.02, L - 0.2, 0.45), band)
    mb.box((0, -0.3, 2.35), (W + 0.03, L - 2.2, 1.15), glass)
    mb.box((0, L / 2 + 0.01, 2.2), (W - 0.2, 0.03, 1.5), glass)
    for y in (-L / 2 + 2.2, L / 2 - 2.6):
        for s in (-1, 1):
            mb.cyl((s * (W / 2 - 0.08), y, 0.5), 0.5, 0.18, tire, seg=14, axis="X")
    tl = mat("Tail_Light", (0.7, 0.05, 0.05), 0.3)
    hl = mat("Car_Light", (0.95, 0.95, 0.9), 0.3)
    for s in (-1, 1):
        mb.box((s * 0.95, -L / 2 - 0.02, 0.9), (0.3, 0.04, 0.25), tl)
        mb.box((s * 0.95, L / 2 + 0.02, 0.8), (0.35, 0.04, 0.2), hl)
    mb.transform(o, Matrix.Translation(Vector(base)) @ rot_z(yaw_deg).to_4x4())


def truck(mb, base, yaw_deg, rng, color=None):
    """小货车（2 吨级）：驾驶室 + 箱子。"""
    color = color or rng.choice(((0.92, 0.92, 0.9), (0.3, 0.45, 0.75), (0.9, 0.9, 0.85)))
    cab = mat(f"Truck_Cab_{int(color[2]*9)}", color, 0.35, 0.2)
    boxm = mat("Truck_Box", (0.85, 0.86, 0.86), 0.5, 0.3)
    glass = mat("Car_Glass", (0.06, 0.08, 0.1), 0.05, 0.5)
    tire = mat("Tire", (0.03, 0.03, 0.03), 0.8)
    o = mb.mark()
    mb.box((0, 2.2, 1.25), (1.8, 1.6, 1.9), cab)
    mb.box((0, 2.95, 1.6), (1.6, 0.05, 0.8), glass)
    mb.box((0, -0.8, 1.55), (1.95, 4.2, 2.3), boxm)
    mb.box((0, 0.6, 0.45), (1.6, 5.6, 0.35), mat("Dark_Metal", (0.12, 0.12, 0.13), 0.4, 0.6))
    for y in (2.2, -1.9):
        for s in (-1, 1):
            mb.cyl((s * 0.82, y, 0.38), 0.38, 0.2, tire, seg=12, axis="X")
    tl = mat("Tail_Light", (0.7, 0.05, 0.05), 0.3)
    for s in (-1, 1):
        mb.box((s * 0.8, -2.92, 0.6), (0.2, 0.04, 0.2), tl)
    mb.transform(o, Matrix.Translation(Vector(base)) @ rot_z(yaw_deg).to_4x4())


def truss_span(mb, x0, x1, y, z, height=6.0, width=5.4, mat_=None, panels=None):
    """
    铁路的下承式桁架桥（Warren 桁架）一跨：沿 X，从 x0 到 x1，桥面在 z。
    两边各一片桁架（上弦、下弦、斜杆），上面有横撑。
    """
    m = mat_ or mat("Truss_Steel", (0.42, 0.3, 0.26), 0.5, 0.4)
    L = x1 - x0
    panels = panels or max(4, int(round(L / 5.0)))
    p = L / panels
    for s in (-1, 1):
        yy = y + s * width / 2
        mb.box(((x0 + x1) / 2, yy, z + 0.3), (L, 0.35, 0.6), m)                   # 下弦
        mb.box(((x0 + x1) / 2, yy, z + height), (L - p, 0.4, 0.45), m)            # 上弦
        for i in range(panels):                                                   # Warren：下-上-下 的三角形
            xa, xb = x0 + i * p, x0 + (i + 1) * p
            tn = (xa + p / 2, yy, z + height)
            mb.tube((xa, yy, z + 0.4), tn, 0.16, 0.16, m, seg=4)
            mb.tube(tn, (xb, yy, z + 0.4), 0.16, 0.16, m, seg=4)
    for i in range(panels):                                                       # 上面的横撑
        x = x0 + (i + 0.5) * p
        mb.box((x, y, z + height + 0.1), (0.25, width, 0.3), m)
        if i % 2:
            mb.tube((x - p, y - width / 2, z + height + 0.1), (x, y + width / 2, z + height + 0.1), 0.08, 0.08, m, seg=4)
    mb.box(((x0 + x1) / 2, y, z + 0.2), (L, width, 0.4), mat("Bridge_Deck", (0.3, 0.3, 0.3), 0.8))


def pylon(mb, base, height=48.0, mat_=None):
    """送电塔（铁塔）：四条腿往上收、横向的 X 撑、三层横担。返回挂电线的点 [(左, 右) × 3]。"""
    m = mat_ or mat("Pylon_Steel", (0.62, 0.63, 0.62), 0.45, 0.6)
    b = Vector(base)
    w0, w1 = height * 0.16, height * 0.035
    levels = 10
    def corner(t, sx, sy):
        w = w0 + (w1 - w0) * t
        return b + Vector((sx * w, sy * w, t * height))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        mb.tube(corner(0, sx, sy), corner(1, sx, sy), 0.18, 0.1, m, seg=4)
    for k in range(levels):
        t0, t1 = k / levels, (k + 1) / levels
        for (ax, ay), (bx, by) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            mb.tube(corner(t0, ax, ay), corner(t1, bx, by), 0.06, 0.06, m, seg=3)
            mb.tube(corner(t0, bx, by), corner(t1, ax, ay), 0.06, 0.06, m, seg=3)
            mb.tube(corner(t1, ax, ay), corner(t1, bx, by), 0.07, 0.07, m, seg=3)
    pts = []
    for k, (t, arm) in enumerate(((0.62, 7.0), (0.76, 8.0), (0.9, 6.5))):
        z = b.z + t * height
        mb.box((b.x, b.y, z), (0.8, 2 * arm, 0.8), m)
        mb.tube(Vector((b.x, b.y - arm, z)), corner(t + 0.06, 0, 0), 0.06, 0.06, m, seg=3)
        mb.tube(Vector((b.x, b.y + arm, z)), corner(t + 0.06, 0, 0), 0.06, 0.06, m, seg=3)
        pts.append((Vector((b.x, b.y - arm, z - 1.5)), Vector((b.x, b.y + arm, z - 1.5))))
    mb.tube(corner(1, 0, 0), corner(1, 0, 0) + Z * 4, 0.1, 0.05, m, seg=4)
    return pts


def backstop(mb, base, facing, rng, width=16.0, height=8.0):
    """河川敷棒球场的挡网（バックネット）：钢柱 + 绿色的网（细条拼成的格子）。"""
    pole = mat("Backstop_Pole", (0.55, 0.57, 0.56), 0.45, 0.6)
    net = mat("Backstop_Net", (0.2, 0.32, 0.26), 0.6)
    b = Vector(base)
    f = Vector(facing).normalized()
    sv = Z.cross(f).normalized()
    o = mb.mark()
    for k in range(5):                                           # 三折：中间一片 + 两边斜的
        t = -1 + 2 * k / 4
        mb.cyl((t * width / 2, 0, 0), 0.1, height, pole, seg=8)
    for zz in (0.1, height * 0.5, height):
        mb.box((0, 0, zz), (width, 0.06, 0.06), pole)
    x = -width / 2
    while x <= width / 2:
        mb.box((x, 0, height / 2), (0.02, 0.02, height), net)
        x += 0.35
    z = 0.3
    while z < height:
        mb.box((0, 0, z), (width, 0.02, 0.02), net)
        z += 0.35
    mb.transform(o, Matrix.Translation(b) @ Matrix((sv, f, Z)).transposed().to_4x4())
