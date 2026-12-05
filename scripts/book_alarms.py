#!/usr/bin/env python3
"""长线报警：扫 chapters/ 全部正文 + 立项卡「报警配置」+ 人物卡 + 爽点账本（只用标准库）。

用法:
  python3 book_alarms.py <书目录> [--layout default|yanyan] [--window 20] [--absent 30] [--cooldown 8]
                         [--style-window 10] [--style-jump 0.3] [--json]

读取：
  00-立项.md「## 报警配置」：赛道、卖点关键词、承诺人物、爽点关键词、数值（「、」分隔；数值写「词=值；词=值」）
  02-人物卡.md：「## 人物：X」标题和表格第一列的人名（重名检查）
  state/爽点账本.md（可选）：章次 / 级别（小/中/大/无）/ 来源
报警项（来源：5 部爆款样本的反面教训，见 references/genre-playbook.md、longrun-structures.md）：
  卖点缺席     任一 --window 章窗口内卖点关键词每章均值 < 前 --window 章均值的 1/4，或连续 ≥ --absent 章为 0
  承诺人物缺席 最近 --absent 章出场为 0
  打脸冷却     没有爽点账本时：连续 ≥ --cooldown 章没有爽点关键词（代理，偏差大）
  中/大爽点断档、爽点空白  有爽点账本时：按赛道默认间隔查中/大爽点；连续 ≥2 章无任何爽点
  重名         人物卡同名；同姓且只差一个字（提示）；人名消失 ≥200 章后再出现（提示：是否同名新角色）
  数值一致     配置里的数值（如 年龄差=8）在正文出现别的值；未配置时自动比对「大/差 N 岁」出现多个值（提示）
  作者留言     正文混入求票、加更、作者有话说、请假等
  文风突变     相邻两个 --style-window 章窗口的句长、短段占比、对白占比变化 > --style-jump；半角引号为主的章
章号连续/重复请用 state_check.py。报警是提示人判断，不自动改稿。有「警告」时退出码为 1。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    body_text, chapter_no, cn_to_int, count_chars, parse_md_table, to_int,
    resolve_layout, chapters_dir, find_state_file,
)

# 赛道默认间隔（章）：中爽点、大爽点、打脸冷却。来源 genre-playbook.md 一，为单本样本观察值。
GENRES = {
    "年代重生": (20, 100, 8), "古言穿书": (5, 60, 8), "现言甜宠": (5, 45, 10),
    "都市神豪": (6, 250, 6), "都市异能": (15, 90, 8),
}
DEFAULT_GAP = (15, 100, 8)
PAYOFF_WORDS = ["打脸", "震惊", "傻眼", "愣住", "懵了", "目瞪口呆", "倒吸", "跪", "到账", "叮", "揭穿", "服软",
                "破防", "升职", "立功", "突破", "全场死寂", "后悔"]
AUTHOR_NOTE = r"求月票|求推荐票|求票|求好评|求打赏|求收藏|求订阅|求催更|加更|作者有话说|作者的话|(今天|今日)[^，。\n]{0,3}[一二两三四]更|感谢[^，。\n]{0,12}(打赏|月票|推荐票)|^\s*(PS|ps|Ps)[:：]|^\s*[（(]?作者[:：]"
SURNAMES = set("赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张孔曹严华金魏陶姜谢邹喻柏水窦章云苏潘葛奚范彭郎鲁韦昌马苗凤花方俞任袁柳鲍史唐费廉岑薛雷贺倪汤滕殷罗毕郝邬安常乐于时傅皮卞齐康伍余元卜顾孟平黄和穆萧尹姚邵湛汪祁毛禹狄米贝明臧计伏成戴谈宋茅庞熊纪舒屈项祝董梁杜阮蓝闵席季麻强贾路娄危江童颜郭梅盛林刁钟徐邱骆高夏蔡田樊胡凌霍虞万支柯管卢莫经房裘缪解应宗丁宣邓郁单杭洪包诸左石崔吉龚程邢裴陆荣翁荀羊惠甄家封储靳焦牧山蔡田胥能苍双闻莘党翟谭贡劳姬申扶堵冉宰雍桑寿通边燕冀浦尚农温别庄晏柴瞿阎慕连习艾鱼容向古易慎戈廖庾终居衡步都耿满弘匡国文寇广禄阙东欧沃利蔚越夔隆师巩聂晁勾敖融冷辛阚那简饶空曾沙养鞠须丰巢关蒯相查后荆红游竺权盖益桓公君宁楚陆")
NUM = r"([0-9]+|[零〇一二两三四五六七八九十百]+)"


def split_vals(s):
    return [x.strip() for x in re.split(r"[、,，;；/]", s or "") if x.strip()]


def read_config(book):
    cfg = {}
    p = book / "00-立项.md"
    if not p.exists():
        return cfg
    text = p.read_text(encoding="utf-8")
    m = re.search(r"^##\s*报警配置.*?$(.*?)(?=^##\s|\Z)", text, re.S | re.M)
    if not m:
        return cfg
    for line in m.group(1).splitlines():
        mm = re.match(r"\s*[-*]\s*([^：:]+)[：:]\s*(.*)$", line)
        if mm:
            v = re.sub(r"[（(][^）)]*[）)]", "", mm.group(2)).strip()  # 去掉括注
            cfg[mm.group(1).strip()] = v
    return cfg


def load_chapters(book, layout="default"):
    d = chapters_dir(book, layout)
    files = [f for f in d.glob("*") if f.suffix in (".md", ".txt") and chapter_no(f.name)] if d.is_dir() else []
    files.sort(key=lambda f: chapter_no(f.name))
    return [(chapter_no(f.name), body_text(f)) for f in files]


def char_names(book):
    p = book / "02-人物卡.md"
    if not p.exists():
        return []
    names, in_minor = [], False
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            m = re.match(r"#+\s*人物[：:]\s*([^\s（(|〔]+)", line)
            if m:
                names.append(m.group(1))
            in_minor = "龙套" in line  # 只在「龙套登记」表里取第一列人名
            continue
        m = re.match(r"\|\s*([\u4e00-\u9fff·]{2,4})\s*\|", line)
        if in_minor and m and m.group(1) != "姓名":
            names.append(m.group(1))
    return names


def style(text):
    paras = [p.strip() for p in text.split("\n") if p.strip()]
    sents = [s for s in re.split(r"[。！？!?…]+", text) if s.strip()]
    n = max(count_chars(text), 1)
    dia = sum(len(x) for x in re.findall(r"“[^”]*”|「[^」]*」|\"[^\"\n]*\"", text))
    return {
        "句长": sum(count_chars(s) for s in sents) / max(len(sents), 1),
        "短段占比": sum(count_chars(p) <= 15 for p in paras) / max(len(paras), 1),
        "对白占比": dia / n,
        "半角引号": text.count('"'), "全角引号": text.count("“") + text.count("「"),
    }


def runs_of_zero(chs, counts, minlen):
    out, start = [], None
    for i, c in enumerate(counts + [1]):
        if c == 0 and start is None:
            start = i
        elif c != 0 and start is not None:
            if i - start >= minlen:
                out.append((chs[start], chs[i - 1], i - start))
            start = None
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book")
    ap.add_argument("--window", type=int, default=20)
    ap.add_argument("--absent", type=int, default=30)
    ap.add_argument("--cooldown", type=int, default=0, help="0=按赛道默认")
    ap.add_argument("--style-window", type=int, default=10)
    ap.add_argument("--style-jump", type=float, default=0.3)
    ap.add_argument("--layout", default="default", help="default|yanyan")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    book = Path(a.book)
    chaps = load_chapters(book, resolve_layout(getattr(args, 'layout', 'default')))
    if not chaps:
        print("chapters/ 下没有带章号的章节文件")
        return 2
    cfg = read_config(book)
    genre = next((g for g in GENRES if g in cfg.get("赛道", "")), None)
    mid_gap, big_gap, cool = GENRES.get(genre, DEFAULT_GAP)
    cool = a.cooldown or cool
    chs = [c for c, _ in chaps]
    texts = [t for _, t in chaps]
    warns, hints = [], []

    # 1 卖点缺席
    kws = split_vals(cfg.get("卖点关键词"))
    if kws:
        counts = [sum(t.count(k) for k in kws) for t in texts]
        w = a.window
        base = sum(counts[:w]) / max(min(w, len(counts)), 1)
        if len(counts) > w and base > 0:
            for s in range(w, len(counts) - w + 1, w // 2 or 1):
                avg = sum(counts[s:s + w]) / w
                if avg < base / 4:
                    warns.append(f"卖点缺席：第{chs[s]}-{chs[s + w - 1]}章「{'、'.join(kws)}」每章 {avg:.2f} 次，低于前 {w} 章均值 {base:.2f} 的 1/4——安排升级/反转，或在大纲写明转向")
                    break
        for st, en, ln in runs_of_zero(chs, counts, a.absent):
            warns.append(f"卖点缺席：第{st}-{en}章连续 {ln} 章没有「{'、'.join(kws)}」")
    else:
        hints.append("立项卡「报警配置」没填卖点关键词，跳过卖点缺席检查")

    # 2 承诺人物缺席
    for name in split_vals(cfg.get("承诺人物")):
        recent = texts[-a.absent:]
        if len(texts) >= a.absent and not any(name in t for t in recent):
            warns.append(f"承诺人物缺席：「{name}」最近 {a.absent} 章（第{chs[-len(recent)]}-{chs[-1]}章）出场为 0")
        elif not any(name in t for t in texts):
            hints.append(f"承诺人物「{name}」在已写章节中从未出现")

    # 3 打脸冷却 / 爽点断档
    ledger = find_state_file(book, "state/爽点账本.md", resolve_layout(getattr(args, "layout", "default")))
    if ledger.exists():
        rows = parse_md_table(ledger.read_text(encoding="utf-8"))
        kcol = next((h for h in (rows[0] if rows else {}) if "章" in h), None)
        lcol = next((h for h in (rows[0] if rows else {}) if "级" in h), None)
        lv = {}
        for r in rows:
            n = to_int(r.get(kcol, "")) if kcol else None
            if n is not None and lcol:
                lv.setdefault(n, set()).add(r[lcol].strip())
        for level, gap, label in (("中", mid_gap, "中爽点"), ("大", big_gap, "大爽点/里程碑")):
            hit = [n for n in chs if level in lv.get(n, set()) or (level == "中" and "大" in lv.get(n, set()))]
            last = 0
            for n in hit + [chs[-1] + 1]:
                if n - last - 1 >= gap and last < chs[-1]:
                    end = min(n - 1, chs[-1])
                    warns.append(f"{label}断档：第{last + 1}-{end}章共 {end - last} 章没有{label}（{genre or '默认'}赛道间隔 {gap}）")
                last = n
        blank = [0 if (lv.get(n, set()) - {"无", ""}) else 1 for n in chs]
        run = 0
        for i, b in enumerate(blank + [0]):
            if b:
                run += 1
            elif run:
                if run >= 2:
                    warns.append(f"爽点空白：第{chs[i - run]}-{chs[i - 1]}章连续 {run} 章没有任何爽点（小爽点默认每章 ≥1）")
                run = 0
        cnt = None  # 账本模式下「冷却」由中/大爽点断档和爽点空白承担
        miss = [n for n in chs if n not in lv]
        if miss:
            hints.append(f"爽点账本缺少：第{'、'.join(map(str, miss[:20]))}章" + ("…" if len(miss) > 20 else ""))
    else:
        words = split_vals(cfg.get("爽点关键词")) or PAYOFF_WORDS
        cnt = [sum(t.count(k) for k in words) for t in texts]
        src = "爽点关键词代理"
        hints.append("没有 state/爽点账本.md，打脸冷却改用关键词代理（偏差大）")
    if cnt is not None:
        for st, en, ln in runs_of_zero(chs, cnt, cool):
            warns.append(f"打脸冷却：第{st}-{en}章连续 {ln} 章没有兑现（{src}，阈值 {cool} 章）")

    # 4 重名
    names = char_names(book)
    seen = {}
    for nm in names:
        seen[nm] = seen.get(nm, 0) + 1
    for nm, c in seen.items():
        if c > 1:
            warns.append(f"重名：人物卡里「{nm}」登记了 {c} 次——是同一人就合并，不是就改名")
    uniq = sorted(seen)
    for i, x in enumerate(uniq):
        for y in uniq[i + 1:]:
            if len(x) == len(y) >= 2 and x[0] == y[0] and x[0] in SURNAMES and sum(p != q for p, q in zip(x, y)) == 1:
                hints.append(f"相似名：「{x}」「{y}」同姓只差一个字，读者容易混")
    for nm in uniq:
        pres = [chs[i] for i, t in enumerate(texts) if nm in t]
        for p, q in zip(pres, pres[1:]):
            if q - p >= 200:
                hints.append(f"「{nm}」第{p}章后隔 {q - p} 章在第{q}章再出现——是旧角色回归，还是重名的新角色？")

    # 5 数值一致
    expect = {}
    for item in re.split(r"[;；]", cfg.get("数值", "")):
        if "=" in item or "＝" in item:
            k, v = re.split(r"[=＝]", item, maxsplit=1)
            if k.strip() and to_int(v) is not None:
                expect[k.strip()] = to_int(v)
    for k, v in expect.items():
        for n, t in chaps:
            for m in re.finditer(re.escape(k) + r"[^。！？\n]{0,8}?" + NUM, t):
                got = cn_to_int(m.group(1))
                if got is not None and got != v:
                    warns.append(f"数值不一致：第{n}章「{m.group(0)[:20]}」= {got}，立项卡设定 {k}={v}")
    if not expect:
        vals = {}
        for n, t in chaps:
            for m in re.finditer(r"(?:大|小|差|相差)了?" + NUM + r"岁", t):
                got = cn_to_int(m.group(1))
                if got is not None:
                    vals.setdefault(got, []).append(n)
        if len(vals) > 1:
            hints.append("年龄差可能不一致：" + "；".join(f"{k}岁见第{'、'.join(map(str, v[:5]))}章" for k, v in sorted(vals.items()))
                         + "——在立项卡「数值」登记后可精确检查")

    # 6 作者留言混入
    for n, t in chaps:
        narr = re.sub(r"“[^”]*”|「[^」]*」|\"[^\"\n]*\"", "", t)  # 对白里的不算
        hits = {m.group(0).strip() for m in re.finditer(AUTHOR_NOTE, narr, re.M)}
        if hits:
            warns.append(f"作者留言混入：第{n}章含「{'、'.join(sorted(hits))[:30]}」——正文里删掉，放到发布环节")

    # 7 文风突变
    st = [style(t) for t in texts]
    k = a.style_window
    half = [n for n, x in zip(chs, st) if x["半角引号"] >= 4 and x["半角引号"] > x["全角引号"]]
    if half:
        warns.append(f"文风：{len(half)} 章以半角引号为主（第{'、'.join(map(str, half[:30]))}章" + ("…" if len(half) > 30 else "") + "）——统一标点，查是否混入别批稿件")
    MIN_ABS = {"句长": 4.0, "短段占比": 0.12, "对白占比": 0.10}  # 相对变化之外还要求的绝对变化，压掉自然波动
    jumps = []
    if len(st) >= 2 * k:
        for i in range(k, len(st) - k + 1, k):
            for key in ("句长", "短段占比", "对白占比"):
                prev = sum(x[key] for x in st[i - k:i]) / k
                cur = sum(x[key] for x in st[i:i + k]) / k
                if prev > 0 and abs(cur - prev) / prev > a.style_jump and abs(cur - prev) >= MIN_ABS[key]:
                    jumps.append((abs(cur - prev) / prev, f"文风突变：第{chs[i]}-{chs[i + k - 1]}章{key} {cur:.2f}，前 {k} 章 {prev:.2f}（变化 {abs(cur - prev) / prev:.0%}）"))
    jumps.sort(reverse=True)
    for _, msg in jumps[:8]:
        hints.append(msg)
    if len(jumps) > 8:
        hints.append(f"另有 {len(jumps) - 8} 处文风变化未列出（只列变化最大的 8 处）")

    if a.json:
        print(json.dumps({"chapters": len(chs), "genre": genre, "warn": warns, "hint": hints}, ensure_ascii=False, indent=2))
    else:
        print(f"书目录：{book}；章节 {len(chs)}（第{chs[0]}-{chs[-1]}章）；赛道：{genre or '未识别（用默认间隔）'}；中/大/冷却阈值 {mid_gap}/{big_gap}/{cool}")
        for w in warns:
            print(f"  [警告] {w}")
        for h in hints:
            print(f"  [提示] {h}")
        if not warns:
            print("  未发现报警" + ("（有提示）" if hints else ""))
    return 1 if warns else 0


if __name__ == "__main__":
    sys.exit(main())
