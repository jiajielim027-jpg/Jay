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
