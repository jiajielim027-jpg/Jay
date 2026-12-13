# 02 · 画风指南：怎样在 Blender 里做出「Blender anime background」的效果

> 读者：gemini-B（主要）、gemini-A（研究后要更新这份文件）、Claude（验收）。
> 这份是**起点**。数字都是「起点值」，Phase 1 看完教程、Phase 2 试过之后要**更新这份文件**，在改过的地方注明来源（哪个视频、几分几秒）。
> 相关：`PLAN.md` §3（参考图）、§10（检查清单）；现有代码 `blender/tokyo_alley.py`。

---

## 0. 一句话

**Simple Box, Strong Light, Warm Tone。** 形状简单但有倒角；一道很强、很暖、影子边缘锐利的阳光；暗部是深的、有颜色的蓝紫；表面像水彩画的纸；天空是画出来的；后期只加柔光、光束、颗粒，**不要用滤镜把画面糊掉**。

---

## 1. 先看懂参考图（每次开工前看一遍）

把 `anime-tokyo/references/private/mailbox/Render_07_Edited_Finall_ish.png` 打开，对照下面的观察：

| 元素 | 参考图里是什么样 | 在 Blender 里对应什么 |
|---|---|---|
| 主光 | 一道斜斜的阳光，从画面上方一侧切进来，亮部几乎过曝成暖白 | Sun 灯：强度高、角度低、**Angle（软度）很小** |
| 影子 | 边缘锐利，影子里是暖棕到深紫，**不是黑、不是灰** | Sun 的 Angle 小；World（天空光）偏蓝紫；不要加太多补光 |
| 亮部 | 高光周围有一圈柔柔的发光 | 合成器 Glare（Bloom 或 Fog Glow），阈值调到只有最亮的地方发光 |
| 表面 | 墙面有水彩、纸纹、颜色不均匀 | 材质：底色 × 手绘纹理（贴图或噪波），**不是后期滤镜** |
| 边缘 | 方块的边有一点圆角，接住了一条细细的高光 | Bevel 修改器（几何）或 Bevel 节点（着色） |
| 轮廓线 | 很细，只在物体外轮廓，远处几乎没有 | Freestyle 细线 + 按距离变淡；或干脆不画 |
| 颜色 | 饱和但干净，暖色为主，阴影偏冷 | 调色：高光偏暖、阴影偏蓝紫（split-tone） |
| 颗粒 | 整个画面有很细的胶片颗粒，四角稍暗 | 合成器加噪声 + 暗角 |
| 构图 | 近景，主体简单，几样东西，每样都精致 | 相机近、焦距 35～50mm、主体占画面 1/3 以上 |

草图上写的三个词：**Simple Box / Strong Light / Warm Tone**。任何时候画面看起来「不对」，先检查这三条。

---

## 2. 渲染设置（起点值）

### 2.1 引擎：Cycles（CPU）为主
- 用户的电脑没有独立显卡。**Cycles 用 CPU 画质一样，只是慢。** EEVEE 要靠核显，可能跑得动，可能跑不动，Phase 0 测。
- 很多教程用 EEVEE 的 **Shader to RGB** 做「色阶」卡通着色。**Cycles 不支持 Shader to RGB。** 我们的风格（背景画，不是人物）主要靠光影和材质，**不需要色阶**。如果教程依赖 Shader to RGB，记下来，问 Claude 要不要用 EEVEE 做那一部分。
- Blender 5.3 新增的 EEVEE 光照节点（80.lv 文章「anime toon shader with Blender 5.3's lighting nodes」）也是 EEVEE 专用。

### 2.2 Cycles 设置
| 设置 | 预览 | 最终 | 说明 |
|---|---|---|---|
| 分辨率 | 960×540 | 1920×1080（或 2560×1440） | 最终必须原生渲染，不能用 AI 放大代替 |
| Max Samples | 32 | 128～256 | 开 Adaptive Sampling，Noise Threshold 0.02（预览）/ 0.01（最终） |
| Denoise | OpenImageDenoise | OpenImageDenoise | CPU 可用；Prefilter: Accurate |
| Light Paths → Max Bounces | Total 6 | Total 8 | 反弹光让阴影有颜色；太低阴影会死黑 |
| Caustics | 关 | 关 | 省时间 |
| Clamp Indirect | 10 | 10 | 防萤火虫噪点 |
| Color Management → View | **Standard** 或 **AgX**（Look: Punchy / Medium High Contrast） | 同左 | AnimeHallway 用 Standard + 高对比。我们旧代码用的看 `setup_render()`。两种都试，用户选 |
| Exposure | 看场景 | 同左 | 宁可亮一点，参考图很通透 |
| Film → Pixel Filter | 1.5 px | 1.0～1.2 px | 小一点更锐利（用户说过「不高清」） |

