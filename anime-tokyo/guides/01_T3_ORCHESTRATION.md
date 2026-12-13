# 01 · T3 Code 设置和指挥流程（Claude 指挥，3 个 Gemini 执行）

> 读者：用户（第一次设置）、T3 里的 Claude（每次派任务前）。
> 相关：`PLAN.md` §8，任务卡在 `anime-tokyo/tasks/`。

---

## 1. 一次性设置（用户到家后做，大约 30 分钟）

### 1.1 装软件
| 软件 | 版本 | 怎么确认装好了 |
|---|---|---|
| T3 Code | 最新版（[pingdotgg/t3code](https://github.com/pingdotgg/t3code)） | 能打开，左边能看到仓库 |
| Git | 任意新版 | 终端里 `git --version` |
| Blender | **5.3.x**（我们的脚本在 5.3.1 测过；5.2 大概也行，4.x 不保证） | `blender --version` |
| Python | Blender 自带，不用另外装 | — |
| Godot（Phase 6 才需要） | **4.8 stable**（标准版，不要 .NET 版，见 `05_GODOT_PIPELINE.md`） | 打开能看到 Project Manager |
| ffmpeg（可选） | 任意 | `ffmpeg -version`；只用来抽帧看教程 |
| yt-dlp（可选） | 任意 | `yt-dlp --version`；只用来下字幕 |

**Windows 注意**：
- Blender 装好后，命令行可能找不到 `blender`。两种办法：
  1. 每次写完整路径：`"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`；
  2. 把这个文件夹加进系统 PATH（设置 → 系统 → 关于 → 高级系统设置 → 环境变量 → Path → 新增）。
- 路径里有空格时，整个路径要用双引号包起来。
- PowerShell 里续行用反引号 `` ` ``，不是 `\`。

**Mac 注意**：
- Blender 的命令行在 `/Applications/Blender.app/Contents/MacOS/Blender`。
- 可以加别名：`echo 'alias blender=/Applications/Blender.app/Contents/MacOS/Blender' >> ~/.zshrc`，然后重开终端。

### 1.2 把仓库拿下来
```
git clone https://github.com/jiajielim027-jpg/Jay.git
cd Jay
git checkout claude/nice-brahmagupta-4fhqcw
git checkout -b anime-tokyo/main        # 之后的工作都从这里分出去
```

### 1.3 接上 Claude 和 3 个 Gemini
1. T3 Code → 登录 Claude Code（终端跑 `claude auth login`，或在 T3 设置页按提示登录）。
2. **Settings → Providers → Antigravity**（Google 的 agent，用 Gemini 模型）→ 用**第 1 个** Google 账号登录。
3. 同一页 **Add provider instance** → 再加一个 Antigravity → 用**第 2 个** Google 账号登录。
4. 再加一个 → **第 3 个**账号。
5. 三个实例改名：**gemini-A**、**gemini-B**、**gemini-C**（名字要完全一样，Claude 派任务时会用这个名字）。
6. 每个实例开一个空白线程，问一句「你是谁，用的是什么模型」，确认三个都能回答，而且是不同的账号。

> ⚠️ T3 Code 的界面和菜单名称可能和这里写的不完全一样（它更新很快）。找不到时，以 T3 Code 仓库 README 为准。
> 核心功能是：**多个 provider 实例（不同账号）** + **delegate_task（把任务派给另一个 agent，在独立 worktree 里做）**。

### 1.4 （可选，推荐）让 AI 能看到 Blender 画面
- 装 [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)（38.7k★）：在 Blender 里装它的插件，再在 T3 / Claude / Gemini 里加这个 MCP 服务器。
- 好处：Gemini 可以直接看开着的 Blender 视窗截图、改场景，不用每次都写脚本再渲染。
- 坏处：要一直开着 Blender 界面；CPU 电脑会比较卡。**命令行渲染（`blender -b`）仍然是主要做法。**
- 另一个选择：[EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills)（5.8k★，MIT）可以在后台（无界面）跑，支持 Gemini CLI。

### 1.5 参考文件放好
把用户之前上传过的参考文件放进（这个文件夹在 .gitignore 里，**不会被提交**）：
```
anime-tokyo/references/private/
├── mailbox/Render_07_Edited_Finall_ish.png    # 橘色信箱（最重要）
├── mailbox/sketch_1.png
├── mailbox/sketch_2.png
├── animehallway/AnimeHallway.blend
├── animehallway/Background.jpeg               # 手绘雪天天空
├── animehallway/Compositing.psd
└── cgdash/                                     # 光束、粒子绿幕素材
```
放好后在终端跑 `git status`，**确认这些文件没有出现**（出现了就是 .gitignore 没生效，先停下来）。

---

## 2. 每个人的角色（再写清楚一次）

| 角色 | 做什么 | 不做什么 |
|---|---|---|
| **用户** | 看图、说「对」或「不对」、做方向决定（选哪个街角、要不要花钱租云电脑） | 不需要写代码 |
| **Claude（总指挥）** | 读 PLAN、拆任务、写任务卡、`delegate_task` 派任务、检查交付（看图、看 diff）、合并、用中文跟用户报告 | **不做重活**：不看长视频、不跑长渲染、不写大段代码（额度少） |
| **gemini-A（研究）** | YouTube 教程、文章、GitHub；写笔记和「做法说明」；以后也负责写文档 | 不改 Blender 场景代码 |
| **gemini-B（画面）** | Blender 里的灯光、材质、天空、合成；做出「一张满意的图」；整理画风套件 | 不碰数据下载 |
| **gemini-C（东京）** | PLATEAU / OSM 数据下载和导入、建筑材质分配、物件库、店铺资料；Phase 6 的 Godot | 不改画风参数（用 gemini-B 的套件） |

> 如果某个 Gemini 额度用完了，Claude 把它的任务卡转给另一个 Gemini，任务卡本身不用改。

---

## 3. 派任务的标准流程（Claude 每次都照做）

```
① 选任务卡（anime-tokyo/tasks/Pxx_*.md）
② 检查前置条件（卡上写的「开始前需要」都满足了吗）
③ delegate_task → 指定 gemini-X，worktree 分支名 = 卡上写的分支名
   派任务时贴的话（模板见 §4）
④ 等交付（Gemini 交「交付报告」，模板见 §5）
⑤ 验收（§6 清单 + PLAN.md §10 图片清单）
   ├─ 不合格 → 退回，写清楚：哪一项不合格、期望是什么、给一张对比图
   └─ 合格   → 把图发给用户（手机看得清楚：1920×1080 JPG + 一张并排对比图）
⑥ 用户说「可以」→ 合并进 anime-tokyo/main → 更新 PLAN.md §14 进度表
   用户说「不对」→ 先问清楚哪里不对，修方向，不加新东西
```

**同时派几个？** Phase 1 三个一起派（互相独立）。之后通常一次 1～2 个：gemini-B 做画面时，gemini-C 可以并行准备数据。

**合并冲突怎么避免？** 每张任务卡都写了「只能改这些文件」。两张卡改同一个文件时，不要同时派。

---

## 4. 派任务时贴给 Gemini 的话（模板）

```
你是 gemini-{A/B/C}，在 anime-tokyo 项目里负责 {研究/画面/东京}。
1. 先读：PLAN.md 的 §1、§2、§3、§10，然后读任务卡 anime-tokyo/tasks/{卡名}.md。
2. 只做任务卡写的事，只改任务卡允许改的文件。
3. 每做完一个步骤，渲染一张图（或截图）存到任务卡指定的路径，并在交付报告里写：做了什么、跟参考图比还差什么。
4. 不能提交：参考图、别人的素材、下载的视频或字幕、原始数据（anime-tokyo/data/raw/）、任何 API key。
5. 遇到任务卡没写到的方向问题（画风、要不要换做法），停下来问我（Claude），不要自己决定。
6. 完成后按 anime-tokyo/guides/01_T3_ORCHESTRATION.md §5 的格式交「交付报告」。
用中文写报告。
```

---

## 5. Gemini 的交付报告格式

```markdown
## 交付报告 · {任务卡编号} · gemini-{X}

### 做了什么（一句话）
...

### 改动的文件
- path/to/file.py：新增/修改了什么
- ...

### 怎么重现（命令，可以直接复制）
blender -b -P blender/xxx.py -- --day --res 1920x1080 --samples 64 --render anime-tokyo/renders/xxx.png

### 结果图
- anime-tokyo/renders/Pxx/01_xxx.jpg（960×540 预览）
- anime-tokyo/renders/Pxx/02_xxx.jpg（1920×1080 最终）
- anime-tokyo/renders/Pxx/compare_ref.jpg（和参考图并排）

### 渲染时间
- 960×540、32 采样：x 分 x 秒（CPU 型号：...）
- 1920×1080、128 采样：x 分 x 秒

### 跟参考图比，还差什么（诚实写）
1. ...
2. ...

### 已知问题 / 没做完的
- ...

### 需要 Claude 或用户决定的事
- ...
```

---

## 6. Claude 的验收清单（看交付报告时）

- [ ] 只改了任务卡允许的文件？（`git diff --stat anime-tokyo/main...{分支}`）
- [ ] 没有提交参考图、视频、原始数据、key？（看 diff 里有没有 .jpg/.png 以外的大文件；`renders/` 里的图是我们自己渲染的才可以）
- [ ] 命令能重现？（挑一条，用 `--preview` 跑一次，看是不是同一张图）
- [ ] 图片过了 `PLAN.md` §10 的清单？
- [ ] 报告里「还差什么」写得诚实？（只写优点、不写差距的，退回）
- [ ] 渲染时间合理？（1080p 超过 30 分钟的，要问为什么，看 `03_CPU_RENDERING.md`）

---

## 7. 给用户的报告格式（Claude 发给用户）

用户经常用手机看，所以：
- **先放图**，再写字；
- 每次最多 3～4 张图；
- 字很短：「这是 X。比上次多了 Y。还差 Z。你觉得这个光的感觉对吗？」
- 问题要具体，让用户容易回答（选 A 还是 B，而不是「你觉得怎么样」）。
- 永远用简体中文。

---

## 8. 额度管理

- Claude 额度少：**不要**让 Claude 读整个大文件、看长视频、跑长渲染。Claude 只读交付报告和图。
- Gemini 额度多但不是无限：一个任务卡卡住超过 2 次退回，Claude 要重新拆小任务，而不是让 Gemini 一直重试。
- 长渲染（1080p 批量）放到晚上，用 `03_CPU_RENDERING.md` 的排队脚本，**不需要任何 AI 在旁边**。
