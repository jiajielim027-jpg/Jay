# 03 · 没有显卡怎么渲染：CPU 渲染指南

> 读者：Claude（Phase 0 测试）、gemini-B / gemini-C（每次渲染）。
> 用户的电脑**没有独立显卡，只有 CPU**。这份文件说明怎样在这个条件下又快又好。

---

## 1. Phase 0：先测出用户电脑的实际速度

### 1.1 查配置
- **Windows**：按 `Win + R` → 输入 `dxdiag` → 看「处理器」「内存」；「显示」页看显卡名称（Intel UHD / Iris Xe / AMD Radeon Graphics 都是**核显**）。
  或者任务管理器 → 性能。
- **Mac**：左上角苹果 → 关于本机。**如果是 M1/M2/M3/M4 芯片**，内置 GPU 很强，Cycles 可以用 Metal（Preferences → System → Cycles Render Devices → Metal），**会快好几倍**；EEVEE 也能用。
- 记下：操作系统、CPU 型号、核心数、内存、核显型号。

### 1.2 跑测试（在仓库根目录）
```
# Windows PowerShell（每行一条）
Measure-Command { blender -b -P blender/tokyo_alley.py -- --day --preview --render anime-tokyo/renders/P0/alley_preview.png }
Measure-Command { blender -b -P blender/tokyo_crossing.py -- --dusk --res 1920x1080 --samples 64 --render anime-tokyo/renders/P0/crossing_1080.png }

# Mac / Linux
time blender -b -P blender/tokyo_alley.py -- --day --preview --render anime-tokyo/renders/P0/alley_preview.png
time blender -b -P blender/tokyo_crossing.py -- --dusk --res 1920x1080 --samples 64 --render anime-tokyo/renders/P0/crossing_1080.png
```
再试 EEVEE（看核显跑不跑得动）：
```
blender -b -P blender/tokyo_alley.py -- --day --preview --eevee --render anime-tokyo/renders/P0/alley_eevee.png
```
- EEVEE 成功：比 Cycles 快很多，但 EEVEE 的阴影、反弹光不一样，**画面要跟 Cycles 版比较**。
- EEVEE 失败（报错、黑图、卡死超过 10 分钟）：记下错误，以后只用 Cycles。

### 1.3 记录到 `anime-tokyo/renders/P0/REPORT.md`
| 测试 | 分辨率 | 采样 | 引擎 | 时间 | 备注 |
|---|---|---|---|---|---|
| alley preview | 960×540 | 预设 | Cycles | | |
| crossing 1080 | 1920×1080 | 64 | Cycles | | |
| alley eevee | 960×540 | — | EEVEE | | 成功/失败 |

以后所有计划的时间估计都用这张表。

---

## 2. Cycles CPU 加速设置（全部试过、对画质影响小的）

| 设置 | 位置 | 建议 | 省多少 |
|---|---|---|---|
| Adaptive Sampling | Render → Sampling | 开，Noise Threshold 0.01～0.02 | 30～60% |
| Denoise | Render → Sampling → Denoise | OpenImageDenoise（CPU 可用） | 可以用一半采样 |
| 采样数 | 同上 | 预览 16～32；最终 64～128 | 线性 |
| Light Paths | Render → Light Paths | Total 8，Diffuse 4，Glossy 4，Transmission 8，Volume 0～2 | 10～30% |
| Caustics | 同上 | 两个都关 | 少量 |
| 体积 | — | 能不用就不用；光柱用合成器 Sun Beams | 体积很慢，可省 2～5 倍 |
| Persistent Data | Render → Performance | 开（批量渲染同一场景多个时间时有用） | 每张省几秒到几十秒 |
| Threads | Render → Performance | Auto（用全部核心）；晚上渲染时可以全开，白天用电脑时设成核心数 -2 | — |
| 细分、毛发、粒子 | — | 远处用低细节；植物用卡片而不是真的叶子 | 视场景 |
| Simplify | Render → Simplify | 预览时开，Max Subdivision 1，Texture Limit 1024 | 预览很快 |

