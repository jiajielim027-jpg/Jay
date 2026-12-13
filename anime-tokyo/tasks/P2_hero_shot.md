# P2 · 一张图做到用户满意 ⭐（最重要，不过关不往下走）

**谁**：gemini-B（主要）；gemini-A 辅助找参考和对比；Claude 每天把图发给用户。
**大约**：3～7 天，看用户什么时候说「对」。
**目标**：在一个**真实的东京角落**，做出一张 1920×1080 的图，用户看了说「**对，就是这个感觉**」。然后把做法整理成「画风套件」`blender/anime_look.py`。

## 开始前需要
- P1A、P1B、P1C 都完成，用户看过。
- **用户选好了街角**（Claude 发三个选项给用户选）：
  1. 新宿附近的平交道 + 电车（用户最喜欢电车；我们已经有 `tokyo_crossing.py`）；
  2. 思い出横丁的小巷（用户喜欢最初的小巷；已经有 `tokyo_alley.py`）；
  3. 《天气之子》的一个地点（`anime-tokyo/data/places/weathering_with_you.json`，坐标要先核对）。

## 先读
- `PLAN.md` §1～§3、§10。
- `anime-tokyo/research/LOOK_RECIPE.md`（P1A 的成果，**照这个做**）。
- `anime-tokyo/research/MAILBOX_ITERATIONS.md`（P1B 的成果：哪些参数有效）。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`。

## 步骤
1. **做场景**（新文件 `blender/hero_<地点>.py`）：
   - 基于用户选的旧脚本（复制后改，不改旧文件），或基于 P1C 的 PLATEAU 白模 + 物件库。
   - **镜头要近**（参考图是近景）：35～50mm，主体占画面 1/3 以上；前景有东西框住画面。
   - 位置要真实：在报告里附地图截图，标出相机位置和方向。
2. **照 LOOK_RECIPE 改灯光、材质、天空、合成**，同 P1B 的迭代方法：每次改一个东西，960×540 渲染，记录在 `anime-tokyo/research/HERO_ITERATIONS.md`。
3. **每天**给 Claude 交 2～3 张最好的版本（960×540），Claude 发给用户问意见。
   - 发给用户的时候，每张图配一句「这张跟上一张的差别是 X」。
   - 用户的意见原话记在 `HERO_ITERATIONS.md`。
4. 用户说「方向对了」→ 出 1920×1080、128～256 采样的最终图（PNG + JPG）。
5. **用户说「对，就是这个感觉」之后**，整理画风套件 `blender/anime_look.py`（规格见 `02_LOOK_GUIDE.md` §9）：
   - 所有用户确认过的数值放在 `PRESETS` 里，加注释说明「用户 YYYY-MM-DD 确认」；
   - 用套件重新渲染这张图，**要跟最终图一模一样**（像素差 < 1%）；
   - 更新 `02_LOOK_GUIDE.md`，把最终数值写进去。

## 只能改 / 新增
- `blender/hero_<地点>.py`、`blender/anime_look.py`（新）
- `anime-tokyo/research/HERO_ITERATIONS.md`
- `anime-tokyo/guides/02_LOOK_GUIDE.md`
- `anime-tokyo/renders/P2/`

## 不能做
- 不改旧的 `blender/tokyo_*.py`（用户喜欢的旧图要能重现）。
- 不用 `--flat`；Kuwahara ≤ 1.5。
- 不要一次改很多东西（用户说「不对」时会不知道是哪个改动造成的）。
- 不用真实品牌 logo；招牌只用文字。

## 交付
- 最终图 1920×1080（PNG + JPG）+ 并排对比图 + `anime_look.py` + 迭代记录 + 交付报告。

## 验收
- [ ] 过 `PLAN.md` §10 全部 9 条。
- [ ] `anime_look.py` 能重现最终图。
- [ ] **用户原话说「对」**（记在 HERO_ITERATIONS.md）。

## 分支
`anime-tokyo/p2-hero`
