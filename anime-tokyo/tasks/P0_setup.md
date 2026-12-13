# P0 · 准备：检查电脑、装好工具、测速度

**谁**：Claude（总指挥）亲自做，用户配合（有些步骤要用户点）。大约 30～60 分钟。
**目标**：确认用户的电脑能跑我们的 Blender 脚本，知道渲染一张图要多久，三个 Gemini 都接好。

## 开始前需要
- 用户在家，电脑开着 T3 Code。

## 先读
- `PLAN.md` 全文；`blender/HANDOFF.md`；`anime-tokyo/guides/01_T3_ORCHESTRATION.md`、`03_CPU_RENDERING.md`。

## 步骤
1. **问用户**电脑的操作系统（Windows / Mac）。按 `03_CPU_RENDERING.md` §1.1 让用户查 CPU、内存、核显，或者 Claude 自己在终端查：
   - Windows：`systeminfo`、`wmic cpu get name,numberofcores`、`wmic path win32_VideoController get name`
   - Mac：`sysctl -n machdep.cpu.brand_string`、`system_profiler SPDisplaysDataType`
2. 确认 `git`、`blender --version`（要 5.3.x）。没装的，告诉用户去哪里下载（blender.org），装好再继续。
3. 切分支：`git checkout claude/nice-brahmagupta-4fhqcw && git checkout -b anime-tokyo/main`。
4. 跑 `03_CPU_RENDERING.md` §1.2 的三个测试（Cycles 预览、Cycles 1080p 64 采样、EEVEE 预览），记录时间。
   - 1080p 那个可能要 10～30 分钟：先跑预览，告诉用户在等，1080p 放后台跑。
5. 让用户把参考文件放进 `anime-tokyo/references/private/`（目录结构见 `01_T3_ORCHESTRATION.md` §1.5），然后 `git status` 确认没有出现。
6. 确认 3 个 Gemini 实例（gemini-A/B/C）都能回答（`01_T3_ORCHESTRATION.md` §1.3 第 6 步）。
7. （可选）问用户要不要装 mcp-for-blender。
8. 让 gemini-A 照 `03_CPU_RENDERING.md` §3 写好 `anime-tokyo/scripts/render_queue.ps1`（Windows）或 `.sh`（Mac）——这是 P0 唯一派出去的小任务。

## 只能改 / 新增
- `anime-tokyo/renders/P0/`（测试图 + `REPORT.md`）
- `anime-tokyo/scripts/render_queue.ps1` 或 `render_queue.sh`
- `PLAN.md` §14 进度表、§5 硬件（填上真实配置）

## 交付（给用户看）
- 一段很短的中文报告：电脑配置、Cycles 预览多久、1080p 多久、EEVEE 能不能跑。
- 两张测试图（手机能看的 JPG）。
- 「接下来我会同时派三个 Gemini 做研究（Phase 1），大概 1～2 天。」

## 验收
- [ ] `anime-tokyo/renders/P0/REPORT.md` 有完整的表。
- [ ] 测试图跟仓库里 `blender/previews/` 的旧图长得一样（证明脚本在用户电脑上正常）。
- [ ] 三个 Gemini 都能用。
- [ ] 参考文件放好、没被 git 追踪。

## 分支
`anime-tokyo/main`（P0 直接在这里提交）
