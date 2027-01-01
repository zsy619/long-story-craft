# CHANGELOG

## 1.9.0 · 2027-01-01
- 萃取 oh-story（https://github.com/zenstory-ai/oh-story，commit `8db1929088b7aa46714470a4cf460ae01bd433c4`，MIT 许可证），新增 `references/oh-story-craft-supplement.md`：排纲四问、跨段期待交接、写纲前六项查缺、新增内容分三级处理、详略四档、重头戏四拍与高潮篇幅、跨章三核、审稿补三问与「删过程留结果」、作者只说感受时的症状对照、中后期纵向漂移四查。全部改写，不照抄原文，不收录题材包案例片段。
- `SKILL.md` 参考文件索引加入口，文末加「新增」小节，版本升至 1.9.0。`README.md` 参考文件表加一行。
- 未改脚本、罗盘、赛道默认值、状态账本与五道门；未采用 oh-story 的平台字数与比例数字。

## 1.8.1 · 2026-12-30
- 据番茄作家课堂（https://fanqienovel.com/writer/zone/tutorial）五个栏目 314 篇公开文章及课堂内链的平台公告，新增 `references/fanqie-writer-academy.md`：选题、书名简介封面标签与多书名实验、黄金三章（开篇 1000 字内交代身份/目标/冲突、前三章节奏）、节奏爽点钩子、人物、中后期防崩四张表、签约与签约评估三维度、完本签约、推荐验证期条件与评估次数、完结、平台低质内容与 AI 粗制滥造口径。
- `SKILL.md` 文件表加入口；第 1 步主平台为番茄时加读。版本升至 1.8.1。
- 未改脚本、赛道默认值和七猫口径。

## 1.8.0 · 2026-12-20
- 升级 `scripts/five_gates_check.py`：去腔门禁并入 50 分去 AI 味评分卡（总分 <40 或任一维 <7 记 P1）、声线锚点与 `--voice-ref` 声线保真对比、中文 AI 套话与叙述中公文/互联网黑话检测（记 P2）；新增 `--deai50-only`；`--json` 新增 `deai50` 字段；既有判定与退出码保持兼容。
- 新增 `references/deai-scorecard-and-voice.md`：先体检后改写、声线锚点锁定、50 分评分卡、定向重写闭环与长篇跨章声线口径。
- 更新 `SKILL.md` 至 v1.8.0。

## 1.7.0 · 2026-12-20
- 新增 `scripts/five_gates_check.py`：纯 Python 3 标准库一键五道门与章后联合体检脚本，按 `P0/P1/P2` 输出去 AI 味高危项、单章破折号上限、单章字数容差、角色对白声口方差、章末说教线索及 `state/` 账本完备度（支持 `--json`）。
- 新增 `references/context-reset-and-four-tables.md`：固化「文件即记忆（Context Reset）」读档卡、跨章四张一致性表（道具链表/时间锚表/术语表/关键数字表）与角色声口差异化自检法。
- 更新 `SKILL.md` 至 v1.7.0。

## 1.6.6 · 2026-12-12

按老朱「skill 添加去 ai 味」补强。立场不变：只为好读，不是为了躲检测；不写降 AI 率、躲识别的做法；用了 AI 辅助的稿子照实勾选申报。

- 新增 references/anti-ai-tone-playbook.md：三层（架构 4、推进 7、字句 9，共 20 类）清单，每类有「怎么判 / 怎么改 / 自拟示例」；逐章去 AI 味流程（定动作 → 扫 → 三层逐项 → 复核 → 交付）、过关标准、防过度改；12 条只有「过 / 不过」的判定项；「不算问题」清单；来源与未采纳项。
- 新增 scripts/ai_tone_locate.py：只读定位器，输出可疑句的行号·段号·句号、规则编号和片段；复用 ai_tone_scan.py 的词表只为给位置，没有改 ai_tone_scan.py 的词表与分级。
- assets/chapter-selfcheck.md：新增「去 AI 味」一节 12 条判定项（assets/self-check-gates.md 是老朱提供的清单，没有动）。
- references/anti-ai-tone.md、failure-diagnosis.md、step-methods.md §8、qimao-notes.md §7、README.md、SKILL.md：各加指针；SKILL.md description 不变；版本 1.6.6。
- 思路来源：lieflat-less-ai-tone（CC BY-NC 4.0，只取思路、用本技能的话和网文例子重写，未复制文字、代码、数字）、story-deslop（许可证未核实，仅取思路）、七猫专栏社区说法（见 qimao-notes.md）。人类与 AI 文本的统计数字、检测打分、降识别率做法一概不采。

