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
