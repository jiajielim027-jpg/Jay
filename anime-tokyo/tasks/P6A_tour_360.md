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
