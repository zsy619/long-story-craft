#!/usr/bin/env python3
"""检查信息账本（罗盘·下一章硬作业）。

用法:
  python3 info_ledger_check.py <state/信息账本.md> [--layout default|yanyan]

--layout yanyan：若只有弱列，进入弱模式提示；不得把弱模式静默当成五列差额检查已通过；缺五列时仍 rc=2。

信息账本为一行一章的 Markdown 表格，必需五列：
  章次 / 读者知道什么（累计）/ 主角知道什么（累计）/ 谁知道得最多 / 本章差额
可选列：结算期限；v1.2 加「谁知道秘密」「钩子」（写 强/软/平 + 时态，如「软·当下」）。
列名按关键词匹配（章次、读者知道、主角知道、谁知道、差额）。

检查：
  [错误] 缺列；必需单元格为空；连续三行差额相同（三章在讲同一件事）
  [警告] 相邻两行差额相同；差额为零；非零差额无结算期限（有该列时）；章次不连续
  [提示] 差额未以「正/负/错/零」标类型；连续三行差额类型相同
  v1.2（有「钩子」列时）：[警告] 连续 --soft-run（默认 3）章软钩；连续 2 章平收
  v1.2（有「谁知道秘密」列时）：[提示] 该列为空
有错误时退出码为 1；缺列时为 2。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import parse_md_table, to_int  # noqa: E402

KEYS = {"章次": "章次", "读者": "读者知道", "主角": "主角知道", "最多": "谁知道", "差额": "差额"}


def norm(s):
    return re.sub(r"[\s，。、；;:：,.!！?？「」“”\"'（）()]", "", s)


def kind(s):
    m = re.match(r"\s*(正|负|错|零)", s)
    if m:
        return m.group(1)
    return "零" if norm(s) in ("0", "无") else None


def main():
    raw = list(sys.argv[1:])
    if any(x in ("-h", "--help") for x in raw):
        print(__doc__)
        print("选项：--soft-run=N  连续 N 章软钩报警（默认 3）；--layout default|yanyan；-h/--help  打印本说明，退出码 0。")
        return 0
    layout = "default"
    if "--layout" in raw:
        i = raw.index("--layout")
        if i + 1 >= len(raw):
            print(__doc__); return 2
        from _common import resolve_layout
        layout = resolve_layout(raw[i + 1])
        raw = raw[:i] + raw[i + 2:]
    soft_run = 3
    kept = []
    for x in raw:
        if x.startswith("--soft-run="):
            soft_run = int(x.split("=")[1])
        else:
            kept.append(x)
    args = kept
    if len(args) != 1:
        print(__doc__)
        return 2
    rows = parse_md_table(Path(args[0]).read_text(encoding="utf-8"))
    if not rows:
        print("[错误] 信息账本为空或没有表格")
        return 1
    header = list(rows[0].keys())
    col = {}
    for k, kw in KEYS.items():
        hit = [h for h in header if kw in h and not (k == "最多" and "秘密" in h)]
        if hit:
            col[k] = hit[0]
    missing = [KEYS[k] for k in KEYS if k not in col]
    if missing:
        if layout == "yanyan":
            print(f"[错误] 信息账本缺列：{'、'.join(missing)}（需要五列：章次/读者知道/主角知道/谁知道得最多/本章差额）")
            print("[提示] layout=yanyan 弱模式：若书内只有「信息/谁知道/谁不知道」，请另维护 LSC 五列表，或接受本检查未通过；弱模式不得记为五列差额已通过。")
            return 2
        print(f"[错误] 信息账本缺列：{'、'.join(missing)}（需要五列：章次/读者知道/主角知道/谁知道得最多/本章差额）")
        return 2
    settle = next((h for h in header if "结算" in h), None)
    secret = next((h for h in header if "秘密" in h), None)
    hookc = next((h for h in header if "钩子" in h), None)
    rows = [r for r in rows if any(v.strip() for v in r.values())]
    errors, warns, hints = [], [], []
    prev_no = None
    for i, r in enumerate(rows):
        no = to_int(r[col["章次"]])
        tag = f"第{no if no is not None else '?'}章"
        for k in KEYS:
            if not r[col[k]].strip():
                errors.append(f"{tag}：「{col[k]}」为空")
        if prev_no is not None and no is not None and no != prev_no + 1:
            warns.append(f"{tag}：章次不连续（上一行第{prev_no}章）")
        prev_no = no
        d = r[col["差额"]]
        kd = kind(d)
        if d.strip() and kd is None:
            hints.append(f"{tag}：差额未标类型（正/负/错/零）：「{d[:20]}」")
        if kd == "零":
            warns.append(f"{tag}：差额为零——罗盘：差额为零，读者就走")
        if settle and kd in ("正", "负", "错") and not r[settle].strip():
            warns.append(f"{tag}：非零差额没有结算期限——有刻度的等待才叫悬念")
        if i >= 1 and d.strip() and norm(d) == norm(rows[i - 1][col["差额"]]):
            if i >= 2 and norm(d) == norm(rows[i - 2][col["差额"]]):
                errors.append(f"{tag}：连续三行差额相同——三章在讲同一件事")
            else:
                warns.append(f"{tag}：差额与上一行相同——每一行的差额必须和上一行不同")
        if secret and not r[secret].strip():
            hints.append(f"{tag}：「谁知道秘密」为空")
        if hookc:
            hk = lambda x: (re.match(r"\s*(强|软|平)", x[hookc]) or [None, None])[1]
            h0 = hk(r)
            if h0 == "软" and i >= soft_run - 1 and all(hk(rows[i - j]) == "软" for j in range(soft_run)):
                warns.append(f"{tag}：连续 {soft_run} 章软钩——下一章给一个现在时冲突或悬念强钩")
            if h0 == "平" and i >= 1 and hk(rows[i - 1]) == "平":
                warns.append(f"{tag}：连续 2 章平收——平叙章只放在单元收尾，且不连续")
        if i >= 2 and kd and kd == kind(rows[i - 1][col["差额"]]) == kind(rows[i - 2][col["差额"]]):
            hints.append(f"{tag}：连续三行差额类型都是「{kd}」，可考虑换一种差额")
    print(f"信息账本共 {len(rows)} 行")
    for t, items in (("错误", errors), ("警告", warns), ("提示", hints)):
        for x in items:
            print(f"  [{t}] {x}")
    if not (errors or warns or hints):
        print("  检查通过")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
