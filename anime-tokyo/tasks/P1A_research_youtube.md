# P1A · 研究：看完「Blender anime background」教程，写成做法说明

**谁**：gemini-A　**大约**：1～2 天
**目标**：把 YouTube 上最好的 Blender 动漫背景教程看完，整理出**我们在 Cycles（CPU）上能用的**具体做法和参数。这是用户说的「**最重要**」的研究。

## 开始前需要
- P0 完成。

## 先读
- `PLAN.md` §1、§2、§3、§7。
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（这次研究要**更新**它）。
- 参考图的说明（`PLAN.md` §3 的表）。如果可以看图片：`anime-tokyo/references/private/mailbox/`。

## 步骤
1. **列清单**：`PLAN.md` §7.1 的 17 个视频 + 自己在 YouTube 搜这些再找 10～15 个（只要近 3 年、Blender 4.x/5.x 的优先）：
   - 频道：Mix 3D Design、CG DASH（CGDASH）、YisenCinema、mclelun、Lightning Boy Studio、Comfee
   - 关键词：`blender anime background`、`blender shinkai style`、`blender anime rain`、`blender anime city`、`blender anime sky clouds`、`blender ghibli background`、`blender anime street japan`、`blender cycles anime look`
2. **每个视频怎么「看」**（选能用的方法）：
   - (a) 在 Gemini 网页版/App 贴链接，问：「按时间戳列出这个教程在 Blender 里的每一步操作和具体参数（灯光强度、角度、颜色值、节点连接、合成器节点和数值）。」
   - (b) 命令行只下载字幕：`yt-dlp --skip-download --write-auto-subs --sub-langs "en.*,ja.*,zh.*" -o "anime-tokyo/research/videos/%(id)s" <链接>`（这个文件夹在 .gitignore 里）。
   - (c) 需要看画面：`yt-dlp -f "bv*[height<=720]" -o "anime-tokyo/research/videos/%(id)s.mp4" <链接>`，再 `ffmpeg -i x.mp4 -vf fps=1/10 anime-tokyo/research/videos/%(id)s_%04d.jpg` 每 10 秒抽一帧给模型看。
   - **不要提交**视频、字幕、截图。
3. **每个视频写一节**到 `anime-tokyo/research/YOUTUBE_NOTES.md`：
   ```markdown
   ## [视频标题](链接) · 频道 · 长度 · 上传年份
   - 相似度（跟用户的参考图，1～5 分）：x，原因：...
   - 引擎：Cycles / EEVEE / 两者；Blender 版本：
   - 要点（带时间戳）：
     - 03:12 灯光：Sun 强度 x，角度 x，颜色 #xxxxxx ...
     - 07:40 材质：...（节点链）
     - 12:05 合成器：...（节点和数值）
   - Cycles CPU 能不能做：能 / 不能（原因：用了 Shader to RGB / EEVEE 专用 …）/ 部分
   - 我们可以直接拿来用的：...
   ```
4. **读文章**：`PLAN.md` §7.2 全部，同样做笔记（可以写在同一个文件最后）。
5. **综合**：写 `anime-tokyo/research/LOOK_RECIPE.md`：
   - 一份「照着做就能出效果」的步骤：灯光 → 材质 → 天空 → 后期 → 构图；
   - 每一步写**具体数值**和来源（视频 + 时间戳）；
   - 分清楚：Cycles CPU 能做的 / 只有 EEVEE 能做的（需要显卡）/ 需要手绘的；
   - 最后列出「跟我们旧代码（`blender/tokyo_alley.py`）不一样的地方」——这是给 gemini-B 改代码用的。
6. **更新** `anime-tokyo/guides/02_LOOK_GUIDE.md`：把研究得到的数值填进去，改过的地方注明来源。**不要删掉**原有内容，用「研究后更新：」标出。
7. **挑出前 3 名**：最像参考图、而且 Cycles 能做的 3 个教程，写在 LOOK_RECIPE.md 最前面，给 gemini-B 优先跟着做。

## 只能改 / 新增
- `anime-tokyo/research/YOUTUBE_NOTES.md`（新）
- `anime-tokyo/research/LOOK_RECIPE.md`（新）
- `anime-tokyo/guides/02_LOOK_GUIDE.md`（更新）

## 不能做
- 不改任何 `blender/*.py`。
- 不提交视频、字幕、截图、教程的工程文件或素材。
- 不要把「付费教程、付费素材」写成必须的步骤（可以记下来，标「付费」）。

## 交付
- 上面三个文件 + 交付报告。
- 报告里列：看了几个视频、前 3 名是哪三个、最重要的 5 个发现。

## 验收
- [ ] 至少 25 个视频有笔记，每个都有相似度分数和时间戳。
- [ ] LOOK_RECIPE.md 每一步都有数值和来源。
- [ ] 明确标出哪些需要 EEVEE / 显卡。
- [ ] Claude 看完能直接写给 gemini-B 的修改清单。
- [ ] 用户看了前 3 名视频的截图（Claude 发给用户），同意方向。

## 分支
`anime-tokyo/p1a-research`
