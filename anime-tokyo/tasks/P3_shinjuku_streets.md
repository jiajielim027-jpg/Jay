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
