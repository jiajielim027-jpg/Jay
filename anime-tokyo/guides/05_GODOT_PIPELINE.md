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
