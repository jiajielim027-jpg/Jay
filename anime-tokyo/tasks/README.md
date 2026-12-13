# 任务卡（Claude 用 delegate_task 派给 gemini-A / B / C）

> 每张卡是**一个完整、独立的任务**：做什么、怎么做、只能改哪些文件、交付什么、怎样算合格。
> 派任务的流程和要贴给 Gemini 的话：`anime-tokyo/guides/01_T3_ORCHESTRATION.md` §3、§4。
> 交付报告格式：同一份文件 §5。

## 任务一览

| 卡 | 阶段 | 谁 | 前置条件 | 可以同时做 |
|---|---|---|---|---|
| [P0_setup](P0_setup.md) | 0 准备 | **Claude** + 用户 | 无 | — |
| [P1A_research_youtube](P1A_research_youtube.md) | 1 研究 | gemini-A | P0 | P1B、P1C |
| [P1B_mailbox_light](P1B_mailbox_light.md) | 1 研究 | gemini-B | P0 | P1A、P1C |
| [P1C_plateau_shinjuku](P1C_plateau_shinjuku.md) | 1 研究 | gemini-C | P0 | P1A、P1B |
| [P2_hero_shot](P2_hero_shot.md) | 2 一张满意的图 ⭐ | gemini-B（gemini-A 辅助） | P1 全部 + 用户选好街角 | P3 的数据准备 |
| [P3_shinjuku_streets](P3_shinjuku_streets.md) | 3 真实新宿 | gemini-C（用 B 的画风套件） | P2 通过 | — |
| [P4_time_season_weather](P4_time_season_weather.md) | 4 时间季节天气 | gemini-B | P3 的一个街角 | P5 的模板建模 |
| [P5_interiors](P5_interiors.md) | 5 店铺室内 | gemini-B（画面）+ gemini-C（数据） | P2 套件；P1C 的店铺资料 | P4 |
| [P6A_tour_360](P6A_tour_360.md) | 6a 全景网站 | gemini-C | P3、P4、P5 通过 | — |
| [P6B_godot_walk](P6B_godot_walk.md) | 6b Godot 游戏 | gemini-C（烘焙：gemini-B） | P6a 通过（或用户决定跳过 6a） | — |

## 每张卡的固定结构
1. **目标**（一句话）
2. **开始前需要**
3. **先读**
4. **步骤**（编号，越细越好）
5. **只能改 / 新增的文件**
6. **不能做**
7. **交付**（文件、图片、报告）
8. **验收标准**（Claude 照这个检查；最后一条永远是「用户同意」）
9. **分支名**

## 全部卡都适用的规则
- 先读 `PLAN.md` §1、§2、§3、§10。
- 渲染图放 `anime-tokyo/renders/<卡编号>/`，编号命名：`01_xxx.jpg`、`02_xxx.jpg`……；预览 960×540 JPG，最终 1920×1080 PNG（另存一份 JPG 给手机看）。
- 每张最终图都要配一张**和参考图并排**的对比图（`compare_*.jpg`）。可以用 Blender 合成器、ImageMagick 或 Python（Pillow）拼。
- 不提交：参考图、别人的素材、下载的视频/字幕、`anime-tokyo/data/raw/` 里的东西、key。
- 不确定的方向问题：停下来，在交付报告的「需要决定的事」里写，不要自己决定。
