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
