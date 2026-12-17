# 双庭环线 ｜ 第一人称走进莱茵实验室

**长廊精修版**　04:00 · 3840 × 2160 · 120 fps · 18 章

进门后，先记住日光树庭里的那棵树。穿过办公室和主实验室，沿温室折返，再乘电梯上楼。最后七秒，你会从连桥上重新看见它。

[总平面](assets/court.svg) · [逐章时间表](examples/chapters.csv) · [九阶段提示词](prompts/README.md) · [离线工作台](docs/prompt-desk.html) · [从源码搭建](docs/refit.md) · [验收数据](examples/refit.json)

![南向温室长廊，斜阳穿过左侧玻璃，地面的黄铜线沿着长椅转向生态馆](assets/refit-garden.jpg)

*02:42.900 · 第 19,549 帧。镜头还看不到转角后的生态馆，地面的嵌线已经指向下一站。*

这是一次《明日方舟》莱茵生命主题的非官方三维创作。参考画面提供了部分房间的构图、色彩与光线。门后的空间、房间相对位置、捷径和上层回廊按这次拍摄的需要设计。仓库收录建模、运镜、渲染、声音与剪辑脚本，以及本项目的三维渲染图和检查数据。

## 入口的同一帧，精修前后

![左侧为双庭初版入口，右侧增加导向牌、浮雕、拱撑、窗格投影和地面嵌线](assets/refit-entry.jpg)

左图和右图都取自第 **1,055** 帧。右图门楣上的「02 · ATRIUM」先告诉你去向。右窗的分格投到地面，金属拱撑接住顶灯，左侧浅浮雕和下方通风口给白墙补上厚度。

| 01:18.233 · 办公翼 | 02:08.967 · 研究翼 |
| --- | --- |
| ![木质板墙、长椅、书架和理事厅导向牌](assets/refit-office.jpg) | ![设备面板和引向转角的青色灯带](assets/refit-research.jpg) |
| 木格栅、皮革坐垫和书架围出等候区。 | 检修面板、冷色灯槽和地面弧线把视线带向右侧。 |

在 [gallery_walls.py](pipeline/Court/src/gallery_walls.py) 找墙饰和设备，在 [overhead.py](pipeline/Court/src/overhead.py) 找吊顶和灯盘，在 [gallery.glsl](pipeline/Court/src/gallery.glsl) 找窗光与材质。精修覆盖 **20 段直廊、8 个转角或分岔**，保留原有的镜头时间和声音切点。用[同机位对照脚本](pipeline/Court/src/refit_compare.py)可在本地复查 10 组画面。

## 跟着镜头看总平面

[![双庭环线总平面，标出办公支线、研究区、温室、前厅捷径和树庭上层的高差](assets/court.svg)](assets/court.svg)

图上的 **14 个地点编号** 用来认路。[影片的 18 章](examples/chapters.csv) 还为支廊、折返和回望留出了独立时间。相机在同一套米制坐标里走过约 **475.15 米** 水平距离，首尾共用一座树庭。

| 时刻 | 跟踪对象 | 如何验证 |
| --- | --- | --- |
| 00:12.150 | 跨过第二道门，进入日光树庭 | [门位与时序](examples/passages.csv)记录了每次进出门槛的帧号 |
| 01:05.083 | 进入办公室，随后原路折返 | 相机在第 7,811 帧和第 8,835 帧两次穿过 D06 |
| 01:51.292 | 到达主实验室 | [建筑总图](pipeline/Court/src/plan.py)定位 05 号房，[room05.py](pipeline/src/room05.py)生成室内模型 |
| 02:36.508 | 走入南向温室长廊 | [摄影路径](pipeline/Court/src/motion.py)控制视线、步态和焦点 |
| 03:38.933 | 电梯开始上行 | 4.10 秒上升 4.585 米。入口门已关严，出口门等轿厢停稳后开启 |
| 03:53.375 | 上层回望日光树庭 | 对照开场的树冠和建筑位置，检查回程是否连贯 |

**为什么有 22 组门，却检查了 26 次通行？** D06、D17 各走两遍，D22 为常开捷径，共有 23 次门机动作。再加上三个敞开通道，一共检查 26 次。每次检查都覆盖了相机进入门槛到离开的整个区间。

## 从一个想法到可检查的镜头

> 保持温室段的步速和门机时序。让窗框的投影落到地面，沿转弯方向延续黄铜嵌线。返回第 19,037、19,549 和 20,507 帧的同机位对照，确认坐凳没有侵入步行路线。

下载仓库并解压，双击 [docs/prompt-desk.html](docs/prompt-desk.html)。左边填写项目参数，右边逐段复制或导出整套 Markdown。页面在本地运行，GitHub 文件页只显示源码。

![新版离线工作台，提供九个阶段、18 章参观路线、参数保存和导出](assets/desk.jpg)

[导演委托](prompts/00-director.md) → [参考核对](prompts/01-evidence.md) → [灰模通行](prompts/02-blockout.md) → [精模光影](prompts/03-art.md) → [摄影](prompts/04-camera.md) → [声音](prompts/05-sound.md) → [渲染](prompts/06-render.md) → [复核](prompts/07-review.md) → [归档](prompts/08-archive.md)

在仓库根目录运行下列命令，只需要 Python 3.11 或更高版本。第一条生成九份提示词，第二条列出本版全流程命令，第三条运行快速检查。

```powershell
python workflow.py prompts
python workflow.py plan refit
python -m unittest discover -s tests -v
```

修改 [film.json](profiles/film.json) 会更新提示词。影片自身的长度、相机、音轨和门机时序由脚本控制。开始建模前请看[环境与分步操作](docs/refit.md)。

## 这四分钟怎样制作

- **Blender 和 Python** 把 12 处场景接进同一座建筑。主工程中有 32,513 个可渲染网格、342 盏灯、101 件标志网格。一台步行相机完成全片，其他相机留给建筑摄影。
- **ModernGL 和 GLSL** 读取导出的网格，计算分区光照、窗格投影、反射和遮蔽。按时间顺序绘制 28,800 帧。每 20 秒存一段，方便续渲，12 段使用同一条相机轨迹。
- **NumPy 和 SciPy** 按步态相位合成 572 次落脚，让门机和电梯声跟随动作。48 kHz 音轨的每个声道每帧对应 400 个采样点。
- **FFmpeg 与 NVENC** 生成 HEVC Main 10 的 4K 120 fps 母版和 H.264 的 1080p 60 fps 观看版。前两秒在画面中央叠加透明底标志。剪辑工程保留配乐、环境声和静音混音对照轨。

[正式版验收摘要](examples/refit.json)来自已经完成的影片。源码迁移后的实测范围与差异见[复现记录](docs/refit.md)。旧版《光庭》的 301.73 米路线、分段换景方案和对应命令保留在[旧版手册](docs/tour-legacy.md)。

## 参考与素材范围

- 构图与明暗参考明日方舟官方[《莱茵生命：访问》](https://www.bilibili.com/video/BV1rr4y1b7sz/)。
- 空间漫游参考狐萝贝先生[《来自建模大佬的莱茵生命实验室 VRChat》](https://www.bilibili.com/video/BV1Db26BmEXz/)。
- 制作与运镜参考路北路陈的[莱茵生命 PV 三维制作展示](https://www.bilibili.com/video/BV1RHCQzwEzY/)。

仓库仅提供源码、提示词、说明、渲染示例和脱敏数据。原画、参考视频、原始标志图片、配乐、成片、Blender 工程文件和本机配置均留在仓库外。没有配乐时可以独立生成环境声版。相关名称与原作权利归各自权利人。
