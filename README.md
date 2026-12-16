# 光庭 ｜ 第一人称走进莱茵实验室

**一棵树，两个高度，四分钟。** 进门时看见树庭的斜肋天窗。走过实验区，坐电梯上楼，最后从玻璃栏杆边看见当初经过的那张长椅。

[提示词手册](prompts/README.md) · [离线工作台](docs/prompt-desk.html) · [主室建模](docs/modeling.md) · [摄影与声音](docs/tour.md) · [复现与验收](docs/reproduce.md)

![从玻璃门外看主实验室的检修塔、中央黑球与黄铜悬阵](assets/hero_09.jpg)

| 成片 | 路线 | 场景 | 声音 |
| --- | --- | --- | --- |
| 04:00 · 4K · 120 fps | 301.73 m · 14 章 | 12 间房 · 11 段连廊 · 1 部电梯 | 453 次落步 · 48 kHz 立体声 |

这个仓库记录一次《明日方舟》莱茵生命场景的非官方三维创作。你可以借用其中的导演提示词，也可以用 Blender 从源码重建布景，检查一扇门何时打开，或者跟着相机走完全程。图中均为本项目三维渲染与工作台截图。连廊、轿厢和楼层关系按拍摄需要补全。

## 从你想做的事开始

| 目标 | 第一步 | 你会得到 |
| --- | --- | --- |
| 给自己的项目写提示词 | 下载仓库，在浏览器打开 `docs/prompt-desk.html` | 可编辑的九阶段制作单，可复制、保存参数或导出 Markdown |
| 看懂镜头如何衔接 | 打开 [14 章分镜表](examples/locations.csv) 和 [20 组门机事件](examples/doors.csv) | 每站的动作、场景依据，以及开门、通行、关门的具体帧 |
| 单独搭出主实验室 | 按[环境说明](docs/reproduce.md)安装后运行 `python workflow.py run demo` | 一间可编辑布景和 12 张第一人称机位检查图 |
| 复现完整流程 | 先运行 `python workflow.py plan full` | 从建模到验收的逐条命令，可按阶段单独执行 |

## 01　把“有参观感”写成能检查的镜头

例如，“主实验室多停一会儿”容易被执行成整段减速。给出观察顺序、允许变化的范围和复核方法，下一轮就能看出改动是否有效。

> 保留 02:18 至 02:50 的进出场时刻。隔着门时先看清两座检修塔。玻璃滑开后走近黑球，向左看表针。脚步停稳，再顺着立柱抬头看黄铜端面。交回开门、驻足、仰视三个时刻的画面和门机事件表。检查相机通过门槛前，门是否已经全开。

![主实验室十二个连续观察机位，从门外到表针，再到黑球上方](assets/labProof.jpg)

| 02:19.92 | 02:25.55 | 02:31.26 | 02:37.93 |
| --- | --- | --- | --- |
| 隔门辨认两座塔 | 走到黑球前 | 停步看表针 | 仰望悬阵 |
| 检查玻璃反射 | 检查前后遮挡 | 检查对焦和暗部 | 检查高光和转头速度 |

[导演委托](prompts/00-director.md) → [参考核对](prompts/01-evidence.md) → [灰模通行](prompts/02-blockout.md) → [精模光影](prompts/03-art.md) → [摄影](prompts/04-camera.md) → [声音](prompts/05-sound.md) → [渲染](prompts/06-render.md) → [复核](prompts/07-review.md) → [归档](prompts/08-archive.md)

### 用自己的参数生成一套

![离线提示词工作台，左侧填写参数，右侧选择阶段并导出](assets/desk.jpg)

在 GitHub 通过 **Code → Download ZIP** 下载并解压，双击 [工作台文件](docs/prompt-desk.html)。左侧修改项目名、时长、帧率、分辨率、路线、画面、声音、目录和限制。右侧选阶段。关闭前点“保存参数”，下次可载入同一份 JSON。页面本地运行，GitHub 文件页只展示源码。

也可以在仓库根目录用 Python 3.11 以上版本生成。提示词功能只用标准库。

```powershell
python workflow.py prompts
```

输出为 `build/prompts/00-director.md` 至 `08-archive.md` 以及汇总的 `all.md`。把 [film.json](profiles/film.json) 复制为 `profiles/local.json` 后，可以使用 `python workflow.py prompts --profile profiles/local.json`。**改参数会更新提示词。** 这套布景的声音切点、相机轨迹和门机时序按 240 秒、120 fps 制作，调整成片长度时也要重排这些数据。

