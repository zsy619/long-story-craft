# CHANGELOG

## 1.3.0 · 2026-12-02

词库与自检清单升级（老朱提供：小说行业词库 534 条、《小说自检清单》五道门）。

- 词库落地：references/lexicon/novel-lexicon-2026-12-02.csv（原 CSV 字节一致，只读）；references/glossary.md 总入口；references/glossary/ 十张按需词表（共 553 条，含与专家稿合并的条目）与四张来源表；scripts/lexicon_lookup.py 反查词库原行。
- 合并口径：钩子、爽点、张放（大纲节奏分册）、转场、潜台词、注水、流水账（正文主笔分册）、吃书、伏笔、信息差、时间线（设定档案分册）、AI 腔词句（审校去腔分册）与词库重叠的，按定义合并成一条，来源编号两边保留；口径不同的只做交叉。
- 纪律：词库 S##/KB 来源编号无法核实，平台数字标来源或「未核实」，社区口径写「社区说法」；「失踪人口」「回收率」只作术语说明，不是规则或达标线。
- 自检落地：assets/self-check-gates.md（五道门，名称同写作罗盘：第一眼 / 同路人 / 下一章 / 一口气 / 长记忆；过/不过二值；写不出具体句子即不过；【找人测】交真人；新稿查第一道门，全稿串联，单章查第三、四道门）；接入第 8 步、assets/chapter-selfcheck.md、references/writing-compass.md、assets/quality-checklist.md。
- 低风险修复：scripts/info_ledger_check.py、scripts/state_check.py 加 `--help`（打印用法，退出码 0）。
- 其余：SKILL.md 触发词与步骤 0/4/5/6/7/8 加词表指针；anti-ai-tone.md、consistency.md、step-methods.md 加术语对照；metadata.version 1.3.0。
- 未改动：8 步流程、A/B/C 档、不提供规避 AI 检测做法、发布由老朱本人操作。

### 1.3.1 · 2026-12-02（后续小改）

- 平台策划要求：词表里带数字的平台词条，平台分册（01 平台策划）已用官方来源核实的，改写成「平台S##（页面日期）」，与「词库S##」区分；其余仍标「未核实」。改了 references/glossary/platform-ops.md 的 14 条（整条核实 2、部分核实 12，部分核实的残留项仍标未核实），新增 references/glossary/sources-pt.md，改 references/glossary.md 与 scripts/lexicon_lookup.py 的说明措辞。词库 CSV 未改。
