# 双庭环线 · 从空目录到第一人称漫游

[回到首页](../README.md) · [建筑总图](../assets/court.svg) · [18 章时间表](../examples/chapters.csv) · [门槛检查](../examples/passages.csv) · [正式版数据](../examples/refit.json)

## 先选一个终点

| 目标 | 在仓库根目录运行 | 依赖 |
| --- | --- | --- |
| 生成九份中文提示词 | `python workflow.py prompts` | Python 3.11+ 标准库 |
| 仅查看本版命令 | `python workflow.py plan refit` | Python 3.11+ 标准库 |
| 打开可编辑建筑 | 执行下表的 `refit-model` | Blender、NumPy、SciPy |
| 查看五个精修机位 | 继续执行 `refit-check` 和 `refit-preview` | 加装渲染依赖和 OpenGL 4.5 |
| 生成带章节的两种视频与剪辑 | 按下表完成其余步骤 | 还需 FFmpeg、FFprobe、NVIDIA 编解码支持 |

`refit` 是当前的长廊精修版。为了让旧命令继续工作，`full`、`demo`、`render` 等不带前缀的命令仍指向[早期光庭版](tour-legacy.md)。两版共用 `pipeline/src` 的单间建模和编码代码。新版不用事先生成旧版布景、电影或配乐。

## 安装与自检

