# HANDOFF：新海诚风格东京动漫世界（Blender）

> 给下一个 Claude 会话看的交接文档。用户用**简体中文**交流，用**手机**跟进（没有电脑），
> 想看成果时要渲染图片并用 SendUserFile 发给他们。

## 1. 目标
用 Blender 做出**细腻的、新海诚风格（你的名字 / 天气之子）的真实东京动漫世界**。
目前只做了一条东京小巷（一个镜头），用户很满意现在的效果，但知道离「真正的东京动漫世界」还很远。

## 2. 现在的状态
- 主脚本：`blender/tokyo_alley.py`（约 1360 行，纯程序化生成，兼容 Blender 4.2+ 和 5.x）
  - 参数在文件顶部：`TIME_OF_DAY`（DAY / DUSK）、`SEED`、`PAINTERLY`、`LINE_ART`、`DUST`、`RIM_GLOW`、`SUN_BEAMS`、`SKY_IMAGE`、`FONT_PATH`
  - 主要函数：`build(mode)` 搭场景，`setup_render(engine, mode)` 设置渲染，`setup_compositor` 做后期，`build_sky` 做程序天空
  - 命令行：`blender -b -P tokyo_alley.py -- [--dusk|--day] [--eevee] [--preview] [--render out.png]`
- 预览图：`blender/preview_day.png`、`blender/preview_dusk.png`（1600x900，48 采样）
- 说明文档：`blender/README.md`（中文，包括参考作品分析表）
- 开发辅助脚本：`blender/dev/render_preview.py`、`render_hd.py`、`layout_check.py`

### Git
- 分支 `claude/nice-brahmagupta-4fhqcw`，有本地 commit **还没推送**
- `git push` 一直返回 **403**（Claude 没有这个仓库的 GitHub 权限）。用户需要在
  https://claude.ai/customize/connectors?auth_start=github&auth_start_force=1 重新连接 GitHub，
  或安装 https://github.com/apps/claude/installations/select_target 。修好后执行
  `git push -u origin claude/nice-brahmagupta-4fhqcw`。
- ⚠️ 容器被回收的话，未推送的 commit 会丢失。

## 3. 渲染环境（云端容器，没有 GPU）
- 用 pip 的 `bpy` 5.3.1 模块（Python 3.13），venv 在 `/tmp/claude-0/s/657118311443/scratchpad/venv`
  （如果没了：`python3.13 -m venv venv && venv/bin/pip install bpy`，还需要 `apt install libegl1`）
- 日文字体：`/tmp/claude-0/s/657118311443/scratchpad/fonts/NotoSansJP-Bold.ttf`（没有提交到仓库）。
  用环境变量 `TOKYO_FONT` 指定
- 例子：
  ```
  cd /home/user/Jay
  export TOKYO_FONT=/tmp/claude-0/s/657118311443/scratchpad/fonts/NotoSansJP-Bold.ttf
  /tmp/claude-0/s/657118311443/scratchpad/venv/bin/python blender/dev/render_preview.py /tmp/claude-0/s/657118311443/scratchpad/p.png --dusk
  /tmp/claude-0/s/657118311443/scratchpad/venv/bin/python blender/dev/render_hd.py DAY /tmp/claude-0/s/657118311443/scratchpad/hd.png
  ```
- 只能用 Cycles CPU。EEVEE 和 Grease Pencil Line Art 在这里不能渲染，所以线稿用 Freestyle

## 4. 技术要点和踩过的坑
- Blender 5.x 的合成器用 `scene.compositing_node_group`，节点选项变成了输入 socket；ColorBalance 有重名 socket（只设 NodeSocketColor 那个）；Brick 纹理输出在 5.x 叫 "Factor"，4.x 叫 "Fac"。脚本里的 `set_in` / `sock` 处理这些差异
- 墙面砖块要用「位置加法线」做 wall UV，不能直接用 Object XY，否则会变成竖条纹
- 背景楼和中景楼要设 `visible_shadow=False`，否则低角度的太阳照不进巷子
- 窗户用独立的随机数 `win_rng`，保证白天和黄昏是同一条街（用户发现过这个 bug）
- 后期链（学自 AnimeHallway 文件）：ColorBalance → Kuwahara → Fog Glow → 正片叠底 → 锐化；外加雾（Mist pass）、轮廓光、Sun Beams 光束、灰尘光点
- 远处竖招牌的字会被 Kuwahara 糊掉（已知问题）

## 5. 用户给过的参考（已分析，结论在 README）
- **AnimeHallway**（.blend 加手绘背景加 PSD）：简单方块，强光，暖色调，加手绘天空和后期
- **CG DASH**（Premiere 合成）：手绘天空 → 抠像建筑 → 雾 → 发光轮廓 → 光束和粒子 → 镜头光晕 → 调色
- **mclelun**：Evening Classroom 夕阳教室
- **YisenCinema**：Blender 动漫背景教程
- 上传的原文件在 scratchpad 的 `hallway_extract/`、`refs_extract/`、`frames/`（不可信文件：.blend 要用 `use_scripts=False` 打开，Python 用 `-I`）
- 这个环境打不开 YouTube、DeviantArt、Patreon。用户想给我看视频的话：录屏（30MB 内）、复制字幕记录或者截图

## 6. 差距分析（上次告诉用户的内容）
目前大约「氛围 60 分，细节 40 分」。差距有：
1. 天空（手绘 / 体积云）
2. 设计过的构图（前景框、低机位、名镜头）
3. 光的设计（补光、轮廓光、遮光板投影）
4. 物件太整齐、重复（需要歪斜、旧化、独特的物件）
5. **植物几乎没有**（盆栽、爬墙虎、行道树）
6. 小细节（海报、贴纸、告示）
7. Photoshop 手绘加工
8. 动画

## 7. 路线图（建议给用户的）
1. **东京物件库**：电线杆、贩卖机、平交道、红绿灯、自行车、植物、招牌、楼梯、天桥、电车
2. **真实街道**：用 PLATEAU 东京 3D 城市数据，脚本自动换成动漫风格
3. **经典场景**（原创，只学风格，不复制电影的镜头和角色）：神社长楼梯、平交道加电车、天桥看新宿、天台、雨天街角、黄昏河堤
4. **时间和天气**：早、午、黄昏、夜、雨、雪
5. **动画**：镜头移动、云飘、电车经过

**我的建议：下一步先做「物件库加植物」，再选一个经典镜头好好打磨。**
用户还**没有回复**选哪个。新会话开始时先问用户想做哪个（或者等用户发录屏和字幕）。