**分辨率策略**：
1. 构图、光的方向：480×270 或 960×540，16 采样（几十秒到几分钟）。
2. 用户确认构图后：1920×1080，64～128 采样。
3. 用户说「这张要」：1920×1080 或 2560×1440，128～256 采样，存 **PNG**（不要 JPG 当最终图）。
4. `--ss 2`（先渲染 2 倍大再缩小）只在边缘锯齿明显时用，时间是 4 倍。

---

## 3. 晚上批量渲染（排队）

### 3.1 Windows：`anime-tokyo/scripts/render_queue.ps1`（Phase 0 时让 Gemini 照这个写）
```powershell
# 用法：右键「用 PowerShell 运行」，或在终端 .\anime-tokyo\scripts\render_queue.ps1
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$out = "anime-tokyo\renders\queue_$(Get-Date -Format yyyyMMdd)"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$jobs = @(
  @("blender\tokyo_crossing.py", "--day",  "crossing_day"),
  @("blender\tokyo_crossing.py", "--dusk", "crossing_dusk"),
  @("blender\tokyo_alley.py",    "--rain", "alley_rain")
)
foreach ($j in $jobs) {
  $t = Measure-Command {
    & $blender -b -P $j[0] -- $j[1] --res 1920x1080 --samples 128 --render "$out\$($j[2]).png" *>> "$out\log.txt"
  }
  "$($j[2]) : $([int]$t.TotalMinutes) min" | Tee-Object -Append "$out\times.txt"
}
```

### 3.2 Mac / Linux：`anime-tokyo/scripts/render_queue.sh`
```bash
#!/usr/bin/env bash
set -u
BLENDER=${BLENDER:-blender}
OUT="anime-tokyo/renders/queue_$(date +%Y%m%d)"
mkdir -p "$OUT"
while read -r script flag name; do
  [ -z "$script" ] && continue
  start=$(date +%s)
  "$BLENDER" -b -P "$script" -- "$flag" --res 1920x1080 --samples 128 --render "$OUT/$name.png" >>"$OUT/log.txt" 2>&1
  echo "$name : $(( ($(date +%s)-start)/60 )) min" | tee -a "$OUT/times.txt"
done <<'EOF'
blender/tokyo_crossing.py --day crossing_day
blender/tokyo_crossing.py --dusk crossing_dusk
blender/tokyo_alley.py --rain alley_rain
EOF
```
- 电脑设成**不睡眠**（Windows：电源设置；Mac：`caffeinate -i ./anime-tokyo/scripts/render_queue.sh`）。
- 笔记本要插电，放在通风的地方（CPU 满载会很热）。
- 早上看 `times.txt` 和图。

---

## 4. 预览放大（只用来看感觉，不是最终图）

- [upscayl](https://github.com/upscayl/upscayl)（54k★，有图形界面）或 [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)（38k★，有动漫模型 `realesrgan-x4plus-anime`）。
- 用途：把 960×540 预览放大 2 倍给用户在手机上看「大概感觉」。
- **最终交付的图一定是原生渲染。** AI 放大会改变细节、产生奇怪的纹理。
- 没有显卡时这两个工具也能跑（用 CPU 或核显的 Vulkan），只是慢一点。

---

## 5. 什么时候需要租云电脑（要先问用户，因为要花钱）

- Phase 6 需要渲染**大量**全景图（一条街 50 个点 × 4 个时间 × 4 季 = 800 张）时，CPU 可能要好几天。
- 选择：按小时租有 GPU 的云电脑（各大云厂商都有），装 Blender，跑同样的命令行脚本。
- **Claude 不能自己决定花钱。** 先给用户估算：张数 × 每张时间 = 总时间；租用每小时价格 × 时间 = 费用；再问。

---

## 6. 估算表（Phase 0 后填上实际数字）

| 工作 | 张数 | 每张时间（填） | 总时间 |
|---|---|---|---|
| Phase 2 迭代（预览） | 每天 20～40 | | |
| Phase 2 最终图 | 3～5 | | |
| Phase 3 五个街角 | 5 | | |
| Phase 4 对照表 | 4 时间 × 4 季 + 雨 + 雪 = 18 | | |
| Phase 6a 一条街的全景 | 30 点 × 4 时间 = 120（全景比普通图慢 1.5～3 倍） | | |
