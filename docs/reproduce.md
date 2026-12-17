# 从干净目录复现

> 旧版《光庭》 · Tour。本页保留 301.73 米路线和分段换景的做法。当前版本见[双庭环线](../README.md)和[长廊精修版复现说明](refit.md)。两版共用的提示词工作台已更新为新版。

用原始脚本生成的上一版工程仍可单独打开。这里运行的是便于迁移的源码版。所有脚本以仓库根为起点，相对位置请保持不变。生成物被 Git 忽略，重跑相应步骤会改写同名生成物。手改过的 .blend 请另存版本。

## 不安装渲染环境也能做的事

直接打开 [离线工作台](prompt-desk.html) 即可改写、复制、导出提示词。若使用命令行，准备 Python 3.11 以上版本，以下示例用 PowerShell。第一组命令只依赖标准库。

```powershell
python workflow.py prompts
python workflow.py plan full
python -m unittest discover -s tests -v
```

改项目时，复制 [film.json](../profiles/film.json) 为 `profiles/local.json`，改完运行 `python workflow.py prompts --profile profiles/local.json`。本地配置和 build 均默认忽略。修改被跟踪的模板或默认参数之后，用 `python tools/build_desk.py` 更新离线页，重新跑测试。

## 本机与新机器

本案在 Windows、Python 3.12、Blender 5.3.1、RTX 4060 Laptop 上测试。Blender 脚本用 Blender 自带的 Python。普通 Python 环境负责数值计算和渲染。现代 OpenGL 4.5 用于实景机位图，编码器使用 NVIDIA NVENC。4K 需要 HEVC Main10，观看版还需要 CUDA 缩放。ffmpeg、ffprobe 和 blender 均可直接放在 PATH 中。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
python workflow.py doctor
python workflow.py run motion
python workflow.py run demo
```

终端不支持激活时，直接用 `.\.venv\Scripts\python` 替代后续命令里的 `python`。如果软件不在 PATH 中，可在本机终端将 `RHINE_BLENDER`、`RHINE_FFMPEG`、`RHINE_FFPROBE` 设为相应程序的完整路径。doctor 仅检查命令、包与编译选项，GPU 能力要以实际渲染为准。依赖版本来自测试机，不同平台的安装包可用性可能不同。

demo 会重建路径并单独生成主室。检查 `pipeline/Tour/check/B9.jpg`，再用 Blender 打开 `pipeline/Tour/data/S09.blend`。本步无须 4K 编码。样片取自控制室，第八段必须已经建好，按下方流程先执行 rooms。

## 正片流程

| 顺序 | 命令 | 检查位置 |
| --- | --- | --- |
| 1 | `python workflow.py run motion` | Tour 下的 schedule.json、motion.npz、camera.csv、doors.csv、locations.csv |
| 2 | `python workflow.py run rooms` | pipeline/scenes 的 12 间房、Tour/data 的 13 段布景 |
| 3 | `python workflow.py run assemble` | clear.json、Promenade.blend、assembly.json、Space.wav、Music.wav、Final.wav |
| 4 | `python workflow.py run preview` | Tour/check 的 12 机位拼图、Native.mp4 和 Preview_960x540_30.mp4。预演导览在 pipeline/.cache/site_test 内 |
| 5 | `python workflow.py run render` | Tour/parts 中 13 组 MP4、帧记录与校验文件 |
| 6 | `python workflow.py run release` | pipeline/output 下两版 MP4 和导览，还有 Tour/Edit.blend |
| 7 | `python workflow.py run audit` | main_audit.json、hd_audit.json、check/focus.png 以及 build 下的统计和升降图 |

`python workflow.py plan full` 只打印命令。`python workflow.py run full` 一次执行上表全部步骤，含原速解码。第一次运行宜分步看完预演再出片。只做两秒原生规格测试用 `python workflow.py run sample`。日志写入 `pipeline/.cache/runs.jsonl`。

**处理续渲**　正式渲染中断后，在同一工作目录执行 `python workflow.py run render`。只核对第九段可加 `--segment 9`。哈希完整且匹配的分段会跳过。调整模型后先重新导出受影响的房间和布景，再检查净空；只改音轨可重做声音及 release 和 audit。手动改动 Promenade.blend 不会回写三角网格缓存。

**存储估算**　原片 4.08 GB，另保留约 4.07 GB 分段和 0.98 GB 观看版。模型、缓存、预演、临时封装还需额外空间。动工前按本机 trial.json 推算，建议预留 20 GB 以上。保留 Edit.blend 旁的 parts。需要释放空间时先移走已确认可以再生成的副本。

## 如何判断本轮有效

1. 先看 clear.json 的 passed，以及穿过门中心时的开度。净空检查覆盖每一帧相机和运动部件，腰膝用抽样点。
2. 对照 [章节表](../examples/locations.csv) 与 [门机表](../examples/doors.csv)。S09 的首帧和主室章节首帧不同，前者仍在连接走廊。
3. 查看 `check/main_doors.jpg` 与四张 `check/main_minute*.jpg`。每秒一张的画面用来发现可疑时刻，原速回放并放大该处再作判断。导览里的参考图仅来自本地可选输入。
4. 核对音轨采样数、时间戳、解码帧数和音频波形。注意第 13 章是电梯，最后一段换景在电梯内部完成。

| 复核项目 | 结果来源 |
| --- | --- |
| 28,800 帧 4K、14,400 帧 HD、14 章、声音比对 | 已完成的原始项目，见 [统计](../examples/case.json) |
| 12 个房间、13 段布景、20 组门、可编辑主工程复开、全部相机位置、三轨音频 | 迁移后的隔离副本重建，使用纯环境声 |
| 两秒 4K 试渲、四分钟 540p 预演、7,200 帧解码、导览 40 个定位点 | 迁移后的隔离副本复测。未用迁移版重跑全长 4K 和最终剪辑 |

## 更新仓库

```powershell
python tools/build_desk.py
python workflow.py prompts
python -m unittest discover -s tests -v
git add -- prompts profiles/film.json docs
git diff --cached --check
python tools/check_staged.py
git diff --cached --stat
```

按变更范围添加其他源码。检查程序读取 Git 索引，核对文件范围、体积、路径和常见凭据格式。仍需人工确认 JPEG 的内容和素材权限。确认后再提交和推送。不要用强制添加绕过忽略规则。若需要补测离线工作台，在已安装 Node.js 和 playwright-core 的环境中设置 `RHINE_BROWSER` 指向 Chromium 内核浏览器，执行 `node tests/check_desk.cjs`。测试比较两边导出的 Markdown，并在隔离页面里模拟剪贴板。
