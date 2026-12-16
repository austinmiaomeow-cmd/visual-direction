# Visual Direction · 视觉导演

给 Codex 用的中文视觉设计 Skill。做网页、海报、产品图或短片时，先判断受众和用途，再为每件作品选择一套风格，按需补上排字、交互、镜头和声音工艺。

**V25**　[13 套风格](visual-direction/styles) · [网页与动效](visual-direction/references/web.md) · [字与画面](visual-direction/references/typography.md) · [完整入口](visual-direction/SKILL.md)

## 安装

把下面这句发给 Codex。

```text
请用 $skill-installer 安装 https://github.com/austinmiaomeow-cmd/visual-direction/tree/main/visual-direction
```

也可以[下载仓库 ZIP](https://github.com/austinmiaomeow-cmd/visual-direction/archive/refs/heads/main.zip)，将内含 `SKILL.md` 的 `visual-direction` 文件夹放入 `~/.agents/skills/`。只在一个项目使用时，放入项目的 `.agents/skills/`。从旧版升级时先备份原目录，再整体替换，避免留下旧规则。

安装后新开对话，输入 `$visual-direction` 检查是否可选。若未出现，重启 Codex 后重试。技能允许自动匹配，也可以在项目的 `AGENTS.md` 写明默认使用范围。

## 试一个任务

> 用 $visual-direction 做一个独立摄影展的首页。观众先看照片，鼠标滑到哪张就展开哪张。移开或停住后画面要稳，手机可以点选和滑动，键盘也能看完所有照片。

展示页可以让照片、标题与底景跟随同一段动作。快速扫过几张，检查标题是否还在追上一张图。换成摄影师每天要用的选片工具，焦点就落在即时响应、选中反馈与快捷键上。

## 按作品选工艺

| 作品 | 风格方向 | 工艺 |
|---|---|---|
| 软件、器物与品牌 | 精密工具、棚拍静物、鲜活消费 | [网页交互](visual-direction/references/web.md) · [图文融合](visual-direction/references/typography.md) |
| 杂志、展览与封面 | 编辑印刷、时尚肖像、空间建筑 | [构图与裁切](visual-direction/references/print.md) |
| 实拍与纪实 | 手作过程、运动竞技、档案纪实 | [镜头与剪辑](visual-direction/references/motion.md) · [声音与节奏](visual-direction/references/audio-rhythm.md) |
| 创意短片 | 实体逐格、动态字体、混合影像、贴纸剪报 | [动效](visual-direction/references/motion.md) · [文案与字幕](visual-direction/references/voice-script.md) |

## 检查路由

在含有 `SKILL.md` 的目录中运行。第一条列出候选与冲突，第二条显式读取一个风格及适用工艺。

```sh
python3 -B scripts/route.py "建筑作品集网站，像瑞士画册"
python3 -B scripts/route.py --style spatial-architecture --medium web --text --read
```

[辅助脚本](visual-direction/scripts)可检查对比度、字幕、动作连续性和音画节奏。实际制作、播放与浏览器测试取决于当前环境可用的工具。
