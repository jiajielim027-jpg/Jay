# PLAN.md · 动漫东京（用 Blender 建模，《天气之子》画风）

> **给 T3 Code 里的 Claude（总指挥）和 Gemini（执行者）：这是整个项目唯一的总计划。**
> 动手之前先读完全文。任何工作和这份文件冲突时，以这份文件为准；这份文件没写到的方向性问题，先问用户。
> 用户用**简体中文**交流，经常用手机看结果。跟用户说话一律用中文，结果要配图（渲染图）。
> 写于 2026-12-13，在云端（没有显卡的容器）完成。用户回到家后会在自己的电脑上用 T3 Code 继续。
>
> **这份是总览。** 每一部分的详细做法在 `anime-tokyo/guides/`（说明书），每个任务的具体步骤在 `anime-tokyo/tasks/`（任务卡）。
> 完整的文件地图在 §13，进度表在 §14。

| 想知道 | 看哪里 |
|---|---|
| 用户到底要什么、什么不能做 | 本文件 §1、§2 |
| 怎样设置 T3 Code 和 3 个 Gemini、怎样派任务和验收 | `anime-tokyo/guides/01_T3_ORCHESTRATION.md` |
| 画风怎么做（灯光、材质、天空、后期的具体数值） | `anime-tokyo/guides/02_LOOK_GUIDE.md` |
| 没有显卡怎么渲染、晚上排队渲染 | `anime-tokyo/guides/03_CPU_RENDERING.md` |
| 真实东京（PLATEAU、OSM）怎么进 Blender | `anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md` |
| Godot 游戏 / 网页怎么做 | `anime-tokyo/guides/05_GODOT_PIPELINE.md` |
| 店铺里面怎么做 | `anime-tokyo/guides/06_INTERIORS.md` |
| 360° 全景漫步网站 | `anime-tokyo/guides/07_TOUR_360.md` |
| 时间、季节、天气 | `anime-tokyo/guides/08_TIME_SEASON_WEATHER.md` |
| 每个阶段的任务卡（派给 Gemini 用） | `anime-tokyo/tasks/README.md` |

---

## 0. 怎么开始（用户到家后照做）

1. 在电脑上打开 T3 Code，打开这个仓库（`jiajielim027-jpg/Jay`），切到分支 `claude/nice-brahmagupta-4fhqcw`
   （或者从它开一个新分支）。
2. 按 §8.1 把 **3 个 Gemini 账号**接进 T3 Code（Antigravity 加 3 个实例）。
3. 开一个 **Claude** 线程，把下面这段话贴给它：

```
请完整阅读仓库根目录的 PLAN.md，再读 blender/HANDOFF.md、anime-tokyo/guides/01_T3_ORCHESTRATION.md
和 anime-tokyo/tasks/README.md（其他 guides 按需要读）。
你是总指挥：你的额度不多，所以你只负责计划、分派任务、检查结果、跟我沟通（用中文）；
重的工作（看 YouTube 教程、写代码、建模、渲染、跑脚本）交给 3 个 Gemini（gemini-A / gemini-B / gemini-C），
用 T3 Code 的 delegate_task 分派，每个任务一个独立的 git worktree。
先照任务卡 anime-tokyo/tasks/P0_setup.md 做 Phase 0（检查我的电脑、装好 Blender、测渲染速度），把结果告诉我；
然后把 P1A、P1B、P1C 三张任务卡同时派给 gemini-A、gemini-B、gemini-C。
每完成一项都要给我看渲染图（我用手机看，图要清楚），我同意了才进下一步。
记住 §2「绝对不能跑歪」。
```

---

## 1. 用户要的是什么

### 1.1 用户的原话（今天说的，按时间顺序）

> 我现在想要你做的是一个东京，可是把东京的**每一个建筑物、每一个角落、每一个部分、每一个细节**都用 Blender 去做出来，
> 这个是我想要的效果。然后把 Blender 做出来的这个效果**换成动漫世界里的**，就好像**《天气之子》**，因为它是在东京拍的，
> 所以我想要的是有那种《天气之子》的画风。

> 你不需要去做什么视频，因为那个不重要。画质，我想要是**高清**的。

> 你可以把它做成一个**网站**，就是可以在网站上开。其实我也是想做成一个**游戏**，我希望我可以跟它有**互动**：
> 假设我是一个旅游的人，我可以在东京走，我可以看到它每一个建筑、每一个角落、每一个细节都可以还原出东京，
> 然后可以有**早上、晚上、下午跟下雪，四季**都可以拥有。

> 如果你可以做到完全跟住东京的，比如说**这个店铺里面有什么**，我可以进去那个店看里面有什么，那么更好。

> 我比较想要用 **Blender 来建模**，因为 Blender 可以放**光影**那些。无论我讲 prompt，我都觉得你做出来的效果不是我要的。
> 今天早上你叫我去找的那种 **Blender anime background**，我看了他们的那种效果，**才是我要的**。

> 我的电脑本身是**没有显卡，只有 CPU**。

> 画质、画面的那种效果、灯光，全部都要去 YouTube 找 **Blender anime background**，这个**最重要**：
> 去看那些 video 人家是怎样做，去参考，去上网找，去 GitHub 找。
> GitHub 我**不要只有几百星的**，我要**很多人推荐**、星星很多的。

> 你（Claude）额度不是很多，Gemini 的额度比较多，所以我要你**指挥 Gemini 做东西**。我一共有 **3 个 Gemini 账号**。

### 1.2 整理成一句话

**用 Blender，把真实的东京（真实的街道、建筑、位置）一区一区建出来，渲染成《天气之子》那样的动漫背景画风。
画质要高清，光影要像用户给的「Blender anime background」参考图那样。
先把画面做对，再把它做成网站上可以像游客一样走来走去、可以进店、可以切换早午晚和四季的互动世界。**

### 1.3 优先顺序（用户的意思）

1. **画面效果**：光影、高清、动漫画风，要和参考图一样。这一条最重要，做不到前面的就不要往后做。
2. **真实的东京**：每栋建筑都在正确的位置，有正确的大小和形状。
3. **时间、季节、天气**：早上、下午、黄昏、夜晚、春夏秋冬、下雪、下雨。
4. **可以互动**：网站或游戏，可以走、可以进店。先做 360° 全景漫步网站，再做 **Godot** 自由走动版（用户问过「用 Godot 可以吗」→ 可以，见 §6.4）。
5. 店铺里面有什么（加分项）。

### 1.4 用户说过「喜欢」和「不喜欢」的（具体的反馈记录）
| 日期 | 用户说 | 意思 | 我们怎么做 |
|---|---|---|---|
| 12-13 之前 | 「为什么这个树会在空中」 | 物件没贴地 | 已修；以后每张图检查浮空（§10 第 8 条） |
| 12-13 之前 | 「为什么好像有点不高清」 | Kuwahara 太重、分辨率低 | 最终图原生 1080p、Kuwahara ≤ 1.5 或不用 |
| 12-13 | 「先停止视频」「你不需要去做什么视频」 | 不要视频 | 动画工作停止 |
| 12-13 | 「有点扁了」 | 否定 `--flat` 试验（阴影变亮、对比变低） | `--flat` 默认关、不再用 |
| 12-13 | 「目前最满意的是火车跟一开始做的小巷」 | 喜欢平交道和小巷的光影和生活感 | 保留 `tokyo_crossing.py`、`tokyo_alley.py`；P2 可以从这两个出发 |
| 12-13 | 「Blender anime background 那种效果才是我要的」 | 参考图（信箱、AnimeHallway） | §3 和 `02_LOOK_GUIDE.md` |
| 12-13 | 「GitHub 不要只有几百星的」 | 工具要选很多人用的 | §7.3 只列高星；低星但对口的单独标出 |
| 12-13 | 「用 Godot 可以吗」 | 想要游戏 | 可以：Blender 烘焙光影 + Godot 做互动（§6.4） |

