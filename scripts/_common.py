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

# --- layout adapters (board T4; --layout yanyan) ---

YANYAN_STATE_ALIASES = {
    "state/进度.md": ["continuity/进度.md", "continuity/progress.md", "story-bible.md"],
    "state/伏笔表.md": ["continuity/foreshadowing.md", "continuity/伏笔表.md", "continuity/伏笔.md"],
    "state/信息账本.md": ["continuity/信息账本.md", "continuity/info-ledger.md", "continuity/知情.md"],
    "state/章节摘要.md": ["continuity/章节摘要.md", "continuity/summaries.md"],
    "state/时间线.md": ["continuity/时间线.md", "continuity/timeline.md"],
    "state/爽点账本.md": ["continuity/爽点账本.md", "continuity/payoff.md"],
}

YANYAN_FORESHADOW_COLS = {
    "编号": ["编号", "伏笔编号", "ID", "id"],
    "伏笔内容": ["伏笔内容", "具体线索", "线索", "内容"],
    "埋设章": ["埋设章", "埋设小节", "埋设节", "出现章"],
    "计划回收章": ["计划回收章", "预期回收", "计划回收", "回收节"],
    "状态": ["状态", "回收状态"],
}


def resolve_layout(layout: str):
    """Return layout name; only default and yanyan supported."""
    layout = (layout or "default").strip().lower()
    if layout in ("", "default", "lsc"):
        return "default"
    if layout in ("yanyan", "yy", "salt"):
        return "yanyan"
    raise SystemExit(f"未知 --layout：{layout}（支持 default / yanyan）")


def chapters_dir(book: Path, layout: str = "default") -> Path:
    if layout == "yanyan":
        for name in ("manuscript", "稿件", "chapters"):
            d = book / name
            if d.is_dir():
                return d
        return book / "manuscript"
    return book / "chapters"


def find_state_file(book: Path, rel: str, layout: str = "default") -> Path:
    """rel like state/伏笔表.md. Under yanyan, try continuity aliases."""
    p = book / rel
    if layout != "yanyan":
        return p
    if p.exists():
        return p
    for alt in YANYAN_STATE_ALIASES.get(rel, []):
        q = book / alt
        if q.exists():
            return q
    q = book / "continuity" / Path(rel).name
    if q.exists():
        return q
    return p


def remap_foreshadow_headers(rows, layout: str = "default"):
    """Under yanyan, alias salt columns to LSC logical names."""
    if layout != "yanyan" or not rows:
        return rows
    header = list(rows[0].keys())
    mapping = {}
    for logical, aliases in YANYAN_FORESHADOW_COLS.items():
        for a in aliases:
            hit = next((h for h in header if h.strip() == a or a in h), None)
            if hit:
                mapping[logical] = hit
                break
    if not mapping:
        return rows
    out = []
    for r in rows:
        nr = dict(r)
        for logical, actual in mapping.items():
            if logical not in nr and actual in nr:
                nr[logical] = nr[actual]
        out.append(nr)
    return out

