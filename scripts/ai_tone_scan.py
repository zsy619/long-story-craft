#!/usr/bin/env python3
"""扫描章节中的 AI 腔高频词与句式（启发式，最终以人读判断为准）。

用法:
  python3 ai_tone_scan.py <章节文件或目录> [...] [--json] [--opening | --no-opening] [--verdict-per-k 1.0]

输出每个文件的：
  高危项：总结式收尾、高频套话
  中危项：高频虚词/神态、「不是…而是…」过多、排比堆砌
  提示（罗盘，不算错误，需人工判断）：
    - 作者裁决词（其实/毕竟/没有别的办法…），区分叙述与对白；v1.2 阈值制：叙述中每千字
      超过 --verdict-per-k 次才标「超阈值」（爆款口语网文里常见，零容忍会误伤）
    - 开头：【】心声和对白一样算「角色口吻包装」，不算信息墙；前 1/3 有 >500 字纯叙述段时提示
    - 开头信息墙：前三段同时出现「时间地点交代/世界规则/身份介绍」两类以上且无对白；
      首段只有风景没有人；开局即「天才/重生/系统」等特殊身份
    开头检查默认只对第 1 章（或文件名无章号）运行；卷首章请加 --opening。
存在高危项时退出码为 1；提示不影响退出码。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import body_text, chapter_no, count_chars  # noqa: E402

HIGH = ["这一刻", "终于明白", "一切才刚刚开始", "命运的齿轮", "新的篇章", "心中五味杂陈",
        "难以言喻", "无法形容", "值得一提的是", "毫无疑问", "不禁感慨", "仿佛整个世界",
        "嘴角勾起一抹", "眼中闪过一丝", "深吸一口气", "空气仿佛凝固", "时间仿佛静止"]
MID = ["与此同时", "然而", "宛如", "仿佛", "不由得", "心中一动", "一丝", "一抹", "淡淡的",
       "感到无比", "无比", "内心深处", "百感交集", "缓缓", "微微一笑", "不可思议", "下意识", "眨巴"]
VERDICT = ["其实", "毕竟", "没有别的办法", "没有别的选择", "说到底", "归根结底", "不得不承认", "说白了"]
WALL = {
    "时间地点交代": r"(\d+|[一二三四五六七八九十百千万]+)\s*(年|月|日)|公元|纪元|王朝|帝国|位于|坐落|大陆|九州|城中",
    "世界规则": r"世界|天下|规则|修炼|修士|灵根|灵气|境界|等级|体系|法则|宗门|传说|千年|万年|异能|末世|系统",
    "身份介绍": r"名叫|叫做|身为|作为一名|是一名|今年\s*\d+\s*岁|[一二三四五六七八九十]+岁|出身|天才|废柴|废物|重生|穿越|大佬|首富",
}
SPECIAL_START = r"天才|重生|穿越|系统|大佬|至尊|废柴|首富|神医|战神"
SCENERY = r"雨|雪|风|天空|夜色|阳光|月光|云|山|江|河|城市|街道|黄昏|清晨"
PERSON = r"他|她|我|你|们|“|「|重生|醒来|睁开|站|坐|走|躺|说|喊|想"  # 有动作的人名段不算孤立风景
ENDING_HINTS = ["终于", "明白", "知道", "从此", "开始", "命运", "未来", "这一刻", "注定", "改变"]


def split_sentences(text):
    return [s.strip() for s in re.split(r"[。！？!?…\n]+", text) if s.strip()]


def strip_dialogue(text):
    return re.sub(r"“[^”]*”|「[^」]*」", "", text)


def opening_hints(text):
    hints = []
    paras = [p.strip() for p in text.split("\n") if p.strip()][:3]
    if not paras:
        return hints
    head = "\n".join(paras)
    cats = [k for k, rx in WALL.items() if re.search(rx, head)]
    if len(cats) >= 2 and not re.search(r"[“「【]", head):
        hints.append(f"开头疑似信息墙：前三段含 {'+'.join(cats)}，且无对白——检查是否在写身份/设定而非处境")
    if re.search(SCENERY, paras[0]) and not re.search(PERSON, paras[0]):
        hints.append(f"首段疑似孤立风景（未见人物）：「{paras[0][:20]}…」——风景要挂在人身上")
    allp = [p.strip() for p in text.split("\n") if p.strip()]
    total, off = sum(count_chars(p) for p in allp), 0
    for p in allp:
        start, off = off, off + count_chars(p)
        if start > total / 3:
            break
        if count_chars(p) > 500 and not re.search(r"[“「【]", p):
            hints.append(f"前 1/3 有 {count_chars(p)} 字的纯叙述段：「{p[:15]}…」——设定说明一次 ≤500 字，前后要有动作，或改用角色口吻")
            break
    m = re.search(SPECIAL_START, head)
    if m:
        hints.append(f"开头出现特殊身份词「{m.group()}」——检查是否先普通后特殊（爽文可先给两三段屈辱处境；重生者按 genre-playbook 三条有条件放行）")
    return hints


def scan(path, opening=None, verdict_k=1.0):
    text = body_text(path)
    n = max(count_chars(text), 1)
    res = {"file": str(path), "chars": n, "high": [], "mid": [], "hint": []}
    narr = strip_dialogue(text)
    narr = re.sub(r"【[^】]*】", "", narr)  # 心声吐槽也算角色口吻
    v_narr = 0
    for w in VERDICT:
        total, in_narr = text.count(w), narr.count(w)
        v_narr += in_narr
        if total:
            res["hint"].append(f"裁决词「{w}」叙述中×{in_narr}、对白/心声中×{total - in_narr}")
    rate = v_narr * 1000 / n
    res["verdict_per_1k"] = round(rate, 2)
    if rate > verdict_k:
        res["hint"].append(f"裁决词超阈值：叙述中每千字 {rate:.2f} 次 > {verdict_k}——逐处判断，作者替读者下结论的删掉")
    elif v_narr:
        res["hint"].append(f"裁决词未超阈值（叙述中每千字 {rate:.2f} 次 ≤ {verdict_k}），可保留口语")
    no = chapter_no(Path(path).name)
    if opening or (opening is None and no in (1, None)):
        res["hint"] += opening_hints(text)
    norm = re.sub(r"[，、,\s]", "", text)  # 「一切，才刚刚开始」也能命中
    for w in HIGH:
        c = norm.count(w)
        if c:
            res["high"].append(f"套话「{w}」×{c}")
    for w in MID:
        c = text.count(w)
        if c >= 3:
            res["mid"].append(f"高频「{w}」×{c}")
    nb = len(re.findall(r"不是[^。！？\n]{1,30}而是", text))
    if nb > 1:
        res["mid"].append(f"「不是…而是…」×{nb}（建议每章≤1）")
    prose = "\n".join(l for l in text.splitlines()
                      if not re.match(r"\s*(\||[-*>]|\d+[.、])", l))  # 排比只看正文段落，跳过表格/列表/引用
    sents = split_sentences(prose)
    run = 1
    for i in range(1, len(sents)):
        if len(sents[i]) >= 4 and sents[i][:2] == sents[i - 1][:2]:
            run += 1
            if run == 3:
                res["mid"].append(f"排比/同首句连续≥3：「{sents[i][:12]}…」")
        else:
            run = 1
    paras = [p.strip() for p in text.split("\n") if p.strip()]
    if paras:
        last = paras[-1]
        hits = [h for h in ENDING_HINTS if h in last]
        if len(hits) >= 2:
            res["high"].append(f"疑似总结式收尾（末段含 {'/'.join(hits)}）：「{last[:30]}…」")
    res["density_per_1k"] = round((len(res["high"]) * 2 + len(res["mid"])) * 1000 / n, 2)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--opening", dest="opening", action="store_true", default=None, help="强制做开头检查（卷首章）")
    g.add_argument("--no-opening", dest="opening", action="store_false", help="不做开头检查")
    ap.add_argument("--verdict-per-k", type=float, default=1.0, help="叙述中裁决词每千字阈值")
    a = ap.parse_args()
    files = []
    for p in map(Path, a.paths):
        files += sorted(x for x in p.rglob("*") if x.suffix in (".md", ".txt")) if p.is_dir() else [p]
    results = [scan(f, a.opening, a.verdict_per_k) for f in files]
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"== {r['file']}（{r['chars']} 字，问题密度 {r['density_per_1k']}/千字）")
            for h in r["high"]:
                print(f"  [高危] {h}")
            for m in r["mid"]:
                print(f"  [中危] {m}")
            for h in r["hint"]:
                print(f"  [提示] {h}")
            if not r["high"] and not r["mid"]:
                print("  未发现明显 AI 腔模式" + ("（另有提示项，需人工判断）" if r["hint"] else ""))
    return 1 if any(r["high"] for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
