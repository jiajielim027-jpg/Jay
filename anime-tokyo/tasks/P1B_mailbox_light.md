# P1B · 研究：拆解 AnimeHallway，在 Cycles 里重现「橘色信箱」的光

**谁**：gemini-B　**大约**：1～2 天
**目标**：搞清楚参考作品的灯光、材质、合成是怎么做的，并且**用最简单的场景（一个盒子、一面墙、一道光）**在我们的 Cycles CPU 环境里做出同样的光感。

## 开始前需要
- P0 完成；参考文件在 `anime-tokyo/references/private/`。

## 先读
- `PLAN.md` §2、§3、§10。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（全部）、`03_CPU_RENDERING.md` §2。
- `blender/HANDOFF.md`（踩过的坑）。

## 步骤

### 第一部分：拆解 AnimeHallway.blend（安全地打开）
1. ⚠️ **安全**：.blend 文件可以带自动运行的脚本。**不要**直接双击打开。用命令行、禁止脚本：
   ```
   blender -b --factory-startup --disable-autoexec -P anime-tokyo/research/dump_blend.py -- anime-tokyo/references/private/animehallway/AnimeHallway.blend
   ```
   （`--disable-autoexec`（简写 `-Y`）= 禁止自动执行 .blend 里的脚本。如果 5.3 的参数名不同，用 `blender --help` 查，**不要**省略这一步。）
   `dump_blend.py` 由你来写：用 `bpy.ops.wm.open_mainfile(filepath=..., load_ui=False, use_scripts=False)` 打开，然后把下面这些**打印成文字**。
2. 记录（写进 `anime-tokyo/research/ANIMEHALLWAY_BREAKDOWN.md`）：
   - 渲染引擎、采样、Color Management（View Transform、Look、Exposure、Gamma）；
   - 每个灯：类型、强度、颜色、角度/大小、位置和方向；
   - World：节点树（每个节点的类型和数值）；
   - 每个材质：节点树（类型、数值、连接）；用了哪些贴图（只记文件名）；
   - 合成器：节点树（顺序、每个节点的数值）——特别注意 Kuwahara 的大小、Glare 的类型和阈值；
   - 相机：焦距、位置、角度；
   - 模型：有没有倒角、多少面。
3. 渲染一张 AnimeHallway 原样的图（960×540，Cycles CPU；如果它是 EEVEE 的，也用 EEVEE 试一次）→ `anime-tokyo/renders/P1B/01_animehallway_original.jpg`。**这张图只放本地，不提交**（是别人的作品）→ 存到 `anime-tokyo/references/private/renders/`。
4. 打开 `Compositing.psd`（用 Krita 或 GIMP 等免费软件，或 Python `psd-tools`），记录图层顺序、混合模式、不透明度 → 写进同一份 BREAKDOWN。

### 第二部分：重现信箱的光（我们自己的场景）
5. 写 `blender/look_tests/mailbox_light.py`（新文件，我们自己的代码）：
   - 一面墙（3m × 3m，奶油色，带水彩纹理）、地面一角、一个简单的盒子（信箱大小 0.35 × 0.25 × 0.45m，橘色 (1.0, 0.45, 0.12)，倒角 0.01m）、墙上方伸出一块屋檐（制造光影分界线）；
   - 一个 Sun：起点值看 `02_LOOK_GUIDE.md` §3.1；
   - World：蓝紫天空光（§3.2）；
   - 合成：§6 的顺序；
   - 命令行参数：`--res`、`--samples`、`--render`（照旧脚本的 `apply_cli` 写法，或直接 `import tokyo_alley as ta` 用 `ta.apply_cli`）。
6. 迭代：每次只改**一个**东西，渲染 960×540，存 `anime-tokyo/renders/P1B/NN_<改了什么>.jpg`，在 `anime-tokyo/research/MAILBOX_ITERATIONS.md` 记一行：改了什么、数值、看起来更像还是更不像。至少 10 次迭代。
   建议的顺序：
   1) 太阳角度和方向（让光斜切过墙面）；2) 太阳 Angle（影子锐利度）；3) 太阳强度和颜色；4) World 颜色（影子的颜色）；5) View Transform（Standard vs AgX）；6) 墙面纹理；7) 倒角；8) Glare；9) 颗粒和暗角；10) 调色。
7. 最终：1920×1080，跟参考图**并排**的对比图 → `anime-tokyo/renders/P1B/compare_final.jpg`（参考图那一半**不提交**：对比图放 `references/private/`；提交的版本只放我们的图，或者用文字描述差距）。

## 只能改 / 新增
- `anime-tokyo/research/dump_blend.py`、`ANIMEHALLWAY_BREAKDOWN.md`、`MAILBOX_ITERATIONS.md`（新）
- `blender/look_tests/mailbox_light.py`（新）
- `anime-tokyo/renders/P1B/`（只放我们自己的渲染图）

## 不能做
- 不改 `blender/tokyo_*.py`（旧场景保持不变）。
- 不提交 AnimeHallway 的任何文件、它的渲染图、参考图、PSD。
- 不用 `--flat`（用户否定过）。
- 不用重 Kuwahara（> 2）。

## 交付
- 两份文字记录 + mailbox_light.py + 迭代图 + 最终图 + 交付报告。
- 报告最重要的部分：「我们的图跟参考图比，**还差什么**」（诚实写 3～5 条）。

## 验收
- [ ] BREAKDOWN 完整（灯、World、材质、合成器都有数值）。
- [ ] 打开 .blend 时禁止了脚本（报告里写出用的命令）。
- [ ] 至少 10 次有记录的迭代。
- [ ] 最终图过 `PLAN.md` §10 清单的 1～5 条。
- [ ] **用户看最终图说「光的感觉对了」**（或指出哪里不对 → 继续迭代）。

## 分支
`anime-tokyo/p1b-mailbox`