## 1.6.5 · 2026-12-12

据七猫作家论坛专栏「拒稿到签约：过稿经验分享」（https://bbs.qimao.com/column/6859f2539995c ，手机版公开页，共 26 篇，2026-12-12 全部读完）整理的写作心得，写入 long-story-craft。26 篇里只有 1 篇出自七猫编辑，其余是作者自述，全部按「社区说法」处理，不当平台规则；帖子里的百分比、字数门槛、稿费与全勤数字一律不采用，不改赛道默认值与任何脚本。去 AI 腔是为了好读，不是为了躲检测。

- 新增 references/qimao-notes.md：七猫向开篇加查 5 项（主角首段在场、出场人物数、第 3 章前目标 / 障碍 / 要做的事三句话、旁支伏笔后移、空转段）；七猫常见拒稿语 → 叙事侧可核对项对照表；受压指向爆发、兑现带收益的补充检查；人设补查；更新与存稿的社区做法（数字不入规则）；AI 说法提示（不改档位）；未采纳清单及原因；来源表。
- SKILL.md：第 1 步、第 8 步各加一句指针，参考索引加一行；版本 1.6.5。
- assets/chapter-selfcheck.md：新增「七猫向加查（主平台为七猫时选用）」一节。
- references/failure-diagnosis.md：加「七猫拒稿语很笼统」一行；references/step-methods.md §8 拒稿叙事侧对照加指针；references/genre-playbook.md 加「平台向默认值（七猫）」一节，只指路、不改数字；assets/project-card.md 拒稿规格处加指针；references/pack-supplements.md、README.md 索引加行。
- 注：本文件此前没有 1.6.4 条目，本条不补写。

## 1.6.3
- 作者偏好卡；--layout yanyan 调用说明与脚本接口；B 组多条。T1 已按确认升硬闸：落账或硬伤未过则标隔离，禁止开写下一章（consistency.md「章后闭环与隔离」、第 7 步、progress.md）。

## 1.6.0 · 2026-12-05

据 2026-12-05 优化清单第一节（六包对照里建议写入的方法）写入 long-story-craft。拟写语句按 notes/11、14、15、16、17 号提案；已有相近规则只补一句对齐，不删 1.5.0 已吸收的内容。只学方法，不搬语料、提示词、模板或原文。去 AI 腔是为了好读，不是为了躲检测。12-04 B 组与本轮 4 项拍板未写入，未改任何脚本。

