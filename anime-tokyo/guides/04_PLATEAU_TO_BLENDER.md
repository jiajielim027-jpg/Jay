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
