#!/usr/bin/env python3
"""检查一本书的状态文件是否齐全、是否跟上 chapters/ 的进度。

用法:
  python3 state_check.py <书目录> [--layout default|yanyan]

--layout yanyan：盐言目录适配（manuscript/ 作章节序列；continuity/ 别名映射到 state/ 逻辑文件）。
无此参数时行为与旧版完全相同。列名不匹配时仍报错，不会静默当成通过。

检查项：必需文件是否存在（含 v1.1 新增 state/信息账本.md）；每个已写章节在
state/章节摘要.md 中是否有「## 第N章」条目、在 state/信息账本.md 中是否有一行；
state/进度.md 的「最新完成章」是否等于 chapters/ 中最大章号；
伏笔表是否有「债型」「大小」列（警告）；已写章节是否有章纲（警告）；
v1.2：章号重复（错误）、章号跳号（警告）、缺 state/爽点账本.md（警告）。
长线报警（卖点缺席、承诺人物缺席、打脸冷却、重名、数值、作者留言、文风突变）请用 book_alarms.py。
信息账本内容（差额重复等）请用 info_ledger_check.py 检查。
有错误时退出码为 1。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    chapter_no, parse_md_table, to_int,
    resolve_layout, chapters_dir, find_state_file,
)

REQUIRED = ["00-立项.md", "01-设定集.md", "02-人物卡.md", "03-大纲.md",
            "state/进度.md", "state/伏笔表.md", "state/信息账本.md", "state/章节摘要.md", "state/时间线.md"]


def main():
    raw = sys.argv[1:]
    if any(x in ("-h", "--help") for x in raw):
        print(__doc__)
        return 0
    layout = "default"
    if "--layout" in raw:
        i = raw.index("--layout")
        if i + 1 >= len(raw):
            print(__doc__)
            return 2
        layout = resolve_layout(raw[i + 1])
        raw = raw[:i] + raw[i + 2:]
    if len(raw) != 1:
        print(__doc__)
        return 2
    book = Path(raw[0])
    errors, warns = [], []
    if layout == "yanyan":
        warns.append("layout=yanyan：按盐言目录别名检查；缺文件时仍报错，不会静默通过")
    for f in REQUIRED:
        if layout == "yanyan" and f.startswith("state/"):
            if not find_state_file(book, f, layout).exists():
                errors.append(f"缺少文件：{f}（yanyan 别名亦未找到）")
        elif layout == "yanyan" and not f.startswith("state/"):
            if not (book / f).exists():
                warns.append(f"盐言布局下未找到 {f}（降为警告；请确认 continuity/ 或书根是否另有对应）")
        else:
            if not (book / f).exists():
                errors.append(f"缺少文件：{f}")
    chap_dir = chapters_dir(book, layout)
    nos = [chapter_no(f.name) for f in chap_dir.glob("*") if f.is_file() and chapter_no(f.name)] if chap_dir.is_dir() else []
    written = sorted(set(nos))
    dup = sorted({n for n in nos if nos.count(n) > 1})
    if dup:
        errors.append(f"章号重复：第{'、'.join(map(str, dup))}章有多个文件")
    if written:
        gaps = [n for n in range(written[0], written[-1] + 1) if n not in written]
        if gaps:
            warns.append(f"章号不连续：缺第{'、'.join(map(str, gaps[:20]))}章" + ("…" if len(gaps) > 20 else ""))
    if written and not find_state_file(book, "state/爽点账本.md", layout).exists():
        warns.append("缺 state/爽点账本.md（v1.2 爽点三级记账，见 assets/payoff-ledger.md）" + ("；yanyan 别名亦未找到" if layout == "yanyan" else ""))
    summ = find_state_file(book, "state/章节摘要.md", layout)
    if summ.exists():
        heads = {chapter_no(l) for l in summ.read_text(encoding="utf-8").splitlines() if l.startswith("#") and chapter_no(l)}
        lack = [n for n in written if n not in heads]
        if lack:
            errors.append(f"章节摘要缺少：第{'、'.join(map(str, lack))}章")
    ledger = find_state_file(book, "state/信息账本.md", layout)
    if ledger.exists():
        rows = parse_md_table(ledger.read_text(encoding="utf-8"))
        key = next((h for h in (rows[0].keys() if rows else []) if "章次" in h), None)
        have = {to_int(r[key]) for r in rows if key and r[key].strip()} if key else set()
        if not key:
            errors.append("信息账本没有「章次」列")
        else:
            lack = [n for n in written if n not in have]
            if lack:
                errors.append(f"信息账本缺少：第{'、'.join(map(str, lack))}章")
    fs = find_state_file(book, "state/伏笔表.md", layout)
    if fs.exists():
        rows = parse_md_table(fs.read_text(encoding="utf-8"))
        if rows and not ("债型" in rows[0] and "大小" in rows[0]):
            warns.append("伏笔表缺「债型」「大小」列（v1.1 伏笔债务表），建议补齐")
    prog = find_state_file(book, "state/进度.md", layout)
    if prog.exists() and written:
        m = re.search(r"最新完成章[：:]\s*(第[^章\n]+章)", prog.read_text(encoding="utf-8"))
        latest = chapter_no(m.group(1)) if m else None
        if latest != max(written):
            errors.append(f"进度.md 最新完成章={latest}，章节目录最大章号={max(written)}")
    outline_dir = book / "04-章纲"
    if written:
        have = {chapter_no(f.name) for f in outline_dir.glob("*")} if outline_dir.is_dir() else set()
        lack = [n for n in written if n not in have]
        if lack:
            warns.append(f"以下已写章节无章纲：第{'、'.join(map(str, lack))}章")
    print(f"书目录：{book}；已写章节：{len(written)}（最大第{max(written) if written else 0}章）")
    for e in errors:
        print(f"  [错误] {e}")
    for w in warns:
        print(f"  [警告] {w}")
    if not errors:
        print("  状态文件检查通过" + ("（有警告）" if warns else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
