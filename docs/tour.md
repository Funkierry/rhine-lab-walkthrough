# 把 12 间房接成 4 分钟的步行路线

> 旧版《光庭》 · Tour。本页保留 301.73 米路线和分段换景的做法。当前版本见[双庭环线](../README.md)和[长廊精修版复现说明](refit.md)。两版共用的提示词工作台已更新为新版。

镜头从夜景入口走上石阶，在树庭记住前台和长椅。约 02:18，它隔着玻璃看见主室的黑球。03:32 进入电梯，03:46 从上层环廊回望树庭。首尾共用树庭几何，因此 12 个房间生成 13 段布景，电梯另算一个章节。

下列 PowerShell 命令都从仓库根运行。先按[建模说明](modeling.md)生成房间。基础路径、声音与提示词可单独使用。渲染需要 OpenGL 4.5、ModernGL、NVIDIA NVENC 和能解码 HEVC Main10 的驱动。观看版还会用到 FFmpeg 的 CUDA 缩放。常规 Python 需安装 NumPy、SciPy 和 Pillow。Blender 脚本用 Blender 自带的 Python，原工程使用 Blender 5.3.1。请用默认断言模式运行，勿加 Python 的 `-O`。

## 先看相机，再决定是否渲染

```powershell
$t = 'pipeline/Tour/src'
python -B "$t/motion.py"
python -B "$t/tables.py"
python -B "$t/sound.py" --ambient
```

先看 `pipeline/Tour/locations.csv` 的 14 个观察段，再查 `camera.csv` 的世界坐标和 `doors.csv` 的开合帧。以主室为例，检查 L13 屏蔽玻璃打开时，相机到门中心的距离。表格和 Blender 从第 1 帧开始，NumPy 数组从 0 开始。时间换算为 `秒数 = (表格帧号 - 1) / 120`。

[公共区](../pipeline/Tour/src/public_path.py)和[研究区](../pipeline/Tour/src/research_path.py)的每个路径点依次为脚下的 X、Y、Z 米数，平面朝向角、俯仰角、对焦距离。朝向 0° 指向局部 +Y，90° 指向 +X。[连接参数](../pipeline/Tour/src/layout.py)把前后房间门中心对齐。电梯上升 4.585 米，换景发生在轿厢关门期间。改门洞时同步改两侧的路径点和门套，并重做连廊、相机、声音、净空检查和导览。片长和镜头节点有联动，单改常量不会自动重排声音和章节。

无音乐文件时自动生成 48 kHz、24 位立体声的脚步、通风、门机和升降声。Music.wav 保持等长静音，Space.wav 与 Final.wav 的采样一致。已有授权配乐时可去掉 `--ambient`，在本地 `pipeline/mix/Calm_48k.wav` 放入双声道 48 kHz、PCM 24 或 32 位、恰好 4,235,200 个采样帧的文件。切点按原有 100 个节拍编排，其他长度或节拍需调整 [make_music](../pipeline/Tour/src/sound.py) 或在剪辑工程里替换第一轨。

## 建立连接与检查净空

```powershell
blender -b --factory-startup --python-exit-code 5 -P "$t/fabric.py" --
python -B "$t/clear_path.py"
blender -b --factory-startup --python-exit-code 5 -P "$t/master_blend.py"
```

- `fabric.py -- 8` 单独重建第九段主室。此脚本的分段参数从 **0** 开始，其他 12 段需要已有缓存。首次构建用上方无编号命令。
- 在 `clear.json` 查 `passed`、`gate_min_open` 与 `min_margin_m`。通过的基准版门口 27 厘米范围内均完全开门，最小安全余量约 0.649 米。腰和膝每 8 帧抽查一次。脚本遇到失败会返回非零退出码。
- 打开 `pipeline/Tour/Promenade.blend`，跳到目标段时间标记，按小键盘 0 看相机。F12 用于检查机位。正式渲染读导出的三角网格和运动数组，手工改过的主工程请另存。脚本重建会写回同名产物。

## 先用一段短测估算时间和存储

```powershell
python -B "$t/shoot.py" boards
python -B "$t/shoot.py" sample
python -B "$t/shoot.py" preview
python -B "$t/release.py" preview
python -B "$t/audit.py" preview
python -B "$t/atlas.py"
python -B "$t/visitor.py" --fixture
```

短测出 240 帧，读取 `trial.json` 的耗时与估算字节数。全程预演位于 `pipeline/Tour/check/Preview_960x540_30.mp4`。用浏览器打开 `pipeline/.cache/site_test/步行参观.html` 检查 14 个章节的平面图和 40 个观察点。检查主室玻璃、贴近镜头的设备和转身时的地面拼缝。预演页的示意图来自 boards，正式页则从分段母版取帧。

## 出片与复核

```powershell
python -B "$t/shoot.py" native
python -B "$t/release.py" master
python -B "$t/release.py" hd
python -B "$t/audit.py" main --play
python -B "$t/audit.py" hd
blender -b --factory-startup --python-exit-code 5 -P "$t/timeline.py"
python -B "$t/visitor.py"
python -B "$t/focus_checks.py"
```

- `shoot.py native 9` 处理第九段，编号从 **1** 开始。重新执行 native 会核对输入、帧表和视频哈希并跳过已通过的分段。分段与原片会同时占用空间，先看实测估算并给几何、导览、观看版和临时文件留余量。
- `pipeline/Tour/Edit.blend` 相对链接同目录下的 parts，配乐与空间声分别打包。最终两个 MP4 与导览页在 `pipeline/output`。请一同保留。
- `--play` 以正常速度解码统计。逐处查看 `check/main_minute*.jpg`、`check/main_doors.jpg` 和 `check/focus.png`。图像的运动量与波形相关度不能替代看片。
- 原画对比为可选项。把自己有权使用的参考图放在 `pipeline/refs/image-5.webp` 等位置，编号不补零。缺少原画时对应按钮禁用。HTML 会嵌入所选图像，分享前确认许可范围。可用已安装的 Node.js、playwright-core 与 Edge 运行 `node pipeline/Tour/src/view_test.cjs`，预演测试追加 `--fixture`。其他支持 H.264 的 Chromium 可通过 RHINE_BROWSER 指定。