### 2.3 我们旧代码已经有的（`blender/tokyo_alley.py`）
- `PRESETS`：DAY / MORNING / DUSK / NIGHT / RAIN / SNOW 六种时间天气，每种有太阳角度、强度、颜色、雾、调色。**保留，作为起点。**
- `KUWAHARA = 3.5`：**太重了**，用户说「不高清」。新的画风套件里改成 0～1.5，或者完全关掉。
- `ANIME_LOOK`（`--flat`）：用户否定的「扁平」试验，**不要打开**。
- `pass_index` 规则：0 = 普通；1 = 植物、雨、雪（不画轮廓线）；2 = 文字、水面、镜子（不画轮廓线、不 Kuwahara）。新代码也要遵守。
- 光束（Sun Beams）阈值在 `P["beams"]`。

---

## 3. 灯光（最重要）

### 3.1 主光：Sun
| 参数 | 白天起点 | 早上 | 黄昏 | 说明 |
|---|---|---|---|---|
| 高度角（Elevation） | 35～50° | 12～20° | 8～14° | 越低影子越长、越有戏剧感。参考图大概 30～40° |
| Strength | 6～8 | 7～9 | 8～10 | 我们旧值 DAY 6.5、MORNING 8.0、DUSK 9.0 |
| 颜色 | (1.0, 0.90, 0.76) | (1.0, 0.84, 0.66) | (1.0, 0.58, 0.30) | **暖**。白天也不要纯白 |
| **Angle（软度）** | **0.5～1.5°** | 1° | 1° | **这个决定影子边缘锐不锐利。** 参考图影子很锐，要小 |

- 太阳的方向要让光**斜着切过主体**（侧光或侧逆光），不要正面平光。
- 想要「一道光切过墙面」：在画面外放一个挡光的东西（屋檐、树、另一栋楼），让光只照到一部分。**光和影的分界线就是画面的主角。**

### 3.2 天空光（World）
- 天空光决定**影子里是什么颜色**。偏蓝紫 → 影子是蓝紫。
- 起点：强度 0.4～0.7，颜色约 (0.55, 0.65, 1.0)（白天）、(0.6, 0.5, 0.9)（黄昏）。
- 如果用手绘天空图片当背景（§5），**看得到的背景**和**照明用的天空光**要分开：用 Light Path 节点的 `Is Camera Ray` 分开，相机看到手绘天空，物体被纯色或渐变天空照亮。这样影子颜色可控。

### 3.3 补光（小心）
- 用户否定过「影子变亮、对比变低」。所以补光**很弱**，只是让最暗的地方不变成死黑。
- 旧代码的 `FILL = 0.16`（冷色、不投影的反方向 Sun）只在 `--flat` 里用。新套件里如果用，强度 ≤ 0.1，而且要跟用户确认。
- 宁可用**反弹光**（Max Bounces 高一点、地面颜色暖一点）让阴影有颜色，也不要用补光把阴影提亮。

### 3.4 体积光（光柱）
- 可选。World 加 Volume Scatter（密度 0.002～0.01），或者只在一个盒子里加体积。CPU 上体积**很慢**，先用合成器的 Sun Beams 代替。
- 旧代码的 Sun Beams 已经在用，起点 `beams` 1.2（白天）、1.8（黄昏）。

### 3.5 Light Linking（Cycles 有，很有用）
- 可以让某个灯只照某些物体。旧代码 `anime_light_rig()` 示范过：树叶单独一个 Sun。
- 用途：给主体单独加一道轮廓光（rim light），不影响整个场景的影子。
- API：`obj.light_linking.receiver_collection` / `blocker_collection`。

---

## 4. 材质：手绘感来自材质，不来自滤镜

