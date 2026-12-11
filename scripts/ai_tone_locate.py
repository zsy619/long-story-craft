#!/usr/bin/env python3
"""去 AI 味定位器：把章节里「读着像模板」的位置列出来（只读，不改文件）。

这是给人读的线索清单，不是检测器，不给「AI 率」，也不能用来衡量能不能过平台识别。
目的只有一个：让作者/审校少翻几遍，直接看到哪几句值得判断要不要改。
每条命中都要回上下文判断：可能是声口、对白节奏、人物口头语或有意的重复；
判完在修改说明里记「已改 / 保留（理由）/ 假阳性」。不要为了命中数变少而改写。
规则编号对应 references/anti-ai-tone-playbook.md（A 架构 / B 推进 / C 字句）。

用法:
  python3 ai_tone_locate.py <章节文件或目录> [...] [--json] [--layer 架构|推进|字句]
                            [--max-per-rule 8] [--context 14] [--no-wordlist]

输出：每条命中的位置（行号·段号·句号）、规则编号、级别（建议看 / 提示）、片段。
  建议看：模板味较明显，建议逐条判断；提示：只有对照上下文才有意义（如称谓、比喻）。
  叙述专用规则只看叙述，对白里的同类说法不算（人物嘴里说「不是…是…」很自然）。
退出码：读文件失败为 2，其余一律 0（命中不是错误）。
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:  # 复用 ai_tone_scan.py 的词表，只为给出位置；不改那边的词表与分级
    from ai_tone_scan import HIGH, MID  # type: ignore
except Exception:  # pragma: no cover
    HIGH, MID = [], []

DLG = re.compile(r"「[^」]*」|“[^”]*”|『[^』]*』")
SENT_END = re.compile(r"(?<=[。！？!?…])")
NAMES_GENERIC = ["男子", "女子", "少年", "少女", "青年", "年轻人", "中年人", "老者", "老人", "那人", "此人",
                 "来人", "对方", "男人", "女人", "汉子", "妇人", "姑娘", "小子", "那男子", "那女子", "黑衣人"]
SCENERY = ["雨", "雪", "风", "云", "天空", "夜色", "阳光", "月光", "山", "江", "河", "街道", "黄昏", "清晨", "暮色", "霞", "雾"]
EMO = "愤怒|悲伤|害怕|恐惧|紧张|难过|高兴|开心|失落|绝望|委屈|不安|焦虑|痛苦|喜悦|激动|愤慨|惊讶|震惊|羞愧|愧疚|孤独|无助|心酸|心痛|五味杂陈"
TRAIT = "善良|聪明|能干|勇敢|冷静|自私|冷酷|温柔|坚强|善解人意|老实|狡猾|高傲|倔强"
SIMILE = re.compile(r"像|仿佛|宛如|如同|好似|似的|犹如")
TAGS = re.compile(r"(冷笑|沉声|低声|轻声|淡淡|冷冷|怒|喝|叹|笑|说|问|答)道")
BOOKISH = re.compile(r"^(然而|因此|此外|与此同时|不仅如此|换言之|总而言之|综上|由此可见|值得一提的是|毫无疑问|不得不说)")
CHAIN = re.compile(r"^(这|因此|于是|由此|也就是说|换句话说|从这个角度|正因如此|正因为|这也)")

# (编号, 层, 名称, 级别, 正则, 只看叙述)
RULES = [
    ("C1", "字句", "翻案腔（不是…而是 / 不是…，是…）", "建议看",
     re.compile(r"不是[^。！？\n「」]{1,22}?(?:，|,|；)?\s*(?:而是|而只是|倒是)|不是[^。！？\n，,「」]{1,18}[，,]\s*是[^。！？\n]{1,}|并非[^。！？\n]{1,25}(?:而是|而只是)|与其说[^。！？\n]{1,30}不如说|(?:表面|看似|看上去|乍看)[^。！？\n]{1,25}(?:实则|其实|实际上|骨子里)|以为[^。！？\n]{1,25}(?:其实|实则|实际)"), True),
    ("C2", "字句", "起手式 / 提示语冒号", "建议看",
     re.compile(r"说白了|说穿了|先说结论|简单来说|简而言之|一句话总结|(?:如下|有[一二三四五六七八九十两\d]+(?:个|点|条|种|件)|这样|结论|答案|核心|关键)[：:]"), True),
    ("C6", "字句", "情绪直说 / 品性直说", "建议看",
     re.compile(r"(?:感到|觉得|心中|心里|内心|不由得|不禁)[^。！？\n，,]{0,5}(?:" + EMO + r")|(?:无比|十分|非常|极其)(?:" + EMO + r")|[他她](?:是个|很|十分|非常)(?:" + TRAIT + r")"), True),
    ("B3", "推进", "叙述者越权（预告 / 剧透 / 定性）", "建议看",
     re.compile(r"[他她我]不知道的是|殊不知|谁也没(?:想到|料到)|多年以后|后来才知道|日后(?:回想|想起)|命运的|注定"), True),
    ("C7", "字句", "书面连词路标开句", "提示",
     None, True),
]


def read_paras(path):
    paras = []
    for i, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(">") or line.startswith("|") or re.fullmatch(r"[-*_]{3,}", line):
            continue
        paras.append((i, line))
    return paras


def narr(line):
    return DLG.sub("「…」", line)


def sents(text):
    return [s.strip() for s in SENT_END.split(text) if s.strip()]


def snip(text, a, b, ctx):
    s = max(0, a - ctx)
    e = min(len(text), b + ctx)
    return ("…" if s else "") + text[s:e].replace("\n", " ") + ("…" if e < len(text) else "")


def lcs_ge(a, b, n):
    """a、b 是否有长度 >= n 的公共子串（只看窗口）。"""
    grams = {a[i:i + n] for i in range(len(a) - n + 1)}
    for j in range(len(b) - n + 1):
        if b[j:j + n] in grams:
            return b[j:j + n]
    return None


def scan(path, ctx, layers, per_rule, wordlist):
    paras = read_paras(path)
    hits = []
    allchars = sum(len(re.sub(r"\s", "", t)) for _, t in paras)

    def add(code, layer, name, level, ln, pi, si, text, a, b):
        hits.append({"rule": code, "layer": layer, "name": name, "level": level, "line": ln, "para": pi,
                     "sent": si, "snippet": snip(text, a, b, ctx)})

    prev_chain = 0
    prev_same = []  # 近几句的 (起首 2 字, 尾 2 字, 句长, 位置)
    for pi, (ln, line) in enumerate(paras, 1):
        nt = narr(line)
        ss = sents(nt)
        # 叙述专用规则
        for code, layer, name, level, rx, _ in RULES:
            if rx is None:
                continue
            for m in rx.finditer(nt):
                add(code, layer, name, level, ln, pi, 0, nt, m.start(), m.end())
        # C7 句首书面连词
        for si, s in enumerate(ss, 1):
            m = BOOKISH.match(s)
            if m:
                add("C7", "字句", "书面连词路标开句", "提示", ln, pi, si, s, 0, m.end())
        # 词表位置（高危直接给，中危只有同章 >=3 次才在后面汇总）
        if wordlist:
            norm = nt
            for w in HIGH:
                for m in re.finditer(re.escape(w), norm):
                    add("C0", "字句", "词表高危（见 anti-ai-tone.md 表）", "建议看", ln, pi, 0, norm, m.start(), m.end())
        # C3 称谓漂移
        used = [w for w in NAMES_GENERIC if w in nt]
        if len(used) >= 3:
            add("C3", "字句", "同段称谓轮换（可能指同一对象）", "提示", ln, pi, 0, nt, 0, min(len(nt), 30))
            hits[-1]["snippet"] += f"  〔段内出现：{'、'.join(used)}〕"
        # 景物段不挂人
        if len(nt) >= 80 and sum(nt.count(w) for w in SCENERY) >= 3 and not re.search(r"[他她我你们]|「", nt):
            add("A4", "架构", "成段景物没挂在人身上", "提示", ln, pi, 0, nt, 0, min(len(nt), 30))
        # 比喻连用
        sim = list(SIMILE.finditer(nt))
        if len(sim) >= 2:
            add("C9", "字句", "同段多个比喻/似的", "提示", ln, pi, 0, nt, sim[0].start(), sim[1].end())
        # 衔接连环
        if CHAIN.match(nt.strip()):
            prev_chain += 1
            if prev_chain == 3:
                add("B6", "推进", "连续 3 段以上顺着上一段接话", "建议看", ln, pi, 0, nt, 0, min(len(nt), 30))
        else:
            prev_chain = 0
        # 句间规则：同构三连 / 动作清单 / 相邻句措辞重复
        pend = []
        for si, s in enumerate(ss, 1):
            if len(s) < 4 or s.startswith("「…」") and len(s) < 8:
                pend = []
                continue
            pend.append((si, s))
            if len(pend) >= 3:
                a, b, c = pend[-3][1], pend[-2][1], pend[-1][1]
                if a[:2] == b[:2] == c[:2] and min(len(a), len(b), len(c)) >= 6:
                    add("C4", "字句", "同首字连续三句（同构）", "建议看", ln, pi, pend[-3][0], nt, nt.find(a), nt.find(a) + len(a))
                elif a[-3:-1] == b[-3:-1] == c[-3:-1] and min(len(a), len(b), len(c)) >= 8 and a[-1] == b[-1] == c[-1]:
                    add("C4", "字句", "收尾同款连续三句（同构）", "建议看", ln, pi, pend[-3][0], nt, nt.find(a), nt.find(a) + len(a))
            if len(pend) >= 4:
                subj = [x[1][:1] if x[1][:1] in "他她它我" else x[1][:2] for x in pend[-4:]]
                if len(set(subj)) == 1 and all(len(x[1]) <= 18 for x in pend[-4:]):
                    add("B2", "推进", "连续 4 句同主语的短动作（动作清单）", "建议看", ln, pi, pend[-4][0], nt, nt.find(pend[-4][1]), nt.find(pend[-4][1]) + len(pend[-4][1]))
        for k in range(1, len(ss)):
            x, y = ss[k - 1], ss[k]
            if len(x) >= 10 and len(y) >= 10:
                com = lcs_ge(x, y, 6)
                if com and not re.fullmatch(r"[「…」]+", com):
                    add("B1", "推进", "相邻句重复措辞（可能把同一动作拆写多遍）", "提示", ln, pi, k + 1, nt, nt.find(y), nt.find(y) + len(y))
                    hits[-1]["snippet"] += f"  〔重复：{com}〕"
    # B7 对白回声：整段是对白，短问句与上一段对白共享 >=2 字的词，全章 >=3 处才列出
    STOP2 = {"什么", "怎么", "不是", "一下", "这个", "那个", "你们", "我们", "没有", "可以", "知道", "是不"}
    echoes, prev_d = [], ""
    for pi, (ln, line) in enumerate(paras, 1):
        quotes = ["".join(g) for g in re.findall(r"「([^」]*)」|“([^”]*)”", line)]
        if not quotes:
            prev_d = ""
            continue
        pure = DLG.sub("", line).strip(" 。，！？…—") == ""
        cur = quotes[-1]
        if pure and prev_d and 2 <= len(quotes[0]) <= 12 :
            q0 = quotes[0]
            grams = {prev_d[i:i + 2] for i in range(len(prev_d) - 1)} - STOP2
            com = [q0[i:i + 2] for i in range(len(q0) - 1) if q0[i:i + 2] in grams and not re.search(r"[，。！？…\s]", q0[i:i + 2])]
            if com:
                echoes.append((ln, pi, line, com[0]))
        prev_d = cur
    if len(echoes) >= 3:
        for ln, pi, line, w in echoes:
            add("B7", "推进", f"疑似复述对方上一句（本章 {len(echoes)} 处，重复词「{w}」）", "提示", ln, pi, 0, line, 0, len(line))
    # C5 破折号/省略号：叙述里的「——」「……」本章 >=6 处且每千字 >=2.5 才列（经验阈值）
    marks = [(ln, pi, narr(line), m) for pi, (ln, line) in enumerate(paras, 1) for m in re.finditer(r"——|……", narr(line))]
    if len(marks) >= 6 and len(marks) * 1000 / max(1, allchars) >= 2.5:
        for ln, pi, nt, m in marks[:4]:
            add("C5", "字句", f"叙述里破折号/省略号本章 {len(marks)} 处（约每千字 {len(marks) * 1000 / max(1, allchars):.1f}）", "提示", ln, pi, 0, nt, m.start(), m.end())
    # B5 段末短句定调：叙述段以 <=8 字的短句收尾，占比高时列出（经验阈值，仅作提示）
    narr_paras = []
    for pi, (ln, line) in enumerate(paras, 1):
        nt = narr(line)
        body = nt.replace("「…」", "").strip()
        if len(body) < 4:
            continue
        ss = sents(nt)
        last = ss[-1].strip() if len(ss) >= 2 else ""
        if "「…" in last or "…」" in last or not last.endswith(("。", "！", "？")):
            last = ""
        narr_paras.append((pi, ln, nt, last))
    pure = [x for x in narr_paras if "「…」" not in x[2] and len(sents(x[2])) >= 2]
    shorts = [x for x in pure if 0 < len(x[3]) <= 8]
    narr_paras = pure
    if len(shorts) >= 4 and len(shorts) / max(1, len(narr_paras)) >= 0.35:
        for pi, ln, nt, last in shorts:
            k = nt.rfind(last)
            add("B5", "推进", f"叙述段以短句定调收尾（本章 {len(shorts)}/{len(narr_paras)} 段）", "提示", ln, pi, 0, nt, max(0, k), len(nt))
    # 中危词、对白标签：章内汇总
    full = "\n".join(narr(t) for _, t in paras)
    if wordlist:
        for w in MID:
            c = full.count(w)
            if c >= 3:
                for ln, pi, t in ((ln, pi, narr(line)) for pi, (ln, line) in enumerate(paras, 1)):
                    m = t.find(w)
                    if m >= 0:
                        add("C0", "字句", f"词表中危「{w}」同章 ×{c}", "提示", ln, pi, 0, t, m, m + len(w))
                        break
    tagpos = []
    for pi, (ln, line) in enumerate(paras, 1):
        for m in TAGS.finditer(line):
            tagpos.append((ln, pi, line, m))
    if len(tagpos) >= 6:
        for ln, pi, line, m in tagpos[:3]:
            add("C8", "字句", f"对白标签「X道」同章 ×{len(tagpos)}（多数可用动作代替）", "提示", ln, pi, 0, line, m.start(), m.end())
    # 过滤层、限量
    out = [h for h in hits if (not layers or h["layer"] in layers)]
    out.sort(key=lambda h: (h["line"], h["sent"]))
    seen, limited, counts = set(), [], Counter()
    for h in out:
        key = (h["rule"], h["line"], h["snippet"][:20])
        if key in seen:
            continue
        seen.add(key)
        counts[h["rule"]] += 1
        if counts[h["rule"]] <= per_rule:
            limited.append(h)
    total_by_rule = Counter()
    for h in out:
        total_by_rule[h["rule"]] += 0
    return {"file": str(path), "chars": allchars, "paras": len(paras), "hits": limited,
            "totals": dict(counts)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--layer", choices=["架构", "推进", "字句"], action="append", help="只看某一层，可重复")
    ap.add_argument("--max-per-rule", type=int, default=8, help="每条规则最多列几处（默认 8）")
    ap.add_argument("--context", type=int, default=14, help="片段前后各取几个字（默认 14）")
    ap.add_argument("--no-wordlist", action="store_true", help="不列 ai_tone_scan.py 词表命中的位置")
    a = ap.parse_args()
    files = []
    for p in map(Path, a.paths):
        if p.is_dir():
            files += sorted(x for x in p.rglob("*") if x.suffix in (".md", ".txt"))
        elif p.exists():
            files.append(p)
        else:
            print(f"找不到文件：{p}", file=sys.stderr)
            return 2
    try:
        results = [scan(f, a.context, a.layer, a.max_per_rule, not a.no_wordlist) for f in files]
    except (OSError, UnicodeDecodeError) as e:
        print(f"读文件失败：{e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    for r in results:
        print(f"== {r['file']}（约 {r['chars']} 字，{r['paras']} 段）")
        if not r["hits"]:
            print("  没有定位到可疑句（不等于没有问题：架构层与推进层多数要人读）")
        for h in r["hits"]:
            pos = f"第{h['line']}行·第{h['para']}段" + (f"·第{h['sent']}句" if h["sent"] else "")
            print(f"  [{h['rule']}·{h['layer']}·{h['level']}] {pos}  {h['name']}\n      {h['snippet']}")
        if r["totals"]:
            print("  汇总（按规则）：" + "，".join(f"{k}×{v}" for k, v in sorted(r["totals"].items())))
        print("  提醒：以上是线索，不是结论，也不是检测分数。逐条回上下文判断，判完记「已改 / 保留（理由）/ 假阳性」；不要为减少命中数而改写。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
