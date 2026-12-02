"""Shared helpers for long-story-craft scripts (standard library only)."""
import re
from pathlib import Path

CN_NUM = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5,
          "六": 6, "七": 7, "八": 8, "九": 9}
CN_UNIT = {"十": 10, "百": 100, "千": 1000}


def cn_to_int(s):
    """Convert a simple Chinese numeral (<10000) like 一百二十三 to int."""
    if s.isdigit():
        return int(s)
    total, cur = 0, 0
    for ch in s:
        if ch in CN_NUM:
            cur = CN_NUM[ch]
        elif ch in CN_UNIT:
            total += (cur or 1) * CN_UNIT[ch]
            cur = 0
        else:
            return None
    return total + cur


CH_RE = re.compile(r"第\s*([0-9]+|[零〇一二两三四五六七八九十百千]+)\s*章")


def chapter_no(text):
    """Return chapter number found in a file name or heading, else None."""
    m = CH_RE.search(text)
    if m:
        return cn_to_int(m.group(1))
    m = re.search(r"(?:ch|chapter)[-_ ]?(\d+)", text, re.I)
    return int(m.group(1)) if m else None


def body_text(path):
    """Chapter text without markdown heading lines."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return "\n".join(l for l in lines if not l.lstrip().startswith("#"))


def count_chars(text):
    """Word-count style: non-whitespace characters (Chinese, punctuation, letters)."""
    return len(re.sub(r"\s", "", text))


def parse_md_table(text):
    """Parse the first markdown table that has a header row; return list of dicts."""
    rows, header = [], None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if header and rows:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        cells += [""] * (len(header) - len(cells))
        rows.append(dict(zip(header, cells)))
    return rows


def to_int(s):
    m = re.search(r"\d+", s or "")
    return int(m.group()) if m else None
