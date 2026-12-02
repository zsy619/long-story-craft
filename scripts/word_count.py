#!/usr/bin/env python3
"""统计长篇章节字数。

用法:
  python3 word_count.py <书目录或chapters目录或单个章节文件> [--min 2000] [--max 4000]
  python3 word_count.py <书目录> --target 2000 [--tol 0.15]   # 按立项卡单章字数 ±15% 检查

字数口径：去掉 Markdown 标题行后的非空白字符数（含标点）。
超出 --min/--max 区间的章节会标记；有标记时退出码为 1。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import body_text, chapter_no, count_chars  # noqa: E402


def collect(target):
    p = Path(target)
    if p.is_file():
        return [p]
    if (p / "chapters").is_dir():
        p = p / "chapters"
    files = [f for f in p.iterdir() if f.suffix in (".md", ".txt")]
    return sorted(files, key=lambda f: (chapter_no(f.name) or 10**9, f.name))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", metavar="target")
    ap.add_argument("--min", type=int, default=0)
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--target", type=int, default=0, help="目标单章字数；与 --tol 一起换算成区间")
    ap.add_argument("--tol", type=float, default=0.15)
    a = ap.parse_args()
    if a.target:
        a.min, a.max = int(a.target * (1 - a.tol)), int(a.target * (1 + a.tol))
        print(f"目标 {a.target} 字 ±{a.tol:.0%} → 区间 {a.min}-{a.max}")
    files = collect(a.path)
    if not files:
        print("未找到章节文件（.md/.txt）")
        return 1
    total, flagged = 0, 0
    print(f"{'章号':>6}  {'字数':>7}  标记  文件")
    for f in files:
        n = count_chars(body_text(f))
        total += n
        flag = ""
        if a.min and n < a.min:
            flag = "偏短"
        elif a.max and n > a.max:
            flag = "偏长"
        flagged += bool(flag)
        no = chapter_no(f.name)
        print(f"{(no if no is not None else '-'):>6}  {n:>7}  {flag or '  ':<4}  {f.name}")
    print(f"共 {len(files)} 章，累计 {total} 字，平均 {total // len(files)} 字/章；区间外 {flagged} 章")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
