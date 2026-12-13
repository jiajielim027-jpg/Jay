# 黄昏东京小巷 · Tokyo Dusk Alley

用 Blender Python 脚本自动生成新海诚风格的东京小巷基础场景。

![preview](preview_tokyo_dusk_alley.png)

## 场景里有什么

| 分类（Collection） | 内容 |
|---|---|
| 01_Road | 湿润沥青（积水倒影）、白色路边线、十字路口、斑马线、停止线、窨井盖 |
| 02_Buildings | 两侧住宅和商铺、程序化窗户（部分亮灯）、阳台、栏杆、屋顶护栏 |
| 03_Props | 自动贩卖机、竖招牌、雨棚、空调外机、晾的衣服、盆栽、水箱、路口反光镜 |
| 04_Poles_Wires | 电线杆、横担、绝缘子、变压器、路灯、交错的电线（带自然下垂） |
| 05_Skyline | 远景高楼（新宿式天际线）、航空障碍灯 |
| 06_Light_FX | 低角度夕阳、路灯、体积雾（丁达尔光） |
| World | 新海诚式晚霞渐变天空 + 太阳光晕 + 程序化云层 |

## 使用方法

1. 安装 [Blender](https://www.blender.org/)（4.2 或更新版本，5.x 也可以）
2. 新建文件，切到 **Scripting** 工作区
3. 打开 `tokyo_dusk_alley.py`，点 ▶ **Run Script**
4. 按小键盘 `0` 进入相机视角，按 `F12` 渲染

命令行渲染：

```bash
blender -b -P tokyo_dusk_alley.py -- --render out.png              # EEVEE
blender -b -P tokyo_dusk_alley.py -- --use-cycles --render out.png # Cycles
```

## 可以调的参数（脚本最上面）

- `SEED`：换个数字，就是另一条街
- `SUN_ELEVATION`：太阳高度，越低越黄昏
- `FOG_DENSITY`：空气雾浓度
- `ENGINE`：`"EEVEE"` 比较快，`"CYCLES"` 比较真实
- `PAINTERLY`：Kuwahara 滤镜，让画面有手绘笔触感
- `LINE_ART`：Freestyle 动漫描边

## 下一步可以加的细节

- 用 PLATEAU 的真实东京建筑替换远景
- 招牌换成真的日文文字（Blender 里要先加载日文字体）
- 平交道、电车、自行车、樱花、雨滴
- 渲染后在 Photoshop 里手绘加工（paint-over）
