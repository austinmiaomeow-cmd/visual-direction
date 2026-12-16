"""Explicit, local, read-only loader. Brief text supplies diagnostics, never permissions."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Flat sets of suggestions. Never use order, weights or first match to pick a pack.
HINTS = {
    "spatial-architecture": "建筑|室内|空间漫游|酒店导览|空间动线|architecture|interior",
    "editorial-print": "书展|书市|书博会|陶艺展|器物展|建筑展|展览|出版|杂志|画册|刊物|展讯|艺术节|艺术招募|招募海报|zine|exhibition",
    "kinetic-type": "故障字|故障风|故障感|故障艺术|glitch|炸字|字效|歌词|动态字|文字编舞|字形运动|动态排印|kinetic type|lyric",
    "tactile-stop-motion": "逐格|黏土|粘土|泥偶|定格动画|stop motion|claymation",
    "process-documentary": "工序|制作过程|工坊|拆镜头|镜头拆解|拉坯|拉花|工艺讲解|幕后|实操|how to|tutorial",
    "archival-documentary": "史料|历史影像|旧影像|老胶片|档案纪实|档案影像|archival",
    "precision-tool": "故障|排障|诊断台|测光仪|工作台|评测台|调色台|管理系统|后台|库存|仪表盘|计算器|编辑器|剪辑软件|开发工具|监测|dashboard|saas",
    "studio-luxury": "美妆|护肤|彩妆|香氛|香水|工业硬件|拉丝|棚拍|静物|玻璃|材质特写|珠宝|耳机|still life|perfume",
    "vibrant-consumer": "美妆|口红|彩妆|口味|气泡饮|饮品|果茶|抹茶|果汁|甜品|咖啡|冰淇淋|食品|饮料|美食|soda|coffee",
    "mixed-media-motion": "拼贴|混合媒介|撕纸|手绘批注|实验影像|形态变换|mixed media|collage",
    "fashion-portrait": "人像|穿搭|时尚大片|时装|街拍|衣摆|肖像|fashion|lookbook",
    "sticker-mashup": "贴纸剪报|贴纸混剪|贴纸混搭|剪报混剪|剪报拼贴|贴纸拼贴|复印剪报|剪报累积|剪报叠贴|静电复印拼贴|剪报式混剪|sticker collage|sticker mash-up|sticker mashup|sticker-mashup|cutout montage|xerox collage|nullzine",
    "sport-action": "抱石|攀岩|跳抓|摆荡抓点|bouldering|竞技|冲线|起跑|过弯|冲刺|球赛|扣篮|追跑|运动员|跑步|sprint",
}
MEDIA = {
    "film": r"混剪|宣传视频|宣传片|品牌片|口播稿|视频|短片|广告片|演示片|口播|片头|纪录片|动画|成片|预告片|预告|先导片|花絮|电影|动效片|trailer|video|film",
    "web": r"网站|官网|网页|剪辑软件|落地页|页面|首屏|后台|工作台|调色台|编辑器|管理系统|控制台|面板|仪表盘|界面|播放器|计算器|生成器|(?<![a-z])app(?![a-z])|web(?:site)?|dashboard|\bui\b",
    "print": r"平面设计|海报|展讯|封面|招贴|画册|图录|传单|折页|排版稿|poster|thumbnail|book cover",
    "still": r"主图|静物照|静物图|实拍图|拍一张|棚拍照|产品图|照片|单张图|摄影图|packshot|product photo",
}
VOICE = r"口播|旁白|配音|解说|对白|讲述|播报|采访|写稿|台词|人声|voice[ -]?over|narration|interview"
NEG = r"(?:不需要|无需|不要|不用|无|没有|去掉|不加|不|no |without )"
SOUND = ("silent", "ambient", "voice")


def suggest(brief):
    """Suggest the deliverable head per clause, excluding comparisons and source roles."""
    text = brief.casefold().strip()
    text = re.sub(r"(?:不做|不要做|不要|别做|避免|不需要|不用|不加)(?:任何)?(?:中文|真人)?(?:"
                  + VOICE + r"|配乐|音乐)", "", text)
    text = re.sub(r"(?:不做|不要做|别做|不要|避免|不需要|不用|不加)[^，,。；;\n]*", "", text)
    # A compound is one cue. Keep independent mentions in the rest of the brief.
    residual = re.sub(HINTS["sticker-mashup"], " ", text)
    styles = []
    for k, words in HINTS.items():
        scope = residual if k in ("mixed-media-motion", "editorial-print") else text
        if any(w in scope for w in words.split("|")):
            styles.append(k)
    styles.sort()
    # Distinguish a diagnostic from a visual glitch. A bare cue still cannot select a pack.
    if "故障" in text and "kinetic-type" not in styles and not re.search(r"故障(?:排查|诊断|监测|分析|告警|日志|检测|报修|面板)", text):
        styles = sorted(set(styles) | {"kinetic-type"})
    if "precision-tool" in styles and re.search(r"故障(?:字|风|感|艺术)", text):
        remaining = re.sub(r"故障(?:字|风|感|艺术)", "", text)
        if not any(w in remaining for w in HINTS["precision-tool"].split("|")):
            styles.remove("precision-tool")
    targets = set()
    # In “视频封面” the head is the cover. In “App 宣传视频” it is the video.
    # Split coordinated deliveries; one mention can never authorize a file read.
    for part in re.split(r"[；;，,。\n、+＋]|以及|还有|和|同时|再做|另做|并做|再剪|再拍|另剪|分别|与|或者|或|及|另出", text):
        # “像画册的作品集网站” puts the reference before the deliverable.
        if not targets:
            part = re.sub(r"^(?:做(?:个|一个|一张)?|设计(?:个|一个|一张)?)?(?:像|参考|模仿|仿照).+?的(?=.+)", "", part.strip())
        clean = re.split(r"(?<![摄人影图])像|风格参考|仿照|借鉴|参考|风格沿用|风格照|风格类似|模仿|质感如|带有", part, maxsplit=1)[0]
        clean = re.sub(r"(?:用于|嵌入|发布在|放到|投放到|取自|素材来自|沿用)[^。]*$", "", clean)
        clean = re.sub(r"(?:视频|电影|画册|网页|海报|杂志)(?:式|风格|风|感)", "", clean)
        clean = re.sub(r"(?:^|给|替|为)(?:[a-z ]+)?app(?=做|制作|剪|拍)", "", clean)
        matches = [(m.end(), k) for k, pat in MEDIA.items() for m in re.finditer(pat, clean)]
        if matches:
            last = max(pos for pos, _ in matches)
            targets.update(k for pos, k in matches if pos == last)
    return styles, sorted(targets)


def route(brief="", style=None, medium=None, sound=None):
    styles, media = suggest(brief)
    problems = []
    if not styles and not style:
        problems.append("题材不足，未指定默认风格。")
    if style not in HINTS:
        problems.append("需要明确一个有效的 --style。")
    if medium not in MEDIA:
        problems.append("需要明确最终交付形态 --medium。")
    if len(media) > 1:
        problems.append("出现多个可能交付物。拆成单件，或只传已确认的参数。")
    elif medium in MEDIA and media and medium not in media:
        problems.append("描述的交付形态与 --medium 不一致。核对成品和参考的关系。")
    if not style and len(styles) > 1:
        problems.append("题材与表现手法可能分属不同风格。按要看清的动作选一个。")
    if sound and (medium != "film" or sound not in SOUND):
        problems.append("--sound 仅供 film 使用，可选 silent、ambient 或 voice。")
    text = brief.casefold()
    nonvoice = NEG + r"(?:任何|中文|额外|真人|ai )?(?:" + VOICE + ")"
    positive = re.sub(nonvoice, "", text)
    voiced = bool(re.search(VOICE, positive))
    quiet = bool(re.search(r"无声|静音|默片|silent|no audio", positive))
    if medium == "film":
        if voiced and re.search(nonvoice, text) and not sound:
            problems.append("口播包含正反两种表述。请明确是否需要话稿。")
        if voiced and quiet:
            problems.append("人声和静音要求并存。请明确 --sound。")
        if (sound == "voice" and re.search(nonvoice, text) and not voiced) or (sound in ("ambient", "silent") and voiced) or (sound in ("ambient", "voice") and quiet):
            problems.append("声音选项与口播要求冲突。请只提交本次的制作用途。")
    if problems:
        return {"candidates": {"styles": styles or sorted(HINTS), "media": media or sorted(MEDIA)},
                "conflicts": problems}
    # No path is constructed from user-controlled text outside the two fixed allowlists.
    files = ["styles/" + style + ".md"]
    if medium in ("print", "web"):
        files.append("references/" + medium + ".md")
    if medium == "film":
        sound = sound or ("silent" if quiet else "voice" if voiced else "ambient")
        files.append("references/motion.md")
        if sound != "silent":
            files.append("references/audio-rhythm.md")
        if sound == "voice":
            files.append("references/voice-script.md")
    return {"style": style, "medium": medium, "load": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("brief", nargs="?", default="", help="可选。一次一件，供冲突检查")
    for flag in ("style", "medium", "sound"):
        parser.add_argument("--" + flag, action="append", nargs="?", const="", metavar=flag.upper())
    parser.add_argument("--read", action="store_true", help="只有明确、单一的选择才会打开文件")
    parser.add_argument("--text", action="store_true", help="有文字、标签、数据或字幕时附加通用字体工艺")
    parser.add_argument("--write-copy", action="store_true", help="影片需要创作或删改画面文案，与是否配音无关")
    args, extra = parser.parse_known_args()
    options = [args.style or [None], args.medium or [None], args.sound or [None]]
    if extra:
        result = route(args.brief)
        result["conflicts"] = ["有无法识别的选项或多段题面。请将单件题面放在一组引号内。"]
    elif any(len(x) != 1 or x[0] == "" for x in options):
        result = route(args.brief)
        result["conflicts"] = ["参数重复或值缺失。一次只提供一个风格和一种媒介。"]
    else:
        result = route(args.brief, *(x[0] for x in options))
    if args.write_copy and "load" in result:
        if result["medium"] != "film":
            result = route(args.brief)
            result["conflicts"] = ["--write-copy 只用于影片文案。请核对最终交付物。"]
        elif "references/voice-script.md" not in result["load"]:
            result["load"].append("references/voice-script.md")
    if args.text and "load" in result:
        result["load"].append("references/typography.md")
    print(json.dumps(result, ensure_ascii=False))
    if args.read and "load" in result:
        for file in result["load"]:
            print((ROOT / file).read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
