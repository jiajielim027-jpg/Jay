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
