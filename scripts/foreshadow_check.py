#!/usr/bin/env python3
"""检查伏笔债务表：未还、逾期、缺计划、小债拖欠、大债早还、假债与留白。

用法:
  python3 foreshadow_check.py <state/伏笔表.md> [--current 本章号] [--window 10]
                              [--small-limit 5] [--big-min 10] [--final]

伏笔表必需列：编号、伏笔内容、埋设章、计划回收章、状态；
v1.1 起建议加：债型（悬念债/正义债/情绪债/假债/梗回扣）、大小（小/大）；v1.2 加「中途提醒」。
见 assets/foreshadow-table.md。远期揭示（计划回收距埋设 ≥ --far 章，默认 50）没写中途提醒时提示。
状态：未回收 / 部分回收 / 已回收 / 已赖 / 留白 / 已废弃。
  --small-limit  小债默认应在埋设后 N 章内还（小债快还）
  --big-min      大债计划回收距埋设少于 N 章时提示（大债慢还）
  --final        全书收尾检查：没有任何「留白」债时提示（结尾留一笔不还的债）
有逾期、缺计划或小债拖欠时退出码为 1；缺必需列为 2。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_md_table, to_int, resolve_layout, remap_foreshadow_headers  # noqa: E402

OPEN = {"未回收", "部分回收", ""}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("table")
    ap.add_argument("--current", type=int, default=None, help="当前已写到的章号")
    ap.add_argument("--window", type=int, default=10)
    ap.add_argument("--small-limit", type=int, default=5)
    ap.add_argument("--big-min", type=int, default=10)
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--far", type=int, default=50, help="远期揭示阈值（章）")
    a = ap.parse_args()
    layout = resolve_layout(a.layout)
    rows = parse_md_table(Path(a.table).read_text(encoding="utf-8"))
    rows = remap_foreshadow_headers(rows, layout)
    if layout == "yanyan":
        print("layout=yanyan：已尝试映射盐言伏笔列；缺逻辑列仍 rc≠0")
    if not rows:
        print("伏笔表为空或无表格")
        return 0
    need = ["编号", "伏笔内容", "埋设章", "计划回收章", "状态"]
    miss = [c for c in need if c not in rows[0]]
    if miss:
        hint = "；可试 --layout yanyan" if layout == "default" else ""
        print(f"伏笔表缺列：{'、'.join(miss)}{hint}")
        return 2
    has_debt = "债型" in rows[0] and "大小" in rows[0]
    hints = []
    if not has_debt:
        hints.append("旧版伏笔表：缺「债型」「大小」列，建议按 assets/foreshadow-table.md 补齐")
    open_rows = [r for r in rows if r["状态"].strip() in OPEN]
    overdue, soon, noplan, small_late = [], [], [], []
    for r in open_rows:
        plan, born = to_int(r["计划回收章"]), to_int(r["埋设章"])
        dtype, size = r.get("债型", ""), r.get("大小", "")
        if dtype == "假债":
            if plan is not None:
                hints.append(f"{r['编号']} 是假债却排了计划回收章——假债要赖，不要隆重回收")
            continue
        if plan is None:
            noplan.append(r)
        elif a.current is not None and plan < a.current:
            overdue.append(r)
        elif a.current is not None and plan <= a.current + a.window:
            soon.append(r)
        if size == "小" and a.current is not None and born is not None and a.current - born > a.small_limit:
            small_late.append(r)
        if plan is not None and born is not None and plan - born >= a.far and not r.get("中途提醒", "").strip():
            hints.append(f"{r['编号']} 远期揭示（隔 {plan - born} 章）没写「中途提醒」——中段安排 1–2 次轻提醒，免得读者忘了")
        if size == "大" and plan is not None and born is not None and plan - born < a.big_min:
            hints.append(f"{r['编号']} 大债计划在埋设后 {plan - born} 章就还——大债慢还，欠得越久还得越重")
    blank = [r for r in rows if r["状态"].strip() == "留白"]
    if a.final and not blank:
        hints.append("全书收尾：没有状态为「留白」的债——账要平，但不能全平")
    print(f"伏笔债务共 {len(rows)} 条，未还 {len(open_rows)} 条，已赖 {sum(r['状态'] == '已赖' for r in rows)}，留白 {len(blank)}")

    def show(title, items):
        if items:
            print(f"\n{title}（{len(items)}）")
            for r in items:
                tag = f"[{r.get('债型', '')}{'/' + r.get('大小', '') if r.get('大小') else ''}] " if has_debt else ""
                print(f"  {r['编号']} {tag}埋于第{r['埋设章']}章 → 计划第{r['计划回收章'] or '?'}章：{r['伏笔内容']}")
    show("【逾期】计划回收章已过", overdue)
    show(f"【小债拖欠】埋设超过 {a.small_limit} 章仍未还", small_late)
    show(f"【即将到期】{a.window} 章内应回收", [r for r in soon if r not in small_late])
    show("【缺计划】未写计划回收章", noplan)
    listed = overdue + soon + noplan + small_late
    show("【其他未还】", [r for r in open_rows if r not in listed and r.get("债型") != "假债"])
    show("【假债】", [r for r in open_rows if r.get("债型") == "假债"])
    if hints:
        print()
        for h in hints:
            print(f"  [提示] {h}")
    return 1 if overdue or noplan or small_late else 0


if __name__ == "__main__":
    sys.exit(main())
