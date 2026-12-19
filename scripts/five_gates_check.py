#!/usr/bin/env python3
"""长篇五道门 + 去 AI 味量化 + 状态账本一键聚合体检（纯 Python 3 标准库，只读）。

输出 P0（硬阻塞）/ P1（建议必修）/ P2（优化提示）分级报告，辅助第 7/8 步章后门禁与五道门体检。
原则：脚本命中是毛刺线索，不是判决；有力短句不为检测器牺牲。

用法：
  python3 scripts/five_gates_check.py 章节.md [--target 2500] [--book-dir <书目录>] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any

HAN_RE = re.compile(r"[\u4e00-\u9fff]")
DASH_RE = re.compile(r"——|--")
QUOTE_RE = re.compile(r"[「“]([^」”]*)[」”]")

P0_PATTERNS = [
    (re.compile(r"而[他她它我]不知道的是"), "上帝腔「而X不知道的是」"),
    (re.compile(r"值得注意的是|不可否认的是|综上所述|总而言之"), "论文/报告衔接腔"),
    (re.compile(r"命运的齿轮开始转动|空气仿佛凝固"), "高频AI陈词"),
    (re.compile(r"\*\*[^*\n]+\*\*"), "正文残留 Markdown 粗体(**)"),
]

P1_PATTERNS = [
    (re.compile(r"不是[^，。！？\n]{1,16}，而是"), "「不是A，而是B」滑词"),
    (re.compile(r"一丝(?:冷笑|苦笑|笑意|寒意|慌乱|异样|不安|愧疚|得意|嘲讽)?"), "微情绪滑词「一丝」"),
    (re.compile(r"不由得|不禁|下意识地|情不自禁"), "弱驱动副词"),
    (re.compile(r"眼底闪过|眸色一沉|嘴角微扬|瞳孔骤缩|指尖发白"), "模板化微表情"),
]

ENDING_PREACH = re.compile(r"(?:这一刻[，,]?我终于明白|原来[，,]?一切都是|这让他懂得了|总而言之)")


def count_han(text: str) -> int:
    return len(HAN_RE.findall(text))


def main() -> int:
    ap = argparse.ArgumentParser(description="长篇五道门与章后联合体检（只读）")
    ap.add_argument("chapter", help="单章 .md 或 .txt 文件")
    ap.add_argument("--target", type=int, default=2500, help="目标单章字数（默认 2500，容差 ±15%%）")
    ap.add_argument("--book-dir", default=None, help="可选：书目录，检查 state/ 账本文件完备度")
    ap.add_argument("--dash-limit", type=int, default=7, help="单章破折号上限（默认 7）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    ch = Path(args.chapter)
    if not ch.exists():
        print(f"错误：章节文件不存在 {ch}", file=sys.stderr)
        return 2

    text = ch.read_text(encoding="utf8")
    body = "\n".join(ln for ln in text.splitlines() if not re.match(r"^\s*#{1,3}\s+", ln))
    han = count_han(body)
    per_k = max(han / 1000.0, 0.1)

    p0: list[dict[str, Any]] = []
    p1: list[dict[str, Any]] = []
    p2: list[dict[str, Any]] = []

    for rx, label in P0_PATTERNS:
        m = rx.findall(body)
        if m:
            p0.append({"rule": label, "count": len(m), "samples": m[:3]})

    for rx, label in P1_PATTERNS:
        m = rx.findall(body)
        if m and (len(m) >= 3 or len(m) / per_k >= 0.8):
            p1.append({"rule": label, "count": len(m), "per_1k": round(len(m) / per_k, 2)})

    dashes = len(DASH_RE.findall(body))
    if dashes > args.dash_limit:
        p1.append({"rule": f"单章破折号超上限({args.dash_limit})", "count": dashes})

    low, high = int(args.target * 0.85), int(args.target * 1.15)
    if han < low or han > high:
        p2.append({"rule": f"单章字数偏离目标 {args.target}±15%（{low}–{high}）", "actual_han": han})

    # 对话占比与角色声口多样性线索（对白句长分布）
    quotes = QUOTE_RE.findall(body)
    q_lens = [count_han(q) for q in quotes if count_han(q) > 0]
    q_han = sum(q_lens)
    q_ratio = round(q_han / max(han, 1), 3)
    q_std = round(statistics.pstdev(q_lens), 1) if len(q_lens) > 1 else 0.0
    if len(q_lens) >= 8 and q_std < 3.5:
        p2.append({"rule": "对白句长标准差偏低，存在全员同声口风险", "dialogue_std": q_std})

    # 章末说教检测
    tail = "\n".join([ln.strip() for ln in body.splitlines() if ln.strip()][-3:])
    if ENDING_PREACH.search(tail):
        p1.append({"rule": "章末疑似总结说教腔（违反章末三避）", "count": 1})

    # 可选：检查书目录 state/ 账本完备度
    ledger_check = None
    if args.book_dir:
        bd = Path(args.book_dir)
        expected = ["state/伏笔表.md", "state/信息账本.md", "state/时间线.md"]
        missing = [rel for rel in expected if not (bd / rel).exists()]
        ledger_check = {"book_dir": str(bd), "checked": expected, "missing": missing}
        if missing:
            p0.append({"rule": "缺少关键状态账本文件", "missing": missing})

    verdict = "PASS" if len(p0) == 0 and len(p1) == 0 else ("HOLD_P1" if len(p0) == 0 else "BLOCK_P0")
    report = {
        "chapter": str(ch),
        "han": han,
        "dash_count": dashes,
        "dialogue_count": len(q_lens),
        "dialogue_ratio": q_ratio,
        "dialogue_len_std": q_std,
        "verdict": verdict,
        "p0": p0,
        "p1": p1,
        "p2": p2,
        "ledger_check": ledger_check,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== 长篇五道门联合体检：{ch.name} [{verdict}] ===")
        print(f"汉字：{han}（目标 {args.target}）| 破折号：{dashes}/{args.dash_limit} | 对话：{len(q_lens)} 句（占比 {q_ratio:.0%}，句长标准差 {q_std}）")
        print(f"分级命中：P0={len(p0)} | P1={len(p1)} | P2={len(p2)}")
        for lvl, items in (("P0", p0), ("P1", p1), ("P2", p2)):
            for it in items:
                print(f"  [{lvl}] {it}")
    return 0 if len(p0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