本次测试使用 Windows、Python 3.12、Blender 5.3.1 和 RTX 4060 Laptop。下面使用 PowerShell。请在独立的仓库目录运行，保留手工修改过的工程副本。生成房间和总装时会写入同名文件。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
python workflow.py doctor
python -m unittest discover -s tests -v
python workflow.py plan refit
```

也可以用 `.\.venv\Scripts\python` 直接调用。将 Blender、FFmpeg、FFprobe 放在 PATH 中，或分别设置 `RHINE_BLENDER`、`RHINE_FFMPEG`、`RHINE_FFPROBE` 为可执行文件路径。Blender 自带 Python 执行建模，其余工作使用虚拟环境。渲染和验收使用断言，请保留默认运行模式。

原生画面需要 OpenGL 4.5，正式编码使用 HEVC Main 10、H.264 NVENC、CUDA 缩放及 ASS 字幕滤镜。`doctor` 只检查程序、Python 包和编译选项。实际驱动能力可用下方的机位图及首段试渲验证。源工程的 12 个分段合计约 4.08 GB，母版约 4.09 GB，观看版约 1.04 GB。另有几何缓冲、音轨、编辑文件和临时封装，建议预留 20 GB 以上。

## 分步执行

下表的执行方式均为 `python workflow.py run 阶段名`。表中输出路径相对 `pipeline/`。全流程命令 `python workflow.py run refit` 会依次执行全部阶段，包含整片渲染。第一次建议分步操作，方便在试渲后修改设计。

| 阶段名 | 做什么 | 产物或检查位置 |
| --- | --- | --- |
| `refit-model` | 计算运镜，搭建 12 处场景，组装园区，再替换直廊和转角 | `Court/Promenade.blend` 是基础建筑，**`Court/Refit/Promenade.blend` 是精修工程** |
| `refit-check` | 复开工程，核验步行机位、门扇、轿厢和标志，扫描通行空间，通过后导出 GPU 几何 | `Court/Refit/` 下的 `assembly.json`、`walk_check.json`、`sweep.json` |
| `refit-preview` | 输出 1,055、4,101、9,389、15,477 和 19,549 帧，宽 960 像素 | `.cache/Court/Refit/tests/` |
| `refit-audio` | 生成环境声和总混，校验 24 位 PCM 的叠加结果 | `Court/audio/` 下的 `Space.wav`、`Final.wav`、`mix.json` |
| `refit-render` | 按 20 秒一段绘制 12 段原生画面 | `Court/Refit/parts/`，每段含 MP4、帧记录与摘要 |
| `refit-release` | 制作居中片头、AAC 和 18 章，封装 4K，再输出 1080p | `output/Court/Refit/` |
| `refit-audit` | 检查封装、时间戳、接缝、解码帧数、音轨和章节 | `Court/Refit/check/`，脱敏摘要另写入仓库根的 `build/refit/` |
| `refit-edit` | 创建并复开带 18 个标记和三条声音轨的 Blender 剪辑 | `Court/Refit/Edit.blend`，外链本版 4K 视频 |
| `refit-page` | 生成可按章跳转的本地放映页、同步地图及海报 | `output/Court/Refit/双庭环线放映页.html` |

```powershell
python workflow.py run refit-model
python workflow.py run refit-check
python workflow.py run refit-preview
python workflow.py run refit-audio
python workflow.py run refit-render --segment 1
```

先看 `Court_01.mp4`，再决定是否继续。运行 `python workflow.py run refit-render` 时，程序逐段核对输入摘要、视频和帧记录，跳过已验证的分段。修改建筑或摄影后请从建模和检查重新开始。只改音轨时可从混音开始，复用原画面。封装程序会拒绝覆盖现有目标，重做前需先将已完成的输出与依赖一起另存。日志在 `pipeline/.cache/runs.jsonl`。

## 建筑里有哪些可改的部分

- [总图与门位](../pipeline/Court/src/plan.py) 使用米制坐标。房间编号与影片章节分开管理。例如 R05 是主实验室，位于第 10 章。运行 `python pipeline/Court/src/map_plan.py` 可以根据已建房间生成 `pipeline/output/Court/总平面.svg`。
- [总装](../pipeline/Court/src/assemble.py) 放入同一座树庭、室内房间、通道、门机与轿厢。[长廊改建](../pipeline/Court/src/refit_build.py) 读取基础工程，处理 H01–H20 直廊和 J01–J08 节点。Blender 打开精修工程后，切到活动相机，按 Shift + 左方向键回片头。
- [标志几何](../pipeline/Court/src/identity.py) 同时为门扇浮雕和[透明片头](../pipeline/Court/src/intro_logo.py)提供轮廓。缺少原始 PNG 时，工程按几何模式生成，并在核验中明确记录。可通过 `RHINE_FONT` 指定导向牌字体。系统缺少同款字体时会使用后备字体。
- [视线与步态](../pipeline/Court/src/motion.py) 由[公共区](../pipeline/Court/src/public_path.py)和[研究区](../pipeline/Court/src/research_path.py)的路径点生成。帧号从 1 开始，秒数为 `(帧号 − 1) / 120`。电梯从 26,273 帧升至 26,765 帧，轿厢与上下层都在同一场景中。
- [GPU 几何导出](../pipeline/Court/src/capture_court.py) 读取 Blender 网格、法线和材质参数。[渲染器](../pipeline/Court/src/engine.py) 使用分区照明与[长廊着色器](../pipeline/Court/src/gallery.glsl)，再由[后处理](../pipeline/Court/src/finish.glsl)完成调色和镜头效果。Blender 直接渲染的光影会有差异。离开设计路线也可能看到布景背面。

## 声音与片头

原片沿用本地提供的配乐。干净仓库默认生成纯环境声版，仍包含脚步、门机、电梯和房间底声。需要配乐时，在 `refit-audio` 前把有权使用的音乐预混到 `pipeline/Tour/Music.wav`，长 240 秒，48 kHz、24 位、双声道 PCM。曾跑过旧版且存在 `Tour/audio.json` 时，程序会核对旧轨摘要。使用独立目录可避免与旧版记录混用。

若已有 240 秒、48 kHz、双声道 PCM 总混，可直接提供 `pipeline/Court/audio/Final.wav`，跳过 `refit-audio` 和依赖分轨的 `refit-edit`，分别运行渲染、封装和验收。普通封装从 WAV 生成 AAC。若另有本地上一版带标志影片，可按 [refit_master.py](../pipeline/Court/src/refit_master.py) 的 `pack --reuse-aac` 分支复用 AAC 与章节。

4K 片头在前 240 帧重编码居中的矢量标志，淡入 0.45 秒、保持 1 秒、淡出 0.55 秒。从第 241 帧开始复用原始压缩画面。观看版每隔一帧取样，缩至 1920 × 1080。剪辑保存了三条打包的声音轨，默认静音总混对照，移动母版后需要在剪辑工程里重新链接视频。

## 复现与验收记录

[正式版数据](../examples/refit.json) 由 [refit_report.py](../tools/refit_report.py) 从制作记录中选取。它核对运动数据、章节与门机时序，仅导出统计和两张 CSV。完整成片按两种规格分别验收，4K 解码 28,800 帧，1080p 解码 14,400 帧。画面质量以抽帧目检为主，自动跳变检测仅作辅助。

本次源码迁移在独立目录从空场景搭建，未使用游戏图像、旧工程或音乐。复开后核对 32,513 个可渲染网格、101 件标志和 26 次通行，最小眼点余量为 0.616265 米。验证了五个 GPU 机位、四分钟环境声和首段 2,400 帧原生 4K 120 fps 试渲。其余 11 段未重新渲染。

封装测试使用正式工程已渲染的 12 个分段和本次生成的纯环境声，独立制作了两种规格的测试片。全长解码与接缝检查通过，4K 画面未检出突跳候选。测试剪辑复开后保留 18 个标记和三条打包声音轨，离线放映页通过 18 章跳转及 390 像素宽度检查。测试片与正式版导出的三份统计文件一致。

## 对比精修前后

有同一条四分钟运镜的精修前母版时，在本地执行以下可选命令。将示例文件名改为实际路径。

```powershell
python pipeline/Court/src/refit_compare.py --before "before.mp4"
```

[对照脚本](../pipeline/Court/src/refit_compare.py) 从两版 4K 影片提取相同帧号，更新 `pipeline/output/Court/Refit/Views` 下的 20 张图和同级放映目录中的 `走廊精修对照.html`。本次实测生成的 10 组图片逐一与正式工程中的对照图匹配。早期《光庭》的路线和时序不同，无法直接对帧。

## 维护和回归

更新 [九字段配置](../profiles/film.json) 或任一[提示词](../prompts/README.md)后，运行 `python tools/build_desk.py` 重建离线页。快速检查覆盖模板、章节、门机、脚本和相对链接。装有 Node.js 和 playwright-core 时，可设置 `RHINE_BROWSER` 指向 Chromium 内核浏览器，执行 `node tests/check_desk.cjs` 对照浏览器与命令行的导出结果。

提交时请先按文件检查 `git diff --cached --stat`，再执行 `git diff --cached --check` 和 `python tools/check_staged.py`。检查器读取 Git 索引中的文件、大小、本机路径和常见凭据格式。图片仍应单独检查内容与使用范围。
