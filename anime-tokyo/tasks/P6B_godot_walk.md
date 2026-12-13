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
