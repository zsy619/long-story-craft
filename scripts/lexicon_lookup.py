#!/usr/bin/env python3
"""在老朱提供的小说行业词库（534 条）里按词查行，免得整表读进上下文。

用法:
  python3 lexicon_lookup.py <关键词> [<关键词> ...] [--cat 01-08] [--genre 长篇|短篇|网文|通用|理论|出版|AI]
                            [--id T0033] [--limit 20] [--json]
  python3 lexicon_lookup.py --stats        # 各分类条数

关键词在「术语、别名别称、英文、释义」里做子串匹配（多个关键词取并集；大小写不敏感）。
词库文件：../references/lexicon/novel-lexicon-2026-12-02.csv（UTF-8 BOM，只读，不要改）。
输出保留原列：id、分类、子分类、术语、别名、英文、释义、例句、热度、来源编号、体裁倾向。
注意：本脚本原样输出词库原行，不做核验标注。来源编号（S01、KB 等）是词库自带编号，词库没有附对照表，
核不到出处，不要与平台分册的「平台S##」混用；原行里带数字的平台词条按词库口径只作线索。其中已由平台
分册用官方来源核实的，核验结果写在 references/glossary/platform-ops.md 里「平台S##（页面日期）」的条目中，
没有核验过的仍是「未核实」。平台规则以 novel-expert-team 的 platform-matrix.md 为准。
只用标准库；只读。退出码：有匹配 0，无匹配 1，参数错误 2。
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent.parent / "references" / "lexicon" / "novel-lexicon-2026-12-02.csv"


def load():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keywords", nargs="*", help="关键词（子串匹配）")
    ap.add_argument("--cat", help="分类编号 01-08")
    ap.add_argument("--genre", help="体裁倾向：长篇/短篇/网文/通用/理论/出版/AI")
    ap.add_argument("--id", dest="tid", help="按 id 取单条，如 T0033")
    ap.add_argument("--limit", type=int, default=20, help="最多输出条数，默认 20")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--stats", action="store_true", help="只打印各分类条数")
    a = ap.parse_args(argv)
    rows = load()
    if a.stats:
        c = Counter((r["分类编号"], r["分类名称"]) for r in rows)
        for (n, name), k in sorted(c.items()):
            print(f"{n} {name}：{k}")
        print(f"合计：{len(rows)}")
        return 0
    if not (a.keywords or a.cat or a.genre or a.tid):
        ap.print_usage(sys.stderr)
        print("请给关键词，或 --cat / --genre / --id / --stats", file=sys.stderr)
        return 2
    out = []
    for r in rows:
        if a.tid and r["id"] != a.tid:
            continue
        if a.cat and r["分类编号"] != a.cat.zfill(2):
            continue
        if a.genre and r["体裁倾向"] != a.genre:
            continue
        if a.keywords:
            hay = " ".join([r["术语"], r["别名别称"], r["英文"], r["释义"]]).lower()
            if not any(k.lower() in hay for k in a.keywords):
                continue
        out.append(r)
    total = len(out)
    out = out[: max(a.limit, 0)]
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for r in out:
            print(f"{r['id']}｜{r['分类编号']} {r['子分类']}｜热度 {r['热度']}｜来源 {r['来源编号']}｜{r['体裁倾向']}")
            print(f"  术语：{r['术语']}" + (f"　别名：{r['别名别称']}" if r["别名别称"] else "") + (f"　英文：{r['英文']}" if r["英文"] else ""))
            print(f"  释义：{r['释义']}")
            if r["使用场景例句"]:
                print(f"  例句：{r['使用场景例句']}")
        if total > len(out):
            print(f"（共 {total} 条，只显示前 {len(out)} 条，--limit 可调）")
    return 0 if total else 1


if __name__ == "__main__":
    sys.exit(main())