- 平台与立项（N15–N23）：篇幅闸门（不设未核实总字数门槛）、主消费点单线、书名避开空壳与标题党、题材生命周期（不附清单）、目标读者栏的阅读场景（不附在书名简介上）、平台对比用定性问句、对标写清失败阶段、复合题材主辅、拒稿后规格复核。落在 assets/project-card.md、references/step-methods.md §1、references/outline-methods-pack.md 第 5 节。
- 大纲（14 第 1–8 条，不含第 9 条）：故事推进引擎与卖点引擎分开（接下来约 10–20 章靠什么往下跑）；因果五环与六格并用；章纲只写读者能感知的承诺；章末必填下一章第一拍，并用删末三句验落点；分卷三向核对；终点清晰度两档；未兑现强钩控制再开（不设硬顶）；开篇抓手与卖点分步（前几百字 / 前一二千字）。落在 assets/outline.md、assets/chapter-outline.md、step-methods.md §4–§5、chapter-craft-pack.md §1。
- 正文（15 的 16–19；描写不凑条）：对白先定要办成哪一件；转场可五感反差、物件串联、跟着行动换场；章末三避；换视角须有物理契机且为信息差。落在 glossary/writing-craft.md，第 6 步指向这些条。
- 连贯（T2、T3、T5、T6、T7 读档三项、T8 的跨节时间锚并入转场锚点、T9）：前提变更分清仍有效事实与已作废计划；转场锚点档案记表、审校标缺锚、怎么接归正文、下一拍归章纲；审查通过不等于已改稿；进度完成状态可标隔离或卡住；读档包必写断在哪、未还的债、已作废计划；中断后续写写清这三项。落在 consistency.md、assets/progress.md、serial-continuity.md、SKILL.md。不含章后隔离升硬闸，不含脚本布局参数，不含作者偏好卡。
- 审校（E1–E8）：扫描命中不是劣稿证据；去腔按功能和效果，三层固定为架构 → 推进 → 字句；三种动作分开；客观矛盾与口味分开；占镜与无关文字；节末只检查；转场缺锚；拒稿叙事侧对照与规格复核并列。落在 anti-ai-tone.md、step-methods.md §8、failure-diagnosis.md。

## 1.5.0 · 2026-12-04

据 2026-12-04 资料包第二轮挖掘后各专家的技能改动提案（11–18 号），落地不需老朱拍板的条目。只抽可复用的写法、清单和流程，用自己的话改写；不收录资料包原文；社区口径写「社区说法」，数字条目标「社区说法」或「未核实」；收益、全勤、签约数字一律不采用。去 AI 腔是为了好读，不是为了躲检测。需老朱定的提案、脚本改动本版均未写入。

- 新增 references/serial-continuity.md（档案侧：断更公告与复更、烂尾补救时的收尾清债、完本前对账）；第 1 节存稿预警、第 5 节完本后开新书待老朱定，编号空着。SKILL.md 第 0 步分诊与参考索引、pack-supplements.md 分册表、consistency.md「长线报警」登记。
- step-methods.md：§2 力量体系自查、金手指自检、代价要能被剧情触发；§3 从性格倒推关键转折、金手指自查指针、取名自检（含不用真实人名企业名）；§4 升级三挂钩、卷高潮三检、结尾收束；§8 标点与排版滥用、对白两个子项（互称姓名、口头禅与口音）、语体要和人配、常识称谓与史实、用词配人物、不满意的情节先别急着换。
- assets：character-card.md 加「遇事先做什么」行、金手指卡、配角定位、同一事件反应对照（注：多女主不等于后宫）；outline.md 加成长线对表；world-bible.md 力量体系加两列、势力加两列、命名规则、历史与纪元；foreshadow-table.md 加人物类伏笔常见型（带合规限定）；project-card.md 风险自检表加「平台依据」列和「历史真人入戏」行。
- chapter-craft-pack.md：开篇加拦腰、晚进早出、材料式、开头后写；开篇明志与认人负担；扮猪吃虎三问与受挫缓冲（合并，带合规限定）；悬念层级、链式接力、高潮之后怎么收、段落节奏；新增第 6 节打斗场面；第 5 节定级口径补标「团队建议口径，待老朱确认」（内容不改）。
- genre-notes-pack.md 新增 §4 古风与历史（官制爵位称谓、区划服饰礼俗、钱物价税）、§5 科幻与自设逻辑、§6 种族与异族档案，及情感线立项自检；genre-playbook.md 补无样本赛道五问。
- longrun-structures.md：§1 升级线与排名；§7 第 1、3、4、5、6 项补降级写法，末句改为只引 platform-matrix 有来源编号的条目。outline-methods-pack.md 加地图与换图、书名简介避坑。
- glossary/writing-craft.md 新增群战、第一人称、群戏、多折、借旁人立人五条，对白标签与转场各补一行；description-usage.md 原则 9–14；anti-ai-tone.md 加「品性直说」「定型套路腔」两行；consistency.md 加时间错乱的补法、事后补救指针；pack-supplements.md「不采用」补「写错了圆回来就是伏笔」。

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