---

## 2. 绝对不能跑歪（每次交付前都对照一遍）

- ✅ **用 Blender 建模和打光。** 光影是用户最在乎的东西。
- ✅ **画风要像用户给的参考**（§3）：一道强烈的阳光，暖色调，影子边缘清楚，亮的地方柔柔地发光，
  表面有手绘、水彩的质感，整体明亮通透，有一点胶片颗粒。
- ✅ **真实的东京**：位置、街道、建筑要对得上地图（PLATEAU / OpenStreetMap 数据）。
- ✅ **高清**：最终图至少 1920×1080，要锐利，不能糊。
- ✅ **一次做一个地方，做到用户满意再扩大。**
- ❌ **不要做视频。** 用户说了不重要。旧的 Blender 视频工作已经停了。
- ❌ **不要变扁。** 用户否定过「影子变亮、对比变低、画面变平」的试验（「有点扁了」）。影子要深，而且是有颜色的蓝紫色，不能是黑的；要有立体感和纵深。
- ❌ **不要用滤镜把画面糊成手绘感。** 以前用 Kuwahara 滤镜加得太重，用户觉得「不高清」。手绘感应该来自**材质和贴图**，不是来自后期模糊。
- ❌ **不要虚构城市。** 没有数据的细节（招牌、杂物、店里面）可以生成，但必须适合那个真实的地方。
- ❌ **不要照抄电影的画面、角色、logo、音乐。** 只学风格。
- ❌ **不要用真实品牌的 logo**（便利店等）。店名用 OpenStreetMap 的文字可以，图形 logo 不行。
- ❌ **不要把别人的素材或参考图提交到仓库。** 这个仓库是**公开的**（public）。参考文件放在 `anime-tokyo/references/private/`（已加进 .gitignore）。
- ❌ **不要在画面还没过关时做互动。** Godot、网站都是 Phase 6，前面每一阶段用户都说「对」了才开始。
- ❌ **不要在 Godot 里用即时光照「重新打光」。** 光影只在 Blender 里做（用户就是因为 Blender 的光影才选它），Godot 只显示烘焙好的结果。
- ❌ **不要自己决定花钱、公开发布。** 租云电脑、把网站发到公开网址，都要先问用户。

---

## 3. 用户给过的参考（今天的文件和照片）

用户上传的原文件在**用户自己那里**（之前上传给云端的 zip）。到家后请放进 `anime-tokyo/references/private/`，
这个文件夹不会被提交。下面是每个文件的内容和分析。

| 文件 | 是什么 | 要学的东西 |
|---|---|---|
| `Render_07 Edited Finall ish.png`（Mix 3D Design，橘色信箱特写） | **用户最想要的效果。** 一个挂在墙上的橘色日本信箱，一道斜斜的强烈阳光切过墙面，樱花花瓣，左下角是楼梯 | 镜头近、主体简单（Simple Box），**一道很强的阳光**（Strong Light），**暖色调**（Warm Tone）。影子边缘锐利，阴影是暖棕到深紫；表面有**水彩、纸纹的手绘纹理**；轮廓线很细，只在边缘出现；亮部有柔光，整个画面有胶片颗粒和轻微的暗角。高光是暖白，不是纯白 |
| `sketch 1.png` / `sketch 2.png` | 同一个信箱的草图，上面写着 **Simple Box / Strong Light / Warm Tone** | 这三个词就是整个风格的核心：**模型简单，光很强，颜色很暖** |
| `AnimeHallway.blend` + `Compositing.psd` + `Background.jpeg`（AnimeHallway 项目） | 学校走廊的 Blender 工程文件，加上 Photoshop 合成文件和一张手绘的雪天公寓天空背景 | 模型是简单的方块加倒角；Standard 色彩加高对比；后期：调色 → Kuwahara（**要轻**）→ Fog Glow → 正片叠底 → 锐化；**天空用手绘图片**，不用程序生成。`Background.jpeg` 是很好的天空和雪天参考：蓝天、发光的积云、雪花、柔光、明亮的白色建筑 |
| CG DASH 光束和粒子素材（绿幕的 light rays 和 particles） | 用来叠在画面上的光束和光点 | 最后合成时**加光束和光点**（Screen 叠加）；CG DASH 的分层合成：天空 → 建筑 → 雾 → 发光轮廓 → 光束 → 粒子 → 镜头光晕 → 调色 |
| mclelun「Evening Classroom」 | 夕阳下的教室 | 强烈的低角度阳光，清楚的投影，深蓝紫色的暗部 |
| YisenCinema | 《铃芽之旅》风格的 Blender 教程 | 模型要有细节，材质用贴图 |

**已经被用户认可的旧作品**（在 `blender/previews/`）：
- 小巷：`alley_day.jpg`、`alley_dusk.jpg`、`alley_rain.jpg`；
- 平交道和电车：`crossing_day.jpg`、`crossing_dusk.jpg`。

用户说：「目前我最满意的是**火车**跟一开始做的**小巷**」。这两张的光影和生活感可以保留，但**还达不到参考图的质感**，问题在下一节。

### 3.1 我们旧作品和参考图的差距（Claude 自己对比后的结论）

| 参考图（用户要的） | 我们以前做的 |
|---|---|
| 镜头近，几样东西，每样都精致 | 镜头远，很多小东西，每样都粗 |
| 表面有手绘、水彩纹理 | 表面是平的纯色，再用 Kuwahara 糊出「手绘感」，结果又脏又糊 |
| 一道强光，影子边缘锐利，亮部发光 | 有光，但不够集中、不够亮 |
| 整体明亮通透，有胶片颗粒 | 偏暗、偏闷 |
| 天空是画的，云很漂亮 | 程序做的天空，比较假 |
| 1920×1080 以上 | 预览只有 960×540，还压缩成 JPG |

---

## 4. 仓库里已经有什么

| 位置 | 内容 |
|---|---|
| `blender/` | 用 Python 脚本程序化生成东京街景的 Blender 项目（Blender 5.3，Cycles）。**先读 `blender/HANDOFF.md`**：渲染环境、踩过的坑、审美指南都在里面 |
| `blender/tokyo_props.py` | **物件库**：树、盆栽、住宅、公寓、办公楼、电线杆加电线、自动贩卖机、踏切、电车、鸟居、石灯笼、凸面镜、公交车、卡车、铁桥、电塔…… |
| `blender/tokyo_alley.py` | 小巷场景，加上共用的天空、材质、合成器（后期）和 6 种时间天气预设 `PRESETS`。`--flat` 是用户否定过的扁平试验，**不要用** |
| `blender/tokyo_crossing.py` | 平交道加电车（用户喜欢） |
| `blender/tokyo_shrine.py`、`tokyo_overpass.py`、`tokyo_rooftop.py`、`tokyo_riverbank.py`、`tokyo_rain_park.py` | 5 个新镜头（神社石阶、天桥、天台、河堤、雨天庭园）。用户没有特别喜欢 |
| `blender/tokyo_crossing_anim.py` | 平交道动画。**已停止**：用户不要视频 |
| `blender/dev/render_shot.py` | 用命令行渲染任何一个场景脚本 |
| `blender/previews/` | 所有预览图 |
| `anime-tokyo/DATA_SOURCES.md` | **东京数据来源大全**：PLATEAU、OpenStreetMap、国土地理院、东京都点云、车站室内地图、版权要求 |
| `anime-tokyo/PRIOR_ART_WEB.md` | 网页版的参考项目（星数不多，只给 Phase 6 参考） |
| `anime-tokyo/scripts/overpass/shinjuku_shops.overpassql` | 下载新宿所有店铺资料（名字、类型、营业时间）的查询 |
| `anime-tokyo/data/places/weathering_with_you.json` | 《天气之子》相关的真实地点（坐标是大概的，用之前要核对） |