### 4.1 基本结构（每种表面都一样）
```
底色（Base Color，饱和、干净）
   × 大块颜色变化（Noise Texture，Scale 0.5～2，对比低，±8% 明度）
   × 水彩/纸纹（Image Texture：手绘纹理图；或 Noise + Voronoi 组合）
   + 边缘磨损/脏污（Ambient Occlusion 节点或 Pointiness → 只在凹角加深一点）
→ Principled BSDF（Roughness 0.6～0.9，Specular 低）
```
- **Roughness 高**：动漫背景几乎没有镜面反射，除了水面、玻璃、湿地面。
- 颜色**饱和但不脏**：不要用接近灰的颜色。墙是奶油色、浅蓝、浅粉、暖白；屋顶是深蓝灰、红褐；植物是黄绿到蓝绿。
- 参考：[ANIME STYLE GROUND TEXTURE](https://www.youtube.com/watch?v=XV-KXLSeGzs)。

### 4.2 手绘纹理从哪里来
1. **自己画**：用户或 Gemini 用免费工具（Krita）画几张 2048×2048 的水彩纸纹、笔刷纹理。
2. **程序生成**：Noise（Detail 8～15，Roughness 0.6）+ Voronoi（Smooth F1）+ ColorRamp 做斑驳；Wave Texture 做纸纹。
3. **AI 生成**：[dream-textures](https://github.com/carson-katri/dream-textures)（8.3k★）可以在 Blender 里生成贴图，但没有显卡会**很慢**。可以在别的机器上生成好再拿来。生成的贴图要检查有没有奇怪的文字、logo。
4. **CC0 素材**：Poly Haven、ambientCG 的纹理是 CC0，可以提交进仓库（写清楚来源）。

### 4.3 倒角（Bevel）
- 每个方块加 **Bevel 修改器**：Amount 0.01～0.03 m（看物体大小），Segments 2～3。边缘会接住一条细高光，这是参考图「精致感」的来源。
- 或者材质里用 **Bevel 节点**（Cycles 支持）连到 Normal，不改几何，省多边形。
- PLATEAU 的建筑模型没有倒角，导入后要统一加（见 `04_PLATEAU_TO_BLENDER.md`）。

### 4.4 特殊材质
| 材质 | 做法 |
|---|---|
| 玻璃窗 | 白天：反射天空（Glossy 加 Fresnel），里面暗；晚上：Emission 暖黄，强度随机（旧代码 `lit_windows`） |
| 湿地面 | Roughness 降到 0.05～0.2，加积水（平面，pass_index 2）。下雨时最重要的效果：**倒影** |
| 植物 | 半透明（Translucent 混合），颜色偏黄绿到蓝绿，亮部很亮；pass_index 1 |
| 招牌文字 | Emission（晚上）、pass_index 2（不被 Kuwahara 和轮廓线影响，保持清楚） |
| 金属（电线杆、栏杆） | 低金属度，主要靠颜色和一条高光 |

---

## 5. 天空

天空在新海诚的画面里占很大比例，**必须漂亮**。程序生成的天空（我们旧的）比较假。

| 做法 | 优点 | 缺点 | 什么时候用 |
|---|---|---|---|
| **手绘天空图片**（像 AnimeHallway 的 `Background.jpeg`） | 最像动漫 | 要有图；视角固定 | 静态图首选 |
| **HDRI 动漫化**（[Comfee 教程](https://www.youtube.com/watch?v=rMm1cFl-Vic)） | 360° 都有，适合全景图和 Godot | 要处理 | Phase 6 的 360° 全景、Godot |
| **风格化体积云**（[教程 1](https://www.youtube.com/watch?v=m4aOZm6auxQ)、[教程 2](https://www.youtube.com/watch?v=zlBI5joKuxc)、80.lv 云文章） | 有立体感、可以被阳光照亮 | CPU 上很慢 | 积雨云特写 |
| 旧代码的程序天空 | 已经有 | 比较假 | 只当后备 |

- 80.lv 的云文章重点：**云的关键在形状**（一团一团、底部平、顶部像花椰菜），不只在材质。
- 《天气之子》的天空：巨大的积雨云、云缝透下来的光、雨后的蓝天。
- 天空图片**不要提交别人的**。自己画、或用 CC0 HDRI 处理、或请用户提供有授权的。

---

## 6. 合成器（后期）：顺序和起点值

```
Render Layers
 → ① 调色：Color Balance（Lift/Gamma/Gain，split-tone：高光偏暖、阴影偏蓝紫）
           + Hue/Saturation（饱和度 1.05～1.15）
 → ② （可选，很轻）Kuwahara：Size ≤ 1.5（1920 宽时），或者不用。pass_index 2 的地方用 ID Mask 排除
 → ③ 柔光：Glare 节点，Type = Bloom（或 Fog Glow），Threshold 0.8～1.0，Size 7～9，Mix -0.7～-0.5
 → ④ 光束：Sun Beams（旧代码已有），源点放在太阳在画面上的位置
 → ⑤ 光点/光束叠加（可选）：CG DASH 素材，Screen 模式，透明度 10～30%（素材不提交）
 → ⑥ 细轮廓线（可选）：Freestyle 0.5～0.8 px，颜色是物体颜色的深色版，不是黑色；远处变淡
 → ⑦ 胶片颗粒：加一层 Noise（很细），Overlay，强度 2～4%
 → ⑧ 暗角：Ellipse Mask + Blur，四角暗 10～15%
 → ⑨ 锐化（可选）：Filter → Sharpen，很轻（0.05～0.1）
 → Composite / Viewer
```
- AnimeHallway 的顺序是：调色 → Kuwahara（轻）→ Fog Glow → 正片叠底 → 锐化。可以拿来对照。
- **每加一个节点就渲染一次，比较前后**，留下真的有帮助的。
- 不确定的效果，做成两个版本给用户选，而不是自己决定。

---

## 7. 构图（每张图都要检查）

- **前景框住画面**：电线、树枝、屋檐、栏杆、招牌的一角，放在画面边缘，有一点模糊或偏暗。
- **生活感**：盆栽、自行车、晾的衣服、自动贩卖机、电线、空调外机、招牌。东京小巷的味道来自这些。
- **纵深**：前景暗、中景主体亮、远景有雾变淡（旧代码 `mist`）。
- **天空占比**：外景通常 30～50% 是天空和云。
- **焦距**：近景 35～50mm；街景 24～35mm；不要太广角（会变形，不像动画）。
- **相机高度**：人眼 1.5～1.6m；低角度（0.5m）仰拍可以有戏剧感。

---

## 8. 常见问题对照表

| 问题 | 可能原因 | 怎么改 |
|---|---|---|
| 「有点扁」 | 阴影太亮、对比太低、补光太强 | 减补光，World 强度降一点，Sun 强度加一点，Max Bounces 维持 |
| 「不高清」 | Kuwahara 太重、分辨率低、JPG 压缩、Pixel Filter 太大 | Kuwahara ≤ 1.5 或关；原生 1080p；存 PNG；Filter 1.0 |
| 阴影是黑的 | 反弹光太少、World 太暗 | Bounces 8；World 加一点蓝紫 |
| 画面闷、灰 | 曝光太低、饱和度低、雾太浓 | Exposure +0.2～0.5；饱和度 1.1；mist 降低 |
| 像照片、不像动漫 | 材质太写实、Roughness 太低、纹理太细 | 换手绘纹理，Roughness 0.7+，颜色更纯 |
| 东西浮在空中 | 物体 z 值没贴地 | 用地面高度函数（旧代码 `ground_z`），渲染前用俯视图检查 |
| 噪点 | 采样不够 | 开降噪，采样加倍，或 Clamp Indirect 降低 |

---

## 9. Phase 2 之后：画风套件（`blender/anime_look.py`）

Phase 2 用户说「对，就是这个感觉」之后，gemini-B 要把设置整理成一个可以重复用的模块：
```python
# blender/anime_look.py（规格，Phase 2 后实现）
def apply_render_settings(scene, quality="preview" | "final")
def build_world(preset_name)            # 天空光 + 背景天空
def add_sun(preset_name)                # 主光
def make_material(kind, base_color, **kw)   # kind: wall / roof / ground / glass / plant / metal / sign / water
def build_compositor(scene, preset_name)
PRESETS = {...}                          # 时间 × 天气，从 tokyo_alley.PRESETS 演化而来
```
- 所有场景脚本和 PLATEAU 导入都用这个套件，**画风只在一个地方改**。
- 写清楚每个参数的意义和用户确认过的值。
