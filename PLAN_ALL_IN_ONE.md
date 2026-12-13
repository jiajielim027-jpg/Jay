# 动漫东京 · 全部计划合在一个文件（PLAN_ALL_IN_ONE.md）

> 这个文件由 `anime-tokyo/scripts/build_all_in_one.py` 自动合并生成，内容和仓库里的分开的文件完全一样。
> 文中提到的路径（例如 `anime-tokyo/guides/05_GODOT_PIPELINE.md`）就是下面某一节的标题，可以在目录里点过去。
> **给 T3 Code 里的 Claude 和 Gemini：先读第一节「PLAN.md」的 §0、§1、§2，再按任务卡做。**
> 修改时改分开的文件，然后重新运行脚本生成这一份。

## 目录

**总计划**

- [PLAN.md](#file-plan-md)

**说明书（怎么做）**

- [anime-tokyo/guides/01_T3_ORCHESTRATION.md](#file-anime-tokyo-guides-01-t3-orchestration-md)
- [anime-tokyo/guides/02_LOOK_GUIDE.md](#file-anime-tokyo-guides-02-look-guide-md)
- [anime-tokyo/guides/03_CPU_RENDERING.md](#file-anime-tokyo-guides-03-cpu-rendering-md)
- [anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md](#file-anime-tokyo-guides-04-plateau-to-blender-md)
- [anime-tokyo/guides/05_GODOT_PIPELINE.md](#file-anime-tokyo-guides-05-godot-pipeline-md)
- [anime-tokyo/guides/06_INTERIORS.md](#file-anime-tokyo-guides-06-interiors-md)
- [anime-tokyo/guides/07_TOUR_360.md](#file-anime-tokyo-guides-07-tour-360-md)
- [anime-tokyo/guides/08_TIME_SEASON_WEATHER.md](#file-anime-tokyo-guides-08-time-season-weather-md)

**任务卡（派给 Gemini）**

- [anime-tokyo/tasks/README.md](#file-anime-tokyo-tasks-readme-md)
- [anime-tokyo/tasks/P0_setup.md](#file-anime-tokyo-tasks-p0-setup-md)
- [anime-tokyo/tasks/P1A_research_youtube.md](#file-anime-tokyo-tasks-p1a-research-youtube-md)
- [anime-tokyo/tasks/P1B_mailbox_light.md](#file-anime-tokyo-tasks-p1b-mailbox-light-md)
- [anime-tokyo/tasks/P1C_plateau_shinjuku.md](#file-anime-tokyo-tasks-p1c-plateau-shinjuku-md)
- [anime-tokyo/tasks/P2_hero_shot.md](#file-anime-tokyo-tasks-p2-hero-shot-md)
- [anime-tokyo/tasks/P3_shinjuku_streets.md](#file-anime-tokyo-tasks-p3-shinjuku-streets-md)
- [anime-tokyo/tasks/P4_time_season_weather.md](#file-anime-tokyo-tasks-p4-time-season-weather-md)
- [anime-tokyo/tasks/P5_interiors.md](#file-anime-tokyo-tasks-p5-interiors-md)
- [anime-tokyo/tasks/P6A_tour_360.md](#file-anime-tokyo-tasks-p6a-tour-360-md)
- [anime-tokyo/tasks/P6B_godot_walk.md](#file-anime-tokyo-tasks-p6b-godot-walk-md)

**附录（资料）**

- [anime-tokyo/DATA_SOURCES.md](#file-anime-tokyo-data-sources-md)
- [anime-tokyo/PRIOR_ART_WEB.md](#file-anime-tokyo-prior-art-web-md)
- [blender/HANDOFF.md](#file-blender-handoff-md)
- [blender/README.md](#file-blender-readme-md)



---
---

<a id="file-plan-md"></a>

# 📄 文件：`PLAN.md`（总计划）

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



---
---

<a id="file-anime-tokyo-guides-01-t3-orchestration-md"></a>

# 📄 文件：`anime-tokyo/guides/01_T3_ORCHESTRATION.md`（说明书（怎么做））

# 01 · T3 Code 设置和指挥流程（Claude 指挥，3 个 Gemini 执行）

> 读者：用户（第一次设置）、T3 里的 Claude（每次派任务前）。
> 相关：`PLAN.md` §8，任务卡在 `anime-tokyo/tasks/`。

---

## 1. 一次性设置（用户到家后做，大约 30 分钟）

### 1.1 装软件
| 软件 | 版本 | 怎么确认装好了 |
|---|---|---|
| T3 Code | 最新版（[pingdotgg/t3code](https://github.com/pingdotgg/t3code)） | 能打开，左边能看到仓库 |
| Git | 任意新版 | 终端里 `git --version` |
| Blender | **5.3.x**（我们的脚本在 5.3.1 测过；5.2 大概也行，4.x 不保证） | `blender --version` |
| Python | Blender 自带，不用另外装 | — |
| Godot（Phase 6 才需要） | **4.8 stable**（标准版，不要 .NET 版，见 `05_GODOT_PIPELINE.md`） | 打开能看到 Project Manager |
| ffmpeg（可选） | 任意 | `ffmpeg -version`；只用来抽帧看教程 |
| yt-dlp（可选） | 任意 | `yt-dlp --version`；只用来下字幕 |

**Windows 注意**：
- Blender 装好后，命令行可能找不到 `blender`。两种办法：
  1. 每次写完整路径：`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`；
  2. 把这个文件夹加进系统 PATH（设置 → 系统 → 关于 → 高级系统设置 → 环境变量 → Path → 新增）。
- 路径里有空格时，整个路径要用双引号包起来。
- PowerShell 里续行用反引号 `` ` ``，不是 `\`。

**Mac 注意**：
- Blender 的命令行在 `/Applications/Blender.app/Contents/MacOS/Blender`。
- 可以加别名：`echo 'alias blender=/Applications/Blender.app/Contents/MacOS/Blender' >> ~/.zshrc`，然后重开终端。

### 1.2 把仓库拿下来
```
git clone https://github.com/jiajielim027-jpg/Jay.git
cd Jay
git checkout claude/nice-brahmagupta-4fhqcw
git checkout -b anime-tokyo/main        # 之后的工作都从这里分出去
```

### 1.3 接上 Claude 和 3 个 Gemini
1. T3 Code → 登录 Claude Code（终端跑 `claude auth login`，或在 T3 设置页按提示登录）。
2. **Settings → Providers → Antigravity**（Google 的 agent，用 Gemini 模型）→ 用**第 1 个** Google 账号登录。
3. 同一页 **Add provider instance** → 再加一个 Antigravity → 用**第 2 个** Google 账号登录。
4. 再加一个 → **第 3 个**账号。
5. 三个实例改名：**gemini-A**、**gemini-B**、**gemini-C**（名字要完全一样，Claude 派任务时会用这个名字）。
6. 每个实例开一个空白线程，问一句「你是谁，用的是什么模型」，确认三个都能回答，而且是不同的账号。

> ⚠️ T3 Code 的界面和菜单名称可能和这里写的不完全一样（它更新很快）。找不到时，以 T3 Code 仓库 README 为准。
> 核心功能是：**多个 provider 实例（不同账号）** + **delegate_task（把任务派给另一个 agent，在独立 worktree 里做）**。

### 1.4 （可选，推荐）让 AI 能看到 Blender 画面
- 装 [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)（38.7k★）：在 Blender 里装它的插件，再在 T3 / Claude / Gemini 里加这个 MCP 服务器。
- 好处：Gemini 可以直接看开着的 Blender 视窗截图、改场景，不用每次都写脚本再渲染。
- 坏处：要一直开着 Blender 界面；CPU 电脑会比较卡。**命令行渲染（`blender -b`）仍然是主要做法。**
- 另一个选择：[EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills)（5.8k★，MIT）可以在后台（无界面）跑，支持 Gemini CLI。

### 1.5 参考文件放好
把用户之前上传过的参考文件放进（这个文件夹在 .gitignore 里，**不会被提交**）：
```
anime-tokyo/references/private/
├── mailbox/Render_07_Edited_Finall_ish.png    # 橘色信箱（最重要）
├── mailbox/sketch_1.png
├── mailbox/sketch_2.png
├── animehallway/AnimeHallway.blend
├── animehallway/Background.jpeg               # 手绘雪天天空
├── animehallway/Compositing.psd
└── cgdash/                                     # 光束、粒子绿幕素材
```
放好后在终端跑 `git status`，**确认这些文件没有出现**（出现了就是 .gitignore 没生效，先停下来）。

---

## 2. 每个人的角色（再写清楚一次）

| 角色 | 做什么 | 不做什么 |
|---|---|---|
| **用户** | 看图、说「对」或「不对」、做方向决定（选哪个街角、要不要花钱租云电脑） | 不需要写代码 |
| **Claude（总指挥）** | 读 PLAN、拆任务、写任务卡、`delegate_task` 派任务、检查交付（看图、看 diff）、合并、用中文跟用户报告 | **不做重活**：不看长视频、不跑长渲染、不写大段代码（额度少） |
| **gemini-A（研究）** | YouTube 教程、文章、GitHub；写笔记和「做法说明」；以后也负责写文档 | 不改 Blender 场景代码 |
| **gemini-B（画面）** | Blender 里的灯光、材质、天空、合成；做出「一张满意的图」；整理画风套件 | 不碰数据下载 |
| **gemini-C（东京）** | PLATEAU / OSM 数据下载和导入、建筑材质分配、物件库、店铺资料；Phase 6 的 Godot | 不改画风参数（用 gemini-B 的套件） |

> 如果某个 Gemini 额度用完了，Claude 把它的任务卡转给另一个 Gemini，任务卡本身不用改。

---

## 3. 派任务的标准流程（Claude 每次都照做）

```
① 选任务卡（anime-tokyo/tasks/Pxx_*.md）
② 检查前置条件（卡上写的「开始前需要」都满足了吗）
③ delegate_task → 指定 gemini-X，worktree 分支名 = 卡上写的分支名
   派任务时贴的话（模板见 §4）
④ 等交付（Gemini 交「交付报告」，模板见 §5）
⑤ 验收（§6 清单 + PLAN.md §10 图片清单）
   ├─ 不合格 → 退回，写清楚：哪一项不合格、期望是什么、给一张对比图
   └─ 合格   → 把图发给用户（手机看得清楚：1920×1080 JPG + 一张并排对比图）
⑥ 用户说「可以」→ 合并进 anime-tokyo/main → 更新 PLAN.md §14 进度表
   用户说「不对」→ 先问清楚哪里不对，修方向，不加新东西
```

**同时派几个？** Phase 1 三个一起派（互相独立）。之后通常一次 1～2 个：gemini-B 做画面时，gemini-C 可以并行准备数据。

**合并冲突怎么避免？** 每张任务卡都写了「只能改这些文件」。两张卡改同一个文件时，不要同时派。

---

## 4. 派任务时贴给 Gemini 的话（模板）

```
你是 gemini-{A/B/C}，在 anime-tokyo 项目里负责 {研究/画面/东京}。
1. 先读：PLAN.md 的 §1、§2、§3、§10，然后读任务卡 anime-tokyo/tasks/{卡名}.md。
2. 只做任务卡写的事，只改任务卡允许改的文件。
3. 每做完一个步骤，渲染一张图（或截图）存到任务卡指定的路径，并在交付报告里写：做了什么、跟参考图比还差什么。
4. 不能提交：参考图、别人的素材、下载的视频或字幕、原始数据（anime-tokyo/data/raw/）、任何 API key。
5. 遇到任务卡没写到的方向问题（画风、要不要换做法），停下来问我（Claude），不要自己决定。
6. 完成后按 anime-tokyo/guides/01_T3_ORCHESTRATION.md §5 的格式交「交付报告」。
用中文写报告。
```

---

## 5. Gemini 的交付报告格式

```markdown
## 交付报告 · {任务卡编号} · gemini-{X}

### 做了什么（一句话）
...

### 改动的文件
- path/to/file.py：新增/修改了什么
- ...

### 怎么重现（命令，可以直接复制）
blender -b -P blender/xxx.py -- --day --res 1920x1080 --samples 64 --render anime-tokyo/renders/xxx.png

### 结果图
- anime-tokyo/renders/Pxx/01_xxx.jpg（960×540 预览）
- anime-tokyo/renders/Pxx/02_xxx.jpg（1920×1080 最终）
- anime-tokyo/renders/Pxx/compare_ref.jpg（和参考图并排）

### 渲染时间
- 960×540、32 采样：x 分 x 秒（CPU 型号：...）
- 1920×1080、128 采样：x 分 x 秒

### 跟参考图比，还差什么（诚实写）
1. ...
2. ...

### 已知问题 / 没做完的
- ...

### 需要 Claude 或用户决定的事
- ...
```

---

## 6. Claude 的验收清单（看交付报告时）

- [ ] 只改了任务卡允许的文件？（`git diff --stat anime-tokyo/main...{分支}`）
- [ ] 没有提交参考图、视频、原始数据、key？（看 diff 里有没有 .jpg/.png 以外的大文件；`renders/` 里的图是我们自己渲染的才可以）
- [ ] 命令能重现？（挑一条，用 `--preview` 跑一次，看是不是同一张图）
- [ ] 图片过了 `PLAN.md` §10 的清单？
- [ ] 报告里「还差什么」写得诚实？（只写优点、不写差距的，退回）
- [ ] 渲染时间合理？（1080p 超过 30 分钟的，要问为什么，看 `03_CPU_RENDERING.md`）

---

## 7. 给用户的报告格式（Claude 发给用户）

用户经常用手机看，所以：
- **先放图**，再写字；
- 每次最多 3～4 张图；
- 字很短：「这是 X。比上次多了 Y。还差 Z。你觉得这个光的感觉对吗？」
- 问题要具体，让用户容易回答（选 A 还是 B，而不是「你觉得怎么样」）。
- 永远用简体中文。

---

## 8. 额度管理

- Claude 额度少：**不要**让 Claude 读整个大文件、看长视频、跑长渲染。Claude 只读交付报告和图。
- Gemini 额度多但不是无限：一个任务卡卡住超过 2 次退回，Claude 要重新拆小任务，而不是让 Gemini 一直重试。
- 长渲染（1080p 批量）放到晚上，用 `03_CPU_RENDERING.md` 的排队脚本，**不需要任何 AI 在旁边**。



---
---

<a id="file-anime-tokyo-guides-02-look-guide-md"></a>

# 📄 文件：`anime-tokyo/guides/02_LOOK_GUIDE.md`（说明书（怎么做））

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



---
---

<a id="file-anime-tokyo-guides-03-cpu-rendering-md"></a>

# 📄 文件：`anime-tokyo/guides/03_CPU_RENDERING.md`（说明书（怎么做））

# 03 · 没有显卡怎么渲染：CPU 渲染指南

> 读者：Claude（Phase 0 测试）、gemini-B / gemini-C（每次渲染）。
> 用户的电脑**没有独立显卡，只有 CPU**。这份文件说明怎样在这个条件下又快又好。

---

## 1. Phase 0：先测出用户电脑的实际速度

### 1.1 查配置
- **Windows**：按 `Win + R` → 输入 `dxdiag` → 看「处理器」「内存」；「显示」页看显卡名称（Intel UHD / Iris Xe / AMD Radeon Graphics 都是**核显**）。
  或者任务管理器 → 性能。
- **Mac**：左上角苹果 → 关于本机。**如果是 M1/M2/M3/M4 芯片**，内置 GPU 很强，Cycles 可以用 Metal（Preferences → System → Cycles Render Devices → Metal），**会快好几倍**；EEVEE 也能用。
- 记下：操作系统、CPU 型号、核心数、内存、核显型号。

### 1.2 跑测试（在仓库根目录）
```
# Windows PowerShell（每行一条）
Measure-Command { blender -b -P blender/tokyo_alley.py -- --day --preview --render anime-tokyo/renders/P0/alley_preview.png }
Measure-Command { blender -b -P blender/tokyo_crossing.py -- --dusk --res 1920x1080 --samples 64 --render anime-tokyo/renders/P0/crossing_1080.png }

# Mac / Linux
time blender -b -P blender/tokyo_alley.py -- --day --preview --render anime-tokyo/renders/P0/alley_preview.png
time blender -b -P blender/tokyo_crossing.py -- --dusk --res 1920x1080 --samples 64 --render anime-tokyo/renders/P0/crossing_1080.png
```
再试 EEVEE（看核显跑不跑得动）：
```
blender -b -P blender/tokyo_alley.py -- --day --preview --eevee --render anime-tokyo/renders/P0/alley_eevee.png
```
- EEVEE 成功：比 Cycles 快很多，但 EEVEE 的阴影、反弹光不一样，**画面要跟 Cycles 版比较**。
- EEVEE 失败（报错、黑图、卡死超过 10 分钟）：记下错误，以后只用 Cycles。

### 1.3 记录到 `anime-tokyo/renders/P0/REPORT.md`
| 测试 | 分辨率 | 采样 | 引擎 | 时间 | 备注 |
|---|---|---|---|---|---|
| alley preview | 960×540 | 预设 | Cycles | | |
| crossing 1080 | 1920×1080 | 64 | Cycles | | |
| alley eevee | 960×540 | — | EEVEE | | 成功/失败 |

以后所有计划的时间估计都用这张表。

---

## 2. Cycles CPU 加速设置（全部试过、对画质影响小的）

| 设置 | 位置 | 建议 | 省多少 |
|---|---|---|---|
| Adaptive Sampling | Render → Sampling | 开，Noise Threshold 0.01～0.02 | 30～60% |
| Denoise | Render → Sampling → Denoise | OpenImageDenoise（CPU 可用） | 可以用一半采样 |
| 采样数 | 同上 | 预览 16～32；最终 64～128 | 线性 |
| Light Paths | Render → Light Paths | Total 8，Diffuse 4，Glossy 4，Transmission 8，Volume 0～2 | 10～30% |
| Caustics | 同上 | 两个都关 | 少量 |
| 体积 | — | 能不用就不用；光柱用合成器 Sun Beams | 体积很慢，可省 2～5 倍 |
| Persistent Data | Render → Performance | 开（批量渲染同一场景多个时间时有用） | 每张省几秒到几十秒 |
| Threads | Render → Performance | Auto（用全部核心）；晚上渲染时可以全开，白天用电脑时设成核心数 -2 | — |
| 细分、毛发、粒子 | — | 远处用低细节；植物用卡片而不是真的叶子 | 视场景 |
| Simplify | Render → Simplify | 预览时开，Max Subdivision 1，Texture Limit 1024 | 预览很快 |

**分辨率策略**：
1. 构图、光的方向：480×270 或 960×540，16 采样（几十秒到几分钟）。
2. 用户确认构图后：1920×1080，64～128 采样。
3. 用户说「这张要」：1920×1080 或 2560×1440，128～256 采样，存 **PNG**（不要 JPG 当最终图）。
4. `--ss 2`（先渲染 2 倍大再缩小）只在边缘锯齿明显时用，时间是 4 倍。

---

## 3. 晚上批量渲染（排队）

### 3.1 Windows：`anime-tokyo/scripts/render_queue.ps1`（Phase 0 时让 Gemini 照这个写）
```powershell
# 用法：右键「用 PowerShell 运行」，或在终端 .\anime-tokyo\scripts\render_queue.ps1
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$out = "anime-tokyo\renders\queue_$(Get-Date -Format yyyyMMdd)"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$jobs = @(
  @("blender\tokyo_crossing.py", "--day",  "crossing_day"),
  @("blender\tokyo_crossing.py", "--dusk", "crossing_dusk"),
  @("blender\tokyo_alley.py",    "--rain", "alley_rain")
)
foreach ($j in $jobs) {
  $t = Measure-Command {
    & $blender -b -P $j[0] -- $j[1] --res 1920x1080 --samples 128 --render "$out\$($j[2]).png" *>> "$out\log.txt"
  }
  "$($j[2]) : $([int]$t.TotalMinutes) min" | Tee-Object -Append "$out\times.txt"
}
```

### 3.2 Mac / Linux：`anime-tokyo/scripts/render_queue.sh`
```bash
#!/usr/bin/env bash
set -u
BLENDER=${BLENDER:-blender}
OUT="anime-tokyo/renders/queue_$(date +%Y%m%d)"
mkdir -p "$OUT"
while read -r script flag name; do
  [ -z "$script" ] && continue
  start=$(date +%s)
  "$BLENDER" -b -P "$script" -- "$flag" --res 1920x1080 --samples 128 --render "$OUT/$name.png" >>"$OUT/log.txt" 2>&1
  echo "$name : $(( ($(date +%s)-start)/60 )) min" | tee -a "$OUT/times.txt"
done <<'EOF'
blender/tokyo_crossing.py --day crossing_day
blender/tokyo_crossing.py --dusk crossing_dusk
blender/tokyo_alley.py --rain alley_rain
EOF
```
- 电脑设成**不睡眠**（Windows：电源设置；Mac：`caffeinate -i ./anime-tokyo/scripts/render_queue.sh`）。
- 笔记本要插电，放在通风的地方（CPU 满载会很热）。
- 早上看 `times.txt` 和图。

---

## 4. 预览放大（只用来看感觉，不是最终图）

- [upscayl](https://github.com/upscayl/upscayl)（54k★，有图形界面）或 [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)（38k★，有动漫模型 `realesrgan-x4plus-anime`）。
- 用途：把 960×540 预览放大 2 倍给用户在手机上看「大概感觉」。
- **最终交付的图一定是原生渲染。** AI 放大会改变细节、产生奇怪的纹理。
- 没有显卡时这两个工具也能跑（用 CPU 或核显的 Vulkan），只是慢一点。

---

## 5. 什么时候需要租云电脑（要先问用户，因为要花钱）

- Phase 6 需要渲染**大量**全景图（一条街 50 个点 × 4 个时间 × 4 季 = 800 张）时，CPU 可能要好几天。
- 选择：按小时租有 GPU 的云电脑（各大云厂商都有），装 Blender，跑同样的命令行脚本。
- **Claude 不能自己决定花钱。** 先给用户估算：张数 × 每张时间 = 总时间；租用每小时价格 × 时间 = 费用；再问。

---

## 6. 估算表（Phase 0 后填上实际数字）

| 工作 | 张数 | 每张时间（填） | 总时间 |
|---|---|---|---|
| Phase 2 迭代（预览） | 每天 20～40 | | |
| Phase 2 最终图 | 3～5 | | |
| Phase 3 五个街角 | 5 | | |
| Phase 4 对照表 | 4 时间 × 4 季 + 雨 + 雪 = 18 | | |
| Phase 6a 一条街的全景 | 30 点 × 4 时间 = 120（全景比普通图慢 1.5～3 倍） | | |



---
---

<a id="file-anime-tokyo-guides-04-plateau-to-blender-md"></a>

# 📄 文件：`anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md`（说明书（怎么做））

# 04 · 真实的东京怎么进 Blender（PLATEAU + OpenStreetMap）

> 读者：gemini-C（主要）、Claude（验收）。
> 相关：`anime-tokyo/DATA_SOURCES.md`（数据来源、版权）、`anime-tokyo/scripts/meshcode.py`（网格编号）、`02_LOOK_GUIDE.md`（材质）。
> ⚠️ 云端容器连不上 geospatial.jp、mlit.go.jp、overpass-api.de，所以**这份文件里的下载步骤都没有在云端实际跑过**。到家后第一次做时，把实际看到的画面、文件名、遇到的问题**补进这份文件**。

---

## 1. 我们要从数据里拿什么

| 要什么 | 从哪里来 | 精度 |
|---|---|---|
| 每栋建筑的**位置、平面形状、高度** | PLATEAU（LOD1 = 方块；LOD2 = 有屋顶形状） | 很准（政府测量） |
| 建筑**用途**（住宅、商业、办公……）、楼层数 | PLATEAU 属性 | 大部分有 |
| 道路、铁路、河流、公园 | OpenStreetMap；PLATEAU 也有道路（tran） | 准 |
| **店名、店的类型、营业时间** | OpenStreetMap（用 Overpass 查询） | 新宿很完整，但不是 100% |
| 地形高低 | 国土地理院 DEM（5m）；PLATEAU 地形（dem） | 准 |
| 核对用的航拍照片 | 国土地理院 | — |

**做不到的**：外墙真正的颜色和招牌（PLATEAU LOD2 有些有照片贴图，但我们要换成动漫材质）、店里面的摆设（见 `06_INTERIORS.md`）。

---

## 2. 选哪一块：网格编号（地域メッシュ）

PLATEAU 按「3 次网格」（约 1 公里见方，8 位数字）分文件。先算出要哪几个网格：

```
python anime-tokyo/scripts/meshcode.py 35.6896 139.7006
```
（输出已经在云端验证过）
```
3rd-level  : 53394526
position   : 0.75 up, 0.05 across     ← 新宿站在这个网格的西边边缘
3x3 (north at top):
   53394535  53394536  53394537       ← 53394536 有歌舞伎町
   53394525  53394526  53394527       ← 53394525 是西新宿高楼区
   53394515  53394516  53394517
```
- **第一步只做 1 个网格**：`53394526`（新宿站东侧、新宿三丁目一带）。
- 第二步：3×3（上面 9 个）。
- 新宿站横跨 `53394525` 和 `53394526`，做车站时两个都要。
- 其他地点：`meshcode.py` 加坐标就能算。《天气之子》的地点坐标在 `anime-tokyo/data/places/weathering_with_you.json`（大概的，用前核对）。

---

## 3. 下载 PLATEAU

### 3.1 去哪里下载
- **G空間情報センター**（geospatial.jp）→ 搜索「PLATEAU 東京都23区」→ 选最新年度的数据集（例如 `plateau-tokyo23ku-2023` 或更新的）。
- 同一个数据集里通常有几种格式：
  - **CityGML**（原始，最完整，有属性）→ 推荐，配合 §4 的转换工具；
  - **3D Tiles / MVT**（给网页地图用）→ 我们不用；
  - 有些年度还提供 **FBX / OBJ**（已经转好的）→ 如果有，最省事，但属性可能少。
- 另一个入口：PLATEAU 官网（mlit.go.jp/plateau）→ 「オープンデータ」→ 会链接到同一个地方。
- 东京 23 区的 CityGML 压缩包**很大**（几 GB）。如果网站支持按网格单独下载，只下载需要的网格；不支持的话，下载整包后只解压需要的网格文件。

### 3.2 放在哪里
```
anime-tokyo/data/raw/plateau/          ← 已经在 .gitignore，不会被提交
└── 13100_tokyo23-ku_2023_citygml_.../
    └── udx/
        ├── bldg/53394526_bldg_6697_op.gml      ← 建筑（文件名开头就是网格编号）
        ├── tran/...                             ← 道路
        ├── dem/...                              ← 地形
        └── ...
```
（文件名格式是按 PLATEAU 惯例写的示意，以实际下载的为准，到家后更正。）

### 3.3 版权
- 必须注明：**「出典：国土交通省 Project PLATEAU」**（网站、游戏的 credits 页面都要有）。
- 原始数据**不提交**进仓库（太大，而且仓库是公开的；转换后的我们自己的 .blend/.glb 可以视情况提交，先问 Claude）。

---

## 4. 转换和导入 Blender：三种方法（按推荐顺序试）

### 方法 A（推荐）：PLATEAU GIS Converter → glTF 或 OBJ → Blender
- 工具：**PLATEAU GIS Converter**（Project PLATEAU 官方发布，开发方 MIERUNE，[GitHub](https://github.com/MIERUNE/plateau-gis-converter)，108★；Windows / Mac 有图形界面安装包，也有命令行版 `nusamai`）。
- 它能把 CityGML 转成：glTF、Wavefront OBJ、3D Tiles、GeoPackage、GeoJSON、Shapefile、KML、CZML、Minecraft……
- 步骤：
  1. 从 [Releases](https://github.com/Project-PLATEAU/PLATEAU-GIS-Converter/releases)（官方）或 [MIERUNE Releases](https://github.com/MIERUNE/plateau-gis-converter/releases)（最新）下载安装。
  2. 输入：选 `udx/bldg/53394526_bldg_*.gml`（只选需要的网格）。
  3. 输出格式：**glTF**（首选）或 **OBJ**。
  4. 坐标参照系：如果能选，选 **EPSG:6677**（JGD2011 平面直角坐标系第 IX 系，东京用这个，单位是米）。不能选的话记下它输出用的是什么。
  5. 输出到 `anime-tokyo/data/raw/plateau_converted/53394526.glb`。
  6. Blender：File → Import → glTF 2.0（或 Wavefront OBJ）。
- 详细用法：[官方手册](https://project-plateau.github.io/PLATEAU-GIS-Converter/)、PLATEAU Learning TOPIC 30。

### 方法 B：Blender 插件直接读 CityGML
| 插件 | 星数 | 说明 |
|---|---|---|
| [nneri-hin/Plateau-Blender-Importer](https://github.com/nneri-hin/Plateau-Blender-Importer) | 30 | 专门读 PLATEAU 的 CityGML。**输入网格编号或经纬度，以它为中心**输出 3D；可以调比例。默认中心是 `53394611`（东京站附近）。安装：下载 zip → Edit → Preferences → Add-ons → Install |
| [virtualcitySYSTEMS/blender-citygml-importer-exporter](https://github.com/virtualcitySYSTEMS/blender-citygml-importer-exporter) | 29 | 通用的 CityGML 2.0 / 3.0 导入导出 |

- 星数都很少（不是「很多人推荐」），但功能刚好对口，只当**方法 A 不行时的备用**。
- 要先确认能在 **Blender 5.3** 上装（旧插件可能只支持 2.x/3.x）。装不上就跳过。

### 方法 C：PLATEAU 官方 Blender 教程（TOPIC 8）
- [TOPIC 8-1](https://www.mlit.go.jp/plateau/learning/tpc08-1/)、[TOPIC 8-2](https://www.mlit.go.jp/plateau/learning/tpc08-2/)：官方的「用 Blender 打开 PLATEAU」教程（云端打不开这两页，**gemini-C 到家后要先读，把步骤补进这里**）。
- 已知：教程里用了已经转好的 OBJ/FBX，以及 BlenderGIS 插件处理地形和地图。

### 导入后马上检查
- [ ] 建筑是不是在差不多的位置（跟航拍图、Google 地图目测对比）？
- [ ] 高度对不对（新宿的高楼有 200m 以上；住宅 2～4 层 = 6～12m）？
- [ ] 比例是米吗（Blender 里一栋 3 层楼大约 9～10 个格子）？
- [ ] 方向对不对（北朝 Blender 的 +Y）？
- 截图：俯视图 + 一个 45° 鸟瞰图 → `anime-tokyo/renders/P1C/`。

---

## 5. 坐标：最容易出错的地方

- **EPSG:6677**（JGD2011 / Japan Plane Rectangular CS IX）：东京都本土用这个。单位米。
  - 注意：日本平面直角坐标的「X」是**南北**（向北为正），「Y」是**东西**。转换工具一般会处理，但如果建筑出现镜像或转了 90°，就是这个原因。
- PLATEAU CityGML 原始坐标是经纬度加高度（JGD2011，EPSG:6697 = 经纬度 + 高度）；转换工具负责投影成平面。
- 东京都的行政边界数据用的是 EPSG:4612（JGD2000），跟 6668/6697 差别很小，但叠图时要注意。
- **坐标数字很大**（离原点几万米）→ Blender 的浮点精度会出问题（物体抖动、阴影错）。**一定要把局部原点移到场景中心**：
  1. 选一个原点（例如新宿站东口），记下它在 EPSG:6677 的坐标（用 `pyproj` 或 QGIS 算），写进 `anime-tokyo/data/origin.json`：
     ```json
     {"name": "Shinjuku Station East Exit", "epsg": 6677, "x": 0.0, "y": 0.0, "lat": 35.6906, "lon": 139.7008, "note": "x/y 到家后用 pyproj 算出来填上"}
     ```
  2. 所有导入的东西都减去这个原点。
  3. BlenderGIS 也设同一个原点（它有「Geoscene」设置，可以设 CRS 和原点）。
- **高度**：PLATEAU 的高度是海拔（东京湾平均海面 T.P.）。新宿大约海拔 35～40m。地面不要放在 z=0 再让建筑浮起来；统一减去原点的地面海拔。

---

## 6. OpenStreetMap：道路、铁路、店铺

### 6.1 用 BlenderGIS（9.8k★，GPL-3.0）导入道路和地图
1. 下载 [BlenderGIS](https://github.com/domlysz/BlenderGIS) 的 zip → Preferences → Add-ons → Install → 打开。确认支持 Blender 5.3（看 Issues 和 Releases；有问题记下来）。
2. 先设 Geoscene：CRS = **EPSG:6677**，原点 = §5 的原点。
3. GIS → Web geodata → **Basemap**（底图，核对位置）。
4. GIS → Web geodata → **Get OSM**：选道路（highway）、铁路（railway）、水（waterway）、建筑（building，只用来和 PLATEAU 对照）。
5. GIS → Web geodata → **Get elevation**（如果 PLATEAU 地形不好用）。
- 文档：[BlenderGIS wiki · OSM import](https://github.com/domlysz/BlenderGIS/wiki/OSM-import)。

### 6.2 店铺资料：Overpass 查询
- 查询文件已经写好：`anime-tokyo/scripts/overpass/shinjuku_shops.overpassql`（新宿范围 35.6770,139.6820 – 35.7020,139.7190；shop / amenity / tourism，带全部标签和中心点）。
- 跑法：
  - 网页：打开 overpass-turbo.eu → 贴进去 → Run → Export → GeoJSON → 存到 `anime-tokyo/data/raw/osm/shinjuku_shops.geojson`。
  - 命令行：
    ```
    curl -o anime-tokyo/data/raw/osm/shinjuku_shops.json --data-urlencode data@anime-tokyo/scripts/overpass/shinjuku_shops.overpassql https://overpass-api.de/api/interpreter
    ```
- 整理成 `anime-tokyo/data/shinjuku_shops_summary.md`：总数、按类型统计（convenience、restaurant、cafe、ramen 用 `cuisine=ramen`……）、前 50 个店名、有多少有 `opening_hours`、有多少有 `level`（楼层）。
- 版权：**© OpenStreetMap contributors**，衍生数据按 **ODbL**。
- **不要用真实 logo**：招牌只用 OSM 里的文字（`name`、`name:ja`）。便利店连锁的 logo 不行。

---

## 7. 导入后在 Blender 里怎么处理（Phase 3 的主要工作）

按这个顺序，写成脚本 `blender/plateau_scene.py`（gemini-C 在 Phase 3 实现）：

1. **清理**：删掉重复面、合并顶点（Merge by Distance 0.01m）、修正法线（Recalculate Outside）。
2. **分开每栋建筑**（如果导入后是一整块：Separate → By Loose Parts），每栋一个物体，名字带 PLATEAU 的建筑 ID。
3. **读属性**：用途（`bldg:usage`）、楼层数（`bldg:storeysAboveGround`）、高度（`bldg:measuredHeight`）。用途代码表以 **PLATEAU 标准仕様书的 codelist** 为准（常见的例子：业务、商业、住宅、共同住宅、店铺兼住宅……）。转换工具如果丢掉了属性，用 CityGML 原文件补（Python 读 XML，按建筑 ID 对应）。
4. **加倒角**：Bevel 修改器 0.05～0.15m（建筑尺度），Segments 2。
5. **分配动漫材质**（用 `02_LOOK_GUIDE.md` / `blender/anime_look.py` 的 `make_material`）：
   | 用途 / 高度 | 外观 |
   |---|---|
   | 住宅（1～3 层） | 奶油色、浅灰、浅蓝的墙；深色瓦或铁皮屋顶；阳台、空调外机 |
   | 共同住宅（公寓） | 白、米色瓷砖；每层阳台栏杆；外走廊 |
   | 商业（低层） | 一楼店面（玻璃、招牌、遮阳棚），楼上是窗户和直立招牌 |
   | 商业/业务（高层） | 玻璃幕墙或规则的窗格；顶上有设备、广告塔 |
   | 公共建筑 | 简洁、混凝土色 |
   - 窗户：用着色器按物体坐标生成规则窗格（不用建模每一扇窗），晚上随机亮灯（旧代码 `lit_windows` 的做法）。
   - 颜色要有随机变化（同一类建筑颜色不一样），但不要太花。
6. **地面和道路**：OSM 道路 → 按宽度生成路面（沥青深灰、白线）、人行道（浅灰砖）、路缘石。
7. **近处的细节**（只在相机附近 100～200m 内）：用 `blender/tokyo_props.py` 的物件，沿道路边缘按规则放：电线杆加电线（每 30m）、自动贩卖机（店门口）、盆栽、自行车、交通标志、红绿灯、护栏。
8. **招牌**：OSM 店铺坐标 → 找最近的建筑一楼外墙 → 放店名招牌（文字，pass_index 2）。
9. **地标精细建模**（单独的 .blend，替换 PLATEAU 的方块）：新宿站东口、歌舞伎町一番街拱门、新宿大ガード、思い出横丁的入口。地标造型要像，但**不复制商标、广告**。
10. **远景**：相机 500m 以外的建筑只用 PLATEAU 方块 + 简单材质 + 雾，不加细节。

---

## 8. 验收（Phase 3）
- 5 个真实街角，各一张 1920×1080：
  1. 新宿站东口广场；2. 新宿大ガード（铁路桥）下；3. 歌舞伎町一番街拱门；4. 思い出横丁小巷；5. 新宿三丁目住宅区的小路。
- 每张都附：地图截图（位置和视角方向画上箭头）+ 航拍照片同一位置。
- 用户确认「这是新宿」。



---
---

<a id="file-anime-tokyo-guides-05-godot-pipeline-md"></a>

# 📄 文件：`anime-tokyo/guides/05_GODOT_PIPELINE.md`（说明书（怎么做））

# 05 · Godot：把 Blender 做好的东京变成可以走的游戏和网站（Phase 6b）

> 读者：gemini-C（实现）、gemini-B（光影烘焙）、Claude（验收）。
> **前提：Phase 2～5 的画面都被用户认可了才开始。** 画面不对时做互动没有意义。
> Phase 6a 的 360° 全景网站（`07_TOUR_360.md`）可以先做，它更便宜、画质 100% 是 Blender 的。
> 本文的 Godot 事实都核对过官方文档（godot-docs 仓库 master 分支，2026-12-13）。没核对过的地方标了「⚠️ 待测」。

---

## 1. 为什么是 Godot，而不是 Unity / three.js

| | Godot 4.8 | Unity | three.js（网页） |
|---|---|---|---|
| 价格、授权 | 免费，MIT | 有收费条款 | 免费，MIT |
| 星数 | godotengine/godot 122k★ | — | mrdoob/three.js 121k★ |
| 没有独立显卡的电脑 | **Compatibility 渲染器用 OpenGL，支持范围最广（旧电脑、核显）** | 需要好一点的显卡 | 浏览器 WebGL，核显可以 |
| 网页版 | 可以导出（只能用 Compatibility） | 可以，但包很大 | 本来就是网页 |
| 桌面游戏 | 可以 | 可以 | 要另外包 |
| 编辑器 | 有，可以摆场景、做 UI | 有 | 没有，全靠写代码 |
| 读 Blender 文件 | glTF（推荐）；也能直接读 .blend（要装 Blender） | FBX | glTF |

结论：**Godot 做「互动层」（走路、碰撞、进门、切换时间、UI），光影全部在 Blender 里用 Cycles 烘焙好。** 用户的电脑没有显卡，所以 Godot 里**不做即时的复杂光照**，只显示烘焙好的结果。

---

## 2. 核对过的 Godot 事实（决定我们怎么做）

| 事实 | 来源（godot-docs） | 对我们的影响 |
|---|---|---|
| 最新稳定版是 **4.8**（git tag `4.8-stable`） | godotengine/godot tags | 装 4.8 标准版 |
| **网页导出只能用 Compatibility 渲染器**（WebGL 2.0） | exporting_for_web、renderers | 整个项目用 Compatibility，一套代码桌面和网页都能跑 |
| Compatibility 用 **OpenGL**，「supports the widest range of hardware」 | renderers | 用户的核显电脑能跑 |
| **Godot 4 的 C# 项目不能导出网页** | exporting_for_web | **只用 GDScript**，装标准版（不是 .NET 版） |
| 4.3 起支持**单线程网页导出**，不需要特殊的服务器设置 | exporting_for_web | 可以放 **GitHub Pages**（它会自动 gzip） |
| 多线程网页导出需要 `Cross-Origin-Opener-Policy: same-origin` 和 `Cross-Origin-Embedder-Policy: require-corp` | exporting_for_web | 不用多线程，避开这个麻烦 |
| Compatibility：LightmapGI **可以显示烘焙好的光照图，但烘焙需要支持 RenderingDevice 的硬件**（Vulkan / D3D12 / Metal） | renderers | Godot 自己烘焙可能在用户电脑上不行 → **在 Blender 里烘焙** |
| Compatibility 支持：Glow、雾（深度和高度）、Tonemapping、Adjustments、SSAO、MSAA 3D、Decals（每面 8 个）、ReflectionProbe（每个 mesh 2 个）、fullscreen quad 自定义后期 | renderers | 柔光和雾可以在 Godot 里加 |
| Compatibility **不支持**：体积雾、SSR、SDFGI、VoxelGI、景深模糊、TAA/FXAA/SMAA、**CompositorEffects 自定义后期**、粒子拖尾、粒子 SDF 碰撞 | renderers | 胶片颗粒、调色用「全屏 shader」代替（§7）；光柱用烘焙或贴片 |
| 烘焙光照图会占用材质的 **UV2** | using_lightmap_gi | Blender 里的第二套 UV = Godot 的 UV2 |
| `*.unwrap_cache` 文件**不要**加进 .gitignore | using_lightmap_gi | 如果用 Godot 生成 UV2，要提交这些文件 |
| 推荐格式 **glTF 2.0**；也能直接导入 `.blend`（**需要 Blender 3.0+**，推荐 3.5+，在 Editor Settings → **Filesystem > Import > Blender > Blender Path** 设路径） | available_formats | 用 .glb；.blend 直读只在开发时方便用 |
| 物体名字加后缀自动生成碰撞：`-col`、`-convcol`、`-colonly`、`-convcolonly`；`-noimp` 不导入；还有 `-occ`（遮挡）、`-navmesh`、`-rigid`、`-loop` | node_type_customization | Blender 里给碰撞盒取名 `xxx-colonly` |
| 网页的音频默认是 Sample 模式（低延迟，但不支持音效、混响） | exporting_for_web | 雨声、电车声、踏切声可以用，简单播放就好 |
| GitHub Pages 会自动 gzip；itch.io、GitLab Pages 不会 | exporting_for_web | 首选 GitHub Pages |

---

## 3. 整体流程

```
Blender（每个街区 100m × 100m 一个文件）
 ├─ 模型（PLATEAU + 物件库 + 地标），倒角已应用
 ├─ UV0：手绘贴图用（可以重复平铺）
 ├─ UV1：光照图用（每个面独一无二、不重叠）   ← Godot 里叫 UV2
 ├─ Cycles 烘焙：每个时间一套光照图（DAY / MORNING / DUSK / NIGHT）
 │               + 夜晚发光图（窗户、路灯、招牌）
 │               + 积雪遮罩（向上的面）
 ├─ 碰撞盒：简单方块，名字加 -colonly
 └─ 导出 .glb（glTF Binary）
        ↓
Godot 4.8（Compatibility）
 ├─ 每个街区一个场景，按玩家位置加载/卸载
 ├─ 材质：自定义 shader = 手绘贴图(UV) × 烘焙光照(UV2)，unshaded
 ├─ 天空：PanoramaSkyMaterial（Blender 渲染的动漫天空全景图）
 ├─ 玩家：CharacterBody3D 第一人称（键盘鼠标 / 手机触控）
 ├─ 店门：Area3D → 进入店内场景
 ├─ UI：切换时间、季节、天气
 ├─ 后期：Environment（Glow、雾、调色）+ 全屏 shader（颗粒、暗角）
 └─ 导出：Web（GitHub Pages）+ Windows/Mac 桌面版
```

---

## 4. Blender 这一侧（gemini-B 负责烘焙，gemini-C 负责导出）

### 4.1 准备模型
1. 每个街区单独一个 .blend：`godot_src/blocks/shinjuku_53394526_b01.blend`（b01、b02… 按 100m 格子编号）。
2. **应用所有修改器**（倒角、阵列……）—— glTF 导出器有「Apply Modifiers」选项，也可以手动 Apply。
3. 合并同材质的小物件（减少 draw call）：同一个街区里同材质的东西合成一个物体。目标：每个街区 < 200 个物体、< 50 万三角面（⚠️ 待测：在用户电脑上测实际帧数后调整）。
4. 远处的东西（超过 300m）用低模版本（LOD）或干脆用一张天际线图片。

### 4.2 第二套 UV（光照图用）
- 每个物体：Object Data → UV Maps → 加第二个 `UVMap_Light`。
- 选中物体 → Edit Mode → 选择 `UVMap_Light` → UV → **Lightmap Pack**（或 Smart UV Project，Island Margin 0.02～0.05）。
- 像素密度（texel density）起点：
  - 街道两边、玩家会走近的建筑底部：**16～32 px/m**；
  - 建筑上部、屋顶：**4～8 px/m**；
  - 远景：1～2 px/m 或不用光照图。
- 一个街区的光照图打包成 1～4 张 2048×2048 的图（atlas）。可以用 Blender 内置的多物体 Lightmap Pack（选中多个物体一起打包到同一张图）。

### 4.3 烘焙光照（Cycles）
- Render Engine = Cycles，Device = CPU。
- Bake Type = **Diffuse**，Contributions：**Direct ✓、Indirect ✓、Color ✗**（不勾 Color = 只烘焙光，不含底色）。这样底色和光分开，底色可以用高分辨率平铺的手绘贴图，光照图分辨率低也没关系。
- Margin：16 px（Extend）。
- 采样：128～256 + 降噪（Bake 本身不降噪：烘焙后在合成器或 Image Editor 里用 Denoise 节点对光照图降噪）。
- 每个时间一套：用 `anime_look.py` 的预设切换太阳和天空，分别烘焙到：
  ```
  godot/assets/lightmaps/b01/day.png
  godot/assets/lightmaps/b01/morning.png
  godot/assets/lightmaps/b01/dusk.png
  godot/assets/lightmaps/b01/night.png
  godot/assets/lightmaps/b01/emission_night.png   # 窗户、路灯、招牌（Emission 烘焙）
  godot/assets/lightmaps/b01/snow_mask.png        # 积雪遮罩：法线朝上的地方白
  ```
- **亮度超过 1 的问题**：阳光直射处的光照值 > 1，存成 8-bit PNG 会被截断。做法：烘焙到 32-bit float 图 → 乘 0.25 → 存 16-bit PNG；Godot shader 里乘回 4（`light_gain = 4.0`）。⚠️ 待测：颜色空间（线性 / sRGB）要并排比较 Blender 渲染图和 Godot 截图，确认一致后把最终设置写回这份文件。
- **CPU 烘焙很慢**：一个街区 × 4 个时间可能要几个小时。用 `03_CPU_RENDERING.md` 的排队方法晚上跑。

### 4.4 碰撞
- 不要用建筑本身的模型做碰撞（太复杂）。另外放简单的方块：
  - 每栋建筑一个方块（或几个）：名字 `bldg_0123-colonly`；
  - 地面：`ground-colonly`；
  - 栏杆、电线杆：`pole_05-colonly`（细长的方块）。
- Godot 导入时看到 `-colonly` 会生成 StaticBody3D + CollisionShape3D，并删掉这个 mesh 的显示。

### 4.5 店门
- 每家可以进的店，在门口放一个空物体（Empty）：名字 `door_<OSM的id>`，例如 `door_node123456789`。
- Godot 里用脚本把 `door_*` 换成 Area3D（§6.3）。

### 4.6 导出 glTF
File → Export → glTF 2.0：
| 选项 | 值 |
|---|---|
| Format | **glTF Binary (.glb)** |
| Include | Visible Objects（或 Selected） |
| Transform | +Y Up（默认，Godot 也是 Y 朝上） |
| Mesh | UVs ✓、Normals ✓、**Apply Modifiers ✓**、Vertex Colors 按需要 |
| Material | Export；Images：Automatic（或 WebP 省空间） |
| Animation | 关（街区没有动画；电车单独做） |
- 输出：`godot/assets/blocks/b01.glb`。
- 也可以写成脚本批量导出：`bpy.ops.export_scene.gltf(filepath=..., export_format='GLB', export_apply=True)`。
- Blender 默认材质不剔除背面，Godot 会照导出的设置显示；单面的墙从背面看会透明，这是正常的。

---

## 5. Godot 项目结构

```
godot/
├── project.godot                 # Rendering → Renderer → Compatibility
├── scenes/
│   ├── main.tscn                 # 世界：WorldEnvironment + 玩家 + 街区加载器 + UI
│   ├── player.tscn
│   ├── blocks/b01.tscn …         # 每个街区（由 .glb 生成，再加 shader 材质）
│   └── interiors/conbini_01.tscn, ramen_01.tscn …
├── scripts/
│   ├── player.gd                 # 第一人称移动
│   ├── touch_controls.gd         # 手机：虚拟摇杆 + 拖动看
│   ├── block_streamer.gd         # 按距离加载/卸载街区
│   ├── door.gd                   # 店门：显示店名、进入
│   ├── time_weather.gd           # 切换时间、季节、天气
│   └── shops_db.gd               # 读 data/shops.json
├── shaders/
│   ├── baked_lit.gdshader        # 手绘贴图 × 烘焙光照
│   └── post.gdshader             # 全屏：颗粒、暗角、调色
├── assets/
│   ├── blocks/*.glb
│   ├── lightmaps/<block>/{day,morning,dusk,night,emission_night,snow_mask}.png
│   ├── skies/{day,morning,dusk,night,overcast,snow}.png   # 等距柱状投影全景
│   └── audio/{rain,crossing,city_day,city_night}.ogg      # 只用自己录的或 CC0
└── data/shops.json               # 由 OSM 资料生成：id、名字、类型、坐标、营业时间、室内模板
```
- 不用 C#。全部 GDScript。
- `project.godot` 里设：Rendering → Renderer → **Compatibility**（rendering_method = "gl_compatibility"）。

---

## 6. 关键脚本（起点代码，Godot 4 语法）

### 6.1 材质 shader：`shaders/baked_lit.gdshader`
```glsl
shader_type spatial;
render_mode unshaded, cull_back;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D light_a : source_color, filter_linear;    // 当前时间的光照图（UV2）
uniform sampler2D light_b : source_color, filter_linear;    // 下一个时间（用于渐变）
uniform float light_mix : hint_range(0.0, 1.0) = 0.0;
uniform float light_gain = 4.0;                              // 对应烘焙时的 ×0.25
uniform sampler2D emission_tex : source_color, filter_linear;
uniform float emission_strength = 0.0;                       // 晚上 1.0
uniform sampler2D snow_mask : filter_linear;
uniform float snow_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 snow_color : source_color = vec3(0.95, 0.97, 1.0);
uniform float wetness : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    vec3 albedo = texture(albedo_tex, UV).rgb;
    albedo = mix(albedo, albedo * 0.6, wetness);                     // 湿了变深
    float snow = smoothstep(0.4, 0.6, texture(snow_mask, UV2).r) * snow_amount;
    albedo = mix(albedo, snow_color, snow);
    vec3 light = mix(texture(light_a, UV2).rgb, texture(light_b, UV2).rgb, light_mix) * light_gain;
    vec3 col = albedo * light + texture(emission_tex, UV2).rgb * emission_strength;
    ALBEDO = col;
}
```
- `unshaded`：Godot 不再计算光照，完全显示 Blender 烘焙的结果（跟 Blender 画面最接近，也最省性能）。
- 发光值 > 1 的地方会被 Glow 抓到，产生柔光。⚠️ 待测：unshaded + Glow 在 Compatibility 的效果。
- 导入 .glb 后，用一个 `@tool` 脚本把每个 MeshInstance3D 的材质换成这个 shader，并按街区名字填入贴图路径。

### 6.2 玩家：`scripts/player.gd`
```gdscript
extends CharacterBody3D

@export var walk_speed := 1.4      # 人走路大约 1.4 m/s
@export var run_speed := 3.5
@export var mouse_sensitivity := 0.0025
@onready var cam: Camera3D = $Camera3D       # 相机高度 1.55m（人眼）
var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseButton and event.pressed:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED   # 网页上必须先点一下才能锁定鼠标
    if event.is_action_pressed("ui_cancel"):
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        rotate_y(-event.relative.x * mouse_sensitivity)
        cam.rotate_x(-event.relative.y * mouse_sensitivity)
        cam.rotation.x = clamp(cam.rotation.x, deg_to_rad(-80), deg_to_rad(80))

func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity.y -= gravity * delta
    var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
    var dir := (transform.basis * Vector3(input.x, 0.0, input.y)).normalized()
    var speed := run_speed if Input.is_action_pressed("run") else walk_speed
    velocity.x = dir.x * speed
    velocity.z = dir.z * speed
    move_and_slide()
```
- Project Settings → Input Map 加：`move_forward`(W/↑)、`move_back`(S/↓)、`move_left`(A/←)、`move_right`(D/→)、`run`(Shift)、`interact`(E / 点击)。
- 碰撞体：CapsuleShape3D，半径 0.3m，高 1.7m。
- 手机：`touch_controls.gd` 左半边屏幕 = 虚拟摇杆（拖动方向写进 `Input.action_press`），右半边拖动 = 转视角。

### 6.3 店门：`scripts/door.gd`
```gdscript
extends Area3D

@export var shop_id := ""
@export_file("*.tscn") var interior_scene := ""
@onready var label: Label3D = $Label3D      # 显示「进入：店名」

func _ready() -> void:
    body_entered.connect(_on_enter)
    body_exited.connect(_on_exit)
    label.visible = false
    var shop = ShopsDB.get_shop(shop_id)     # ShopsDB 是 autoload（shops_db.gd）
    if shop:
        label.text = "进入：%s" % shop.name

func _on_enter(body: Node) -> void:
    if body.is_in_group("player"):
        label.visible = true

func _on_exit(body: Node) -> void:
    if body.is_in_group("player"):
        label.visible = false

func _unhandled_input(event: InputEvent) -> void:
    if label.visible and event.is_action_pressed("interact") and interior_scene != "":
        get_tree().change_scene_to_file(interior_scene)
```
- 店内场景出口也放一个 Area3D，回到街上（记住玩家原来的位置，用 autoload 保存）。

### 6.4 时间和天气：`scripts/time_weather.gd`（规格）
- `set_time(name)`：换所有街区材质的 `light_a`/`light_b`、`light_mix` 渐变 1～2 秒；换天空全景图；夜晚 `emission_strength = 1`。
- `set_season(name)`：春 → 樱花粒子（花瓣）；夏 → 积雨云天空；秋 → 换树叶贴图颜色（银杏黄）；冬 → `snow_amount` 0.8 + 雪粒子。
- `set_weather(name)`：晴 / 阴（换天空、光照图乘 0.7、降低对比）/ 雨（`wetness` 1、雨粒子、雨声）/ 雪。
- 粒子用 **CPUParticles3D**（最稳）或 GPUParticles3D（Compatibility 支持基本功能，但不支持拖尾和 SDF 碰撞）。雨和雪只在玩家周围 30m 生成，跟着玩家走。
- UI：屏幕角落一个小面板：🌅 早上 / ☀️ 下午 / 🌆 黄昏 / 🌙 夜晚；🌸 / 🌻 / 🍁 / ❄️；☀️ / ☁️ / 🌧 / 🌨。

### 6.5 街区加载：`scripts/block_streamer.gd`（规格）
- 世界按 100m 格子切；玩家所在格子 + 周围 8 格加载，其余卸载。
- 用 `ResourceLoader.load_threaded_request()` 后台加载。⚠️ 待测：单线程网页版没有真正的后台线程，加载时可能卡一下 → 每个街区保持小（< 20MB），或者在网页版用较小的范围。
- 远景：一圈天际线（低模或贴图）永远显示。

---

## 7. 后期（让 Godot 画面接近 Blender 的合成效果）

Blender 合成器的效果（柔光、调色、颗粒、暗角）**不在烘焙图里**，要在 Godot 重做：
1. **WorldEnvironment → Environment**：
   - Background：Sky → PanoramaSkyMaterial（天空全景图）；
   - Tonemap：Linear 或 Filmic（跟 Blender 的 Standard / AgX 比较后选）；
   - **Glow**：开，Intensity 0.6～1.0，Bloom 0.05～0.1，HDR Threshold 1.0（Compatibility 支持）；
   - **Fog**：深度雾，颜色用预设的 `fog_col`，远景变淡（Compatibility 支持深度和高度雾，不支持体积雾）；
   - Adjustments：Brightness / Contrast / Saturation（饱和度 1.1）。Compatibility 支持 Tonemapping 和 Adjustments（已核对）。
2. **全屏 shader**（`post.gdshader`，canvas_item shader，放在最上层 CanvasLayer 的 ColorRect 上，读 `hint_screen_texture`）：
   - split-tone：高光偏暖、阴影偏蓝紫；
   - 胶片颗粒：用 `TIME` 和 UV 做噪声，强度 2～4%；
   - 暗角：四角暗 10～15%。
   - Compatibility **不支持 CompositorEffects**，但**支持「fullscreen quad」的自定义后期**（已核对），所以用这种做法。
3. 抗锯齿：Compatibility 支持 MSAA 3D（没有 alpha to coverage；不支持 FXAA/TAA/SMAA）→ Project Settings → Rendering → Anti Aliasing → MSAA 3D = 2x 或 4x（⚠️ 待测性能）。

---

## 8. 导出和发布

### 8.1 先装导出模板
Godot 编辑器 → Editor → Manage Export Templates → Download and Install（要跟编辑器版本一样，4.8）。

### 8.2 网页版
1. Project → Export → Add… → **Web**。
2. **Thread Support：关**（单线程，不需要特殊服务器设置）。
3. VRAM Texture Compression：桌面（S3TC/BPTC）和手机（ETC2/ASTC）都勾，这样电脑和手机浏览器都能用压缩贴图。
4. 导出到 `godot/build/web/index.html`。
5. 本地测试：`python -m http.server 8000 --directory godot/build/web` → 浏览器打开 `http://localhost:8000`（不能直接双击 index.html 打开）。
6. 发布到 **GitHub Pages**：
   - 方法 1：把 `build/web` 的内容推到一个 `gh-pages` 分支，在仓库 Settings → Pages 选这个分支。
   - 方法 2：另开一个仓库专门放网页版。
   - ⚠️ GitHub 单个文件上限 100MB、Pages 网站建议 1GB 以内 → `.pck` 太大时要分割（按区域拆成多个 pck 或按需下载）。
   - **先问用户**：仓库是公开的，发布网页 = 全世界都能看到。确认没有不能公开的素材再发布。
7. 首次加载目标：< 100MB（gzip 后），手机 4G 要能等得了。

### 8.3 桌面版（用户自己电脑玩，画质最好）
- Project → Export → Add… → Windows Desktop（或 macOS）→ 导出 `.exe`（或 `.app`）。
- 桌面版也用 Compatibility（同一个项目）。如果以后发现用户核显支持 Vulkan，可以试 Forward+（多了体积雾、SSR 等），但网页版永远是 Compatibility。

---

## 9. 性能目标和测试（⚠️ 全部要在用户电脑上实测）

| 项目 | 目标 |
|---|---|
| 桌面版帧数（用户电脑、1080p） | ≥ 30 fps |
| 网页版帧数（用户电脑、Chrome） | ≥ 30 fps |
| 手机网页版 | ≥ 24 fps（可以降分辨率：Viewport Scaling 0.75） |
| 每个街区 | < 50 万三角面、< 200 个物体、贴图 < 20MB |

测试方法：Godot 编辑器 → Debugger → Monitors 看 FPS、Draw Calls、Video RAM。帧数不够时按这个顺序减：MSAA → 阴影（我们本来就没有即时阴影）→ 粒子数量 → 加载范围 → 模型细节 → 贴图分辨率。

---

## 10. Phase 6b 的步骤（gemini-C 的任务卡会引用这里）

1. **6b-0 测试**：Godot 4.8 新项目（Compatibility）→ 导入一个烘焙好的小场景（Phase 2 的那个角落）→ 玩家走一圈 → 在用户电脑上测帧数 → 导出网页版本地测试。**跟 Blender 渲染图并排截图比较。**
2. **6b-1 一条街**：Phase 3 的一个街区（100m）+ 4 个时间的光照图 + 时间切换。
3. **6b-2 进店**：便利店、拉面店各一家（Phase 5 的室内）。
4. **6b-3 季节和天气**：雪、雨、樱花、银杏。
5. **6b-4 扩大**：3×3 网格的街区加载。
6. **6b-5 发布**：网页版（问过用户后）+ 桌面版。

每一步的验收：**用户在自己的电脑和手机上打开，自己走一走，说可以。**

---

## 11. 给 Claude 和 Gemini 装的 Godot skill / MCP（只选高星的）

> 2026-12-13 在 GitHub 搜索，按星数排，读过每个项目的 README。**Phase 6b 开始时才装**，不要现在装（用不到，还会占 skill 清单的位置）。

### 11.1 推荐装的 4 个

| 星数 | 项目 | 作用 | 对我们哪一步有用 |
|---|---|---|---|
| 14,987 | **gamedev-skills/awesome-gamedev-agent-skills**（Apache-2.0） | 16 个 Godot skill：`godot-gdscript`、`godot-nodes-scenes`、`godot-physics`（碰撞、Area）、`godot-ui-control`、`godot-shaders`（有无界面编译检查）、`godot-3d-essentials`（相机、灯、WorldEnvironment、材质）、`godot-resources`（线程加载）、`godot-audio`、`godot-export`（命令行导出、网页 COOP/COEP）、`godot-gdscript-headless-testing` 等；router 会按任务自动挑 2～3 个 | 6b 全部步骤：写 player.gd、door.gd、shader、导出网页版 |
| 7,675 | **htdt/godogen**（MIT） | `engine-guide`：Godot 项目结构、**无界面截图/录像**（AI 可以自己截图看画面）、「不报错但会失败」的坑 | 6b-0 并排比较截图；每一步交图给 Claude |
| 7,038 | **Coding-Solo/godot-mcp**（MIT） | MCP 服务器：打开编辑器、**运行项目、读调试输出和错误**、停止、建场景、加节点、读项目信息 | AI 改完代码自己跑、自己修错，不用用户帮忙复制错误 |
| 4,080 | **hi-godot/godot-ai**（MIT） | MCP + Godot 插件：连接**开着的编辑器**，46 个工具（场景、节点、脚本、信号、材质、粒子、相机、环境、UI）；要 Godot 4.7+、`uv` | 在编辑器里摆场景、调 WorldEnvironment（Glow、雾）、调粒子 |

**不装的**：
- `htdt/godogen` 的 `asset-gen`：生成图片、3D 模型、声音，要付费 API key（OpenAI、xAI、Gemini、Tripo）或 NVIDIA 显卡。我们的模型和画面全部来自 Blender，不需要。
- `Donchitos/Claude-Code-Game-Studios`（43k★）：星最多，但它是一个「描述一个游戏 → 做出网页小游戏」的整套仓库模板，有自己的 49 个 agent 和流程。它自己写着 Godot 路线「还没被验证」。放进来会跟我们的 PLAN 和任务卡冲突 → **不用**。
- 其他 Godot MCP（godot-mcp-pro 656★、Godot-MCP 627★、GoPeak 278★……）：星数少，不用。
- `Calinou/awesome-godot`（11k★）只是清单，需要找插件时查。

### 11.2 怎么装（在 Godot 项目文件夹 `godot/` 里）

**skill（Gemini / Antigravity 和 Claude 都能读）**
```bash
cd godot
# gamedev skills：只装 router + godot（Claude Code 的插件方式）
claude plugin marketplace add gamedev-skills/awesome-gamedev-agent-skills
claude plugin install router@awesome-gamedev-agent-skills
claude plugin install godot@awesome-gamedev-agent-skills
# 给 Antigravity / Gemini：用 skills CLI（需要 Node.js 22.20+），装的时候只选 router 和 godot 相关的
npx skills add gamedev-skills/awesome-gamedev-agent-skills
# godogen：装的时候只留 engine-guide
npx skills add htdt/godogen
```
- `npx skills add` 会问你用哪些 agent，选 **Claude Code** 和 **Antigravity**。文件会放在项目的 `.agents/skills/`（Antigravity、Gemini CLI 读这里）和 `.claude/skills/`（Claude Code）。
- Antigravity 不读项目里「链接」的文件夹，只读复制进来的（godogen README 写的）。
- 装完把不要的 skill 文件夹删掉（例如 `asset-gen`、Unity、Unreal 的）。

**MCP**
```bash
# Coding-Solo/godot-mcp（需要 Node.js 18+）
claude mcp add godot -e GODOT_PATH="<Godot 4.8 的完整路径>" -- npx @coding-solo/godot-mcp
# Antigravity / Gemini：在它的 MCP 设置里加同样的 command（npx）和参数（@coding-solo/godot-mcp）
```
```
# hi-godot/godot-ai：
# 1. 装 uv（Windows PowerShell：irm https://astral.sh/uv/install.ps1 | iex；Mac：curl -LsSf https://astral.sh/uv/install.sh | sh）
# 2. Godot 编辑器 → AssetLib 搜「Godot AI」安装（或从 GitHub release 放进 godot/addons/godot_ai/）
# 3. Project → Project Settings → Plugins → 打开 Godot AI
# 4. 编辑器里的 Godot AI 面板 → 在 Claude Code 和 Antigravity 旁边按 Configure → 重启客户端
```
- 两个 MCP 可以都装：`godot-mcp` 负责「跑游戏、读错误」，`godot-ai` 负责「在编辑器里改东西」。如果 AI 弄混了，先只留 `godot-ai`。

### 11.3 安全和注意事项（一定要做）
- **skill 是会被 AI 照着做的说明书。** 装之前 Claude 先看一遍要装的 skill 文件（尤其是有没有叫 AI 上传文件、改全局设置、跑来路不明的脚本的内容）。
- 版本：gamedev skills 按 Godot **4.7.2** 写的，我们用 **4.8**。大部分一样；如果 skill 说的和本文 §2 的官方文档事实冲突，**以本文为准**（例如：我们用单线程网页导出，不需要 COOP/COEP 设置）。
- 这些 skill 是通用的游戏开发知识，**不知道我们的规则**：光影只在 Blender 烘焙、只用 Compatibility、只用 GDScript、不在 Godot 里重新打光。派任务时 Claude 要在话里再写一次这几条。
- `godot-ai` 有匿名使用统计（README 写的），可以在它的设置里关掉。
- 星数是 2026-12-13 查的，装之前再看一眼仓库还在维护（最近有更新）。



---
---

<a id="file-anime-tokyo-guides-06-interiors-md"></a>

# 📄 文件：`anime-tokyo/guides/06_INTERIORS.md`（说明书（怎么做））

# 06 · 店铺里面：可以走进去看的店（Phase 5）

> 读者：gemini-C（数据、模板逻辑）、gemini-B（室内画面）、Claude。
> 用户原话：「如果你可以做到完全跟住东京的，比如说这个店铺里面有什么，我可以进去那个店看里面有什么，那么更好。」→ **加分项**，排在画面、真实东京、时间季节之后。

---

## 1. 现实：拿得到什么、拿不到什么

| 资料 | 拿得到吗 | 来源 |
|---|---|---|
| 店名、店的类型（便利店、拉面、咖啡店、书店……） | ✅ | OpenStreetMap（`name`、`shop=*`、`amenity=*`、`cuisine=*`） |
| 营业时间 | ✅ 一部分 | OSM `opening_hours` |
| 在几楼 | ✅ 一部分 | OSM `level` |
| 店门在哪里 | ✅ 大概 | OSM 点的坐标（有时是建筑中心，要放到最近的临街墙面） |
| 新宿站、东京站的通道和楼层 | ✅ | 国土交通省的室内地图（`DATA_SOURCES.md` A5） |
| **店里面卖什么、怎么摆** | ❌ **没有任何公开资料** | — |
| 店内照片 | ❌ 不能用 | Google 地图、街景、食べログ的图片**不能爬、不能用**（违反使用条款、版权） |

**结论**：用「**按店的类型做室内模板**」+「真实的店名和营业时间」。用户自己去过、拍过照的店，可以照用户的照片精细做。

---

## 2. 室内模板（先做两种，最有东京感）

### 2.1 便利店（`shop=convenience`）
- 尺寸：宽 8～12m × 深 15～20m × 高 3m。
- 布局（进门顺序）：
  1. 入口：自动门、伞架（下雨时有伞）、ATM、复印机；
  2. 靠窗：杂志架（面对窗外，这是日本便利店的特征）；
  3. 中间：3～4 排货架（零食、文具、日用品、杯面）；
  4. 最里面整面墙：饮料冷柜（玻璃门、里面发光）；
  5. 一侧：便当、饭团、三明治冷藏柜（开放式，有冷气）；
  6. 收银台：两台收银机、炸物保温柜、关东煮（冬天）、咖啡机、香烟墙；
  7. 天花板：白色日光灯一排一排，很亮。
- 灯光：**很亮、偏冷白**（5000K 左右），跟外面黄昏、夜晚的暖色对比最漂亮（这是新海诚常用的画面：夜晚便利店的光照在湿地面上）。
- 商品：不用真实品牌。用色块、简单的瓶子、盒子形状，贴**我们自己写的假商品名**（日文，例如「おにぎり 鮭」「緑茶」），pass_index 2 保持清楚。
- 季节变化：冬天关东煮、圣诞蛋糕海报；夏天冰品、凉面。

### 2.2 拉面店（`amenity=restaurant` + `cuisine=ramen`）
- 尺寸：宽 4～6m × 深 8～12m（东京的拉面店很窄）。
- 布局：门口**食券机**；L 形或 I 形**吧台**（8～12 个座位）；吧台后面是开放式厨房（大汤锅冒蒸气、面锅、碗架）；墙上手写菜单（木板）；水壶、调味料（胡椒、辣油、蒜）；暖帘挂在门口。
- 灯光：**暖黄**（2700K），厨房上方吊灯，蒸气在灯光下发亮（体积效果或贴片）。
- 声音（Godot 阶段）：煮面声、「いらっしゃいませ」（自己录或 CC0）。

### 2.3 以后再加的模板（按 OSM 数量排序后决定）
咖啡店（`amenity=cafe`）、居酒屋（`amenity=pub`/`restaurant`+`cuisine=japanese`）、书店（`shop=books`）、药妆店（`shop=chemist`）、服装店（`shop=clothes`）、二手唱片店、扭蛋店、游戏中心（`leisure=amusement_arcade`）。

---

## 3. 从 OSM 资料到室内（自动选模板）

`anime-tokyo/data/shops.json`（由 Overpass 结果生成，gemini-C 写转换脚本 `anime-tokyo/scripts/build_shops_json.py`）：
```json
{
  "id": "node/123456789",
  "name": "ラーメン ○○",
  "kind": "ramen",
  "lat": 35.6912, "lon": 139.7031,
  "level": "0",
  "opening_hours": "Mo-Su 11:00-23:00",
  "template": "ramen_A",
  "variant_seed": 4821
}
```
- `kind` 的对应规则：`shop=convenience` → convenience；`cuisine` 包含 `ramen` → ramen；其他先归到 `generic_shop`（只有门面，进不去）。
- `variant_seed`：同一个模板用不同的种子改变颜色、货架数量、菜单内容，让每家店看起来不完全一样。
- **营业时间**：Godot 阶段，晚上关门的店灯是暗的、铁卷门拉下（用 `opening_hours` 判断）。这是很棒的「真实感」细节。

---

## 4. 在 Blender 里怎么做

1. `blender/interiors/convenience.py`、`blender/interiors/ramen.py`：参数化生成（宽、深、种子）。
2. 先做**一间**做到漂亮（Phase 5 验收图），再参数化。
3. 画风跟外面一样用 `anime_look.py`；室内参考 CGDASH 的「Anime Room Breakdown」和「Simple Blender settings… anime style interior scene」（`PLAN.md` §7.1 #2、#7）。
4. 室内的「窗外」：放一张同一位置的街景渲染图（或简单的模糊街景），时间要对应。
5. 出图：
   - 360° 全景（给 Phase 6a 网站用）：相机放在店中间，人眼高度 1.55m；
   - 普通图：从门口往里看、从里面往外看（窗外是街道）。

---

## 5. 验收（Phase 5）
- 同一家店的三张图：**街上看店门 → 站在门口 → 店里面**，1920×1080。
- 时间：至少白天和夜晚两套（夜晚店里的光照到外面湿地面上）。
- 用户说「对，我想要的就是这个感觉」。



---
---

<a id="file-anime-tokyo-guides-07-tour-360-md"></a>

# 📄 文件：`anime-tokyo/guides/07_TOUR_360.md`（说明书（怎么做））

# 07 · 360° 全景漫步网站（Phase 6a：最便宜、画质 100% 是 Blender）

> 读者：gemini-C（实现）、gemini-B（渲染设置）、Claude。
> 这是「像游客一样在东京走」的**第一个版本**：像 Google 街景一样，一点一点往前走，每个点可以 360° 转头看。
> 好处：任何电脑、手机都打得开；画面就是 Blender Cycles 的最终画质；没有显卡也没问题（渲染在家里慢慢跑）。
> 坏处：不能自由走，只能在点和点之间跳。→ 自由走动是 Phase 6b 的 Godot（`05_GODOT_PIPELINE.md`）。

---

## 1. 在 Blender 里渲染全景图

- 相机：Camera → Type = **Panoramic** → Panorama Type = **Equirectangular**（等距柱状投影）。Cycles 支持。
- 分辨率：**4096×2048**（预览 2048×1024）。手机看 4096 已经够清楚；8192×4096 太慢、太大。
- 相机高度：1.55m（人眼）；相机**不要**有旋转倾斜（X 旋转 90°、Y 0°，Z 决定「起始方向」）。
- 采样：比普通图多（全景每个方向都要干净），64～128 + 降噪。时间大约是同分辨率普通图的 1.5～3 倍。
- 合成器：调色、柔光、颗粒都可以用。**不要用暗角**（全景没有「四角」），**光束（Sun Beams）要小心**（在全景里位置会怪）→ 全景版关掉 Sun Beams，或改成体积光。
- 天空：用 360° 的天空（HDRI 动漫化或程序天空），手绘的平面天空图片在全景里会穿帮。
- 输出：JPG 质量 90（网页用），同时存一份 PNG 原图（不上传）。

## 2. 走的路线和点

- 沿街每 **5～8m** 一个点（太远会「跳」得很不自然；太近渲染太多）。
- 路口、店门口、风景好的地方加点。
- 每个点记录：`id`、在 Blender 里的坐标、朝向（北是多少度）、连接到哪些点、附近有哪些店门。
- 写在 `anime-tokyo/tour/route.json`（由 Blender 脚本 `blender/tour_render.py` 读，用来批量渲染）：
```json
{
  "scene": "shinjuku_53394526",
  "points": [
    {"id": "p001", "x": 0.0, "y": 0.0, "z": 1.55, "north_deg": 0, "links": ["p002"], "doors": []},
    {"id": "p002", "x": 6.0, "y": 0.5, "z": 1.55, "north_deg": 0, "links": ["p001", "p003"], "doors": ["node/123456789"]}
  ],
  "times": ["day", "dusk", "night"]
}
```

## 3. 网页：Pannellum

- [mpetroff/pannellum](https://github.com/mpetroff/pannellum)（4.9k★，MIT）：一个 JS 文件 + 一个 CSS 文件，**不需要服务器程序**，可以放 GitHub Pages。
- 用它的 **Tour** 功能（多个 scene + hotSpots）：
```js
pannellum.viewer('panorama', {
  default: { firstScene: 'p001_day', sceneFadeDuration: 600, autoLoad: true },
  scenes: {
    p001_day: {
      type: 'equirectangular', panorama: 'img/day/p001.jpg', northOffset: 0,
      hotSpots: [
        { pitch: -10, yaw: 90, type: 'scene', text: '往前走', sceneId: 'p002_day' }
      ]
    },
    p002_day: {
      type: 'equirectangular', panorama: 'img/day/p002.jpg',
      hotSpots: [
        { pitch: -10, yaw: 270, type: 'scene', text: '往回走', sceneId: 'p001_day' },
        { pitch: 0, yaw: 10, type: 'scene', text: '进入：ラーメン ○○', sceneId: 'ramen01_day' }
      ]
    }
  }
});
```
- `yaw`（热点的水平角度）由 `route.json` 里两个点的相对位置自动算出：`yaw = atan2(dx, dy)` 转成度数，再减去相机朝向。写一个生成脚本 `anime-tokyo/tour/build_tour.py`：读 `route.json` → 输出 `tour.json` → 网页读取。
- 时间切换：页面角落按钮（早上 / 下午 / 黄昏 / 夜晚）→ 换到同一个点的另一个时间（`p002_day` → `p002_night`），保持当前视角（`viewer.getYaw()` / `getPitch()`）。
- 季节、天气同理（文件夹 `img/<time>_<season>_<weather>/`）。
- 手机：Pannellum 支持触控拖动和陀螺仪（`orientationOnByDefault`）。

## 4. 数量和时间估算（先做小的）

| 范围 | 点数 | × 时间 | 张数 | CPU 时间（每张 10 分钟估） |
|---|---|---|---|---|
| 试做：一段 50m 的街 | 8 | × 2（白天、夜晚） | 16 | 约 3 小时 |
| 一条街 300m | 45 | × 4 | 180 | 约 30 小时 |
| 加季节 | | × 4 季 | 720 | 约 5 天 → **要问用户要不要租云电脑** |
- Phase 0 后用实际渲染时间更新这张表。

## 5. 文件放哪里
```
anime-tokyo/tour/
├── index.html, tour.js, style.css     # 我们写的（提交）
├── vendor/pannellum/                   # Pannellum 的 js/css（MIT，可以提交，保留 LICENSE）
├── route.json, tour.json               # 提交
└── img/                                 # 全景图：太大，不提交到主仓库
```
- 图片放哪里：先在本地测试；发布时问用户（另一个仓库的 GitHub Pages、或其他免费静态托管）。

## 6. 验收（Phase 6a）
- 用户在电脑和手机上打开，从街头走到街尾，进一家店，切换白天和夜晚。
- 转头时没有明显的接缝、扭曲；跳到下一个点时方向对（往前走的热点真的在前面）。



---
---

<a id="file-anime-tokyo-guides-08-time-season-weather-md"></a>

# 📄 文件：`anime-tokyo/guides/08_TIME_SEASON_WEATHER.md`（说明书（怎么做））

# 08 · 时间、季节、天气（Phase 4）

> 读者：gemini-B（主要）、Claude。
> 用户原话：「可以有早上、晚上、下午跟下雪，四季都可以拥有。」
> 起点：`blender/tokyo_alley.py` 的 `PRESETS`（DAY / MORNING / DUSK / NIGHT / RAIN / SNOW），Phase 2 后搬进 `blender/anime_look.py`。

---

## 1. 时间（5 种）

| 时间 | 太阳高度 / 方位 | 太阳强度 / 颜色 | 天空 | 画面重点 | 旧预设 |
|---|---|---|---|---|---|
| 早上（7～8 点） | 12～20°，东 | 7～9，(1.0, 0.84, 0.66) | 淡蓝到淡粉，薄雾 | 长影子、空气透明、晨雾 | MORNING |
| 中午 / 下午（13～15 点） | 40～55°，南偏西 | 6～7，(1.0, 0.90, 0.76) | 深蓝，大积云 | **参考图的主要感觉**：强光、锐影、暖色 | DAY |
| 黄昏（日落前 30 分钟） | 6～12°，西 | 8～10，(1.0, 0.58, 0.30) | 橘、粉、紫渐变，云被照亮 | 逆光、光束、剪影、窗户开始亮灯 | DUSK |
| 蓝调时刻（日落后 20 分钟） | 太阳在地平线下 | 太阳 0，天空光为主 | 深蓝紫 | 灯光和天空一样亮，最有新海诚味道 | **新加** |
| 夜晚 | 月光很弱 | 0.1，冷蓝 | 深蓝，星星（城市里只有几颗） | 招牌、窗户、路灯、便利店的光；湿地面反射 | NIGHT |

- 东京的太阳方位：夏天日出在东北、日落在西北；冬天日出在东南、日落在西南。真实的东京地点要用**真实的太阳方位**（用经纬度、日期算；Blender 有内置的 Sun Position 插件可以按地点和时间放太阳）。
- 夜晚的灯：窗户随机亮（`lit_windows`）、路灯（暖白点光源）、招牌（Emission）、自动贩卖机（冷白）、便利店（冷白，很亮）。

## 2. 季节（4 种）

| 季节 | 植物 | 天空 | 地面 | 东京的典型画面 | 新宿附近的真实地点 |
|---|---|---|---|---|---|
| 春 | 樱花（粉白，花瓣飘落）、新绿 | 淡蓝、薄云、有点朦胧 | 花瓣落在地上、水面 | 樱花隧道、花瓣在光里飘 | 新宿御苑、目黑川（较远） |
| 夏 | 浓绿、蝉 | **巨大的积雨云**（《天气之子》最重要的天空）、强烈的蓝 | 热浪、雨后的积水 | 积雨云下的街道、雷雨、雨后天晴 | 整个新宿 |
| 秋 | **银杏黄**、红叶 | 高、清澈、卷云 | 黄色落叶铺满人行道 | 银杏大道、斜阳 | 明治神宫外苑银杏大道（新宿旁边） |
| 冬 | 落叶的枝干、常绿树 | 很蓝很干净，或灰白下雪 | **积雪**、结冰的反光 | 雪夜的路灯和便利店、圣诞灯饰 | 新宿南口的灯饰 |

- 季节主要改：**植物颜色和形状**（樱花 / 绿 / 黄 / 秃枝）、**地面**（花瓣 / 积水 / 落叶 / 积雪）、**天空**、**装饰**（夏祭灯笼、圣诞灯饰）。
- 植物要做成可以换的版本：同一棵树的 4 个季节（例如 `tokyo_props.py` 的树加一个 `season` 参数）。

## 3. 天气（4 种）

| 天气 | 怎么做 | 注意 |
|---|---|---|
| 晴 | 默认 | — |
| 阴 | 太阳很弱、很软（Angle 20～35°）、天空灰白、对比低 | 不要做成「扁」：阴天也要有前后深浅 |
| **雨**（《天气之子》的主题） | 湿地面（Roughness 0.05～0.2）+ 积水倒影（pass_index 2）+ 雨丝（细长的透明面片，pass_index 1）+ 水花 + 雨伞、湿的招牌倒影 | 雨丝不要太密，画面会脏；倒影是最重要的效果 |
| **雪** | 积雪：法线朝上的面加白色（Geometry Nodes 或着色器按法线 Z 混合）；雪花（小白点，近大远小）；屋顶、电线、栏杆上有雪；呼出的白气（人物不做，省略） | 雪夜 + 暖色路灯 + 便利店冷光 = 很美 |
| 雨后天晴（加分） | 湿地面 + 强烈阳光 + 天空有大块云和蓝天 + 光束 | 《天气之子》最经典的画面之一 |

## 4. 怎么组合（不要一次做全部）

- 理论上：5 时间 × 4 季 × 4 天气 = 80 种。**不需要全部做。**
- Phase 4 先做这一组（在 Phase 3 的同一个街角）：
  1. 夏 × 下午 × 晴（基准）
  2. 夏 × 黄昏 × 晴
  3. 夏 × 夜晚 × 雨
  4. 夏 × 下午 × 雨后天晴
  5. 春 × 下午 × 晴（樱花）
  6. 秋 × 黄昏 × 晴（银杏）
  7. 冬 × 夜晚 × 雪
  8. 冬 × 早上 × 晴（积雪、蓝天）
- 做成一张**对照表图**（2 行 × 4 列，每格 960×540 缩小），发给用户。用户选最喜欢的，再决定要补哪些。

## 5. 程序结构（在 `anime_look.py` 里）
```python
apply_conditions(scene, time="day", season="summer", weather="clear", location=(35.69, 139.70), date=None)
```
- `time` 决定太阳和天空；`season` 决定植物和装饰；`weather` 决定雨、雪、湿度、云量。
- 所有场景脚本加命令行参数：`--time dusk --season winter --weather snow`（保留旧的 `--day`、`--dusk` 等写法，兼容旧命令）。



---
---

<a id="file-anime-tokyo-tasks-readme-md"></a>

# 📄 文件：`anime-tokyo/tasks/README.md`（任务卡（派给 Gemini））

# 任务卡（Claude 用 delegate_task 派给 gemini-A / B / C）

> 每张卡是**一个完整、独立的任务**：做什么、怎么做、只能改哪些文件、交付什么、怎样算合格。
> 派任务的流程和要贴给 Gemini 的话：`anime-tokyo/guides/01_T3_ORCHESTRATION.md` §3、§4。
> 交付报告格式：同一份文件 §5。

## 任务一览

| 卡 | 阶段 | 谁 | 前置条件 | 可以同时做 |
|---|---|---|---|---|
| [P0_setup](P0_setup.md) | 0 准备 | **Claude** + 用户 | 无 | — |
| [P1A_research_youtube](P1A_research_youtube.md) | 1 研究 | gemini-A | P0 | P1B、P1C |
| [P1B_mailbox_light](P1B_mailbox_light.md) | 1 研究 | gemini-B | P0 | P1A、P1C |
| [P1C_plateau_shinjuku](P1C_plateau_shinjuku.md) | 1 研究 | gemini-C | P0 | P1A、P1B |
| [P2_hero_shot](P2_hero_shot.md) | 2 一张满意的图 ⭐ | gemini-B（gemini-A 辅助） | P1 全部 + 用户选好街角 | P3 的数据准备 |
| [P3_shinjuku_streets](P3_shinjuku_streets.md) | 3 真实新宿 | gemini-C（用 B 的画风套件） | P2 通过 | — |
| [P4_time_season_weather](P4_time_season_weather.md) | 4 时间季节天气 | gemini-B | P3 的一个街角 | P5 的模板建模 |
| [P5_interiors](P5_interiors.md) | 5 店铺室内 | gemini-B（画面）+ gemini-C（数据） | P2 套件；P1C 的店铺资料 | P4 |
| [P6A_tour_360](P6A_tour_360.md) | 6a 全景网站 | gemini-C | P3、P4、P5 通过 | — |
| [P6B_godot_walk](P6B_godot_walk.md) | 6b Godot 游戏 | gemini-C（烘焙：gemini-B） | P6a 通过（或用户决定跳过 6a） | — |

## 每张卡的固定结构
1. **目标**（一句话）
2. **开始前需要**
3. **先读**
4. **步骤**（编号，越细越好）
5. **只能改 / 新增的文件**
6. **不能做**
7. **交付**（文件、图片、报告）
8. **验收标准**（Claude 照这个检查；最后一条永远是「用户同意」）
9. **分支名**

## 全部卡都适用的规则
- 先读 `PLAN.md` §1、§2、§3、§10。
- 渲染图放 `anime-tokyo/renders/<卡编号>/`，编号命名：`01_xxx.jpg`、`02_xxx.jpg`……；预览 960×540 JPG，最终 1920×1080 PNG（另存一份 JPG 给手机看）。
- 每张最终图都要配一张**和参考图并排**的对比图（`compare_*.jpg`）。可以用 Blender 合成器、ImageMagick 或 Python（Pillow）拼。
- 不提交：参考图、别人的素材、下载的视频/字幕、`anime-tokyo/data/raw/` 里的东西、key。
- 不确定的方向问题：停下来，在交付报告的「需要决定的事」里写，不要自己决定。



---
---

<a id="file-anime-tokyo-tasks-p0-setup-md"></a>

# 📄 文件：`anime-tokyo/tasks/P0_setup.md`（任务卡（派给 Gemini））

# P0 · 准备：检查电脑、装好工具、测速度

**谁**：Claude（总指挥）亲自做，用户配合（有些步骤要用户点）。大约 30～60 分钟。
**目标**：确认用户的电脑能跑我们的 Blender 脚本，知道渲染一张图要多久，三个 Gemini 都接好。

## 开始前需要
- 用户在家，电脑开着 T3 Code。

## 先读
- `PLAN.md` 全文；`blender/HANDOFF.md`；`anime-tokyo/guides/01_T3_ORCHESTRATION.md`、`03_CPU_RENDERING.md`。

## 步骤
1. **问用户**电脑的操作系统（Windows / Mac）。按 `03_CPU_RENDERING.md` §1.1 让用户查 CPU、内存、核显，或者 Claude 自己在终端查：
   - Windows：`systeminfo`、`wmic cpu get name,numberofcores`、`wmic path win32_VideoController get name`
   - Mac：`sysctl -n machdep.cpu.brand_string`、`system_profiler SPDisplaysDataType`
2. 确认 `git`、`blender --version`（要 5.3.x）。没装的，告诉用户去哪里下载（blender.org），装好再继续。
3. 切分支：`git checkout claude/nice-brahmagupta-4fhqcw && git checkout -b anime-tokyo/main`。
4. 跑 `03_CPU_RENDERING.md` §1.2 的三个测试（Cycles 预览、Cycles 1080p 64 采样、EEVEE 预览），记录时间。
   - 1080p 那个可能要 10～30 分钟：先跑预览，告诉用户在等，1080p 放后台跑。
5. 让用户把参考文件放进 `anime-tokyo/references/private/`（目录结构见 `01_T3_ORCHESTRATION.md` §1.5），然后 `git status` 确认没有出现。
6. 确认 3 个 Gemini 实例（gemini-A/B/C）都能回答（`01_T3_ORCHESTRATION.md` §1.3 第 6 步）。
7. （可选）问用户要不要装 mcp-for-blender。
8. 让 gemini-A 照 `03_CPU_RENDERING.md` §3 写好 `anime-tokyo/scripts/render_queue.ps1`（Windows）或 `.sh`（Mac）——这是 P0 唯一派出去的小任务。

## 只能改 / 新增
- `anime-tokyo/renders/P0/`（测试图 + `REPORT.md`）
- `anime-tokyo/scripts/render_queue.ps1` 或 `render_queue.sh`
- `PLAN.md` §14 进度表、§5 硬件（填上真实配置）

## 交付（给用户看）
- 一段很短的中文报告：电脑配置、Cycles 预览多久、1080p 多久、EEVEE 能不能跑。
- 两张测试图（手机能看的 JPG）。
- 「接下来我会同时派三个 Gemini 做研究（Phase 1），大概 1～2 天。」

## 验收
- [ ] `anime-tokyo/renders/P0/REPORT.md` 有完整的表。
- [ ] 测试图跟仓库里 `blender/previews/` 的旧图长得一样（证明脚本在用户电脑上正常）。
- [ ] 三个 Gemini 都能用。
- [ ] 参考文件放好、没被 git 追踪。

## 分支
`anime-tokyo/main`（P0 直接在这里提交）



---
---

<a id="file-anime-tokyo-tasks-p1a-research-youtube-md"></a>

# 📄 文件：`anime-tokyo/tasks/P1A_research_youtube.md`（任务卡（派给 Gemini））

# P1A · 研究：看完「Blender anime background」教程，写成做法说明

**谁**：gemini-A　**大约**：1～2 天
**目标**：把 YouTube 上最好的 Blender 动漫背景教程看完，整理出**我们在 Cycles（CPU）上能用的**具体做法和参数。这是用户说的「**最重要**」的研究。

## 开始前需要
- P0 完成。

## 先读
- `PLAN.md` §1、§2、§3、§7。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（这次研究要**更新**它）。
- 参考图的说明（`PLAN.md` §3 的表）。如果可以看图片：`anime-tokyo/references/private/mailbox/`。

## 步骤
1. **列清单**：`PLAN.md` §7.1 的 17 个视频 + 自己在 YouTube 搜这些再找 10～15 个（只要近 3 年、Blender 4.x/5.x 的优先）：
   - 频道：Mix 3D Design、CG DASH（CGDASH）、YisenCinema、mclelun、Lightning Boy Studio、Comfee
   - 关键词：`blender anime background`、`blender shinkai style`、`blender anime rain`、`blender anime city`、`blender anime sky clouds`、`blender ghibli background`、`blender anime street japan`、`blender cycles anime look`
2. **每个视频怎么「看」**（选能用的方法）：
   - (a) 在 Gemini 网页版/App 贴链接，问：「按时间戳列出这个教程在 Blender 里的每一步操作和具体参数（灯光强度、角度、颜色值、节点连接、合成器节点和数值）。」
   - (b) 命令行只下载字幕：`yt-dlp --skip-download --write-auto-subs --sub-langs "en.*,ja.*,zh.*" -o "anime-tokyo/research/videos/%(id)s" <链接>`（这个文件夹在 .gitignore 里）。
   - (c) 需要看画面：`yt-dlp -f "bv*[height<=720]" -o "anime-tokyo/research/videos/%(id)s.mp4" <链接>`，再 `ffmpeg -i x.mp4 -vf fps=1/10 anime-tokyo/research/videos/%(id)s_%04d.jpg` 每 10 秒抽一帧给模型看。
   - **不要提交**视频、字幕、截图。
3. **每个视频写一节**到 `anime-tokyo/research/YOUTUBE_NOTES.md`：
   ```markdown
   ## [视频标题](链接) · 频道 · 长度 · 上传年份
   - 相似度（跟用户的参考图，1～5 分）：x，原因：...
   - 引擎：Cycles / EEVEE / 两者；Blender 版本：
   - 要点（带时间戳）：
     - 03:12 灯光：Sun 强度 x，角度 x，颜色 #xxxxxx ...
     - 07:40 材质：...（节点链）
     - 12:05 合成器：...（节点和数值）
   - Cycles CPU 能不能做：能 / 不能（原因：用了 Shader to RGB / EEVEE 专用 …）/ 部分
   - 我们可以直接拿来用的：...
   ```
4. **读文章**：`PLAN.md` §7.2 全部，同样做笔记（可以写在同一个文件最后）。
5. **综合**：写 `anime-tokyo/research/LOOK_RECIPE.md`：
   - 一份「照着做就能出效果」的步骤：灯光 → 材质 → 天空 → 后期 → 构图；
   - 每一步写**具体数值**和来源（视频 + 时间戳）；
   - 分清楚：Cycles CPU 能做的 / 只有 EEVEE 能做的（需要显卡）/ 需要手绘的；
   - 最后列出「跟我们旧代码（`blender/tokyo_alley.py`）不一样的地方」——这是给 gemini-B 改代码用的。
6. **更新** `anime-tokyo/guides/02_LOOK_GUIDE.md`：把研究得到的数值填进去，改过的地方注明来源。**不要删掉**原有内容，用「研究后更新：」标出。
7. **挑出前 3 名**：最像参考图、而且 Cycles 能做的 3 个教程，写在 LOOK_RECIPE.md 最前面，给 gemini-B 优先跟着做。

## 只能改 / 新增
- `anime-tokyo/research/YOUTUBE_NOTES.md`（新）
- `anime-tokyo/research/LOOK_RECIPE.md`（新）
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（更新）

## 不能做
- 不改任何 `blender/*.py`。
- 不提交视频、字幕、截图、教程的工程文件或素材。
- 不要把「付费教程、付费素材」写成必须的步骤（可以记下来，标「付费」）。

## 交付
- 上面三个文件 + 交付报告。
- 报告里列：看了几个视频、前 3 名是哪三个、最重要的 5 个发现。

## 验收
- [ ] 至少 25 个视频有笔记，每个都有相似度分数和时间戳。
- [ ] LOOK_RECIPE.md 每一步都有数值和来源。
- [ ] 明确标出哪些需要 EEVEE / 显卡。
- [ ] Claude 看完能直接写给 gemini-B 的修改清单。
- [ ] 用户看了前 3 名视频的截图（Claude 发给用户），同意方向。

## 分支
`anime-tokyo/p1a-research`



---
---

<a id="file-anime-tokyo-tasks-p1b-mailbox-light-md"></a>

# 📄 文件：`anime-tokyo/tasks/P1B_mailbox_light.md`（任务卡（派给 Gemini））

# P1B · 研究：拆解 AnimeHallway，在 Cycles 里重现「橘色信箱」的光

**谁**：gemini-B　**大约**：1～2 天
**目标**：搞清楚参考作品的灯光、材质、合成是怎么做的，并且**用最简单的场景（一个盒子、一面墙、一道光）**在我们的 Cycles CPU 环境里做出同样的光感。

## 开始前需要
- P0 完成；参考文件在 `anime-tokyo/references/private/`。

## 先读
- `PLAN.md` §2、§3、§10。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（全部）、`03_CPU_RENDERING.md` §2。
- `blender/HANDOFF.md`（踩过的坑）。

## 步骤

### 第一部分：拆解 AnimeHallway.blend（安全地打开）
1. ⚠️ **安全**：.blend 文件可以带自动运行的脚本。**不要**直接双击打开。用命令行、禁止脚本：
   ```
   blender -b --factory-startup --disable-autoexec -P anime-tokyo/research/dump_blend.py -- anime-tokyo/references/private/animehallway/AnimeHallway.blend
   ```
   （`--disable-autoexec`（简写 `-Y`）= 禁止自动执行 .blend 里的脚本。如果 5.3 的参数名不同，用 `blender --help` 查，**不要**省略这一步。）
   `dump_blend.py` 由你来写：用 `bpy.ops.wm.open_mainfile(filepath=..., load_ui=False, use_scripts=False)` 打开，然后把下面这些**打印成文字**。
2. 记录（写进 `anime-tokyo/research/ANIMEHALLWAY_BREAKDOWN.md`）：
   - 渲染引擎、采样、Color Management（View Transform、Look、Exposure、Gamma）；
   - 每个灯：类型、强度、颜色、角度/大小、位置和方向；
   - World：节点树（每个节点的类型和数值）；
   - 每个材质：节点树（类型、数值、连接）；用了哪些贴图（只记文件名）；
   - 合成器：节点树（顺序、每个节点的数值）——特别注意 Kuwahara 的大小、Glare 的类型和阈值；
   - 相机：焦距、位置、角度；
   - 模型：有没有倒角、多少面。
3. 渲染一张 AnimeHallway 原样的图（960×540，Cycles CPU；如果它是 EEVEE 的，也用 EEVEE 试一次）→ `anime-tokyo/renders/P1B/01_animehallway_original.jpg`。**这张图只放本地，不提交**（是别人的作品）→ 存到 `anime-tokyo/references/private/renders/`。
4. 打开 `Compositing.psd`（用 Krita 或 GIMP 等免费软件，或 Python `psd-tools`），记录图层顺序、混合模式、不透明度 → 写进同一份 BREAKDOWN。

### 第二部分：重现信箱的光（我们自己的场景）
5. 写 `blender/look_tests/mailbox_light.py`（新文件，我们自己的代码）：
   - 一面墙（3m × 3m，奶油色，带水彩纹理）、地面一角、一个简单的盒子（信箱大小 0.35 × 0.25 × 0.45m，橘色 (1.0, 0.45, 0.12)，倒角 0.01m）、墙上方伸出一块屋檐（制造光影分界线）；
   - 一个 Sun：起点值看 `02_LOOK_GUIDE.md` §3.1；
   - World：蓝紫天空光（§3.2）；
   - 合成：§6 的顺序；
   - 命令行参数：`--res`、`--samples`、`--render`（照旧脚本的 `apply_cli` 写法，或直接 `import tokyo_alley as ta` 用 `ta.apply_cli`）。
6. 迭代：每次只改**一个**东西，渲染 960×540，存 `anime-tokyo/renders/P1B/NN_<改了什么>.jpg`，在 `anime-tokyo/research/MAILBOX_ITERATIONS.md` 记一行：改了什么、数值、看起来更像还是更不像。至少 10 次迭代。
   建议的顺序：
   1) 太阳角度和方向（让光斜切过墙面）；2) 太阳 Angle（影子锐利度）；3) 太阳强度和颜色；4) World 颜色（影子的颜色）；5) View Transform（Standard vs AgX）；6) 墙面纹理；7) 倒角；8) Glare；9) 颗粒和暗角；10) 调色。
7. 最终：1920×1080，跟参考图**并排**的对比图 → `anime-tokyo/renders/P1B/compare_final.jpg`（参考图那一半**不提交**：对比图放 `references/private/`；提交的版本只放我们的图，或者用文字描述差距）。

## 只能改 / 新增
- `anime-tokyo/research/dump_blend.py`、`ANIMEHALLWAY_BREAKDOWN.md`、`MAILBOX_ITERATIONS.md`（新）
- `blender/look_tests/mailbox_light.py`（新）
- `anime-tokyo/renders/P1B/`（只放我们自己的渲染图）

## 不能做
- 不改 `blender/tokyo_*.py`（旧场景保持不变）。
- 不提交 AnimeHallway 的任何文件、它的渲染图、参考图、PSD。
- 不用 `--flat`（用户否定过）。
- 不用重 Kuwahara（> 2）。

## 交付
- 两份文字记录 + mailbox_light.py + 迭代图 + 最终图 + 交付报告。
- 报告最重要的部分：「我们的图跟参考图比，**还差什么**」（诚实写 3～5 条）。

## 验收
- [ ] BREAKDOWN 完整（灯、World、材质、合成器都有数值）。
- [ ] 打开 .blend 时禁止了脚本（报告里写出用的命令）。
- [ ] 至少 10 次有记录的迭代。
- [ ] 最终图过 `PLAN.md` §10 清单的 1～5 条。
- [ ] **用户看最终图说「光的感觉对了」**（或指出哪里不对 → 继续迭代）。

## 分支
`anime-tokyo/p1b-mailbox`



---
---

<a id="file-anime-tokyo-tasks-p1c-plateau-shinjuku-md"></a>

# 📄 文件：`anime-tokyo/tasks/P1C_plateau_shinjuku.md`（任务卡（派给 Gemini））

# P1C · 研究：新宿的真实数据进 Blender（一个网格）+ 店铺资料

**谁**：gemini-C　**大约**：1～2 天
**目标**：证明「真实的新宿」能进 Blender：下载一个 1km 网格的 PLATEAU 建筑，导入、对齐、截图；下载新宿的店铺资料并整理。**这次不做画风**，只要白模正确。

## 开始前需要
- P0 完成；用户的电脑能上 geospatial.jp、overpass-api.de（云端不行，家里可以）。
- 硬盘空间：至少 10GB 空闲（PLATEAU 压缩包很大）。

## 先读
- `PLAN.md` §1、§2、§6.3。
- `anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md`（全部，这是这张卡的说明书）。
- `anime-tokyo/DATA_SOURCES.md`（来源和版权）。

## 步骤
1. **读官方教程**：PLATEAU Learning TOPIC 8-1、8-2（Blender）和 TOPIC 30（GIS Converter）。把关键步骤用中文补进 `04_PLATEAU_TO_BLENDER.md` §4「方法 C」（云端打不开，所以那里是空的）。
2. **算网格**：`python anime-tokyo/scripts/meshcode.py 35.6896 139.7006` → 应该得到 `53394526`。
3. **下载**：照 `04` §3。只要 `53394526` 的 bldg（建筑），以及同一网格的 tran（道路）、dem（地形）如果有。放 `anime-tokyo/data/raw/plateau/`。记下：数据集名称、年度、下载网址、文件大小、日期 → 写进 `anime-tokyo/data/SOURCES_LOG.md`（新文件，提交）。
4. **转换和导入**：先试方法 A（PLATEAU GIS Converter → glb），不行再试方法 B 的插件。每种方法记录：成功/失败、错误信息、花了多久。
5. **对齐**：
   - 确定局部原点（新宿站东口，约 35.6906, 139.7008），用 `pyproj` 算 EPSG:6677 坐标（`pip install pyproj`；`Transformer.from_crs(4326, 6677, always_xy=True).transform(139.7008, 35.6906)`），填进 `anime-tokyo/data/origin.json`。
   - 导入的建筑减去原点，地面高度归零。
   - 写成脚本 `blender/plateau_import.py`：参数 `--glb <路径> --origin anime-tokyo/data/origin.json --out <.blend>`，可以重复跑。
6. **检查**（`04` §4「导入后马上检查」的四项），截图：
   - `anime-tokyo/renders/P1C/01_top.jpg`（俯视，跟地图同比例）；
   - `02_bird.jpg`（45° 鸟瞰，能看出新宿三丁目、伊势丹一带的街区形状）；
   - `03_street.jpg`（站在街上人眼高度，看到真实的街道两边）。
   - 白模就好，用简单的灰色材质 + 一个太阳。
7. **店铺资料**：
   - 用 `anime-tokyo/scripts/overpass/shinjuku_shops.overpassql` 下载（`04` §6.2）→ `anime-tokyo/data/raw/osm/`；
   - 写 `anime-tokyo/scripts/build_shops_json.py`：读 Overpass 结果 → 输出 `anime-tokyo/data/shops_shinjuku.json`（格式见 `guides/06_INTERIORS.md` §3；`template` 先按规则填）；
   - 写 `anime-tokyo/data/shinjuku_shops_summary.md`：总数、按类型统计表（前 20 类）、拉面店和便利店的数量、有 `opening_hours` 的比例、有 `level` 的比例、前 50 个店名（只要名字和类型）。
   - 版权：`shops_shinjuku.json` 是 OSM 衍生数据（ODbL）→ 文件旁边放 `anime-tokyo/data/LICENSE_OSM.md` 写清楚「© OpenStreetMap contributors, ODbL」。
8. （可选）用 BlenderGIS 叠 OSM 道路，看跟 PLATEAU 建筑对不对得上 → `04_overlay.jpg`。

## 只能改 / 新增
- `anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md`（补充实际步骤）
- `anime-tokyo/data/SOURCES_LOG.md`、`origin.json`、`shops_shinjuku.json`、`shinjuku_shops_summary.md`、`LICENSE_OSM.md`
- `anime-tokyo/scripts/build_shops_json.py`
- `blender/plateau_import.py`
- `anime-tokyo/renders/P1C/`

## 不能做
- 不提交 `anime-tokyo/data/raw/` 里的任何东西（PLATEAU 原始数据、Overpass 原始结果）。
- 不提交转换后的大 .glb / .blend（> 20MB 的先问 Claude）。
- 不改画风相关的代码。
- 不爬 Google 地图、街景、食べログ。

## 交付
- 截图 3～4 张 + 上面的文件 + 交付报告。
- 报告写：用了哪个导入方法、遇到什么问题、建筑数量、高度范围、位置误差（目测，跟航拍比大概差几米）。

## 验收
- [ ] 俯视图的街区形状跟地图一致；高楼和低层住宅高度合理。
- [ ] `plateau_import.py` 可以重复跑出同一个结果。
- [ ] 店铺统计表完整；JSON 格式正确（`python -m json.tool` 能读）。
- [ ] 没有提交原始数据。
- [ ] 用户看了街道视角截图，认得出「这是新宿」。

## 分支
`anime-tokyo/p1c-plateau`



---
---

<a id="file-anime-tokyo-tasks-p2-hero-shot-md"></a>

# 📄 文件：`anime-tokyo/tasks/P2_hero_shot.md`（任务卡（派给 Gemini））

# P2 · 一张图做到用户满意 ⭐（最重要，不过关不往下走）

**谁**：gemini-B（主要）；gemini-A 辅助找参考和对比；Claude 每天把图发给用户。
**大约**：3～7 天，看用户什么时候说「对」。
**目标**：在一个**真实的东京角落**，做出一张 1920×1080 的图，用户看了说「**对，就是这个感觉**」。然后把做法整理成「画风套件」`blender/anime_look.py`。

## 开始前需要
- P1A、P1B、P1C 都完成，用户看过。
- **用户选好了街角**（Claude 发三个选项给用户选）：
  1. 新宿附近的平交道 + 电车（用户最喜欢电车；我们已经有 `tokyo_crossing.py`）；
  2. 思い出横丁的小巷（用户喜欢最初的小巷；已经有 `tokyo_alley.py`）；
  3. 《天气之子》的一个地点（`anime-tokyo/data/places/weathering_with_you.json`，坐标要先核对）。

## 先读
- `PLAN.md` §1～§3、§10。
- `anime-tokyo/research/LOOK_RECIPE.md`（P1A 的成果，**照这个做**）。
- `anime-tokyo/research/MAILBOX_ITERATIONS.md`（P1B 的成果：哪些参数有效）。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`。

## 步骤
1. **做场景**（新文件 `blender/hero_<地点>.py`）：
   - 基于用户选的旧脚本（复制后改，不改旧文件），或基于 P1C 的 PLATEAU 白模 + 物件库。
   - **镜头要近**（参考图是近景）：35～50mm，主体占画面 1/3 以上；前景有东西框住画面。
   - 位置要真实：在报告里附地图截图，标出相机位置和方向。
2. **照 LOOK_RECIPE 改灯光、材质、天空、合成**，同 P1B 的迭代方法：每次改一个东西，960×540 渲染，记录在 `anime-tokyo/research/HERO_ITERATIONS.md`。
3. **每天**给 Claude 交 2～3 张最好的版本（960×540），Claude 发给用户问意见。
   - 发给用户的时候，每张图配一句「这张跟上一张的差别是 X」。
   - 用户的意见原话记在 `HERO_ITERATIONS.md`。
4. 用户说「方向对了」→ 出 1920×1080、128～256 采样的最终图（PNG + JPG）。
5. **用户说「对，就是这个感觉」之后**，整理画风套件 `blender/anime_look.py`（规格见 `02_LOOK_GUIDE.md` §9）：
   - 所有用户确认过的数值放在 `PRESETS` 里，加注释说明「用户 YYYY-MM-DD 确认」；
   - 用套件重新渲染这张图，**要跟最终图一模一样**（像素差 < 1%）；
   - 更新 `02_LOOK_GUIDE.md`，把最终数值写进去。

## 只能改 / 新增
- `blender/hero_<地点>.py`、`blender/anime_look.py`（新）
- `anime-tokyo/research/HERO_ITERATIONS.md`
- `anime-tokyo/guides/02_LOOK_GUIDE.md`
- `anime-tokyo/renders/P2/`

## 不能做
- 不改旧的 `blender/tokyo_*.py`（用户喜欢的旧图要能重现）。
- 不用 `--flat`；Kuwahara ≤ 1.5。
- 不要一次改很多东西（用户说「不对」时会不知道是哪个改动造成的）。
- 不用真实品牌 logo；招牌只用文字。

## 交付
- 最终图 1920×1080（PNG + JPG）+ 并排对比图 + `anime_look.py` + 迭代记录 + 交付报告。

## 验收
- [ ] 过 `PLAN.md` §10 全部 9 条。
- [ ] `anime_look.py` 能重现最终图。
- [ ] **用户原话说「对」**（记在 HERO_ITERATIONS.md）。

## 分支
`anime-tokyo/p2-hero`



---
---

<a id="file-anime-tokyo-tasks-p3-shinjuku-streets-md"></a>

# 📄 文件：`anime-tokyo/tasks/P3_shinjuku_streets.md`（任务卡（派给 Gemini））

# P3 · 真实的新宿：5 个街角

**谁**：gemini-C（用 gemini-B 的 `anime_look.py`）　**大约**：1～2 周
**目标**：PLATEAU 新宿（先 1 个网格，再 3×3）套上画风套件，加上街道细节，在 5 个真实街角各出一张 1920×1080，用户认得出是新宿、而且画风跟 P2 一样。

## 开始前需要
- P2 通过（`blender/anime_look.py` 存在，用户确认过）。
- P1C 的 `plateau_import.py`、`origin.json`、`shops_shinjuku.json`。

## 先读
- `anime-tokyo/guides/04_PLATEAU_TO_BLENDER.md` §5～§8（这张卡的说明书）。
- `anime-tokyo/guides/02_LOOK_GUIDE.md` §4（材质）、§7（构图）。
- `blender/tokyo_props.py`（物件库有什么）。

## 步骤
1. `blender/plateau_scene.py`：照 `04` §7 的 10 个步骤，**按顺序做，每一步截图**：
   清理 → 分开建筑 → 读属性 → 倒角 → 分配材质（用 `anime_look.make_material`）→ 地面道路 → 近处细节 → 招牌 → 地标 → 远景。
2. 参数：`--mesh 53394526 --camera <街角名> --time day --res ... --samples ... --render ...`。
3. 5 个街角的相机（写进 `anime-tokyo/data/cameras_shinjuku.json`：名字、经纬度、高度、朝向、焦距）：
   1. 新宿站东口广场；2. 新宿大ガード下；3. 歌舞伎町一番街拱门（只做拱门造型，不复制商标）；4. 思い出横丁；5. 新宿三丁目住宅区小路。
   （有的在 `53394525`、`53394536`，那时扩展到 3×3。）
4. 地标单独建模：`blender/landmarks/<名字>.py`。
5. 每个街角：960×540 预览给 Claude → 用户看 → 1920×1080 最终。
6. 每张附：地图截图（相机位置和方向箭头）。

## 只能改 / 新增
- `blender/plateau_scene.py`、`blender/landmarks/`、`blender/tokyo_props.py`（只能**新增**物件，不能改旧物件的外观）
- `anime-tokyo/data/cameras_shinjuku.json`
- `anime-tokyo/renders/P3/`

## 不能做
- 不改 `anime_look.py` 的画风数值（要改的话请 gemini-B 改，而且要用户同意）。
- 不提交原始数据和大文件。
- 不用真实 logo、不复制广告牌内容。

## 验收
- [ ] 5 张 1920×1080，画风跟 P2 一致（Claude 并排比较）。
- [ ] 位置、街道形状跟地图对得上；没有浮空、穿模。
- [ ] 过 `PLAN.md` §10。
- [ ] 用户认得出每个街角，说可以。

## 分支
`anime-tokyo/p3-shinjuku`



---
---

<a id="file-anime-tokyo-tasks-p4-time-season-weather-md"></a>

# 📄 文件：`anime-tokyo/tasks/P4_time_season_weather.md`（任务卡（派给 Gemini））

# P4 · 时间、季节、天气

**谁**：gemini-B　**大约**：1 周
**目标**：在 P3 的一个街角，做出 `guides/08_TIME_SEASON_WEATHER.md` §4 的 8 种组合，拼成对照表给用户。

## 开始前需要
- P3 至少一个街角通过（用户选一个最喜欢的）。

## 先读
- `anime-tokyo/guides/08_TIME_SEASON_WEATHER.md`（全部）、`02_LOOK_GUIDE.md`。

## 步骤
1. 在 `blender/anime_look.py` 加 `apply_conditions(scene, time, season, weather, location, date)`（`08` §5）。
2. 加「蓝调时刻」预设；太阳位置改用真实的经纬度和日期计算（Sun Position 插件或自己算）。
3. 物件库加季节版本：樱花树、银杏（黄）、秃枝；地面的花瓣、落叶、积雪；雨丝、积水、雪花（旧代码已有部分：`precip="rain"/"snow"`、`wet`）。
4. 场景脚本加参数 `--time --season --weather`，保留旧的 `--day` 等。
5. 渲染 8 种组合（960×540 先，用户选完再出 1080），拼成 2×4 对照表 `anime-tokyo/renders/P4/grid.jpg`。
6. 用户选喜欢的 → 那几张出 1920×1080。

## 只能改 / 新增
- `blender/anime_look.py`（加功能，**不改**用户确认过的 P2 数值）、`blender/tokyo_props.py`（加季节版本）、场景脚本的参数
- `anime-tokyo/renders/P4/`

## 验收
- [ ] 8 种组合都有，对照表清楚。
- [ ] 夏 × 下午 × 晴 跟 P3 的图一样（证明没破坏原来的画风）。
- [ ] 雨有倒影；雪有积雪；樱花和银杏的颜色漂亮。
- [ ] 没有变扁（阴天、雨天也有深浅）。
- [ ] 用户说可以。

## 分支
`anime-tokyo/p4-conditions`



---
---

<a id="file-anime-tokyo-tasks-p5-interiors-md"></a>

# 📄 文件：`anime-tokyo/tasks/P5_interiors.md`（任务卡（派给 Gemini））

# P5 · 店铺室内：便利店、拉面店

**谁**：gemini-B（室内建模、画面）+ gemini-C（`shops_shinjuku.json`、模板选择逻辑）
**大约**：1～2 周
**目标**：可以「走进去」的两种店，各做到用户满意：街上看店门 → 门口 → 店里面，三张图，白天和夜晚。

## 开始前需要
- P2 的 `anime_look.py`；P1C 的 `shops_shinjuku.json`。

## 先读
- `anime-tokyo/guides/06_INTERIORS.md`（全部，这张卡的说明书）。
- `PLAN.md` §7.1 的 #2（Anime Room Breakdown）和 #7（interior scene）。

## 步骤
### gemini-B
1. `blender/interiors/convenience.py`：照 `06` §2.1 的布局。先做一间固定的，做到漂亮。
2. 三张图（白天）：街上看店门、门口、店里面 → 用户看。
3. 夜晚版：店里冷白光照到外面湿地面上。
4. 用户满意后：参数化（宽、深、种子 → 货架数量、颜色、商品排列不同）。
5. 同样做 `blender/interiors/ramen.py`（`06` §2.2）。
6. 每间店再出一张 360° 全景（4096×2048，给 P6A 用）。

### gemini-C
7. `build_shops_json.py` 加模板选择规则（`06` §3），`variant_seed` 用店的 OSM id 算（同一家店每次生成一样）。
8. 选新宿真实的一家便利店、一家拉面店（OSM 资料里），用它们的真实店名（文字）做招牌和店内菜单。

## 只能改 / 新增
- `blender/interiors/`、`anime-tokyo/scripts/build_shops_json.py`、`anime-tokyo/data/shops_shinjuku.json`
- `anime-tokyo/renders/P5/`

## 不能做
- 不用真实连锁店的 logo、商品包装、制服设计。商品名用我们自己写的。
- 不用 Google 地图、食べログ的照片当参考（用户自己拍的可以，放 `references/private/`）。

## 验收
- [ ] 两种店 × 三张 × 白天夜晚。
- [ ] 画风跟街道一致；室内灯光的颜色对（便利店冷白、拉面店暖黄）。
- [ ] 没有任何真实 logo。
- [ ] 用户说「对」。

## 分支
`anime-tokyo/p5-interiors`



---
---

<a id="file-anime-tokyo-tasks-p6a-tour-360-md"></a>

# 📄 文件：`anime-tokyo/tasks/P6A_tour_360.md`（任务卡（派给 Gemini））

# P6A · 360° 全景漫步网站

**谁**：gemini-C（网页、批量渲染脚本）；gemini-B 检查全景画面　**大约**：1～2 周（主要是渲染时间）
**目标**：一个在浏览器打开就能「走」的网站：沿着新宿的一条街，一点一点往前走，360° 转头看，可以切换时间，可以进一家店。

## 开始前需要
- P3、P4、P5 通过。
- Phase 0 的渲染速度表（估算总渲染时间，超过 2 天的要问用户）。

## 先读
- `anime-tokyo/guides/07_TOUR_360.md`（全部，这张卡的说明书）。
- `anime-tokyo/guides/03_CPU_RENDERING.md` §3（排队）、§5（租云电脑要先问）。

## 步骤
1. 跟用户确认路线（Claude 在地图上画一条 50m 的试做路线发给用户）。
2. `anime-tokyo/tour/route.json`：试做 8 个点 + 1 家店的店内点。
3. `blender/tour_render.py`：读 route.json，对每个点 × 每个时间渲染等距柱状全景（`07` §1 的设置）。
4. 先渲染 2048×1024 预览全部点（白天），做网页，用户试走。
5. `anime-tokyo/tour/build_tour.py` → `tour.json`；`index.html` + `tour.js` + `style.css`；Pannellum 放 `vendor/pannellum/`（保留它的 LICENSE）。
6. 时间切换按钮（保持视角）、进店热点、手机触控和陀螺仪。
7. 用户满意后：4096×2048、白天 + 黄昏 + 夜晚。
8. 本地测试：`python -m http.server 8000 --directory anime-tokyo/tour`。
9. 发布（GitHub Pages 或别的）**先问用户**。

## 只能改 / 新增
- `anime-tokyo/tour/`（图片除外）、`blender/tour_render.py`

## 不能做
- 不把几百 MB 的全景图提交进主仓库。
- 没问用户不发布到公开网址。

## 验收
- [ ] 电脑和手机都能打开、能走、能转头、能进店、能切换时间。
- [ ] 热点方向正确（往前走的箭头在前面）。
- [ ] 全景没有明显接缝或扭曲；天空在全景里不穿帮。
- [ ] 用户自己走一遍，说可以。

## 分支
`anime-tokyo/p6a-tour`



---
---

<a id="file-anime-tokyo-tasks-p6b-godot-walk-md"></a>

# 📄 文件：`anime-tokyo/tasks/P6B_godot_walk.md`（任务卡（派给 Gemini））

# P6B · Godot：可以自由走动的东京（游戏 + 网页）

**谁**：gemini-C（Godot 项目、脚本、导出）；gemini-B（Blender 烘焙光照图）
**大约**：2～4 周
**目标**：用户在自己的电脑（没有独立显卡）和浏览器里，像游客一样在新宿自由走动，可以进店，可以切换早上、下午、黄昏、夜晚和季节、天气。画面要接近 Blender 渲染图。

## 开始前需要
- P6A 通过，或用户决定跳过 P6A。
- 装好 **Godot 4.8 标准版**（不要 .NET 版）+ 导出模板。

## 先读
- `anime-tokyo/guides/05_GODOT_PIPELINE.md`（全部，这张卡的说明书；里面的 Godot 事实核对过官方文档）。

## 步骤（每一步都要用户试玩确认才进下一步）
### 6b-0 测试（最重要：确认用户的电脑跑得动、画面对）
0. 照 `05_GODOT_PIPELINE.md` §11 装 Godot 的 skill 和 MCP（gamedev-skills 的 router + godot、godogen 的 engine-guide、godot-mcp、godot-ai）。装之前 Claude 先看 skill 内容。
1. gemini-B：P2 的街角做 UV2、烘焙白天光照图（`05` §4.2、§4.3），导出 .glb。
2. gemini-C：新 Godot 项目 `godot/`（Renderer = **Compatibility**），`baked_lit.gdshader`、`player.gd`（`05` §6.1、§6.2），导入 .glb，换材质。
3. 同一个相机位置：Blender 渲染图 vs Godot 截图，并排 → `anime-tokyo/renders/P6B/00_compare.jpg`。差太多（颜色、亮度）就回去调烘焙的颜色空间和 `light_gain`，把结论写回 `05` §4.3。
4. 在用户电脑测帧数（桌面版 + 网页版本地测试），填 `05` §9 的表。
### 6b-1 一条街
5. P3 的一个街区（100m）+ 4 个时间的光照图 + `time_weather.gd` 的 `set_time` + 时间切换 UI。
### 6b-2 进店
6. `door.gd` + P5 的便利店、拉面店（室内单独烘焙）。
### 6b-3 季节和天气
7. 雪（`snow_mask` + 雪粒子）、雨（`wetness` + 雨粒子 + 雨声）、樱花、银杏。粒子用 CPUParticles3D。
### 6b-4 扩大
8. `block_streamer.gd`，3×3 网格。
### 6b-5 发布
9. 网页版（单线程，不需要特殊服务器设置）+ Windows/Mac 桌面版。公开发布前**问用户**。

## 只能改 / 新增
- `godot/`（全部）、`blender/bake/`（烘焙和导出脚本）
- `anime-tokyo/guides/05_GODOT_PIPELINE.md`（把「⚠️ 待测」改成实测结果）
- `anime-tokyo/renders/P6B/`

## 不能做
- 不用 C#（网页版不支持）。
- 不用 Forward+ 独有的功能（体积雾、SSR、CompositorEffects 等）——网页版只有 Compatibility。
- 不在 Godot 里做即时阴影代替烘焙（用户电脑跑不动，画面也不像 Blender）。
- 不提交没授权的音效、素材；大文件先问 Claude。

## 验收
- [ ] 6b-0：Godot 截图跟 Blender 渲染图看起来是同一张画（Claude 并排检查）；用户电脑 ≥ 30 fps。
- [ ] 每一步：用户自己在电脑（和手机浏览器）上走一走，说可以。
- [ ] `05` 里所有「⚠️ 待测」都更新成实测结果。

## 分支
`anime-tokyo/p6b-godot`



---
---

<a id="file-anime-tokyo-data-sources-md"></a>

# 📄 文件：`anime-tokyo/DATA_SOURCES.md`（附录（资料））

# Data sources: everything we know about "what is where" in Tokyo

> Appendix to `../PLAN.md`. Used in Phase 3 (Tokyo into Blender) and Phase 5 (interiors).

> The data hosts below were **not reachable from the cloud session** that wrote this file. Downloads run on the
> owner's home machine. Raw data is large: never commit it to git
> (`data/raw/` is ignored).

## A. City geometry (the "every building" part)

### A1. Project PLATEAU (MLIT): the 3D city model of Japan ★ main source
- **What:** every building in Tokyo's 23 wards, with its footprint, height, storey count and use (`bldg:usage`). It is **LOD2** in central
  districts, with roof shapes and aerial roof and wall photo textures. Also roads (LOD1–3), bridges, rail, urban facilities (signals,
  benches, signs…), vegetation (single trees) and underground malls (Shinjuku and Shibuya station areas). Coverage varies by
  district; facilities and vegetation were modelled first in 西新宿, 大丸有, 南大沢 and the bay area (豊洲, 竹芝).
- **Where:**
  - [PLATEAU](https://www.mlit.go.jp/plateau/en/);
  - [open data by city](https://www.mlit.go.jp/plateau/open-data/);
  - [G-Spatial catalogue](https://www.geospatial.jp/ckan/dataset/plateau) (the Tokyo 23 wards dataset is `plateau-tokyo23ku`);
  - [PLATEAU VIEW](https://plateauview.mlit.go.jp/) to preview the data;
  - the PLATEAU data catalog API, which jeantimex/tokyo's `npm run fetch` already calls, per 3rd-level mesh.
- **Formats:** CityGML (the master format; this is what the pipeline reads), 3D Tiles, MVT and FBX/OBJ.
- **Licence:** PLATEAU's terms (CC BY 4.0 compatible). Credit: `出典：国土交通省 Project PLATEAU`.
- **Gotchas:**
  - Tokyo lists a mesh under every ward it touches → deduplicate by `gml:id` (the pipeline does this already).
  - Tokyo's own "road LOD2" equals the national LOD3.
  - PLATEAU 3D Tiles use `CESIUM_RTC` → apply the offset yourself if you load them directly.

### A2. OpenStreetMap ★ main source for "what is this place"
- **What:**
  - the road graph (lanes, one-way, layer, bridges, tunnels), railways, stations and platforms;
  - parks, water and trees;
  - **shops and POIs with name, `shop=*` / `amenity=*` type, `brand`, `cuisine`, `opening_hours` and `level`**;
  - building levels and roof shapes;
  - signals and crossings.
- **Where:**
  - the Overpass API (`https://overpass-api.de/api/interpreter`, or the community instance listed on
    [OSM wiki: Japan](https://wiki.openstreetmap.org/wiki/Japan));
  - bulk download from the [Geofabrik Kanto extract](https://download.geofabrik.de/asia/japan/kanto.html).
- **Licence:** **ODbL**. Credit: `© OpenStreetMap contributors`. If we publish a *derived database* (for example our shop list
  JSON), it must stay under ODbL. The game code itself can stay MIT.
- **Japanese chain naming conventions:** [OSM wiki: JA:Naming sample](https://wiki.openstreetmap.org/wiki/JA:Naming_sample).
- **Query we prepared:** `scripts/overpass/shinjuku_shops.overpassql` (every shop and amenity in the first area, with tags).

### A3. GSI (国土地理院): terrain and aerial photos
- **What:**
  - 5 m elevation (`dem5a`) and 10 m elevation (`dem`) tiles;
  - the seamless aerial photo (`seamlessphoto`), used as roof and ground colour and for audits.
- **Where:** `https://cyberjapandata.gsi.go.jp/xyz/...` ([tile list](https://maps.gsi.go.jp/development/ichiran.html)).
- **Licence:** the GSI terms of use. Credit: `出典：国土地理院（地理院タイル）`.

### A4. Tokyo Metropolitan Government: point clouds and 3D digital map (optional, very detailed)
- **3D point cloud of the 23 wards** (published 2024-10-31): airborne LiDAR, the most precise open point cloud in Japan,
  with a DSM grid of 0.25 m. Commercial and personal reuse is allowed.
  - Where to get it: in the [東京都デジタルツイン3Dビューア](https://3dview.tokyo-digitaltwin.metro.tokyo.lg.jp/), choose
    データを追加 → 点群データ → LP点群ダウンロード. See the
    [press release](https://www.metro.tokyo.lg.jp/information/press/2024/10/2024103126).
- **3D digital map** of the wards and Tama (published 2024-03-29).
- **What it is for:** checking the true heights of trees, walls and roof equipment, and auditing the accuracy of hero landmarks. Not needed for M1–M3.

### A5. Indoor maps (for station interiors)
- MLIT published **open indoor maps** of the **Shinjuku station area** (2017; updated 2020 with the new east–west passage)
  and the **Tokyo Station area** (2018; about 1 × 2 km). They cover passages, stairs, toilets and elevators, by floor.
  - Formats: Shapefile and PDF.
  - Specification: GSI's 階層別屋内地理空間情報データ仕様書（案）.
  - Where: the G-Spatial Information Center (search 新宿駅 屋内地図 / 東京駅周辺屋内地図).
  - Reports: [travelvoice](https://www.travelvoice.jp/20180913-117056), [MLIT](https://www.mlit.go.jp/common/001211511.pdf).
- **What it is for:** a walkable Shinjuku Station interior in a later milestone.

### A6. Tokyo open data catalogue
- [東京都オープンデータカタログ](https://catalog.data.metro.tokyo.lg.jp/): tree inventories, parks, bus stops, public toilets, and more.
  Useful for street trees (species, so the seasons are right) and for small public facilities.

## B. "What is inside each shop"

**No open dataset lists the actual contents of real shops.** This is what is available (details in `../PLAN.md`, Phase 5):

| Level | Source | Example |
|---|---|---|
| Type of shop | OSM `shop` / `amenity` / `cuisine` | `shop=convenience`, `amenity=restaurant` + `cuisine=ramen` |
| Name and brand | OSM `name`, `name:ja`, `brand` | a real name in text; **no logo** |
| Opening hours | OSM `opening_hours` | lights on or off, shutters down at night |
| Floor | OSM `level`, PLATEAU storeys | shops on the 2F and above get signs on the window |
| Interior layout | **generated** from a per-category template | konbini: shelves, fridges, counter, coffee machine, magazine rack |

Do **not** scrape Google Maps, Street View, Tabelog or similar: their terms forbid it. For hero shops, the owner may supply
photos they took themselves.

## C. Weathering With You places (points of interest, approximate)

`data/places/weathering_with_you.json` lists the publicly known real places linked to the film (Yoyogi Kaikan site,
Shinjuku Kabukicho, Ōgado-nishi, Tabata station south exit, Kōenji Hikawa shrine with the 気象神社, Ginza Asahi Inari shrine,
Roppongi Hills Sky Deck…). **The coordinates are approximate and must be checked on the map before use.**
We build the real place, not a copy of a film frame.

## D. Reference only: how a web project does it

jeantimex/tokyo:
- `npm run fetch -- --area=shinjuku` downloads PLATEAU (by mesh), OSM (Overpass), GSI DEM and the aerial photo into `data/raw/shinjuku/`;
- `npm run compile -- --area=shinjuku` writes the binary tiles into `public/tiles/shinjuku/`.

The Shinjuku area is already defined (centre 139.7005, 35.6896; 3×3 meshes ≈ 3.4 × 2.8 km).



---
---

<a id="file-anime-tokyo-prior-art-web-md"></a>

# 📄 文件：`anime-tokyo/PRIOR_ART_WEB.md`（附录（资料））

# Appendix: browser-based projects (reference only)

> Appendix to `../PLAN.md`. The owner chose **Blender** for modelling and lighting. These web projects matter only for
> Phase 6 (the walkable website). Most have few stars: we read them for ideas and do not depend on them.

Researched 2026-12-13 (web and GitHub). Star counts were taken on that day. All the code projects we plan to reuse are
**MIT licensed**: we may copy and modify them, but we must keep their copyright notices.

## The two halves of our project already exist separately

| Need | Best existing project | License / stars | What it gives us |
|---|---|---|---|
| **Real Tokyo** in a browser | [jeantimex/tokyo](https://github.com/jeantimex/tokyo) "Procedural Tokyo" ([live](https://jeantimex.github.io/tokyo/)) | MIT · 170★ · pinned `1984760653e4800adeadcb3505b1e92347415dc3` | Data pipeline PLATEAU + OSM + GSI → binary tiles; streaming client (three.js 0.186, Vite); real buildings with facades, roads with markings, poles and wires, vending machines, signals, traffic on the real road graph, trains on real lines, day/night, clouds, water mirror. **Areas already defined: Tokyo Station, Shiba, Shibuya, Shinjuku, Chiyoda (Akihabara), Chuo, Fujinomiya.** |
| **Anime look + walkable + enterable shops** | [Kenton-GMI/sakuragaoka-station](https://github.com/Kenton-GMI/sakuragaoka-station) | MIT · 121★ · pinned `4112f57208b7e29998344ca71fef74202c2b2bdd` | Plain three.js, first-person player and physics, toon ramp materials, colour-aware screen-space outlines, **blue-violet shadows**, bloom, grading, light leaks, painted sky with wind-stretched clouds. **Enterable, furnished shops**: konbini, café, flower shop, bookstore, wagashi, ramen, general store, bicycle shop, and a station interior. Static batching (~4M triangles at 60+ fps). |
| Anime look (more documentation) | [Kenton-GMI/sakura-crossing](https://github.com/Kenton-GMI/sakura-crossing) | MIT · 577★ · pinned `de01898e89c7f6ab3fad93fa802f0f5ac66fbd81` | Its README explains the 3D-to-2D look: hue-shifted shadows, a second difference of depth for lines that fade with distance, inverted-hull outlines on hero props, a two-light anime setup, and rendering at 1.5–2× then resolving down. |

## Someone already combined the two halves (for another city)

[ss251/kesenmemento-v2](https://github.com/ss251/kesenmemento-v2) (MIT, pinned `8b2346c2d575bc572cbc786b7099e7b10a20cd68`,
[live demo](https://kesennuma-living-city-production.up.railway.app/)) shows the real city of **Kesennuma** (Miyagi) as an
anime-style 3D world in the browser:
- it uses GSI and OSM data;
- its renderer is ported from sakuragaoka-station;
- you can walk, drive and fly;
- it has real shop names, an interior, POI search and a phone UI;
- it streams 100 m tiles and runs an automated accuracy audit against the aerial photo.

**This is the proof that our plan works. Read its README and code for how the port was done.**

## Other references

| Project | Why it matters |
|---|---|
| [StarKnightt/summer-cycle](https://github.com/StarKnightt/summer-cycle) (80★) | A Ghibli and Shinkai background-painting look in three.js, with the time of day switched with T (afternoon / golden hour / sunset / dusk), a painted leaf atlas and code-generated clouds. |
| [mkturkcan/boundless-nyc](https://github.com/mkturkcan/boundless-nyc) | The architecture that jeantimex/tokyo follows (an offline compiler, binary tiles and a streaming client). |
| [takram three-geospatial](https://github.com/takram-design-engineering/three-geospatial) | The atmosphere and volumetric clouds jeantimex/tokyo uses (physically based: it will need anime grading on top). |
| [Synesthesias/PLATEAU-SDK-for-Unity](https://github.com/Synesthesias/PLATEAU-SDK-for-Unity) (120★) | The official Unity route. Not chosen: the owner's PC has no dedicated graphics card. |
| [pixelx-jp/plateau-creative-mcp](https://github.com/pixelx-jp/plateau-creative-mcp) | An MCP server that exports PLATEAU blocks as `.glb` files, useful for hand-modelling landmarks in Blender. |
| [MLIT PLATEAU × three.js tutorial](https://www.mlit.go.jp/plateau/learning/tpc12-1/) | The official tutorial. Watch out for the CESIUM_RTC offset in PLATEAU 3D Tiles. |
| [ahujasid blender-mcp](https://github.com/ahujasid/mcp-for-blender) (38k★) | Lets an agent drive a running Blender. Optional, for hero-asset modelling at home. |

## What the owner has already approved

The owner liked the **Blender alley and level-crossing renders** in `../blender/previews/`:
- `alley_day.jpg`, `alley_dusk.jpg`, `alley_rain.jpg`;
- `crossing_day.jpg`, `crossing_dusk.jpg`.

They are the colour, light and density target. The owner **disliked** a later "flat" test with lifted shadows and less contrast.
`../blender/HANDOFF.md` §6 lists the aesthetic rules learned so far.



---
---

<a id="file-blender-handoff-md"></a>

# 📄 文件：`blender/HANDOFF.md`（附录（资料））

# HANDOFF：新海诚风格东京动漫世界（Blender）

> ⚠️ **2026-12-13 起，总计划在仓库根目录的 `PLAN.md`。** 这份 HANDOFF 只记录 Blender 部分的技术细节和踩过的坑。
> 用户已决定：不要视频、要高清、要真实的东京、要像「Blender anime background」参考图那样的光影。

> 给下一个 AI 会话看的交接文档（Claude Code 或 T3 Code 里的其他模型都可以）。
> 用户用**简体中文**交流，有时用手机跟进，有时用电脑。想看成果时要渲染图片发给他们。
> 第二次会话结束时间：2026-12-13。用户说回到电脑后用 T3 Code 继续。

## 1. 目标
用 Blender 做出**细腻的、新海诚风格（你的名字 / 天气之子）的真实东京动漫世界**。
目前只做了一条东京小巷（一个镜头），用户很满意现在的效果，但知道离「真正的东京动漫世界」还很远。

## 2. 现在的状态（第二次会话之后）
用户选了：**1 物件库加植物、2 时间和天气、3 经典镜头都做**；参考资料让 Claude 自己上网找。
- `blender/tokyo_props.py`：**物件库**（MB 网格构建器也搬到这里了）
  - 植物用「叶团 + 法线转移」：`Foliage.clump()` 用 `normals_split_custom_set_from_vertices` 把叶片法线换成叶团球体法线；
    颜色在顶点颜色 `Col`；`set_lod(cam)` 远处叶子变大变少
  - 叶片多边形要**逆时针**（面朝向=叶片朝向），不然 Cycles 背面变黑
  - 函数：tree / potted_plant / pot_cluster / ivy_wall / hanging_plant / hedge / weeds / house / block_wall /
    utility_pole + Wires / mamachari / small_car / notice_board / garbage_station / poster / stickers /
    track / crossing_signal / catenary_pole / train_car / stripe_mat
- `blender/tokyo_alley.py`：小巷
  - `PRESETS`：DAY / MORNING / DUSK / NIGHT / RAIN / SNOW（太阳、天空风格 `SKY_STYLES`、雾、lights、wet、precip、调色）
  - 命令行 `--day --dusk --morning --night --rain --snow`
  - 植物和小物件用独立随机数 `prng`，不改变原来的街道；镜头前的植物是「设计过的」（`fronts` 列表 + Hero_Plants，左上角一棵树做前景框）
  - `precip_particles()`：雨丝 / 雪花，两个场景共用
- `blender/tokyo_crossing.py`：经典镜头 1：住宅区平交道 + 电车（import tokyo_alley 共用天空/材质/后期）
- 预览图在 `blender/previews/`（alley_*.jpg、crossing_*.jpg）
- `blender/dev/props_test.py`：物件库测试场景

### 第四次会话（2026-12-13）做完的（§8 的 0~3 项）
- 凸面镜 `tp.convex_mirror()`（橘色粗框 + 浅球冠镜面 + 遮檐），小巷和平交道都换了
- 夜晚招牌字：文字自发光降低，合成器里 Glow 之后把 pass_index 2 的原像素混回来（字不再糊）
- 平交道左上的松树改成「見越しの松」：`tp.tree(..., lean=...)`，叶团跟着倾斜的树干走
- 新镜头脚本（每个都有 DAY + DUSK，庭园还有 RAIN；预览在 `previews/`）：
  `tokyo_shrine.py`、`tokyo_overpass.py`、`tokyo_rooftop.py`、`tokyo_riverbank.py`、`tokyo_rain_park.py`
- 共用工具 `tokyo_shot.py`：`begin / sun_and_sky / mist / camera / finish_foliage / precip / scatter_city / skyline / main`
- 物件库新增：`torii / shimenawa / stone_lantern / cedar / simple_house / apartment / office / bus / truck /
  truss_span / pylon / backstop / bent_beam / convex_mirror`；`tree()` 多了 `lean`、`colors` 参数
- 动画 `tokyo_crossing_anim.py`：电车（Train 物体 location.x 关键帧）、警报灯（两种灯材质的 Emission Strength
  交替关键帧，CONSTANT 插值）、云（天空节点树里的 `CloudDrift` Value 节点，静帧是 0）、
  雨（整块雨丝网格沿倾斜方向往下移，雨丝高度范围加长；水花 4 组轮流 hide_render）、镜头推近。
  固定 `cycles.seed`，Kuwahara 才不会每帧闪
- 用户反馈过：神社鸟居旁边的杉树「为什么会在空中」——平台外面没有地面，树要放在地面范围里（已修）

### 描边改了（重要）
Freestyle 碰到几百万片叶子会卡死（10 分钟以上、吃 13GB 内存）。现在默认 `LINE_MODE = "COMPOSITE"`：
合成器里对 Normal pass 和 log(Depth) 做 Sobel → 阈值 → 收细 1 像素；`pass_index = 1` 的物体（植物、文字、雨雪）不描边。
预览从 3.5 分钟变成 45 秒。Blender 5.x 的 Object Index 输出叫 `"Object Index"`（4.x 叫 `IndexOB`）。

### Git
- 分支 `claude/nice-brahmagupta-4fhqcw`，第四次会话起已经可以推送（403 已解决），每做完一项就 commit + push

## 3. 渲染环境（云端容器，没有 GPU）
- 用 pip 的 `bpy` 5.3.1 模块（Python 3.13），venv 在 `/tmp/claude-0/s/657118311443/scratchpad/venv`
  （如果没了：`python3.13 -m venv venv && venv/bin/pip install bpy`，还需要 `apt install libegl1`）
- 日文字体：`/tmp/claude-0/s/657118311443/scratchpad/fonts/NotoSansJP-Bold.ttf`（没有提交到仓库）。
  用环境变量 `TOKYO_FONT` 指定
- 例子：
  ```
  cd /home/user/Jay
  export TOKYO_FONT=/tmp/claude-0/s/657118311443/scratchpad/fonts/NotoSansJP-Bold.ttf
  /tmp/claude-0/s/657118311443/scratchpad/venv/bin/python blender/dev/render_preview.py /tmp/claude-0/s/657118311443/scratchpad/p.png --dusk
  /tmp/claude-0/s/657118311443/scratchpad/venv/bin/python blender/dev/render_hd.py DAY /tmp/claude-0/s/657118311443/scratchpad/hd.png
  ```
- 只能用 Cycles CPU。EEVEE 和 Grease Pencil Line Art 在这里不能渲染
- 时间：预览（960x540, 24 采样）约 45~60 秒；HD（1600x900, 48 采样）约 4~5 分钟
- **任何镜头脚本**都可以用 `blender/dev/render_shot.py`：
  `venv/bin/python blender/dev/render_shot.py tokyo_shrine out.png --dusk --preview`（或 `--res 640x360 --samples 12` 快速测试，约 10~35 秒）
- 动画：`venv/bin/python blender/dev/render_shot.py tokyo_crossing_anim out_dir --dusk --frames 72`
  （480x270、12 采样，每帧约 18 秒，72 帧约 20 分钟；`--still N` 只渲一帧）。ffmpeg 在 `/usr/bin/ffmpeg`
- HD 平交道：`blender/dev/` 里没有，用 `import tokyo_crossing as tc; tc.build(mode); tc.ta.setup_render("CYCLES", mode)` 再改分辨率
- 在用户自己的电脑上：直接用 Blender 打开脚本 Run Script，或 `blender -b -P tokyo_alley.py -- --rain --render out.png`

## 4. 技术要点和踩过的坑
- Blender 5.x 的合成器用 `scene.compositing_node_group`，节点选项变成了输入 socket；ColorBalance 有重名 socket（只设 NodeSocketColor 那个）；Brick 纹理输出在 5.x 叫 "Factor"，4.x 叫 "Fac"。脚本里的 `set_in` / `sock` 处理这些差异
- 墙面砖块要用「位置加法线」做 wall UV，不能直接用 Object XY，否则会变成竖条纹
- 背景楼和中景楼要设 `visible_shadow=False`，否则低角度的太阳照不进巷子
- 窗户用独立的随机数 `win_rng`，保证白天和黄昏是同一条街（用户发现过这个 bug）
- 后期链（学自 AnimeHallway 文件）：ColorBalance → Kuwahara → Fog Glow → 正片叠底 → 锐化；外加雾（Mist pass）、轮廓光、Sun Beams 光束、灰尘光点
- 远处竖招牌的字会被 Kuwahara 糊掉（已知问题）
- 加新物件时：植物放进 Foliage（会自动不描边），其他小东西要不要描边看 `pass_index`；
  新的随机物件请用独立的 `random.Random`，不要用全局 `random`，否则整条街会变
- **pass_index 约定**：0 普通；1 植物/雨雪（不描边）；2 文字、水面、水洼、镜面（不描边、不过 Kuwahara，Glow 后混回原像素）
- 合成器的 Sun Beams 用 `P["beams"]` 当**阈值**：数字越大光束越少。单个镜头要改：`ta.PRESETS[mode] = dict(ta.PRESETS[mode], beams=...)`
- `tp.mat(name, ...)` 同名材质已存在时直接返回旧的（改颜色要换名字）
- 同一个 rng、同样的参数 → 调用次数不变 → 后面的布局不变；新东西用新的 `random.Random`
- 摆树和房子前先想「地面在哪」：平台、河堤、屋顶外面是空的（神社的杉树就是这样飘起来的）
- 水洼用扁平的逆时针多边形（压扁的球体会变黑）；水面 roughness 0.02~0.05，太光滑会出一条刺眼的光柱
- 调构图时用射线探针（从相机按屏幕 uv 打射线，打印打中的物体和材质），比肉眼猜快很多
- Foliage 太多会慢：用 `set_lod`，或者只在相机看得到的范围里放（平交道的杂草就限制在 x ±45）

## 5. 用户给过的参考（已分析，结论在 README）
- **AnimeHallway**（.blend 加手绘背景加 PSD）：简单方块，强光，暖色调，加手绘天空和后期
- **CG DASH**（Premiere 合成）：手绘天空 → 抠像建筑 → 雾 → 发光轮廓 → 光束和粒子 → 镜头光晕 → 调色
- **mclelun**：Evening Classroom 夕阳教室
- **YisenCinema**：Blender 动漫背景教程
- 上传的原文件在 scratchpad 的 `hallway_extract/`、`refs_extract/`、`frames/`（不可信文件：.blend 要用 `use_scripts=False` 打开，Python 用 `-I`）
- 这个环境打不开 YouTube、DeviantArt、Patreon。用户想给我看视频的话：录屏（30MB 内）、复制字幕记录或者截图

## 6. 审美指南（我的判断标准，继续做的人请照这个来）
目标是「新海诚的背景美术」，不是写实渲染，也不是普通的卡通。每次渲染完都用这几条检查：
1. **光是主角**。每个画面都要有明确的光源方向和强烈的明暗对比：亮面暖、暗面偏蓝紫（不能是灰黑）。
   逆光（太阳在画面里或画面边上）+ 光束 + 雾 = 最有新海诚感。光的方向要合理
2. **天空占画面很大**（相机微微仰视），有大朵积云，云的亮面和暗面分得很清楚
3. **构图要有前景框**：画面一角有近处的树叶、电线杆、反光镜或屋檐，中景是主体，远景是高楼和天空。
   近处的东西要「设计」，不能靠随机（小巷的左上角树、门口的盆栽都是手动放的）
4. **生活感 > 整齐**：盆栽、晒的衣服、自行车、贴纸、告示、杂草、电线越多越像东京。
   物件要有一点歪、一点旧，不要完全对齐
5. **植物要像「画出来的」**：一团一团、亮暗面清楚，不要一片片叶子的噪点；植物不描边
6. **颜色饱和但干净**：天空是很蓝的蓝（不是灰蓝），植物是鲜绿，夜晚是深蓝加暖黄的灯光。
   雨天要亮（高调子），地面要有倒影
7. **描边要细**：粗黑线会变成美式卡通。发光的东西（字、灯）不要描边
8. 不要复制电影里的具体镜头、角色或地点设计；学风格，构图要原创

## 7. 第二次会话的结果评价（用户看过的图）
- 小巷 6 种天气：白天、黄昏、清晨、雨天比较成功；夜晚还可以
- 平交道：白天和黄昏都不错。可以加电车动画、警报灯交替闪

### 第三次会话（同一天）修好的
- 雪花：改成半透明小圆球，离镜头 2.5 米内不放 → 不再变方块
- 雪天植物上有积雪（`Foliage.snow`，用位置算，不用随机数，所以雪天和其他天气是同一条街）
- 松树：树干长到顶，横枝接到叶团底下（日本庭院松的样子）
- 凸面镜：用压扁的球，会照出街景
- 文字 `pass_index = 2`：不描边、不经过 Kuwahara（远处招牌的字清楚了；夜晚发光太强的字还是会被 Glow 糊一点）
- 夜晚每家店的灯光颜色和亮度不同，门口地上多一圈聚光灯
- 平交道：叶子用自己的随机数 `frng`（以前和街道共用，改植物整条街都会变）；
  镜头前的两块地一定有树（左松右榉），不挡远处的警报机
- pass_index 约定：0 普通、1 植物和雨雪（不描边）、2 文字（不描边、不糊）

## 8. 路线图（第四次会话开始前，用户的最新决定）
已完成：物件库加植物、6 种时间天气、平交道镜头、五个小问题。
**第四次会话：0、1、2 全部做完，3 做了平交道动画（DUSK + RAIN 低分辨率 3 秒）。剩下：动画加长/高清、4 PLATEAU。**

**用户说：下面全部都做。** 建议顺序（每做完一项就渲染预览发给用户，提交推送）：

0. **先修凸面镜（用户说看起来怪）**：平交道右边那面镜子（tokyo_crossing.py，`my = T0 - 13.0`）。
   用户截图里它像一颗银色的球，镜面反射出一块块绿色和白色的方块，没有边框感。
   真实的日本道路凸面镜：橘色圆框（粗边框，约 8cm 宽），镜面只微微鼓起（球冠，不是半个球），
   镜面朝向路口、稍微向下倾，支柱是橘色细杆，镜子上方常有小遮檐。
   做法建议：镜框用橘色 tube/环，镜面用很浅的球冠（scale y 约 0.05~0.08），
   镜面材质 roughness 0.05 左右的金属，再加一点点白色（不要纯镜面，会太黑或太花）；
   镜面给 pass_index 1 或 2，避免描边和 Kuwahara 把反射弄成方块。
1. 小瑕疵：夜晚强发光招牌字被 Glow 糊（可以降低文字自发光强度，或让文字不进 Fog Glow）；
   平交道左上角松树叶团看起来浮着（让树枝进入画面，或把松树换位置）。
2. 新经典镜头（原创构图，学风格不抄画面），各做一个脚本，至少 DAY + DUSK 两种：
   - 神社长楼梯（石阶往上、鸟居、两边树、远处城市）
   - 天桥看新宿（人行天桥上看高楼群和马路）
   - 天台（高楼屋顶、水塔、栏杆、天空占大面积）
   - 黄昏河堤（河、堤岸草地、铁桥、电车）
   - 雨天公园（亭子、池塘、雨、湿地面反光，言叶之庭风格）
3. 动画：电车开过平交道、警报灯交替闪、云在飘、雨滴、镜头慢慢推。
   注意 CPU 渲染很慢（预览一帧约 45–60 秒），先做低分辨率短片（如 480x270、24 帧），确认后再加长。
   可以用 ffmpeg 合成（先确认容器里有没有 ffmpeg）。
4. （以后）用 PLATEAU 东京 3D 城市数据做真实街道。

## 9. 关于「让 Gemini 继续、Claude 监督」
用户问过能不能让 Gemini 继续做、Claude 监督指挥。在 Claude Code 云端会话里做不到（没有连接 Gemini）。
用户打算在电脑上用 T3 Code 安排。如果是别的模型接手：先读这份文档，特别是第 6 节审美指南，
每做一步就渲染预览图，对照第 6 节检查后再继续。



---
---

<a id="file-blender-readme-md"></a>

# 📄 文件：`blender/README.md`（附录（资料））

# 新海诚风格的东京 · Tokyo Anime World（Blender）

用 Blender Python 脚本自动生成新海诚风格（你的名字 / 天气之子）的东京街景。
全部程序化生成，不需要任何外部模型或贴图。

| 文件 | 内容 |
|---|---|
| `tokyo_alley.py` | 东京小巷（第一个镜头），6 种时间和天气 |
| `tokyo_crossing.py` | 住宅区的平交道（踏切）和开过的电车（经典镜头，原创构图） |
| `tokyo_shrine.py` | 神社长石阶：鸟居、杉树、石灯笼，左边看得到一片屋顶和远处的城市 |
| `tokyo_overpass.py` | 人行天桥上看新宿方向：八车道、银杏行道树、路牌、高楼群 |
| `tokyo_rooftop.py` | 天台：水塔、绿色防水地面、水洼、栏杆、晒的床单，天空占大半个画面 |
| `tokyo_riverbank.py` | 黄昏河堤：河、芒草、铁桥和开过的电车、棒球场的挡网、高压电塔 |
| `tokyo_rain_park.py` | 雨天庭园：池塘、东屋（亭子）、飞石、石灯笼、杜鹃花，雨天水面有涟漪 |
| `tokyo_crossing_anim.py` | 平交道动画：电车开过、警报灯交替闪、云在飘、雨往下落、镜头慢慢推 |
| `tokyo_shot.py` | 新镜头共用的小工具（太阳和天空、相机、雾、远处城市和天际线、命令行参数） |
| `tokyo_props.py` | **东京物件库**：植物、住宅、电线杆、踏切、电车、鸟居、石灯笼、办公楼、公交车、铁桥、电塔…… 所有场景共用 |

所有文件要放在**同一个文件夹**。

## 小巷：6 种时间和天气

| 白天 `--day` | 黄昏 `--dusk` | 清晨 `--morning` |
|---|---|---|
| ![](previews/alley_day.jpg) | ![](previews/alley_dusk.jpg) | ![](previews/alley_morning.jpg) |
| **夜晚 `--night`** | **雨天 `--rain`** | **下雪 `--snow`** |
| ![](previews/alley_night.jpg) | ![](previews/alley_rain.jpg) | ![](previews/alley_snow.jpg) |

## 平交道（踏切）

| 白天 | 黄昏 |
|---|---|
| ![](previews/crossing_day.jpg) | ![](previews/crossing_dusk.jpg) |

## 新的经典镜头（原创构图）

| 镜头 | 白天 `--day` | 黄昏 `--dusk` |
|---|---|---|
| 神社长石阶 | ![](previews/shrine_day.jpg) | ![](previews/shrine_dusk.jpg) |
| 天桥看新宿 | ![](previews/overpass_day.jpg) | ![](previews/overpass_dusk.jpg) |
| 天台 | ![](previews/rooftop_day.jpg) | ![](previews/rooftop_dusk.jpg) |
| 黄昏河堤 | ![](previews/riverbank_day.jpg) | ![](previews/riverbank_dusk.jpg) |
| 雨天庭园（还有 `--rain`） | ![](previews/rainpark_day.jpg) | ![](previews/rainpark_dusk.jpg) |

![雨天庭园 --rain](previews/rainpark_rain.jpg)

## 动画

`tokyo_crossing_anim.py`：在平交道场景上加关键帧，渲染成一串 PNG，再用 ffmpeg 合成 mp4。

```bash
blender -b -P tokyo_crossing_anim.py -- --dusk --frames 72 --res 480x270 --samples 12 --render out_dir
blender -b -P tokyo_crossing_anim.py -- --rain --still 40 --render f40.png   # 只渲染一帧看看
```

## 使用方法

1. 安装 [Blender](https://www.blender.org/)（4.2 或以上，5.x 也可以）
2. 新建文件，切到 **Scripting** 工作区
3. 打开 `tokyo_alley.py`（或 `tokyo_crossing.py`），点 ▶ **Run Script**
4. 按小键盘 `0` 进入相机视角，按 `F12` 渲染

命令行：

```bash
blender -b -P tokyo_alley.py -- --render day.png             # 白天
blender -b -P tokyo_alley.py -- --rain --render rain.png     # 雨天（--dusk --morning --night --snow）
blender -b -P tokyo_crossing.py -- --dusk --render cross.png # 平交道
blender -b -P tokyo_alley.py -- --preview --render p.png     # 快速预览（960x540，24 采样）
blender -b -P tokyo_shrine.py -- --dusk --preview --render s.png   # 新镜头都一样（--res 1920x1080 --samples 64 也可以）
```

## 参数（`tokyo_alley.py` 最上面）

- `TIME_OF_DAY`：`DAY` / `DUSK` / `MORNING` / `NIGHT` / `RAIN` / `SNOW`（每种的太阳、天空、雾、灯光、湿路面、调色都在 `PRESETS` 里）
- `SEED`：换个数字，就会生成另一条街
- `PLANTS`：植物（盆栽、爬墙虎、行道树、杂草）
- `CLUTTER`：生活感小物件（海报、告示板、垃圾站、贴纸、ママチャリ）
- `PAINTERLY`：Kuwahara 手绘笔触滤镜
- `LINE_ART` / `LINE_MODE`：描边。`COMPOSITE`（默认）在后期用法线加深度找边，快，植物自动不描；`FREESTYLE` 很慢
- `DUST` / `RIM_GLOW` / `SUN_BEAMS`：光点、轮廓柔光、光束
- `SKY_IMAGE`：手绘天空图片路径（不填就用程序化天空）
- `FONT_PATH`：日文字体路径。留空会自动找系统字体（Windows 的游ゴシック、メイリオ，Mac 的ヒラギノ），也可以用环境变量 `TOKYO_FONT`

## 植物是怎么做的

参考了网上的动漫树教程（Ghibli 树、anime foliage pipeline、foliage normal transfer）：

1. 叶子是很多小多边形，一团一团堆成**叶团**
2. **关键技巧：法线转移**。把每片叶子的法线换成「叶团球体」的法线，
   光照就不会被叶子的角度打碎成噪点，而是像手绘一样有清楚的亮面、暗面和明暗交界线
3. 大树多一层**大体块**：法线在叶团和体块之间混合，所以有大的明暗关系，边缘又有小的起伏
4. 顶点颜色：叶团下面暗、上面亮，加随机色差；材质是漫反射加透光（逆光时叶子发亮）
5. 离相机越远，叶子越大、越少（LOD），渲染快很多

## 物件库 `tokyo_props.py`

| 类别 | 函数 |
|---|---|
| 植物 | `tree`（榉树 / 樱花 / 常绿圆树 / 松 / 银杏）、`potted_plant`（6 种）、`pot_cluster`（门口一排盆栽）、`ivy_wall`（爬墙虎）、`hanging_plant`、`hedge`（生垣）、`weeds`（杂草） |
| 住宅 | `house`（两三层、坡屋顶、阳台晒衣服）、`block_wall`（ブロック塀） |
| 街道 | `utility_pole` + `Wires`（电线杆和电线）、`mamachari`、`small_car`、`notice_board`（町内会告示板）、`garbage_station`（垃圾站和防乌鸦网）、`poster`、`stickers` |
| 铁路 | `track`、`crossing_signal`（警报机 + 遮断机）、`catenary_pole`（电车线杆）、`train_car`（通勤电车） |

## 参考的做法

**核心结论："Simple Box, Strong Light, Warm Tone"**：
细节感主要不是来自复杂的模型，而是来自**强烈的光、温暖的色调和后期合成**。

| 参考 | 学到的做法 | 脚本里怎么做 |
|---|---|---|
| **AnimeHallway**（.blend 项目文件） | 模型简单（方块加倒角）；Standard 色彩加高对比；黑色描边；后期链：调色 → Kuwahara → Fog Glow（阈值 0）→ 曝光 -0.3 → 正片叠底 40% → 轻微锐化 | 照这个后期链做 |
| **CG DASH**（Comp 素材 + Premiere 项目） | 分层合成：手绘天空 + 透明背景的建筑 + Mist + 轮廓 Glow + 光束 + 光点 + 调色 | 在 Blender 合成器里一次做完 |
| **mclelun**（Evening Classroom 等） | 强烈的低角度阳光、清晰的投影、深蓝紫色暗部 | 天光调暗，太阳更强更暖 |
| **YisenCinema**（铃芽之旅风格） | 细节模型加 PBR 贴图 | 窗框、栏杆、管道都是真的模型 |
| **新海诚 / 美术监督滝口比呂志的访谈** | 光和颜色是画面的主角；太阳方向要合理；背景按角色和故事设计 | 每种天气单独设计光和调色；镜头前的植物和物件是安排好的，不靠随机 |

## 下一步

- 动画做长、做高清，其他镜头也加动画（河堤的电车、天台的床单、庭园的雨）
- 用 PLATEAU 东京 3D 城市数据做真实街道
- 手绘加工（paint-over）：渲染后在 Krita 里画云、光束、边缘高光
