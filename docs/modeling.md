# 改一间房，检查一条动线

> 旧版《光庭》 · Tour。本页保留 301.73 米路线和分段换景的做法。当前版本见[双庭环线](../README.md)和[长廊精修版复现说明](refit.md)。两版共用的提示词工作台已更新为新版。

以主实验室为例。它的原画编号是 **05**，在步行路线里排第 **9** 段，构造脚本使用从零开始的索引 **8**。三者对应同一个空间。编号 12 的原画和 06 一致，树庭楼上的视角复用 04 的几何。

| 想改什么 | 找到哪里 | 怎样确认 |
| --- | --- | --- |
| 玻璃隔断与收口 | [room05.py](../pipeline/src/room05.py) 的 05.1 组 | 在开门之前看竖梃、黑球和门后亮面是否还分得开 |
| 悬阵、黑球、栏杆 | 同文件的 05.2、05.3、05.4 组 | 用仰视画面检查阵列端面，用侧面检查平台护栏和灯光是否相穿 |
| 木作、圆角、管线 | [forms.py](../pipeline/src/forms.py) 与 [central_model.py](../pipeline/src/central_model.py) | 构件按米建模，控制倒角宽度，防止两张面重叠 |
| 树冠与植床 | [room04.py](../pipeline/src/room04.py)、[arb_geometry.py](../pipeline/src/arb_geometry.py) | 同时检查 S02、S13。楼下向上看有无树枝侵入，楼上向下看有无树冠断面 |
| 门洞、联廊和轿厢 | [layout.py](../pipeline/Tour/src/layout.py)、[bridges.py](../pipeline/Tour/src/bridges.py) | 同一段连接件要重建左右两间房，核对关门时机与两端坐标 |

## 从单间开始

以下命令从仓库根目录执行，假设 Blender 已在终端的 PATH 中。Blender 在独立后台进程里构建布景。每次运行会重建该房间的同名输出，已手调的文件请先另存。

```powershell
blender -b --factory-startup --python-exit-code 5 -P pipeline/src/build.py -- 5
blender -b --factory-startup --python-exit-code 5 -P pipeline/Tour/src/fabric.py -- 8
```

第一条命令在 `pipeline/scenes/` 写入可编辑的 `room05.blend`、灯光和参考机位数据 `room05.json`、按材质分组的三角形缓存 `room05.npz`。第二条根据步行路线处理门洞，加入连接件并在 `pipeline/Tour/data/` 生成 S09 对应的三份文件。若已直接手改 `room05.blend` 的网格，只运行第二条即可。灯光和参考机位来自 JSON，建议在建模源码的 `LIGHTS` 与 `CAMS` 修改。成片运动路径由 [motion.py](../pipeline/Tour/src/motion.py) 单独计算。

在 Blender 5.3.1 的独立目录重新生成 03、05，分别得到 2,176 与 4,255 个对象，340,864 与 1,292,092 个三角面。两组的边界、三角面位置和灯光机位描述与制作记录一致。网格导出顺序和部分浮点法线会有差异，跨构建检查请比较面数、空间范围、关键帧和净空，校验摘要用于核对同一次构建的文件。

## 先检查门，再渲染

```powershell
python pipeline/Tour/src/motion.py
python pipeline/src/sequence.py
python pipeline/src/clearance.py
```

[sequence.py](../pipeline/src/sequence.py) 会列出每一段的 Blender 首尾帧、换景时刻和走入房间的时刻。S09 从第 16,365 帧开始，实际进场约为 138.35 秒，中间约两秒留给连接通道。检查器会拒绝丢帧、重复区间和错开的 30 fps 预演边界。

最后一条只测试点到三角面的距离函数。全部 13 段生成后，再运行 `python pipeline/Tour/src/clear_path.py` 检查实际相机、门扇、玻璃和升降轨迹。

## 保留同一间房的明暗关系

[grade.json](../pipeline/src/grade.json) 保存各房间的曝光、饱和度、柔光和 256 行曲线。每行四个值分别为目标亮度及红、绿、蓝三个偏移量。数值来自对项目原画和渲染图的整体亮度分布与分色统计，再作局部调整。仓库未附参考图。每个房间共用一条曲线，以免镜头转向亮窗时暗部忽明忽暗。

如有可使用的同角度原画和未套曲线的 16∶9 渲染图，可生成独立候选参数。准备好本地图片后运行以下命令。

```powershell
python pipeline/src/grade.py 5 before.png reference.png candidate.json
```

脚本输出第 10、50、90 百分位亮度。仅当主室全景、表盘近景、悬阵暗部都合适时，才用候选文件里的键 `"5"` 更新正式配置。候选文件只含一个房间，请保留其余房间的键。曲线无法修复门位偏移或投影角度错误，这两类问题应回到模型和相机处理。
