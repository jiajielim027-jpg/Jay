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