## 02　让电梯藏住一次换景

| 00:22.90 · 从树下找路 | 03:37.80 · 视线移向扶手 | 03:55.74 · 从上层认出树庭 |
| --- | --- | --- |
| ![楼下看树](assets/hero_02.jpg) | ![电梯黄铜扶手与按键](assets/hero_13.jpg) | ![楼上回望](assets/hero_14.jpg) |

前后两段共用轿厢。入口门在第 26,112 帧关严，轿厢随后升高 4.585 米。第 **26,361** 帧替换轿厢外的布景。直到第 26,616 帧，出口门才开始打开。观众此时看到的木纹、按键和照明必须连续。

![电梯双门开合与上升时刻，虚线标出隐藏的换景点](assets/lift.svg)

全片有 12 处这样的隐藏衔接。其余换景放在共用通道内。13 个渲染分段用于制作，14 个章节供观看，电梯单独成章。详见[连接参数](pipeline/Tour/src/layout.py)、[门与轿厢模型](pipeline/Tour/src/bridges.py)和[动作采样](pipeline/Tour/src/motion.py)。

## 03　从单间布景走到成片

![夜景、树庭、前厅、休息区、办公室、会议厅、玻璃连廊、控制室、主室、环廊、生态室与上层的三维机位](assets/gallery.jpg)

```mermaid
flowchart LR
    A[核对参考和尺寸] --> B[Blender 建模]
    B --> C[相机与门机动画]
    C --> D[预演和净空检查]
    D -->|穿模或换景跳变| C
    D -->|通过| E[分段渲染]
    C --> F[脚步与空间声]
    E --> G[剪辑与封装]
    F --> G
    G --> H[解码验收与归档]
```

在 Windows 测试过的环境包括 Blender 5.3.1、Python 3.12、OpenGL 4.5、FFmpeg、NVIDIA NVENC 与 CUDA。运行示例前请看[安装和磁盘预算](docs/reproduce.md)。全程预演和正式输出需要显卡支持。

```powershell
python workflow.py doctor
python workflow.py run demo
python workflow.py plan full
```

- **改模型**　主室原画编号 05，对应 [room05.py](pipeline/src/room05.py)，在时间线上是 S09。展示机位写入 `pipeline/Tour/check/B9.jpg`。
- **改路线**　编辑[公共区](pipeline/Tour/src/public_path.py)或[研究区](pipeline/Tour/src/research_path.py)的路径点。每个点分别写脚下位置、朝向、俯仰和对焦距离。
- **改声音**　默认可直接合成脚步、通风、门机及电梯声。原片另用了用户提供的配乐，完整播放后回奏片段。仓库不附音源，接入方法见[声音说明](docs/tour.md)。
- **断点续渲**　准备好上游数据后，`python workflow.py run render --segment 9` 只处理第九段。每次检查输入、逐帧记录和已完成分段的摘要。
- **改剪辑**　Promenade.blend 保存布景与动画，Edit.blend 链接 parts 中的 13 个分段并打包双音轨。正式画面由 OpenGL 读取导出的网格绘制，Blender 的 F12 检查画面会有差异。

## 04　怎么看这次复现结果

原片的 [验收摘要](examples/case.json) 记录了 28,800 帧 4K HEVC Main10 与 14,400 帧 1080p H.264。迁移后，独立副本从源码搭出 **33,396 个对象**，通过全程相机净空检查、主工程复开、两秒 4K 短测和四分钟 540p 预演。迁移版尚未重跑全长 4K。复测命令和检查范围见[操作文档](docs/reproduce.md)。

[提示词复盘](prompts/README.md)记录了从建筑摄影、27 镜精修到第一人称的取舍，另附三条局部返修示例。参考画面有限，推断区主要集中在门后、连接段和上层。全程按拍摄路线建立，离开路线可能看到布景背面。

---

**文件范围**　仓库收录工作流源码、九份重写的中文提示词、脱敏统计、示例帧和文档。游戏原画、原曲、参考视频、原始对话、完整成片、历史工程及本机配置均留在仓库外。项目为非官方创作，相关名称和原作权利归各自权利人。
