#!/usr/bin/env python3
"""Flag timing and line-break risks in UTF-8 SRT and WebVTT files. No network."""
import argparse
import math
import re
import sys
from pathlib import Path

STAMP = r"(?:(?:\d{2,}):)?[0-5]\d:[0-5]\d[.,]\d{3}"
TIMING = re.compile(rf"^({STAMP})\s+-->\s+({STAMP})(?:\s+.*)?$")
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]")
WORD = re.compile(r"[^\W_]+(?:[’'.-][^\W_]+)*", re.UNICODE)
SPLIT = re.compile(r"(?:[零一二两三四五六七八九十百千万亿\d] *\n *(?:秒|分钟|小时|个|倍|元|米|毫|年|月|天|%|％|[km]g|px|fps|GB|TB)|[不无没] *\n *[\u3400-\u9fff]|\n *[，。、！：；？）》」』,.!?])")

def seconds(s):
    h, m, sec = (['0'] + s.replace(',', '.').split(':'))[-3:]
    return 3600 * int(h) + 60 * int(m) + float(sec)

def cues(text):
    text = text.lstrip('\ufeff').replace('\r\n', '\n').replace('\r', '\n')
    for i, block in enumerate(re.split(r'\n[ \t]*\n+', text.strip()), 1):
        lines = block.strip().splitlines()
        if i == 1 and lines and re.match(r'^WEBVTT(?:\s|$)', lines[0]):
            if '-->' in block:
                raise ValueError('WebVTT 文件头后缺少空行')
            continue
        if not lines or re.match(r'^(NOTE|STYLE|REGION)(\s|$)', lines[0]):
            continue
        j = 0 if '-->' in lines[0] else 1
        match = TIMING.fullmatch(lines[j].strip()) if len(lines) > j else None
        body = '\n'.join(lines[j + 1:])
        if not match or '-->' in body:
            raise ValueError(f'第 {i} 块时间码或分隔空行不正确')
        yield seconds(match[1]), seconds(match[2]), re.sub(r'<[^>]*>', '', body).strip()

def review(rows, min_hold=1., cps=9., wpm=180.):
    last, end = -1., -1.
    for i, (a, b, body) in enumerate(rows, 1):
        warnings = []
        length = b - a
        if a < last:
            warnings.append('起点倒序')
        elif a < end - .0001:
            warnings.append('与前文重叠，核实是否分区')
        if not body:
            warnings.append('空字幕')
        if length <= 0:
            warnings.append('终点没有晚于起点')
        elif length + .0001 < min_hold:
            warnings.append(f'仅 {length:.2f} 秒')
        if len(body.splitlines()) > 2:
            warnings.append('超过两行')
        if SPLIT.search(body):
            warnings.append('检查断行')
        han = len(CJK.findall(body))
        words = len(WORD.findall(CJK.sub(' ', body)))
        estimate = han / cps + 60 * words / wpm
        if 0 < length < estimate - .0001:
            warnings.append(f'按设置估读 {estimate:.2f} 秒，实际 {length:.2f} 秒')
        if warnings:
            yield f'{i:03d}  {a:.3f}s  ' + ' / '.join(warnings)
        last, end = a, max(end, b)

def positive(s):
    n = float(s)
    if not math.isfinite(n) or n <= 0:
        raise argparse.ArgumentTypeError('请输入正数')
    return n

def main():
    p = argparse.ArgumentParser(description='SRT / WebVTT 单轨初筛，不修改源文件。阈值可调，需原速复看。')
    p.add_argument('file', type=Path)
    p.add_argument('--min-hold', type=positive, default=1., help='最短整条秒数，默认 1')
    p.add_argument('--cps', type=positive, default=9., help='中日韩字符每秒，默认 9')
    p.add_argument('--wpm', type=positive, default=180., help='其他词每分钟，默认 180，数字计词')
    args = p.parse_args()
    try:
        rows = list(cues(args.file.read_text(encoding='utf-8-sig')))
        if not rows:
            raise ValueError('未找到字幕')
    except (OSError, ValueError) as e:
        p.error(str(e))
    flags = list(review(rows, args.min_hold, args.cps, args.wpm))
    for msg in flags:
        print(msg)
    print(f'{len(rows)} 条字幕，{len(flags)} 条需要复核。请另查遮挡、逐字停留与口播同步。')
    return 1 if flags else 0

if __name__ == '__main__':
    sys.exit(main())
