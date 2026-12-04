# CHANGELOG

## 1.4.1 · 2026-12-04

据 🔍 审校去腔对审校与去 AI 腔改动的逐条核对（0 条 P0/P1，4 条 P2，8 条 P3）修订。去 AI 腔是为了好读，不是为了躲检测。

- 新增 references/step-methods.md §8 审校细查（冷读、基础校对层、目录章名、对白、视角越界、切换衔接、描写、侧面吹捧、改稿边界、洗稿红线；C 档只做基础校对层）。
- chapter-craft-pack.md 第 5 节补判定口径（先看信息、关系、选择有没有变；适度松弛不算病；A/B/C 档各自动作）、「为占行而碎行」判据，第 12 条改为「换着手法掺」；征象定级为团队建议口径（单处记低/P3，成段成章、拖住主线记中/P2），不是资料原话，待老朱确认。
- 第 8 步与 failure-diagnosis.md 问题清单加「严重度」列；chapter-selfcheck.md 加视角越界、对白归属两项；description-usage.md 原则 1 限定为同一人物一次登场；anti-ai-tone.md 与反注水征象互指。
- 套话类（如「倒吸一口凉气」）暂不进 ai_tone_scan 词表，先拿真稿试跑再定。
- step-methods §8「目录与章名」：求票、更新说明不进章名改标「编辑实务，社区说法」；依据改为番茄「标题与内容相符」、阅文「非正文放作品相关」，七猫、晋江、盐言未核实（📊 平台策划 2026-12-04 核）；删去「改写自旧站上架审核」半句。
- glossary/sources-pt.md 补 S41–S48 来源行与 12-04 核查说明（📊 平台策划）；§8 章名条引平台S41、S43、S19。

## 1.4.0 · 2026-12-04

据老朱提供的知乎小说素材包（2026-12-04 筛选）作方法增补。只抽取可复用的写法、清单和流程，用自己的话改写；不收录资料包原文、成书、拆文、词汇表原文或付费课程讲义。

- 新增 references/pack-supplements.md（总入口与「不采用」清单）、outline-methods-pack.md（开书七问、总纲/细纲、可选线清单、书名简介检查）、chapter-craft-pack.md（开篇类型、悬念三种差额、伏笔与铺垫、反注水识别）、genre-notes-pack.md（无样本赛道元素、侦探公平竞赛工作版）、description-usage.md（描写用法，不附词表）。
- 更新 SKILL.md（1.4.0，步骤 0/1/2/4/5/6/7/8 与参考索引加指针）、references/step-methods.md、references/consistency.md（资料包增补：在场、道具、中途提醒；不采用「作者不知用途的道具」）、assets/chapter-selfcheck.md（语言项加反注水、描写用法）。
- 纪律：社区口径写「社区说法」，不改 genre-playbook 样本值；资料包分成/全勤/签约数字不采用；「失踪人口」「回收率」仍只作术语说明；「去 AI 腔是为了好读，不是为了躲检测」保留；不把掺水十六法写成注水教程。
- 未改动：8 步流程、五道门名称、词库 CSV、不提供规避 AI 检测做法。
- 设定档案过目后：伏笔提醒写明 ≥50 章门槛；单章自检存档行补在场/道具/知情核对。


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