命令行渲染的例子（Windows 用 `blender.exe`，路径要换成自己的）：
```
blender -b -P blender/tokyo_crossing.py -- --dusk --render out.png                    # 1920x1080, 128 采样
blender -b -P blender/tokyo_crossing.py -- --dusk --preview --render p.png            # 960x540 快速预览
blender -b -P blender/tokyo_shrine.py  -- --day --res 1920x1080 --samples 64 --render s.png
```

---

## 5. 硬件和限制

- **用户的电脑没有独立显卡，只有 CPU。** Phase 0 先确认型号：
  - 如果是**苹果 M 系列芯片的 Mac**：内置显卡很强，Blender 的 Cycles（Metal）和 EEVEE 都会快很多。计划照做，但每一步都会快。
  - 如果是 **Intel 或 AMD 的笔记本、台式机**：通常有核显（例如 Intel Iris Xe、Radeon 核显），EEVEE 可能跑得动，但会慢；
    Cycles 只用 CPU，**画质一样，只是慢**（一张 1080p 大约 5～20 分钟）。
- **Unity 不适合**：Unity 做游戏需要显卡，没有显卡会很卡，画面也不会比 Blender 好。不要用 Unity。
- **在 CPU 上加快渲染的办法**：
  - Cycles 开降噪（OpenImageDenoise 用 CPU）和自适应采样；先用 960×540 看构图，定了再出 1920×1080。
  - 晚上批量渲染（排队，睡觉时跑）。
  - 小图先用 AI 放大看效果：[upscayl](https://github.com/upscayl/upscayl)（54k★）或
    [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)（38k★，有动漫模型）。**最终图还是要原生渲染。**
  - 需要大量渲染时，可以按小时租有显卡的云电脑（要先问用户，因为要花钱）。
- **Godot 在没有显卡的电脑上**：用 **Compatibility 渲染器**（OpenGL，官方文档说它支持的硬件范围最广），光影在 Blender 烘焙好，Godot 只显示 → 核显也跑得动（Phase 6b 第一步要实测帧数）。Godot 自己的光照烘焙（LightmapGI）需要支持 Vulkan/D3D12/Metal 的硬件才能烘焙，所以**我们在 Blender 里烘焙**。
- 详细的速度测试、加速设置、晚上排队渲染的脚本：`anime-tokyo/guides/03_CPU_RENDERING.md`。
- **Claude 额度少**：Claude 只做计划、分派、检查、沟通。重活交给 Gemini。
- **仓库是公开的**：不要提交别人的素材、参考图、下载的视频、API key。

---

## 6. 技术路线

### 6.1 为什么用 Blender（用户的决定）
Blender 的光影（Cycles 的光线追踪：真实的投影、反弹光、发光）就是参考图那种质感的来源。
所有参考作品都是 Blender 做的。我们继续用 Blender 5.x。

### 6.2 画风怎么做（Phase 1 研究后再细化）
按参考图的「**Simple Box, Strong Light, Warm Tone**」，加上 YouTube 教程的做法：
1. **模型**：简单的形状，但边缘要有**倒角**（Bevel），才接得住高光。近处的东西精致，远处的简单。
2. **材质**：底色加**手绘、水彩纹理**（贴图或程序纹理），让墙面、地面看起来像画的；颜色饱和但干净。
   参考：[ANIME STYLE GROUND TEXTURE](https://www.youtube.com/watch?v=XV-KXLSeGzs)。
3. **灯光**：一个很强的暖色太阳（低角度、影子锐利）；天空光偏蓝紫，所以阴影是蓝紫色的，**而且要深**。
   可以加一点体积雾，做出光柱。
4. **天空**：用**手绘的天空图片**（例如 AnimeHallway 的 `Background.jpeg` 那种），或者把真实 HDRI 处理成画的风格
   （[Comfee 教程](https://www.youtube.com/watch?v=rMm1cFl-Vic)），或者参考教程做风格化的云
   （[1](https://www.youtube.com/watch?v=m4aOZm6auxQ)、[2](https://www.youtube.com/watch?v=zlBI5joKuxc)）。
5. **后期**（合成器）：调色 → **很轻的** Kuwahara（或不用）→ 柔光（Glare / Bloom）→ 光束和光点叠加 → 胶片颗粒 → 暗角 → 细描边（只在轮廓）。
6. **高清**：1920×1080 以上，必要时先渲染 2 倍大再缩小（`--ss 2`）。
7. 《天气之子》特有的效果：雨、积水倒影、云缝里透下来的阳光、巨大的积雨云、雨后天晴的强烈对比。

**详细的起点数值**（太阳角度、强度、颜色、Angle、World 颜色、Cycles 设置、材质节点结构、合成器每个节点的数值、常见问题对照表）都在
`anime-tokyo/guides/02_LOOK_GUIDE.md`。Phase 1 研究后由 gemini-A 更新，Phase 2 用户确认后变成 `blender/anime_look.py`（画风套件）。

### 6.3 真实的东京怎么进 Blender（Phase 3）
- **PLATEAU**（日本政府的 3D 城市模型，东京 23 区每一栋建筑都有）：
  - 官方有 **Blender 导入教程**：[TOPIC 8-1](https://www.mlit.go.jp/plateau/learning/tpc08-1/)、[TOPIC 8-2](https://www.mlit.go.jp/plateau/learning/tpc08-2/)。
  - ⚠️ 东京的 OBJ 用 EPSG:6677（平面直角坐标系第 IX 系），叠其他数据前要统一坐标。
- **OpenStreetMap**：道路、铁路、公园，还有**店铺的名字、类型、营业时间**。
  - Blender 插件：[BlenderGIS](https://github.com/domlysz/BlenderGIS)（9.8k★，GPL-3.0），可以导入 OSM、地形和航拍图；
    或 [Blosm](https://github.com/vvoovv/blosm)（2.2k★）。
  - 店铺资料用 `anime-tokyo/scripts/overpass/shinjuku_shops.overpassql` 下载。
- **国土地理院**：5 米精度的地形和航拍照片（核对用）。
- 数据的细节、下载地址和版权要求见 `anime-tokyo/DATA_SOURCES.md`。
- **做法**：
  1. 用 PLATEAU 的建筑**形状和位置**（真实）；
  2. 外观换成我们自己的动漫材质（按建筑用途：住宅、商店、办公……）；
  3. 近处的街道用我们的物件库（`tokyo_props.py`）补上电线杆、招牌、盆栽、自动贩卖机；
  4. 地标（车站、神社等）单独精细建模。
- **范围**：「每一栋建筑」用 PLATEAU 做得到。「每一个细节」只能用规则生成，近处的再手工加强。
  **一次只做一区，先做新宿**（《天气之子》的主要舞台）。
- **从哪一块开始**：PLATEAU 按 1km 网格（3 次メッシュ，8 位数字）分文件。`python anime-tokyo/scripts/meshcode.py 35.6896 139.7006`
  算出新宿站在 **53394526**（站在网格西边边缘；西新宿高楼在 53394525，歌舞伎町在 53394536）。先做 53394526，再做周围 3×3。
- **转换工具**：首选 **PLATEAU GIS Converter**（官方发布、MIERUNE 开发，CityGML → glTF / OBJ 等）；
  备用 Blender 插件 Plateau-Blender-Importer、blender-citygml-importer-exporter（星数少，只当备用）。
- **坐标**：EPSG:6677（JGD2011 平面直角第 IX 系，米）。坐标数字很大 → 一定要把局部原点移到新宿站东口（`anime-tokyo/data/origin.json`）。
- 详细步骤（下载、转换、对齐、属性、材质分配、道路、招牌、地标）：`anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md`。

### 6.4 互动（网站或游戏）怎么做（Phase 6，画面通过以后才做）
没有显卡的电脑跑不动「即时计算光影的高画质城市」，所以原则是：**光影在 Blender 里算好，互动层只负责显示和走路。** 分两步：

**6a · 360° 全景漫步网站（先做，最便宜，画质 100% 是 Blender）**
- 在街上每隔 5～8 米，用 Blender（Cycles 全景相机，等距柱状投影，4096×2048）渲染一张 360° 全景图，每个时间、季节各一套；
- 用 [Pannellum](https://github.com/mpetroff/pannellum)（4.9k★，MIT）做成网页，像 Google 街景那样一点一点往前走；
- 店铺门口点一下就进入店内的全景；角落按钮切换早上 / 下午 / 黄昏 / 夜晚；
- 任何电脑和手机都打得开。详细：`anime-tokyo/guides/07_TOUR_360.md`。

**6b · Godot 自由走动版（游戏 + 网页）**
- 用户问「用 Godot 可以吗」→ **可以，而且很适合**：[godotengine/godot](https://github.com/godotengine/godot)（122k★，MIT，免费）。
- 做法：
  1. **Blender**：每个街区（100m × 100m）做第二套 UV → 用 Cycles **烘焙光照图**（每个时间一套：早上、下午、黄昏、夜晚；加夜晚发光图、积雪遮罩）→ 放简单的碰撞盒（名字加 `-colonly`）→ 导出 **.glb**（glTF）。
  2. **Godot 4.8**（2026-12 最新稳定版）+ **Compatibility 渲染器**（OpenGL，支持旧电脑和核显；**网页导出只能用这个**）。
  3. 材质用自定义 shader：「手绘贴图 × 烘焙光照」，unshaded（Godot 不重新打光，画面最接近 Blender）。
  4. 第一人称走路（CharacterBody3D，键盘鼠标；手机用虚拟摇杆）；店门用 Area3D，按 E 进店（换到店内场景）。
  5. 切换时间、季节、天气：换光照图（可以渐变）、换天空全景图、开关雨雪粒子（CPUParticles3D）、调湿度和积雪。
  6. 后期：Environment 的 Glow、雾、调色（Compatibility 都支持）+ 全屏 shader 做颗粒和暗角（Compatibility 不支持 CompositorEffects，但支持全屏 quad）。
  7. 导出：**网页版**（单线程导出，Godot 4.3 起支持，不需要特殊服务器设置，可以放 GitHub Pages）+ Windows / Mac 桌面版。
- 注意：**只用 GDScript**（官方文档：Godot 4 的 C# 项目不能导出网页）；Godot 自己的 LightmapGI 烘焙需要 Vulkan 级别的显卡，所以在 Blender 烘焙。
- 详细（核对过官方文档的事实表、Blender 烘焙设置、项目结构、shader 和 GDScript 起点代码、性能目标、发布步骤）：`anime-tokyo/guides/05_GODOT_PIPELINE.md`。

**为什么不用别的**：Unity 需要较好的显卡、有收费条款；three.js（121k★）只做网页、没有编辑器，要全部手写——留作备选（`anime-tokyo/PRIOR_ART_WEB.md` 里的网页项目都是 three.js 做的，可以参考它们的做法）。

### 6.5 店铺里面（Phase 5）
- **没有任何公开资料记录每家店里面卖什么、怎么摆。** 能拿到的是 OSM 的店名、类型（便利店、拉面、书店……）、营业时间、楼层。
- 做法：每一种店做一套「室内模板」（便利店：货架、冷柜、收银台、咖啡机、杂志架……），按真实店铺的类型和店名生成。
  有名的店，用户可以自己拍照当参考。**不要爬 Google 地图、街景、食べログ**（违反它们的使用条款）。
- 新宿站、东京站的通道和楼层：国土交通省有公开的**室内地图**（见 `DATA_SOURCES.md` A5）。
- 先做两种模板：**便利店**（杂志架靠窗、整面饮料冷柜、冷白灯光）和**拉面店**（食券机、吧台、开放厨房、暖黄灯光、蒸气）。
- 营业时间（OSM `opening_hours`）可以用在 Godot 里：晚上关门的店灯暗、铁卷门拉下。
- 详细布局、尺寸、灯光、模板选择规则、`shops.json` 格式：`anime-tokyo/guides/06_INTERIORS.md`。

### 6.6 时间、季节、天气（Phase 4）
- 时间：早上、中午、下午、黄昏、夜晚（`blender/tokyo_alley.py` 的 `PRESETS` 已有太阳角度、颜色、调色可以沿用）。
- 季节：
  - 春：樱花，新宿御苑；
  - 夏：《天气之子》的雨季，积雨云；
  - 秋：银杏和红叶，明治神宫外苑的银杏大道就在新宿旁边；
  - 冬：下雪（电影里也有夏天下雪的场景）。
- 天气：晴、多云、雨（湿地面倒影、雨丝、水花）、雪（积雪）、雨后天晴（《天气之子》最经典）。
- 加一个「**蓝调时刻**」（日落后 20 分钟，天空深蓝紫、灯光和天空一样亮）——最有新海诚味道。
- 太阳方位用真实的经纬度和日期计算（夏天日落在西北、冬天在西南）。
- 不做全部 80 种组合，Phase 4 先做 8 种代表组合拼成对照表给用户选。
- 每种时间的太阳参数、每个季节的植物和地面、雨雪的做法：`anime-tokyo/guides/08_TIME_SEASON_WEATHER.md`。

---

## 7. 学习资源（Gemini-A 在 Phase 1 要逐一看完、做笔记）

### 7.1 YouTube：Blender anime background（⭐ 最重要）
Claude 在云端打不开 YouTube，以下是搜索到的，**还没看过、没验证**。Gemini 要一个个看，按「跟参考图有多像」打分，
写进 `anime-tokyo/research/YOUTUBE_NOTES.md`：每个视频的步骤、节点设置、灯光参数、时间戳。

| # | 视频 | 重点 |
|---|---|---|
| 1 | [Anime Environment Breakdown – Makoto Shinkai's Style（CGDASH）](https://www.youtube.com/watch?v=Cd2hTZNP4Qg) | 新海诚风格场景的完整拆解（用户给过 CG DASH 的素材） |
| 2 | [Anime Room Breakdown – Makoto Shinkai's Style（CGDASH）](https://www.youtube.com/watch?v=8VLbtFDZOuo) | 室内（店铺内部可以参考） |
| 3 | [Making the Makoto Shinkai Anime Style in Blender](https://www.youtube.com/watch?v=Tdk9NLv-gdA) | 新海诚风格的要素分析 |
| 4 | [Master Anime Style Like in Kimi No Nawa Movie](https://m.youtube.com/watch?v=vp3KnXxHwBc) | 《你的名字》风格的城市：程序化材质、动态光 |
| 5 | [How To Make Your 3D Render Look Like An Anime](https://m.youtube.com/watch?v=QKgbiSWWhhE) | 用 EEVEE 把 3D 渲染变成动漫画面 |
| 6 | [Simple Blender 3D settings to render anime style background art](https://www.youtube.com/watch?v=tbWBIT28Zts) | 灯光、材质设置，画天空和云，后期 paint-over |
| 7 | [Simple Blender settings… anime style interior scene](https://www.youtube.com/watch?v=-31HNc1zD5E) | 室内版 |
| 8 | [Anime Style Background Shading and Lighting in Blender 4.5](https://www.youtube.com/watch?v=a6S24nq3Xdc) | 着色和打光 |
| 9 | [The ABSOLUTE BEST Way to Create 3D Anime Backgrounds in Blender](https://www.youtube.com/watch?v=hM_uhazFOl0) | 相机投影（camera projection） |
| 10 | [Anime environment in Blender Tutorial (Part 1)](https://www.youtube.com/watch?v=d1TSesjGHpw) | 从白模到完成的系列教程 |
| 11 | [Turning Photo Realistic HDRIs Into Anime Style Skies（Comfee）](https://www.youtube.com/watch?v=rMm1cFl-Vic) | 动漫天空 |
| 12 | [Anime style clouds and starry night sky](https://www.youtube.com/watch?v=m4aOZm6auxQ) | 云和星空（附《你的名字》风格的工程文件） |
| 13 | [Make Stylized Animated Clouds in Blender](https://www.youtube.com/watch?v=zlBI5joKuxc) | 新海诚风格的云 |
| 14 | [ANIME STYLE GROUND TEXTURE IN BLENDER](https://www.youtube.com/watch?v=XV-KXLSeGzs) | 手绘感的地面材质 |
| 15 | [Creating an Anime Background with Blender & Procreate](https://www.youtube.com/watch?v=0Qp1wPuaayo) | 3D 加手绘修饰 |
| 16 | [How Anime Studios Use Blender: The Full Production Workflow](https://www.youtube.com/watch?v=Vhyj1u8QFio) | 动画公司怎么用 Blender |
| 17 | [播放列表：How to make Anime in Blender](https://www.youtube.com/playlist?list=PLJOtFYnswCDSKJ-bCs3De26_XzZbC2xtm) | 系列 |

另外要在 YouTube 搜这些频道或关键词，补充进笔记：**Mix 3D Design**（信箱参考图的作者）、**CG DASH**、**YisenCinema**、
**mclelun**、**Lightning Boy Studio**、`blender anime background`、`blender shinkai`、`blender anime rain`、`blender anime city`。

**Gemini 怎么「看」YouTube：**
- (a) 在 Gemini 网页版或 App（gemini.google.com）直接贴视频链接，请它按时间戳列出每一步的 Blender 操作和参数。
- (b) 在命令行用 [yt-dlp](https://github.com/yt-dlp/yt-dlp)（215k★）只下载字幕：
  `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*,ja.*,zh.*" <链接>`；
  需要画面时下载 720p，用 `ffmpeg -vf fps=1/10` 抽帧给模型看。
- 下载的视频和字幕**只做个人学习，不要提交到仓库**。

### 7.2 文章
- [Using Kuwahara filter for anime style look in Blender](https://80.lv/articles/using-kuwahara-filter-for-anime-style-look-in-blender)（80.lv）
- [Anime style clouds in Blender: step by step](https://80.lv/articles/anime-style-clouds-in-blender-step-by-step-tutorial)（80.lv：云的关键在**形状**，不只在材质）
- [How to build an anime toon shader with Blender 5.3's lighting nodes](https://80.lv/articles/how-to-build-an-anime-toon-shader-with-blender-5-3-s-lighting-nodes)（80.lv，EEVEE 的新光照节点）
- [Creating anime backgrounds in Blender using projection mapping](https://blendernation.com/2024/10/11/creating-anime-backgrounds-in-blender-using-projection-mapping)（BlenderNation）
- [The Garden of Words scenes remade in Blender](https://80.lv/articles/the-garden-of-words-scenes-remade-in-blender)（用 Blender 重现《言叶之庭》）
- [mclelun: anime background 3D render](https://www.deviantart.com/mclelun/art/anime-background-3d-render-490725803)
- 《天气之子》的美术访谈（CGWORLD）：[1](https://cgworld.jp/interview/201909-tenkinoko01.html)、[2](https://cgworld.jp/interview/201910-tenkinoko02.html)、[3](https://cgworld.jp/interview/201910-tenkinoko03.html)
  - 美术监督是滝口比呂志；废弃大楼、公寓等场景先用 3D 做；
  - 雨的画法很多样，透明伞上的水滴颜色会反映背景的颜色。

### 7.3 GitHub（只列星数多、很多人推荐的）

**让 AI 操作 Blender：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 38,696 | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)（原名 blender-mcp） | 让 Claude 或 Gemini **直接控制你电脑上开着的 Blender**（看画面、改场景、截图）。最多人用 |
| 7,323 | [arjun988/blender-skills](https://github.com/arjun988/blender-skills)（MIT） | 94 个 Blender 技能，给 Claude Code、Codex 等用（需要上面的 MCP） |
| 5,822 | [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills)（MIT） | Blender 5.2、5.3 的技能包，**可以在后台跑，不用开界面**；有构图、合成调色、检查渲染结果的技能；支持 Gemini CLI |
| 7,952 | [agmmnn/awesome-blender](https://github.com/agmmnn/awesome-blender)（CC0） | Blender 插件、AI 工具、教程的大清单：找插件先查这里 |
| 207,598 | [anthropics/skills](https://github.com/anthropics/skills) | Anthropic 官方的 Agent Skills |
| 109,932 | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli)（Apache-2.0） | Gemini 的命令行工具（T3 Code 里是 Antigravity） |
| 81,559 | [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | Claude 技能清单 |
| 59,953 | [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Claude Code 资源清单 |

**真实地图进 Blender：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 9,852 | [domlysz/BlenderGIS](https://github.com/domlysz/BlenderGIS)（GPL-3.0） | 在 Blender 里导入 OpenStreetMap、地形、航拍图、Shapefile；PLATEAU 官方教程也用它 |
| 2,214 | [vvoovv/blosm](https://github.com/vvoovv/blosm) | 一键导入 OSM 建筑、地形（进阶功能要付费） |

**画质、贴图、动漫化：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 23,471 | [blender/blender](https://github.com/blender/blender) | Blender 本体 |
| 8,299 | [carson-katri/dream-textures](https://github.com/carson-katri/dream-textures) | Blender 里的 Stable Diffusion：生成手绘贴图、天空图。**没有显卡会很慢**，可以在别的机器上生成好再拿来用 |
| 54,270 | [upscayl/upscayl](https://github.com/upscayl/upscayl)（AGPL-3.0） | AI 放大图片（有图形界面） |
| 38,114 | [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)（BSD-3） | AI 放大，有**动漫专用模型** |
| 5,376 | [TachibanaYoshino/AnimeGANv2](https://github.com/TachibanaYoshino/AnimeGANv2) | 把照片变成动漫风，**有新海诚风格的模型**。可以试着处理渲染图，但它会改变画面，只当实验 |
| 4,010 | [SystemErrorWang/White-box-Cartoonization](https://github.com/SystemErrorWang/White-box-Cartoonization) | 另一种照片转卡通（CVPR 2020） |
| 1,523 | [dillongoostudios/goo-engine](https://github.com/dillongoostudios/goo-engine) | 专门做动漫渲染的 Blender 改版（EEVEE 加 NPR 功能）。**需要显卡** |
| 1,159 | [bnpr/Malt](https://github.com/bnpr/Malt) | 非写实（NPR）渲染框架。**需要显卡** |

**网站（Phase 6）：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 121,031 | [mrdoob/three.js](https://github.com/mrdoob/three.js)（MIT） | 网页 3D 引擎 |
| 4,943 | [mpetroff/pannellum](https://github.com/mpetroff/pannellum)（MIT） | 网页 360° 全景浏览器（「全景漫步」用） |
| 1,713 | [KhronosGroup/glTF-Blender-IO](https://github.com/KhronosGroup/glTF-Blender-IO)（Apache-2.0） | Blender 导出 glTF（给 Godot 和网页用；Blender 内置） |

**游戏引擎（Phase 6b）：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 122,050 | [godotengine/godot](https://github.com/godotengine/godot)（MIT） | **Phase 6b 的游戏引擎**。4.8 稳定版；Compatibility 渲染器支持核显和网页导出 |
| — | [godotengine/godot-docs](https://github.com/godotengine/godot-docs) | 官方文档原文（docs.godotengine.org 打不开时，可以在这里读 .rst 原文） |

**给 AI（Claude / Gemini）用的 Godot skill 和 MCP（Phase 6b 装，2026-12-13 查的星数）：**

| 星数 | 项目 | 是什么 | 我们用不用 |
|---|---|---|---|
| 14,987 | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)（Apache-2.0） | 79 个游戏开发 skill + 自动挑 skill 的 router；**Godot 有 16 个**（GDScript、场景、物理、UI、shader、3D、资源加载、音频、**导出**、无界面测试……），按官方文档写、对 Godot 4.7.2 测过；支持 Claude Code、Gemini CLI、**Antigravity** | ✅ **装**：只装 `router` + `godot` 两包（全部装会让 skill 清单太长） |
| 7,675 | [htdt/godogen](https://github.com/htdt/godogen)（MIT） | 给 Claude Code、Codex、**Antigravity** 的 skill：`engine-guide`（Godot 项目结构、**无界面截图和录像**、没有报错的坑）和 `asset-gen` | ✅ 装 `engine-guide`；❌ `asset-gen` 不用（要付费 API key 或 NVIDIA 显卡） |
| 7,038 | [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp)（MIT） | MCP：让 AI 打开 Godot 编辑器、**运行游戏、读错误输出**、建场景、加节点 | ✅ **装**：AI 写完代码可以自己跑、自己看报错 |
| 4,080 | [hi-godot/godot-ai](https://github.com/hi-godot/godot-ai)（MIT） | MCP：连接**开着的 Godot 编辑器**，46 个工具 / 120+ 操作（场景、节点、脚本、材质、粒子、相机、环境、UI）；一键配置 26 种客户端，包括 Claude Code、**Antigravity**、Gemini CLI；要 Godot 4.7+ | ✅ 装（我们用 4.8）；和上一个二选一也可以，先试这个 |
| 11,096 | [Calinou/awesome-godot](https://github.com/Calinou/awesome-godot)（CC-BY-4.0） | Godot 免费插件、脚本大清单 | 📖 找插件先查这里 |
| 43,088 | [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)（MIT） | 星最多，但它是「从零做一个**网页小游戏**」的整套模板；自己写着 Godot 路线「还没被验证」 | ❌ 不用：跟我们的流程（Blender 烘焙 + Godot）不合，会跑歪 |

安装方法、安全注意事项：`anime-tokyo/guides/05_GODOT_PIPELINE.md` §11。

**PLATEAU 专用工具（星数不多，但是官方或专门做这件事的，没有高星的替代）：**

| 星数 | 项目 | 用途 |
|---|---|---|
| 108 | [MIERUNE/plateau-gis-converter](https://github.com/MIERUNE/plateau-gis-converter)（官方版在 Project-PLATEAU 组织发布） | **首选**：PLATEAU CityGML → glTF / OBJ / GeoPackage……，有图形界面和命令行 |
| 30 | [nneri-hin/Plateau-Blender-Importer](https://github.com/nneri-hin/Plateau-Blender-Importer) | Blender 插件，按网格编号或经纬度导入（备用，要先确认支持 Blender 5.3） |
| 29 | [virtualcitySYSTEMS/blender-citygml-importer-exporter](https://github.com/virtualcitySYSTEMS/blender-citygml-importer-exporter) | 通用 CityGML 2.0/3.0 导入导出（备用） |
| 56 | [Project-PLATEAU/Data-Conversion-Manual-for-3D-City-Model](https://github.com/Project-PLATEAU/Data-Conversion-Manual-for-3D-City-Model) | 官方：用 FME 把 CityGML 转 FBX/OBJ（FME 要付费，只参考） |

> 星数不多、但**跟我们做的事一模一样**的项目（真实东京的网页版、真实城市的动漫版）放在 `anime-tokyo/PRIOR_ART_WEB.md`，只在 Phase 6 参考。

---

## 8. 分工：Claude 指挥，3 个 Gemini 执行

> 完整版（装哪些软件、Windows/Mac 的坑、派任务的话术模板、交付报告格式、验收清单、给用户报告的格式、额度管理）：
> `anime-tokyo/guides/01_T3_ORCHESTRATION.md`。每个阶段的任务卡：`anime-tokyo/tasks/`。

### 8.1 在 T3 Code 里设置（用户到家后做一次）
1. 安装 T3 Code（[说明](https://github.com/pingdotgg/t3code)），登录 Claude Code（`claude auth login`）。
2. **Settings → Providers → Antigravity**（Google 的 agent，用 Gemini 模型）→ 用第 1 个 Google 账号登录。
3. 在同一页 **Add provider instance**，再加两个 Antigravity 实例，分别用第 2、第 3 个 Google 账号登录。
   T3 Code 支持「Multiple instances: separate accounts」。
4. 三个实例分别命名 **gemini-A / gemini-B / gemini-C**。
5. 装 Blender 5.x（我们用的是 5.3.1），确认命令行 `blender --version` 能用（Windows 可能要写完整路径）。
6. （可选）装 [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)，让 Gemini 能直接操作开着的 Blender、看截图。

### 8.2 角色
- **Claude（总指挥，额度少）**：读计划，拆任务，用 `delegate_task` 派给 gemini-A/B/C（每个任务一个独立 worktree），
  检查结果（看渲染图、看改动），合并，跟用户沟通（中文）。**自己不做重的工作。**
- **gemini-A（研究）**：看 YouTube 教程、读文章和 GitHub，写笔记，整理成「做法说明」。
- **gemini-B（画面）**：在 Blender 里做画风，包括材质、灯光、天空、后期合成，以及「一张满意的图」。
- **gemini-C（东京）**：数据，包括 PLATEAU、OpenStreetMap 下载和导入 Blender、建筑和街道、物件库、店铺资料；Phase 6 的网站和 Godot 项目。
- 某个 Gemini 额度用完：Claude 把它的任务卡转给另一个，任务卡不用改。

### 8.3 每个任务的规则（写给 Gemini）
1. 先读 `PLAN.md` §1、§2、§3，再读自己的任务卡。
2. 只改任务卡写的文件；新文件放在任务卡指定的位置。
3. 每完成一步，渲染一张图放在 `anime-tokyo/renders/`（小图 960×540，最终图 1920×1080），并写一段说明：做了什么、跟参考图比还差什么。
4. 不要提交：参考图、别人的素材、下载的视频、原始数据（`data/raw/`）、API key。
5. 不确定方向时停下来问 Claude，不要自己发挥。
6. 交付时附上：改了哪些文件、怎么重现（命令）、渲染图路径、已知问题。

### 8.4 Claude 的检查循环
派任务 → Gemini 交付 → Claude 对照 §2 和 §10 检查清单 → 不合格就退回（写清楚哪里不对）→
合格就**把图发给用户** → 用户同意才合并和进下一步。用户说不对，先修方向，不加新东西。

---

## 9. 阶段计划

### Phase 0 · 准备（Claude 自己做，半小时到一小时）· 任务卡 `tasks/P0_setup.md`
- 查电脑配置：操作系统、CPU、内存、有没有核显（Windows：`dxdiag` 或任务管理器；Mac：关于本机）。
- 装 Blender 5.x，跑一次 `blender -b -P blender/tokyo_alley.py -- --preview --render test.png`，**记下用了多少时间**。
- 试 EEVEE 能不能跑：同一个场景加 `--eevee`。
- 设好 3 个 Gemini 实例（§8.1），把参考文件放进 `anime-tokyo/references/private/`。
- **交付**：一段配置报告，加上测试图和渲染时间，告诉用户。

### Phase 1 · 研究，三个 Gemini 同时做（1～2 天）· 任务卡 `tasks/P1A_*.md`、`P1B_*.md`、`P1C_*.md`
- **gemini-A**：看完 §7.1 的视频，加上搜索到的其他视频。产出：
  - `anime-tokyo/research/YOUTUBE_NOTES.md`：每个视频一节，写步骤、参数、时间戳、跟参考图的相似度 1～5 分；
  - `anime-tokyo/research/LOOK_RECIPE.md`：综合成**一份做法说明**，包括灯光、材质、天空、后期，以及哪些必须用 EEVEE（要显卡）、哪些 Cycles 也能做。
- **gemini-B**：打开 AnimeHallway.blend（Python 用 `use_scripts=False` 打开，不要执行里面的脚本），
  把它的灯光、材质、合成节点**逐个记录**，写进 `anime-tokyo/research/ANIMEHALLWAY_BREAKDOWN.md`；
  然后在 Cycles 里重现「橘色信箱」那种光：一个简单的盒子、一面墙、一道强光，渲染出来跟参考图并排比较。
- **gemini-C**：
  - 照 PLATEAU 官方 Blender 教程（TOPIC 8），下载新宿的**一个**网格（约 1 公里见方）的建筑，导入 Blender，截图；
  - 用 Overpass 查询下载新宿的店铺资料，整理成 `anime-tokyo/data/shinjuku_shops_summary.md`：多少家、什么类型、前 50 个店名。
- **验收**：三份笔记，加上信箱对比图和新宿白模截图，发给用户看。

### Phase 2 · 一张图做到满意（⭐ 最重要，不过关不往下走）· 任务卡 `tasks/P2_hero_shot.md`
- 选一个**真实的东京角落**，由用户决定。建议：
  - 新宿附近的平交道（用户喜欢电车，也是《天气之子》的地点之一）；
  - 思い出横丁的小巷；
  - 代々木站西口的街道。
- 用 Phase 1 的做法说明：近一点的镜头，主体清楚，一道强光，手绘材质，画的天空，柔光，光束，胶片颗粒。
- 先 960×540 看构图，再出 **1920×1080 的最终图**。
- 每一版都跟参考图**并排**放在一张对比图里给用户看。
- **验收：用户说「对，就是这个感觉」。** 然后把灯光、材质、合成整理成可以重复使用的「画风套件」
  （`blender/anime_look.py` 或一个 `.blend` 资源库）。

### Phase 3 · 真实的新宿进 Blender · 任务卡 `tasks/P3_shinjuku_streets.md`
- PLATEAU 新宿（先一个网格，再 3×3）→ 建筑套上画风套件的材质（按用途：住宅、商店、办公）→ 近处的街道用物件库补细节 → 店铺用 OSM 的名字做招牌（只有文字）。
- 地标：新宿站、歌舞伎町一番街的门、新宿大ガード等，单独精细建模。
- **验收**：在新宿真实的 5 个街角各渲染一张 1920×1080，跟地图和航拍照片核对位置；用户同意。

### Phase 4 · 时间、季节、天气 · 任务卡 `tasks/P4_time_season_weather.md`
- 早上、下午、黄昏、夜晚 × 春、夏、秋、冬，加上雨、雪。先在 Phase 3 的一个街角做齐，再推广。
- **验收**：同一个街角的对照表（例如 4 个时间 × 4 个季节，加上雨、雪），用户同意。

### Phase 5 · 店铺室内 · 任务卡 `tasks/P5_interiors.md`
- 先做两种：便利店、拉面店（最有东京感）。按 OSM 的店铺类型自动选模板，店名用真的（只有文字，不用 logo）。
- **验收**：从街上走到门口，再到店里的三张图，用户同意。

### Phase 6 · 像游客一样走：网站和游戏（画面都通过以后才做）
- **6a · 360° 全景漫步网站**（任务卡 `tasks/P6A_tour_360.md`）：
  - 先做一段 50m 的街（8 个点），白天和夜晚，用户试走；满意后扩到整条街、4 个时间；
  - Pannellum 网页：往前走、转头、切换时间、进店；电脑和手机都能开。
- **6b · Godot 自由走动版**（任务卡 `tasks/P6B_godot_walk.md`）：
  - 6b-0 测试：P2 的那个街角烘焙光照 → Godot（Compatibility）→ **跟 Blender 渲染图并排比较** + 在用户电脑测帧数（目标 ≥ 30 fps）；
  - 6b-1 一条街 + 时间切换 → 6b-2 进店 → 6b-3 季节天气 → 6b-4 3×3 网格街区加载 → 6b-5 发布网页版和桌面版（公开前问用户）。
- **验收**：用户在自己的浏览器（电脑和手机）和电脑上打开就能走，说可以。

### Phase 7 · 扩大
- 新宿做完，再往外做：代々木 → 涩谷 → 东京站 → 秋叶原……每一区都重复 Phase 3～6。

---

## 10. 每张图的检查清单（Claude 验收用）

1. 跟参考图并排看：**光够不够强、够不够暖？影子边缘清不清楚？亮的地方有没有柔柔地发光？**
2. 阴影是**深的蓝紫色**（不是黑的，也不是被提亮变灰）？画面有没有立体感，有没有变扁？
3. 表面有没有手绘、水彩的质感？是不是靠滤镜糊出来的（不行）？
4. 天空漂不漂亮？云有没有形状和体积？
5. 够不够高清（1920×1080，锐利）？
6. 是不是**真实的东京**（跟地图对得上）？
7. 有没有前景框住画面？有没有生活感（盆栽、电线、自行车、招牌）？
8. 有没有浮在空中的东西、穿模、黑块？（以前出过「树浮在空中」的错）
9. 有没有照抄电影画面、真实品牌的 logo？

---

## 11. 风险和注意事项

- **渲染慢**：CPU 渲染一张 1080p 可能要 5～20 分钟。先小图，晚上批量出大图。
- **EEVEE 和 toon 着色**：很多教程用 EEVEE 的「Shader to RGB」做色阶，Cycles 不支持。Phase 1 要找出 Cycles 的替代做法，或确认用户的核显能跑 EEVEE。
- **数据量**：PLATEAU 东京的数据很大。一次只下载一个区、一个网格，不要提交原始数据。
- **版权**：
  - PLATEAU 要注明「出典：国土交通省 Project PLATEAU」；
  - OSM 要注明「© OpenStreetMap contributors」，由它衍生的店铺资料按 ODbL；
  - 国土地理院要注明出处；
  - 教程只学方法，不搬素材；
  - 参考图和购买的素材不能放进公开仓库。
- **跑歪的风险**：每个 Phase 结束都要用户看图确认。用户说「不是这个感觉」时，回到 Phase 2 修画风。
- **Godot 画面跟 Blender 不一样**：烘焙图的颜色空间、亮度超过 1 的部分、后期效果（Blender 合成器的东西不在烘焙图里）都可能造成差异 → 6b-0 先并排比较，调好再往下做。
- **Godot 网页版太大**：GitHub 单个文件上限 100MB → 街区分开加载、贴图压缩；首次加载目标 < 100MB。
- **PLATEAU 工具在 Blender 5.3 不能用**：转换工具首选独立程序（GIS Converter），不依赖 Blender 插件版本。
- **云端打不开的网站**：mlit.go.jp、geospatial.jp、overpass-api.de、docs.godotengine.org 在云端都连不上，所以 PLATEAU 官方教程（TOPIC 8）的内容**还没读过**，P1C 的第一步就是读它们并补进 `04_PLATEAU_TO_BLENDER.md`。

---

## 12. 附录：今天的研究来源

- 真实东京的网页版：[jeantimex/tokyo](https://github.com/jeantimex/tokyo)；真实城市的动漫版：[ss251/kesenmemento-v2](https://github.com/ss251/kesenmemento-v2)；
  动漫小镇：[Kenton-GMI/sakura-crossing](https://github.com/Kenton-GMI/sakura-crossing)、[sakuragaoka-station](https://github.com/Kenton-GMI/sakuragaoka-station)（星数不多，详见 `anime-tokyo/PRIOR_ART_WEB.md`）
- PLATEAU：[官网](https://www.mlit.go.jp/plateau/en/)、[Blender 教程 8-1](https://www.mlit.go.jp/plateau/learning/tpc08-1/)、[three.js 教程](https://www.mlit.go.jp/plateau/learning/tpc12-1/)
- BlenderGIS 的 OSM 导入：[wiki](https://github.com/domlysz/BlenderGIS/wiki/OSM-import)；Blosm：[文档](https://github.com/vvoovv/blosm/wiki/Documentation)
- 东京都点云（2024-10）：[新闻稿](https://www.metro.tokyo.lg.jp/information/press/2024/10/2024103126)
- 车站室内地图：[travelvoice](https://www.travelvoice.jp/20180913-117056)
- 《天气之子》地点：[rurubu](https://rurubu.jp/andmore/article/8333)、[tsunagujapan](https://www.tsunagujapan.com/zh-hans/tennkinoko-seitijunnrei/)、[Business Insider](https://www.businessinsider.jp/post-195692)
- T3 Code：[仓库](https://github.com/pingdotgg/t3code)（支持 Claude Code、Antigravity；可以加多个实例对应多个账号；`delegate_task` 可以把任务派给别的 agent）
- Godot 官方文档（从 [godot-docs](https://github.com/godotengine/godot-docs) 读的原文）：exporting_for_web、renderers、using_lightmap_gi、available_formats、node_type_customization；版本从 godotengine/godot 的 git tag 确认（4.8-stable）
- PLATEAU GIS Converter：[README](https://github.com/MIERUNE/plateau-gis-converter)、[手册](https://project-plateau.github.io/PLATEAU-GIS-Converter/)；Plateau-Blender-Importer：[README](https://github.com/nneri-hin/Plateau-Blender-Importer)
- Gemini CLI 无界面模式：[文档](https://geminicli.com/docs/cli/headless/)。注意：网页上提到免费版和 Google One 用户会改用 Antigravity CLI，以 T3 Code 里的 Antigravity 为准。

---

## 13. 文件地图（所有给 T3 用的文件）

```
PLAN.md                                  ← 总计划（本文件）
blender/
├── HANDOFF.md, README.md                ← Blender 项目说明、踩过的坑
├── tokyo_*.py, dev/render_shot.py       ← 现有场景脚本
└── previews/                            ← 旧预览图（用户喜欢 alley_*、crossing_*）
anime-tokyo/
├── guides/                              ← 说明书（怎么做）
│   ├── 01_T3_ORCHESTRATION.md           ← T3 设置、派任务、验收、报告格式
│   ├── 02_LOOK_GUIDE.md                 ← 画风：灯光、材质、天空、后期的数值
│   ├── 03_CPU_RENDERING.md              ← 没有显卡怎么渲染、排队脚本
│   ├── 04_PLATEAU_TO_BLENDER.md         ← 真实东京进 Blender
│   ├── 05_GODOT_PIPELINE.md             ← Godot 游戏和网页（核对过官方文档）
│   ├── 06_INTERIORS.md                  ← 店铺室内
│   ├── 07_TOUR_360.md                   ← 360° 全景漫步网站
│   └── 08_TIME_SEASON_WEATHER.md        ← 时间、季节、天气
├── tasks/                               ← 任务卡（派给 Gemini）
│   ├── README.md                        ← 一览表、卡的格式
│   ├── P0_setup.md … P6B_godot_walk.md
├── DATA_SOURCES.md                      ← 数据来源和版权
├── PRIOR_ART_WEB.md                     ← 网页版参考项目
├── scripts/
│   ├── meshcode.py                      ← 经纬度 ↔ PLATEAU 网格编号（已测试）
│   └── overpass/shinjuku_shops.overpassql
├── data/places/weathering_with_you.json
├── references/private/                  ← 参考图（不提交，.gitignore）
├── data/raw/                            ← 原始数据（不提交）
└── research/videos/                     ← 下载的视频、字幕（不提交）
```

---

## 14. 进度表（Claude 每次合并后更新）

| 阶段 | 状态 | 日期 | 备注 |
|---|---|---|---|
| 旧工作：小巷、平交道、5 个镜头 | ✅ 完成 | 12-13 之前 | 用户最喜欢平交道和小巷 |
| 旧工作：动画 | ⏹ 停止 | 12-13 | 用户不要视频 |
| 计划：PLAN.md + guides + tasks | ✅ 完成 | 12-13 | 云端写的，到家后开始执行 |
| P0 准备 | ⬜ 未开始 | | |
| P1A YouTube 研究 | ⬜ | | |
| P1B 信箱的光 | ⬜ | | |
| P1C PLATEAU 新宿 | ⬜ | | |
| P2 一张满意的图 ⭐ | ⬜ | | |
| P3 新宿 5 个街角 | ⬜ | | |
| P4 时间季节天气 | ⬜ | | |
| P5 店铺室内 | ⬜ | | |
| P6A 360° 网站 | ⬜ | | |
| P6B Godot | ⬜ | | |
