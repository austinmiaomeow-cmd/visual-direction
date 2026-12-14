![Visual Direction · 视觉导演。橙色琴弦托住音箱，穿过纸雕耳朵，最后落成金属声环。](docs/visual-direction.jpg)

# Visual Direction · 视觉导演

**给 Codex 的中文视觉设计 Skill，覆盖网页与 App、产品图、封面和短视频。** 它会根据主题选择构图、材质、字体和配乐，并给出能在成品上检查的细节。

两张歌单都叫《凌晨两点》。一张给关了灯想睡的人，一张给刚进舞池的人。前一张的月亮映在水里，歌名很小。后一张把镜球和大字排满了整张封面。点播放之前，听众就能挑出自己想听的那张。Visual Direction 帮 Codex 做的就是这种选择。

[安装](#安装) · [试一条提示词](#试一条提示词) · [阅读技能](visual-direction/SKILL.md) · [看声画案例](visual-direction/references/rhythm-sources.md)

## 安装

把下面这句发给 Codex。

```text
请用 $skill-installer 安装 https://github.com/austinmiaomeow-cmd/visual-direction/tree/main/visual-direction
```

也可以[下载仓库 ZIP](https://github.com/austinmiaomeow-cmd/visual-direction/archive/refs/heads/main.zip)，把解压后含有 `SKILL.md` 的内层 `visual-direction` 文件夹放进 `~/.agents/skills/`。仅供单个项目使用时，放进项目的 `.agents/skills/`。两种安装方式选一种即可。

在 Codex 输入 `$visual-direction` 检查是否可选。若未出现，重启 Codex 后重试。技能支持按任务自动匹配，想指定使用时直接点名。详见 [Codex 官方技能文档](https://developers.openai.com/codex/skills/)。

## 试一条提示词

**做一个能听出差别的网页**

> 用 $visual-direction 做一个耳机试听页。首屏只有一副耳机，点选两种听感时保持同一播放进度。先把手机端做通，保留键盘操作和减弱动态模式。缺少真实试听素材时标清演示音频。

**让材料参与构图**

> 用 $visual-direction 为《回声》做一张竖版播客封面。只用纸、一道光和一个标题，把声音的回返做成看得见的层次。试排两种不同的字，缩到 160 像素宽再选。

**把动作落在声音上**

> 用 $visual-direction 给这段产品片重剪前 12 秒。先听音乐，选出最值得强调的三个动作。接触之前留出蓄力，重音落在接触那一帧。保留一段完整运镜，导出后带声和静音各看一次。

**给视频写一句值得留在画面里的话**

> 用 $visual-direction 重写这支产品片。先把你看到的关键动作告诉我，试一版把题句放在动作前，另一版只留发布配文。两版共用画面和配乐。有人说话就保留完整可读的字幕。

## 里面有什么

| 要做的事 | 可以先读 |
| --- | --- |
| 从参考里找出值得复用的手法 | [审美判断](visual-direction/references/taste.md) · [设计与摄影资料](visual-direction/references/sources.md) |
| 选择配色、材质、构图和双语字体 | [画面与字](visual-direction/references/frame.md) · [字体实排](visual-direction/references/type.md) · [四组配色](visual-direction/assets/palettes.json) |
| 设计落地页、工具、表单、图表与交互 | [前端与交互](visual-direction/references/interface.md) |
| 做主图、海报、封面和多比例版本 | [图像与版式](visual-direction/references/stills.md) |
| 写开场、对白、字幕与发布配文 | [视频文案与字幕](visual-direction/references/video-copy.md) · [144 条 TikTok 原帖与 11 段回听](visual-direction/references/caption-sources.md) |
| 规划运镜、转场、配乐、留白和卡点 | [镜头与时间](visual-direction/references/motion.md) · [声画节奏](visual-direction/references/rhythm.md) · [11 条 TikTok 片段和工作室案例](visual-direction/references/rhythm-sources.md) |

Skill 提供设计方法和检查步骤。生成图片、视频、音乐或运行前端项目，需要当前环境具备相应工具。案例只收录公开链接与分析，没有打包第三方音视频。

## 两个镜头怎样接得顺

把相邻几帧的跟踪点记下来。假设它依次移动到 100、108、116、124，下一个镜头又从 124 起步。两张画面对上了，动作却多停了一帧。先试从 132 接入，再回到原速看。音乐也一样，同一段旋律可以换一种配器继续走。

[转场与声音衔接](visual-direction/references/transitions.md) · [14 条 TikTok 转场观察与原帖](visual-direction/references/transition-sources.md)

## 怎么把工具拍清楚

先把故事讲给没看过项目的人听。这个人想做什么？哪里难？用了工具以后，哪一步有了办法？等这些问题讲清楚，再决定哪里拍操作，哪里让人看成品。

[按 Story Ladder 写故事和分镜](visual-direction/references/story.md) · [七条 TikTok 短片拆解](visual-direction/references/story-examples.md)

[给软件和 Skill 写口播](visual-direction/references/tool-script.md) · [60 条 TikTok 工具片与 23 段开场回听](visual-direction/references/tool-examples.md)

## 字幕什么时候该退

给《潮声》做产品片，开头可以只排两行。「音箱拿走。」接着补一句「挂绳留下。」纸耳、网页和声环接下来都带着这根橙线。环收成一线时，留给人自己认出来。做幕后教学时，可以把同一句换成具体操作，把成片和制作过程安排在两个不同的阅读时段。

## 可选的本地检查

进入含有 `SKILL.md` 的目录后执行。把 `clip.mp4` 换成自己的文件名，时间单位为秒。

```sh
python3 scripts/captions.py captions.srt
python3 scripts/contrast.py assets/palettes.json
python3 scripts/motion_check.py clip.mp4 --fps 60
python3 scripts/accents.py clip.mp4 2 4 6 7.467 8 10
```

- **字幕**只用 Python 标准库，检查 UTF-8 SRT 或 WebVTT 的时码、重叠、断行及阅读压力。替换为自己的字幕文件。阈值可调，发现待复核项返回 1。
- **配色**只用 Python 标准库，按指定门槛计算不透明纯色之间的对比度。
- **画面**需要 FFmpeg 或 Python 包 `imageio-ffmpeg`，列出相邻采样帧亮度变化较大的位置，方便回看。
- **声音**额外需要 NumPy，适用于 180 秒以内的片段。脚本寻找指定时间附近的声音起点，按解码音轨首样本计时。正偏差表示声音较晚。它不识别画面动作，最终仍要合起来听和看。
- **运动轨迹**只用 Python 标准库。已有逐帧坐标时，用 `python3 scripts/continuity.py track.csv 120` 比较切点前后的位移、转向和大小变化。[示例与输入格式](visual-direction/references/transitions.md#可选的轨迹检查)。
