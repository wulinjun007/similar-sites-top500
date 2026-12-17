# 类似 Oil Book 的高质量知识型网站 · 全球 500

一份面向“个人主导、内容驱动、以实操和深度见长”的知识型网站名单。每一条都实际访问核验过，附入选理由、评级和核验记录。

## 在线浏览

这份名单已做成可筛选的网站：<https://wulinjun007.github.io/similar-sites-top500/>。每个站点一张卡片，取该站首页的截图与自述作为入口，支持按品类、评级、语种、类型筛选和搜索；深色画廊版式，首屏是 6 张 S 级标杆拼图，卡片可打开快速预览逐站浏览。设计取舍与参考出处见 [`DESIGN.md`](DESIGN.md)。

缩略图与站点自述抓取于 2026-12-17：464 个站点有首页截图，其余 36 个因人机验证未放行或本机网络无法直连，以占位卡显示。

截图抓取与网站生成（需要本机 Chrome、Playwright、Pillow）：

```bash
NODE_PATH=$(npm root -g) node tools/shoot.cjs sites.json _raw _state/shots.json --conc 5
python3 -I tools/flag.py sites.json _state/shots.json _raw
python3 -I tools/build_site.py sites.json _state/shots.json _raw .
```

`shoot.cjs` 可反复运行，只补拍没有成功记录的站点；`flag.py` 列出空白页和没人机验证放行的截图，这些站点在网站上显示为占位卡。

| 文件 | 内容 |
|---|---|
| `index.html` | 网站页面：500 张卡片静态渲染，筛选与快速预览在浏览器端完成 |
| `assets/` | 网站样式、脚本与图标 |
| `thumbs/` | 各站首页缩略图（800×500 与 400×250 两档 WebP） |
| `DESIGN.md` | 设计说明：版式方向、设计令牌、动效规则与参考项目 |
| `README.md` | 本文件：方法说明与完整目录 |
| `sites.csv` | 结构化数据（含 HTTP 状态、页面标题、最终地址、核验日期），可用 Excel 或脚本筛选 |
| `sites.json` | 同样的数据，JSON 格式 |
| `src/*.txt` | 候选名单源数据（竖线分隔），可在此基础上增删 |
| `tools/` | 核验脚本（`verify.py`）、名单生成（`build.py`）、首页截图（`shoot.cjs`）、网站生成（`build_site.py`），以及截图质检用的可疑截图标记（`flag.py`）、联络表（`sheet.py`）、多轮截图汇总（`pick.py`）和单站诊断（`diag.cjs`） |
| `data/` | 核验原始记录、Tranco 排名映射、落选与复核清单（`review.md`）、三路发现的原始结果（`agents/`） |

## 速览

- 共 **500** 个站点，来自 2026-12-17 对 846 个候选的核验（剔除 14 个无法访问的，另有 332 个因超出 500 被裁掉）
- 个人站点 329 个，小团队 80 个，公司团队 39 个，媒体 30 个，社区 22 个
- 英文 333 个，中文 116 个，其他语种 51 个
- 21 个站点因反爬限制只拿到状态码、未取回页面标题；6 个站点本机网络访问不了、经远程代取确认在线；21 个站点的最终地址与收录地址不同（见 `最终地址` 列）

| 品类 | S | A | B | C | 合计 |
|---|---|---|---|---|---|
| [AI 工程与实践](#ai-eng) | 9 | 20 | 11 | 0 | 40 |
| [AI 研究、解读与通讯](#ai-research) | 6 | 9 | 9 | 0 | 24 |
| [AI 中文实践与知识库](#ai-zh) | 3 | 5 | 6 | 14 | 28 |
| [软件工程与编程（英文）](#eng-en) | 20 | 22 | 13 | 0 | 55 |
| [编程与工程（中文）](#eng-zh) | 2 | 18 | 23 | 5 | 48 |
| [前端、设计与交互](#frontend) | 8 | 17 | 15 | 0 | 40 |
| [产品、创业与独立开发](#product) | 3 | 8 | 10 | 3 | 24 |
| [学习方法、知识管理与数字花园](#learning) | 3 | 9 | 10 | 4 | 26 |
| [精选导读、通讯与科技媒体](#curation) | 7 | 17 | 6 | 0 | 30 |
| [数学、科学与数据可视化](#science) | 10 | 10 | 10 | 2 | 32 |
| [安全、密码学与系统底层](#security) | 6 | 6 | 8 | 0 | 20 |
| [人文、思想与写作](#humanities) | 4 | 8 | 8 | 2 | 22 |
| [教程与结构化知识库](#tutorials) | 13 | 13 | 10 | 0 | 36 |
| [顶级团队工程博客](#team) | 5 | 15 | 8 | 0 | 28 |
| [其他语种科技站](#other-lang) | 2 | 14 | 31 | 0 | 47 |
| **合计** | 101 | 191 | 178 | 30 | **500** |

## 这份名单怎么来的

### 1. 什么叫“类似 Oil Book”

[Oil Book](https://book.oiloil.org/) 是一个人维护的知识型站点：以 AI 时代的实战内容为主（AI 编程、Agent、模型评测），
配上精选翻译、模型/工具栏目和自己的课程。据此，“类似”的判定标准是：

- **个人或小团队主导**，有鲜明的作者视角，不是机构流水线内容；
- **内容驱动**：实操指南、深度长文、体系化教程、精选导读，而不是资讯聚合或产品营销；
- **主题相邻**：AI 工程、编程与工程、前端与设计、产品与独立开发、学习方法与知识管理、科学科普、安全、人文写作；
- **质量过硬**：原创、有一手经验、持续或曾经持续产出，被同行反复引用或推荐。

按这个标准分 15 个品类收录。团队工程博客、科技媒体、社区导航这三类**不是个人站**，
但 Oil Book 本身也大量引用它们，是这类内容生态的源头，所以单列出来、控制在少数。

### 2. 发现渠道

- 以长期积累的知名站点为骨架，逐品类列出候选；
- 另外三路并行检索补充骨架之外的站点，共 168 个，每一路都要求**先取回首页**才能入选：
  - **2023 年后活跃的 AI 实践站（36 个）**：用 HN Algolia 接口按约 125 个关键词拉取 2024 年以来 9000 多条故事，按域名聚合后挑出个人站，再对照几份策展目录；
  - **非英语站点（52 个）**：用对应语种的关键词搜索，并顺着一圈口碑较好的博客清单页逐个核实，覆盖日、韩、德、法、西、俄、葡、意、荷九个语种；
  - **中文个人独立博客（80 个）**：候选池来自 timqian 的中文独立博客列表、indi.blog 目录和开往成员列表，再用 V2EX、博客园上的推荐帖交叉比对；
- 合并后按域名去重，共得到 846 个候选。

### 3. 核验：每个网址都实际访问过

2026-12-17 对全部候选逐个发起了访问，记录 HTTP 状态、跳转后的最终地址和页面标题。连不上的再分两步确认，避免把网络问题误判成站点下线：

1. **直接访问**：取回首页并记录标题。返回 403/429 的多为反爬限制，保留但在 `核验方式` 列如实标注；
2. **查域名是否还在**：对访问失败的域名用公共 DNS 逐个查询。域名已不存在的（如 cooltools.org、linux.cn）、证书签给了别的域名的、跳到停放页的，确认下线并剔除；
3. **远程代取**：域名还在但本机连不上的，换一条远程通路取回页面，确认在线的才保留（6 个，如只有 IPv6 地址的 rachelbythebay.com）。

此外，凡是页面标题与站名对不上的都逐条人工复核，据此更正了约 40 个换了域名的地址（如 Draveness、OpenAI Cookbook），
并剔除了已关停或域名被改作他用的站（如 FiveThirtyEight、mlops.community）。

核验过程中共有 49 个候选被排除：35 个在复核时确认失效并已从名单移除，14 个到最后仍无法访问。
后者中有 5 个评级较高、域名仍然存在的站点列在文末附录里，没有计入 500。

`sites.csv` 里的 `HTTP`、`页面标题`、`最终地址`、`核验方式`、`核验日期` 几列就是这次核验的原始记录，可以自行复核。

### 4. 评级：四档，而不是假装精确的排名

“价值和质量”没有公认的量化标准，所以不做 1–500 的精确名次，而是按下面四档分级，
同档内按品类和重要程度大致排列，`排名` 列只是一个稳定序号：

| 评级 | 含义 |
|---|---|
| **S 标杆** | 所在品类公认的第一梯队，深度、原创性、影响力俱佳，属于“必读” |
| **A 优秀** | 持续产出高质量内容，在某个方向有鲜明专长或独到视角 |
| **B 优质** | 稳定可靠、有明确价值，适合按主题订阅 |
| **C 值得收藏** | 小众但独特；或主要依据目录收录和首页信息判断，把握较低 |

评级时看的五个维度：**深度与原创性、可操作性、持续更新与稳定性、影响力与口碑、阅读体验与组织方式**。
需要说清楚的是：评级是编辑判断，不是测量结果；同一档内先后顺序不代表高下。

### 5. 名额：按品类分配，保证全球与各主题的平衡

候选数量在各品类之间很不均衡（比如前端有 80 多个候选，安全只有 40 多个）。如果单纯按评级从高到低截取 500 个，
前端和英文编程会挤掉其他主题。所以给每个品类设了名额，品类内按评级、同档内按重要程度取前 N 个，
名额没用完时再用其余候选里评级最高的补齐。各品类的名额见上面速览表的“合计”列。

### 6. 一个客观参照：域名热度

`sites.csv` 里的 `域名热度(Tranco)` 列来自 [Tranco 榜单](https://tranco-list.eu/)（2026-12-15 这一期），
它按多个数据源的 DNS 使用量给全球域名排名，数值越小越热门。它**不参与评级**，只是给读者一个可复核的参照，原因有两个：

- Tranco 的数据源偏向欧美网络环境，对中文站点和个人博客明显低估（科学空间、JavaGuide 都排不进前一百万）；
- 托管在 GitHub Pages、Substack、Medium 等平台上的站点，没有自己的域名排名，表里标为“平台托管”。

### 7. 已知局限

- 没有逐篇通读每个站点的全部内容，判断依据是长期阅读印象、同行引用和本次核验时看到的首页；
- 更新频率没有逐站核实，只有已知停更的站点标了“已停更”；
- 三路补充的 168 个站点里，80 个中文独立博客只根据目录收录情况和首页信息判断，没有通读正文，其中把握较低的 24 个统一标为 C 档；
- 英语和中文站点占多数，其他语种覆盖不均：日语 14 个，俄、葡、意、荷等各只有 1–5 个，且多为媒体和社区而非个人博客；
- 个人站点寿命短，地址随时可能变化；Substack、Medium 等平台托管的站点可能随平台策略变动；
- 核验是在接入代理的网络环境下做的：能确认站点在线，但国内网络能否直接访问没有逐一测试，
  Google、Medium、Substack 上的站点通常需要自备网络条件。

## 怎么用

- 想系统学习：优先看 **教程与结构化知识库** 和各品类的 S 级站点；
- 想找订阅源：在 `sites.csv` 里按 `品类`、`语种`、`类型` 筛选，`评级` 列可用于分级订阅；
- 想研究这类网站本身（设计、信息架构、作者运营方式）：优先看 `类型` 为“个人”且 `评级` 为 S/A 的站点；
- `备注` 列标了“已停更”的站点，存量内容仍有价值，但不要再期待更新。

## 附：未能核验的站点（未计入 500）

下面这些站点在核验时连接被重置或超时，没能取回页面。它们**不在上面 500 个里**，因为“在线”没有得到确认；域名目前仍然存在，其中多数应该是拒绝自动化访问，或只是核验所在网络不通。仅供参考，不构成推荐。

- [fefe's blog](https://blog.fefe.de/) — 德语圈最有名的安全与网络政策博客
- [奥 一穂 (Kazuho Oku)](https://blog.kazuhooku.com/) — HTTP 与 Web 安全专家的博客
- [The Intrinsic Perspective (Erik Hoel)](https://www.erikhoel.substack.com/) — 神经科学家的跨学科随笔
- [Dave Winer](https://scripting.com/) — 博客与 RSS 的奠基者仍在更新
- [腾讯 CDC](https://cdc.tencent.com/) — 腾讯用户研究与体验设计部的文章

## 目录

每个品类内按 S → A → B → C 排列。条目格式：**评级** 名称 — 入选理由（主题）。

<a id="ai-eng"></a>

### AI 工程与实践（40）

- **S** [Simon Willison](https://simonwillison.net/) · 个人 — 几乎每日更新的 LLM 实战笔记，prompt injection 研究最常被引用的民间来源（LLM 工具、Prompt 注入、Datasette）
- **S** [Lil' Log (Lilian Weng)](https://lilianweng.github.io/) · 个人 — 长文把论文讲透，业内引用极多的个人技术博客（Transformer、Agent、强化学习）
- **S** [Jay Alammar](https://jalammar.github.io/) · 个人 — 用图把模型结构讲明白的代表作（图解 Transformer、GPT、BERT）
- **S** [Eugene Yan](https://eugeneyan.com/) · 个人 — 一线应用 ML 与 LLM 系统的实战模式总结（应用机器学习、LLM 模式、推荐系统）
- **S** [Chip Huyen](https://huyenchip.com/) · 个人 — 《AI Engineering》作者，ML 系统设计讲义影响广泛（ML 系统、AI Engineering）
- **S** [Hamel Husain](https://hamel.dev/) · 个人 — 把 LLM Evals 从玄学变成流程的实战派（LLM 评估、数据审查）
- **S** [Andrej Karpathy](https://karpathy.ai/) · 个人 — 手写 GPT 系列与直觉讲解，神经网络教学标杆（神经网络、从零实现 GPT）
- **S** [colah's blog](https://colah.github.io/) · 个人 — 神经网络可视化解释的标杆（可解释性、神经网络图解）
- **S** [One Useful Thing (Ethan Mollick)](https://www.oneusefulthing.org/) · 个人 — 沃顿教授的生成式 AI 实用方法，实验与案例并重（生成式 AI 应用、教学实验）
- **A** [Ahead of AI (Sebastian Raschka)](https://magazine.sebastianraschka.com/) · 个人 — 每月拆解 LLM 论文并附可运行代码（LLM 研究、微调、推理）
- **A** [Prompt Engineering Guide](https://www.promptingguide.ai/) · 小团队 — 最系统的提示工程参考，持续跟进新论文（提示工程、论文追踪）
- **A** [Latent Space](https://latent.space/) · 小团队 — AI 工程师社区与播客，深访一线团队（AI 工程、Agent、基础设施）
- **A** [Interconnects (Nathan Lambert)](https://www.interconnects.ai/) · 个人 — 一线研究者对训练与开源模型的深度解读（RLHF、后训练、开源模型）
- **A** [Every · Chain of Thought](https://every.to/chain-of-thought) · 小团队 — Dan Shipper 用 AI 做研究与创作的连续实验（AI 写作、AI 工具实践）
- **A** [Jason Liu](https://jxnl.co/) · 个人 — Instructor 作者的 LLM 工程笔记（结构化输出、RAG、推理优化）
- **A** [Maxime Labonne](https://mlabonne.github.io/blog/) · 个人 — 每篇附可运行 Notebook 的 LLM 实操教程（微调、量化、DPO）
- **A** [Learn Prompting](https://learnprompting.org/) · 个人 — 免费、结构化的提示工程课程（提示工程课程）
- **A** [Understanding AI (Timothy B. Lee)](https://www.understandingai.org/) · 个人 — 清晰克制的 AI 论文与产业解读（AI 论文解读、产业）
- **A** [AI as Normal Technology (Sayash Kapoor)](https://www.normaltech.ai/) · 个人 — 把 AI 当普通技术来冷静评估实际效果，原 AI Snake Oil（AI 评估、去泡沫）
- **A** [Geoffrey Huntley](https://ghuntley.com/) · 个人 — 高频更新的一线 agent 编码实践记录，Ralph loop 的发源地（Coding Agent、Ralph loop、AI 辅助开发）
- **A** [Philipp Schmid](https://www.philschmid.de/) · 个人 — Google DeepMind 工程师带代码的 agent、MCP 与微调实践文（Agent、MCP、上下文工程、微调）
- **A** [Exploring Language Models (Maarten Grootendorst)](https://newsletter.maartengrootendorst.com/) · 个人 — 用图解把 LLM 内部机制讲透的个人通讯（LLM 可视化讲解、Agent harness、MoE）
- **A** [Drew Breunig](https://www.dbreunig.com/) · 个人 — 上下文工程系列有一手实验，更新频繁（上下文工程、RAG、Agent）
- **A** [Harper Reed](https://harper.blog/) · 个人 — LLM 代码生成工作流一文被广泛引用，持续记录 agent 搭建过程（LLM 代码生成工作流、Agent、本地 AI）
- **A** [Geoffrey Litt](https://www.geoffreylitt.com/) · 个人 — 从界面与工具设计角度写 LLM 应用的原创长文（可塑软件、AI 原生界面、LLM 交互设计）
- **A** [crawshaw blog (David Crawshaw)](https://crawshaw.io/) · 个人 — How I program with LLMs 系列被大量引用，篇篇是一手经验（用 LLM 编程、Agent、Agent 经济性）
- **A** [Vicki Boykis](https://vickiboykis.com/) · 个人 — 本地模型与检索工程的实测长文，高产（本地 LLM、检索与排序、Embedding）
- **A** [Max Woolf](https://minimaxir.com/) · 个人 — 以数据实验和图表见长的 AI 实践博客（LLM 实验、提示工程、价格分析）
- **A** [Peter Steinberger](https://steipete.me/) · 个人 — 以 build-in-public 方式记录 AI 工具开发（Agentic engineering、Claude Code）
- **B** [swyx](https://swyx.io/) · 个人 — "Learn in public" 倡导者，AI Engineering 概念的推手（AI Engineering、Learn in public）
- **B** [LLM Visualization](https://bbycroft.net/) · 个人 — 交互式 3D 展示 LLM 每一层在做什么（LLM 内部结构）
- **B** [Machine Learning Mastery](https://machinelearningmastery.com/) · 小团队 — 教程数量可观的机器学习实战博客（机器学习实战教程）
- **B** [Thorsten Ball](https://thorstenball.com/) · 个人 — How to Build an Agent 系列作者（Agent、终端工具）
- **B** [Steve Yegge](https://steve-yegge.medium.com/) · 个人 — 观点鲜明的长文，近年聚焦 AI 辅助编程（AI 编程、工程文化）
- **B** [Alex Kim](https://alex000kim.com/) · 个人 — 对 Claude Code 源码的逆向拆解被广泛引用（Harness engineering、Claude Code 内部机制）
- **B** [Can.ac](https://blog.can.ac/) · 个人 — 用对照实验说明 harness 对编码模型的影响（Agent harness、上下文压缩）
- **B** [Giles Thomas](https://gilesthomas.com/) · 个人 — 一步步复现并改进 GPT-2 的一手训练记录（从零训练 GPT-2、JAX）
- **B** [Shrivu Shankar](https://blog.sshh.io/) · 个人 — 带实验的个人 AI 使用报告，例如让 100 个 agent 攻击自己（AI 编码工作流、Agent 安全）
- **B** [SimEdw](https://simedw.com/) · 个人 — build-in-public 风格，每篇对应可运行的小模型或 agent 项目（小模型训练、端侧推理）
- **B** [WTF In Tech (Bhavishya Pandit)](https://bhavishyapandit9.substack.com/) · 个人 — 一线 GenAI 工程师每周更新的落地指南（RAG、自托管 LLM、Agent 架构）

<a id="ai-research"></a>

### AI 研究、解读与通讯（24）

- **S** [Stratechery (Ben Thompson)](https://stratechery.com/) · 个人 — 科技战略分析的标杆，近年以 AI 为主线（科技战略、AI、平台经济）
- **S** [Benedict Evans](https://www.ben-evans.com/) · 个人 — 每年一次的宏观趋势长文，数据与判断并重（科技宏观趋势、AI）
- **S** [Gwern Branwen](https://gwern.net/) · 个人 — 深不见底的研究笔记，考据与自实验并重（机器学习、统计、研究方法）
- **S** [Michael Nielsen](https://michaelnotebook.com/) · 个人 — 《Neural Networks and Deep Learning》作者，随笔与工作笔记谈思维工具与元科学（思维工具、科学方法、神经网络）
- **S** [Distill](https://distill.pub/) · 小团队 — 把研究讲清楚的交互式期刊，存档仍是必读（交互式机器学习解释） `已停更`
- **S** [Stephen Wolfram](https://writings.stephenwolfram.com/) · 个人 — 长文拆解 ChatGPT 原理等，体系感极强（计算、AI、科学写作）
- **A** [The Batch (DeepLearning.AI)](https://www.deeplearning.ai/the-batch/) · 个人 — 吴恩达团队每周筛选的 AI 要闻与短评（AI 周报）
- **A** [Import AI (Jack Clark)](https://importai.substack.com/) · 个人 — 前 OpenAI 政策负责人的 AI 周报（AI 政策、技术周报）
- **A** [Exponential View (Azeem Azhar)](https://www.exponentialview.co/) · 个人 — 技术指数与社会结构的交叉分析（技术、能源、社会）
- **A** [Marcus on AI (Gary Marcus)](https://garymarcus.substack.com/) · 个人 — 知名批评者的持续写作，观点鲜明（深度学习局限、AI 批评）
- **A** [Cold Takes (Holden Karnofsky)](https://www.cold-takes.com/) · 个人 — 关于 AI 风险与人类长期未来的长文（AI 风险、长期主义）
- **A** [Epoch AI](https://epoch.ai/latest) · 小团队 — 用数据跟踪算力、数据与 AI 能力趋势（算力趋势、AI 预测）
- **A** [Hazy Research](https://hazyresearch.stanford.edu/) · 小团队 — 斯坦福实验室博客，系统与研究并重（ML 系统、基础模型）
- **A** [AI Alignment Forum](https://www.alignmentforum.org/) · 社区 — 对齐研究者的核心讨论区（对齐研究、安全）
- **A** [François Chollet](https://fchollet.substack.com/) · 个人 — 关于智能与 ARC 奖的作者一手说明（智能、ARC、Keras 之父）
- **B** [Neel Nanda](https://www.neelnanda.io/) · 个人 — 新一代可解释性研究者公开分享的研究笔记与教程（机制可解释性）
- **B** [Joe Carlsmith](https://joecarlsmith.com/) · 个人 — 把 AI 风险论证写得像哲学论文一样清楚（AI 风险、哲学）
- **B** [AI Impacts](https://aiimpacts.org/) · 小团队 — 关于 AI 进展速度的量化证据整理（AI 预测、证据整理）
- **B** [Last Week in AI](https://lastweekin.ai/) · 个人 — 每周 AI 新闻与访谈（AI 周报、播客）
- **B** [The Decoder](https://the-decoder.com/) · 小团队 — 对论文报道相对准确的 AI 新闻站（AI 研究新闻）
- **B** [Token for Token (Jack Morris)](https://blog.jxmo.io/) · 个人 — 研究者视角的长文，偏研究分析（Embedding 训练、语言模型研究）
- **B** [Alex Wang](https://alexwang.ai/) · 个人 — 带完整推导的教学型长文（Transformer 推导、推理目标函数）
- **B** [Colin Raffel](https://colinraffel.com/blog/) · 个人 — 研究者博客，有原创分析长文（语言模型研究、算力估算）
- **B** [Cruxponent (Louis Faury)](https://cruxponent.com/) · 个人 — 面向 LLM 后训练的数学与强化学习教程（强化学习、后训练）

<a id="ai-zh"></a>

### AI 中文实践与知识库（28）

- **S** [科学空间（苏剑林）](https://kexue.fm/) · 个人 — 中文里最深入的模型原理长文，推导完整（模型原理、NLP、数学）
- **S** [宝玉的分享](https://baoyu.io/) · 个人 — 持续翻译与评注英文 AI 一手内容，中文圈重要信息源（AI 翻译、ChatGPT、Prompt）
- **S** [李宏毅](https://speech.ee.ntu.edu.tw/~hylee/) · 个人 — 台大教授的机器学习与 LLM 课程主页，讲义视频公开（机器学习课程、LLM）
- **A** [WaytoAGI](https://www.waytoagi.com/) · 社区 — 社区共建的 AI 百科，从入门到提示词都有整理（AI 知识库、提示词、学习路径）
- **A** [歸藏](https://www.guizang.ai/) · 个人 — 更新极快的 AI 工具体验与行业观察（AI 工具评测、行业快评）
- **A** [AI 工具集](https://ai-bot.cn/) · 社区 — 中文 AI 工具导航与上手教程（AI 工具导航、教程）
- **A** [Guangzhengli](https://guangzhengli.com/) · 个人 — LLM 应用开发的中文系统教程（LLM 应用、LangChain、RAG）
- **A** [DataWhale](https://www.datawhale.cn/) · 社区 — 开源学习社区，组队共学的教程丰富（开源学习、数据科学、LLM）
- **B** [Piglei](https://www.piglei.com/) · 个人 — Python 工程实践与 AI 编程的清醒思考（Python、AI 辅助编程）
- **B** [Phodal](https://www.phodal.com/) · 个人 — AI 辅助编程方法论的持续探索（AI 辅助研发、架构）
- **B** [pseudoyu](https://www.pseudoyu.com/) · 个人 — 工具测评与数字游民生活方式记录（AI 工具、Web3、效率）
- **B** [Randy Lu](https://lutaonan.com/) · 个人 — 独立开发者手记，AI 编程实战细节多（独立开发、AI 编程）
- **B** [池建强 MacTalk](https://macshuo.com/) · 个人 — 软件与 AI 领域的随笔与观察（软件、AI、创作）
- **B** [VALSE](https://www.valser.org/) · 社区 — 计算机视觉青年学者研讨会的主页（计算机视觉、学术报告）
- **C** [Tony's Lab](https://u1-lab.xiaoxia.io/) · 个人 — 以源码级拆解与实测数据整理 AI Agent 与模型工程笔记，更新极频繁（AI Agent、模型工程、AI 编程）
- **C** [青雲的博客](https://www.echovic.com/) · 个人 — 系统拆解 Codex、DeepSeek Harness 等 Coding Agent 的工程实现（AI Coding Agent、源码解析）
- **C** [Zoe's Blog](https://zoe.im/) · 个人 — AI Infra 工程师记录 LLM 推理基础设施与造工具的过程（AI Infra、LLM Serving、推理优化）
- **C** [Sagasu](https://www.sagasu.art/) · 个人 — 持续复盘用 AI 做产品的实验，更新密集（AI 做产品、Spec 驱动开发） `部分内容需会员`
- **C** [创见思考](https://www.fengcan.net/) · 个人 — 一位心内科医生写 AI 实践、阅读与决策的长文随笔，视角独特（AI 实践、读书、人生决策）
- **C** [杨轩｜创业、投资与 AI 实践](https://yangxuan.ai/) · 个人 — 创业者写“怎样让 AI 的研究结果可复用”等可操作的工作方法（AI 研究方法、创业、投资）
- **C** [技术派罗恩](https://luoruihuan.top/) · 个人 — 全栈工程师记录 AI Agent 工程与独立产品的真实项目复盘（AI Agent 工程、全栈开发）
- **C** [OpenGEO](https://opengeo.page/) · 个人 — 公开记录豆包、DeepSeek、Kimi 等如何选择和引用信息来源的数据型研究（AI 搜索、信息引用测量）
- **C** [Log4D](https://blog.alswl.com/) · 个人 — 有“AI Native 实践”系列长文，记录把完整任务交给 Agent 调度的工作方式（AI Native 工作流、编程、读书）
- **C** [Leo Lu｜AI 应用与产品实践](https://lu.wiki/) · 个人 — 记录 AI 产品落地与智能体工程，含作品与开源项目（AI 产品、智能体工程）
- **C** [阿東的AI手记](https://antonailog.com/) · 个人 — AI 产品经理用 AI 做产品、造 Skill 的实践记录（AI 产品、AI 编程、Skill）
- **C** [Latent Grove · 潜野](https://blog.dimtide.com/) · 个人 — AI 应用开发者关于 LLM 与 Agent 的长文和公开学习笔记（LLM、Agent、AI 应用开发）
- **C** [研究工程笔记](https://timyefi.github.io/) · 个人 — 关于 AI 如何落到研究工作中的方法论，每篇来自具体实践（AI、Skill 工程化、研究方法）
- **C** [Data4Fun](https://data4fun.cc/) · 个人 — 有 AI Skill 实战指南、如何用 AI 接手新项目等实操长文（数据分析、AI Skill、提示词）

<a id="eng-en"></a>

### 软件工程与编程（英文）（55）

- **S** [The Pragmatic Engineer](https://blog.pragmaticengineer.com/) · 个人 — 订阅量最大的软件工程通讯，工程实践与行业剖析并重（软件工程、职业、行业）
- **S** [Martin Fowler](https://martinfowler.com/) · 个人 — 企业软件架构领域最重要的个人站点，Bliki 皆是经典（架构、重构、持续交付）
- **S** [Dan Luu](https://danluu.com/) · 个人 — 更新不勤但篇篇扎实，考据详尽（系统、性能、社会技术）
- **S** [Julia Evans](https://jvns.ca/) · 个人 — 用漫画与 zine 把系统知识讲得亲切透彻（调试、网络、系统基础）
- **S** [Mitchell Hashimoto](https://mitchellh.com/) · 个人 — Ghostty 作者的深度工程记录（终端、编译器、系统）
- **S** [Armin Ronacher](https://lucumr.pocoo.org/) · 个人 — Flask 作者，工程思考犀利（Python、Rust、AI Agent）
- **S** [Sean Goedecke](https://www.seangoedecke.com/) · 个人 — 关于复杂度、协作与职业的清醒短文（软件工程、协作、写作）
- **S** [Patrick McKenzie](https://www.kalzumeus.com/) · 个人 — 把软件、定价与谈判讲得极透的个人博客（商业、工程、职业）
- **S** [rachelbythebay](https://rachelbythebay.com/w/) · 个人 — 匿名工程师的犀利技术杂文（系统、工程判断）
- **S** [Raymond Chen (The Old New Thing)](https://devblogs.microsoft.com/oldnewthing/) · 个人 — 写了三十年的 Windows 内部故事（Windows、历史、底层）
- **S** [fasterthanli.me](https://fasterthanli.me/) · 个人 — 极长但极清晰的 Rust 深潜（Rust、系统编程）
- **S** [Aphyr (Kyle Kingsbury)](https://aphyr.com/) · 个人 — Jepsen 系列测试与技术写作都自成一家（分布式系统、一致性）
- **S** [The Morning Paper (Adrian Colyer)](https://blog.acolyer.org/) · 个人 — 每天一篇计算机论文导读的传奇存档（论文导读） `已停更`
- **S** [Brendan Gregg](https://www.brendangregg.com/) · 个人 — Linux 性能分析最系统的个人站点（性能分析、eBPF）
- **S** [Daniel Stenberg](https://daniel.haxx.se/) · 个人 — curl 作者的项目日志与协议讲解（curl、网络协议）
- **S** [Russ Cox](https://research.swtch.com/) · 个人 — Go 前技术负责人的深度长文（Go、软件供应链）
- **S** [Eli Bendersky](https://eli.thegreenplace.net/) · 个人 — 主题跨度大但篇篇扎实的工程博客（编译器、Go、Python）
- **S** [Ned Batchelder](https://nedbatchelder.com/blog/) · 个人 — Coverage.py 作者，Python 社区常青树（Python、测试）
- **S** [Peter Norvig](https://www.norvig.com/) · 个人 — 经典教程与随笔的宝库（AI、Python、教育）
- **S** [Luca Palmieri](https://www.lpalmieri.com/) · 个人 — 《Zero to Production in Rust》作者（Rust、后端）
- **A** [Marc Brooker](https://brooker.co.za/blog/) · 个人 — AWS 杰出工程师的工程思考（分布式系统、AWS）
- **A** [Dave Cheney](https://dave.cheney.net/) · 个人 — Go 社区最有影响力的工程写作之一（Go 性能与设计）
- **A** [Casey Muratori](https://caseymuratori.com/) · 个人 — 观点鲜明的性能与工程哲学（性能、工程哲学）
- **A** [Fabien Sanglard](https://fabiensanglard.net/) · 个人 — 逐行拆解经典游戏引擎代码（游戏引擎、图形、逆向）
- **A** [Josh Haberman](https://blog.reverberate.org/) · 个人 — upb 与 Protobuf 作者的硬核长文（编译器、序列化）
- **A** [Brett Cannon](https://snarky.ca/) · 个人 — Python 核心开发者关于语言与打包的长文（Python 核心）
- **A** [Hynek Schlawack](https://hynek.me/) · 个人 — Python 打包与安全的权威声音（Python、打包、安全）
- **A** [Itamar Turner-Trauring](https://pythonspeed.com/) · 个人 — 把 Python 性能问题讲成可操作步骤（Python 性能）
- **A** [Hillel Wayne](https://www.hillelwayne.com/) · 个人 — 把形式化方法讲得好玩的 Putanumonit（形式化方法、软件工程）
- **A** [Drew DeVault](https://drewdevault.com/) · 个人 — Sourcehut 作者，开源与系统编程的直率写作（系统编程、开源）
- **A** [Xe Iaso](https://xeiaso.net/) · 个人 — 写作坦率，技术与生活并重（系统、AI、Nix）
- **A** [Charity Majors](https://charity.wtf/) · 个人 — 观点泼辣的运维与工程文化写作（DevOps、可观测性）
- **A** [Sam Newman](https://samnewman.io/) · 个人 — 《Building Microservices》作者（微服务、架构）
- **A** [Martin Kleppmann](https://ept.github.io/) · 个人 — 《DDIA》作者的文章与讲义（分布式系统、CRDT）
- **A** [Filippo Valsorda](https://words.filippo.io/) · 个人 — Go 密码学维护者，age 作者（密码学、Go）
- **A** [matklad](https://matklad.github.io/) · 个人 — rust-analyzer 作者（Rust、编译器、开发工具）
- **A** [Baby Steps (Niko Matsakis)](https://smallcultfollowing.com/babysteps/) · 个人 — Rust 语言团队负责人的设计笔记（Rust 语言设计）
- **A** [Graydon Hoare](https://graydon2.dreamwidth.org/) · 个人 — Rust 最初作者的博学杂文（语言设计、系统）
- **A** [Aleksey Shipilëv](https://shipilev.net/) · 个人 — JVM 性能与并发的权威实验笔记（JVM 性能、并发）
- **A** [Vlad Mihalcea](https://vladmihalcea.com/) · 个人 — Java 持久化最系统的个人博客（Java、Hibernate、JPA）
- **A** [Go Blog](https://go.dev/blog) · 小团队 — Go 官方博客，设计说明与深度教程（Go 语言）
- **A** [Will Larson](https://lethain.com/) · 个人 — 《Staff Engineer》《An Elegant Puzzle》作者（工程领导、职业）
- **B** [Tanya Reilly](https://www.noidea.dog/) · 个人 — 《The Staff Engineer's Path》作者（SRE、工程领导）
- **B** [Liz Fong-Jones](https://lizthegrey.com/) · 个人 — SRE 与可观测性的长期实践者（SRE、可观测性）
- **B** [without boats](https://without.boats/) · 个人 — Rust 语言贡献者的深度长文（Rust、类型系统）
- **B** [Andrew Kelley](https://andrewkelley.me/) · 个人 — Zig 作者的项目日志（Zig、编译器）
- **B** [Chris Wellons](https://nullprogram.com/) · 个人 — 纯 C 的高质量技巧与洞察（C、底层编程）
- **B** [Jeff Preshing](https://preshing.com/) · 个人 — 并发与内存模型的经典讲解（C++、并发）
- **B** [Bruce Dawson](https://randomascii.wordpress.com/) · 个人 — 微软工程师的底层调试笔记（性能、调试）
- **B** [Matt Godbolt](https://xania.org/) · 个人 — Compiler Explorer 作者（编译器、工具）
- **B** [Nitsan Wakart](https://psy-lob-saw.blogspot.com/) · 个人 — JIT 与延迟的硬核分析（JVM 性能）
- **B** [Martin Thompson](https://mechanical-sympathy.blogspot.com/) · 个人 — Mechanical Sympathy 博客（低延迟、并发）
- **B** [Thorben Janssen](https://thorben-janssen.com/) · 个人 — Java 持久化与 Hibernate 的实战教程（Java、JPA）
- **B** [Baeldung](https://www.baeldung.com/) · 小团队 — Java 与 Spring 教程最全的站点之一（Java、Spring）
- **B** [Kent Beck](https://newsletter.kentbeck.com/) · 个人 — Tidy First 与 TDD 的作者近作（TDD、设计）

<a id="eng-zh"></a>

### 编程与工程（中文）（48）

- **S** [阮一峰的网络日志](https://www.ruanyifeng.com/) · 个人 — 《科技爱好者周刊》影响了一代中文开发者（科技、编程、周刊）
- **S** [酷壳 CoolShell](https://coolshell.cn/) · 个人 — 陈皓留下的中文技术写作标杆（编程、架构、工程） `作者已故，存档`
- **A** [onevcat（王巍）](https://onevcat.com/) · 个人 — iOS 与 Swift 深度文章的代表作者（iOS、Swift）
- **A** [云风的编程技术博客](https://www.codingnow.com/) · 个人 — 二十余年的游戏服务端与编程思考（游戏、Go、C）
- **A** [Fenng](https://dbanotes.net/) · 个人 — 冯大辉持续二十年的互联网观察（互联网、软件、创业）
- **A** [唐巧的技术博客](https://www.devtang.com/) · 个人 — 《iOS 开发进阶》作者的长期博客（iOS、创业）
- **A** [Draveness](https://draven.co/) · 个人 — 源码分析与计算机基础的中文长文（iOS、编译器、Go）
- **A** [Harttle](https://www.harttle.com/) · 个人 — 重视原理与细节的工程博客（前端工程、编译、算法）
- **A** [Tony Bai](https://tonybai.com/) · 个人 — Go 语言深度解析的中文代表站（Go、Go Runtime）
- **A** [鸟窝](https://colobu.com/) · 个人 — 高产且覆盖面广的 Go 与云原生博客（Go、分布式、云原生）
- **A** [煎鱼的深夜书房](https://eddycjy.com/) · 个人 — 《Go 语言编程之旅》作者的持续输出（Go、编程、职场）
- **A** [HollisChuang](http://www.hollischuang.com/) · 个人 — Java 与并发的系统化中文讲解（Java、并发、面试） `仅 HTTP 可访问，HTTPS 证书已过期`
- **A** [谢益辉](https://yihui.org/) · 个人 — knitr 与 bookdown 作者的统计与工具笔记（R、统计、可重复研究）
- **A** [sunnyxx（孙源）](https://blog.sunnyxx.com/) · 个人 — iOS 开发者的技术与思考（iOS、编程）
- **A** [crossoverJie](https://crossoverjie.top/) · 个人 — Java 中间件与开源项目实践（Java、中间件）
- **A** [程序猿 DD](https://blog.didispace.com/) · 个人 — Spring 系列教程的代表性中文博客（Spring Boot、Spring Cloud）
- **A** [芋道源码](https://www.iocoder.cn/) · 个人 — 以源码解析与实战为特色的中文站（源码解析、Java）
- **A** [bang's blog](https://blog.cnbang.net/) · 个人 — 前端与 iOS 工程师 bang 的技术与产品思考，低频更新（iOS、前端、Agent）
- **A** [Keen on Android](https://androidperformance.com/) · 个人 — Android 性能优化系列文章（Android、性能）
- **A** [肘子的 Swift 记事本](https://fatbobman.com/) · 个人 — 专注 Swift、SwiftUI 与 Core Data 的知名个人博客（Swift、SwiftUI、Core Data）
- **B** [Gityuan](https://gityuan.com/) · 个人 — Android Framework 源码分析的系统整理（Android、Framework）
- **B** [Weishu](https://weishu.me/) · 个人 — Taichi 与 EdXposed 作者的技术文章（Android、逆向）
- **B** [江南一点雨](https://www.javaboy.org/) · 个人 — Spring Boot 与 Security 的系列教程（Spring Boot、Security）
- **B** [数据库内核月报](http://mysql.taobao.org/monthly/) · 小团队 — 淘宝数据库团队留下的内核月报存档（MySQL、数据库内核） `已停更`
- **B** [四火的 Readings](https://www.raychase.net/) · 个人 — 工程师的读书与技术思考（软件、工程、阅读）
- **B** [Tim Yang](https://timyang.net/) · 个人 — 架构与互联网产品的长期观察（架构、互联网）
- **B** [Tinyfool](https://tinyfool.com/) · 个人 — 老一代独立开发者的人生与编程记录（创业、编程、英语）
- **B** [泰晓科技](https://tinylab.org/) · 小团队 — Linux 内核与嵌入式技术的中文社区（Linux、嵌入式）
- **B** [C++ 那些事](https://light-city.github.io/) · 个人 — C++ 知识点的系统整理（C++）
- **B** [SmartKeyerror](https://smartkeyerror.com/) · 个人 — 知其然而知其所以然的系统与语言笔记（Rust、系统、编程语言）
- **B** [Linux 内核之旅](https://www.kerneltravel.net/) · 小团队 — Linux 内核学习路线与文章（Linux 内核）
- **B** [蜗窝科技](http://www.wowotech.net/) · 小团队 — Linux 内核子系统的中文深入分析（Linux 内核、电源管理）
- **B** [Lenciel](https://www.lenciel.com/) · 个人 — Lenciel 的技术与产品思考（技术、产品、创业）
- **B** [Java 技术栈](https://www.javastack.cn/) · 媒体 — Java 教程与面试资料（Java）
- **B** [良许教程网](https://www.lxlinux.net/) · 小团队 — Linux 命令与 Shell 的入门教程（Linux、命令行）
- **B** [二丫讲梵](https://wiki.eryajf.net/) · 小团队 — 体系化的运维与编程知识库，长期更新学习周刊（运维、Kubernetes、Docker、学习周刊）
- **B** [est の 输入 输出和出入](https://blog.est.im/) · 个人 — 长期更新的个人博客，记录技术、产品与互联网观察，文章量大（编程、创业、互联网观察）
- **B** [豌豆花下猫（Python猫）](https://pythoncat.top/) · 个人 — “Python 为什么系列”与 PEP 中文翻译，附 Python 潮流周刊（Python、PEP 翻译、周刊）
- **B** [XINDOO的博客](https://zxs.io/) · 个人 — 十余年技术博客，覆盖 Java、算法与系统原理（Java、算法、计算机原理）
- **B** [谢乾坤 · Kingname](https://kingname.info/) · 个人 — 《Python 爬虫开发 从入门到实战》作者的技术与认知升级文章（Python、爬虫、数据挖掘、AI 应用）
- **B** [卡瓦邦噶！](https://www.kawabangga.com/) · 个人 — 声明不含 AI 生成内容的原创博客，Vim、Python 系列与运维方法论有深度（SRE、Vim、Python、运维方法论）
- **B** [依云's Blog](https://blog.lilydjwg.me/) · 个人 — 关于 Linux 系统、安全与开源软件的技术笔记（Linux、系统编程、开源）
- **B** [剑毅阁志 - 王福强的博客](https://afoo.me/) · 个人 — 《Spring 揭秘》作者、架构师关于架构与研发管理的思考（软件架构、创业、技术管理）
- **C** [ibireme](https://blog.ibireme.com/) · 个人 — iOS 渲染与性能的经典文章（iOS、渲染） `已停更`
- **C** [张涛的开源实验室](https://kymjs.com/) · 个人 — Android 开源项目作者的技术博客（Android、开源）
- **C** [颜海镜](https://yanhaijing.com/) · 个人 — 前端工程师的长期技术博客（前端、JavaScript）
- **C** [清霜之辰](https://h89.cn/) · 个人 — 源码级拆解 Android Framework 与端侧 AI 部署，附真机数据（Android 系统、车载座舱、端侧 AI）
- **C** [土法炼钢兴趣小组](https://quant67.com/) · 个人 — 按工程问题组织的内核、存储、网络与 LLM 基础设施笔记（Linux 内核、存储与网络、LLM 基础设施）

<a id="frontend"></a>

### 前端、设计与交互（40）

- **S** [Josh W. Comeau](https://www.joshwcomeau.com/) · 个人 — 把 CSS 与 React 讲得最有趣的交互式博客（CSS、React、交互式教学）
- **S** [Dan Abramov](https://overreacted.io/) · 个人 — React 核心开发者的个人文章（React、JavaScript、写作）
- **S** [Lea Verou](https://lea.verou.me/) · 个人 — CSS 工作组受邀专家的研究与文章（CSS、颜色、开源）
- **S** [Butterick's Practical Typography](https://practicaltypography.com/) · 个人 — 网页上最实用的排版指南（排版、字体、写作）
- **S** [Nielsen Norman Group](https://www.nngroup.com/articles/) · 小团队 — 循证 UX 研究最权威的文章库（UX 研究、可用性）
- **S** [Smashing Magazine](https://www.smashingmagazine.com/) · 小团队 — 前端与设计的深度长文老牌杂志（前端、设计、性能）
- **S** [MDN Web Docs](https://developer.mozilla.org/) · 公司团队 — Web 技术最权威的参考文档（Web 标准、参考文档）
- **S** [张鑫旭的博客](https://www.zhangxinxu.com/) · 个人 — 中文 CSS 文章的代表站点（CSS、前端）
- **A** [Addy Osmani](https://addyosmani.com/) · 个人 — Chrome 团队工程师的工程与性能笔记（性能、Chrome、工程）
- **A** [Harry Roberts](https://csswizardry.com/) · 个人 — CSS 工程化最有影响力的顾问博客（CSS 架构、性能）
- **A** [Sara Soueidan](https://www.sarasoueidan.com/) · 个人 — SVG 与可访问性的深度教程（SVG、可访问性、CSS）
- **A** [Jake Archibald](https://jakearchibald.com/) · 个人 — Google 工程师的技术漫画与深度文章（JavaScript、性能、漫画）
- **A** [Robin Rendle](https://robinrendle.com/) · 个人 — 关于网页设计与排版的好看又好读的随笔（网页、排版、写作）
- **A** [Baymard Institute](https://baymard.com/blog) · 小团队 — 电商用户体验的实证研究（电商 UX、可用性研究）
- **A** [CSS-Tricks](https://css-tricks.com/) · 小团队 — CSS 学习者绕不开的站点（CSS、前端）
- **A** [web.dev](https://web.dev/) · 公司团队 — Google 团队的现代 Web 最佳实践（性能、PWA、最佳实践）
- **A** [Kent C. Dodds](https://kentcdodds.com/) · 个人 — React 与测试实践的代表作者（React、测试）
- **A** [Emil Kowalski](https://emilkowal.ski/) · 个人 — 界面动效与细节的教科书级讲解（动画、界面细节）
- **A** [Anthony Fu](https://antfu.me/) · 个人 — Vite 与 Vue 生态核心贡献者（Vue、Vite、开源）
- **A** [Don Norman (jnd.org)](https://jnd.org/) · 个人 — 《设计心理学》作者的文章（设计、认知）
- **A** [Julie Zhuo](https://juliezhuo.com/) · 个人 — Facebook 前设计 VP 的产品与设计文章（产品设计、管理）
- **A** [Chrome for Developers](https://developer.chrome.com/blog) · 公司团队 — Chrome 团队的 Web 平台更新与深度文章（浏览器、Web API）
- **A** [小胡子哥 Barret Lee](https://www.barretlee.com/) · 个人 — 前端与工程化的长期中文博客（前端、工程）
- **A** [优设](https://www.uisdc.com/) · 媒体 — 中文设计师最常逛的设计站（UI 设计、教程）
- **A** [The Type](https://www.thetype.com/) · 小团队 — 关于字体与数字文化的中文独立刊物（字体、排版、数字文化）
- **B** [Ahmad Shadeed](https://ishadeed.com/) · 个人 — CSS 实战案例的细致拆解（CSS、调试、可访问性）
- **B** [Manuel Matuzović](https://www.matuzo.at/) · 个人 — 可访问性问题的持续记录（HTML、可访问性）
- **B** [Heydon Pickering](https://heydonworks.com/) · 个人 — 幽默而深刻的可访问性写作（可访问性、CSS）
- **B** [Adrian Roselli](https://adrianroselli.com/) · 个人 — 可访问性与语义化的长期倡导者（可访问性、HTML）
- **B** [Bruce Lawson](https://www.brucelawson.co.uk/) · 个人 — Web 标准的直率布道者（Web 标准、可访问性）
- **B** [Surma](https://surma.dev/) · 个人 — Google 工程师的硬核 Web 文章（Web、WebGPU、工具链）
- **B** [Una Kravets](https://una.im/) · 个人 — CSS 新特性的热情讲解者（CSS、界面工程）
- **B** [Bramus Van Damme](https://www.bram.us/) · 个人 — Chrome 团队工程师的技术速递（CSS、JavaScript、Chrome）
- **B** [Michelle Barker](https://css-irl.info/) · 个人 — CSS 实战问题的深入解析（CSS、布局）
- **B** [Temani Afif](https://css-tip.com/) · 个人 — CSS 奇技与底层原理的高产作者（CSS 技巧）
- **B** [Mark Erikson](https://blog.isquaredsoftware.com/) · 个人 — Redux 维护者的深度文章（Redux、React）
- **B** [Guillermo Rauch](https://rauchg.com/) · 个人 — Next.js 作者的随笔（Next.js、前端）
- **B** [Lee Robinson](https://leerob.com/) · 个人 — Vercel 团队的前端与 AI 实践（Next.js、AI、产品）
- **B** [Flavio Copes](https://flaviocopes.com/) · 个人 — 覆盖面极广的前端教程站（JavaScript、教程）
- **B** [Luke Wroblewski](https://www.lukew.com/) · 个人 — 表单与移动设计的权威文章（表单设计、移动优先）

<a id="product"></a>

### 产品、创业与独立开发（24）

- **S** [Paul Graham](https://paulgraham.com/) · 个人 — Y Combinator 创始人的经典文集（创业、写作、思考）
- **S** [Lenny's Newsletter](https://www.lennysnewsletter.com/) · 个人 — 订阅量最大的产品通讯，深度访谈与实操并重（产品、增长、AI）
- **S** [Derek Sivers](https://sive.rs/) · 个人 — CD Baby 创始人的极短而深刻的笔记（创业、人生）
- **A** [Indie Hackers](https://www.indiehackers.com/) · 社区 — 独立开发者公开收入与经验的社区（独立开发、订阅收入）
- **A** [DHH](https://world.hey.com/dhh) · 个人 — Rails 创始人的工程与经营随笔（Rails、创业、远程办公）
- **A** [SVPG](https://www.svpg.com/) · 小团队 — Marty Cagan 团队的产品管理文章（产品发现、产品管理）
- **A** [Andrew Chen](https://andrewchen.co/) · 个人 — a16z 合伙人的增长与产品写作（增长、消费者产品）
- **A** [Pieter Levels](https://levelsio.com/) · 个人 — 公开收入与自动化产品的先驱（独立开发、数字游民）
- **A** [First Round Review](https://review.firstround.com/) · 小团队 — 创业公司创始人与高管的深度访谈（创业、领导力、产品）
- **A** [Naval](https://nav.al/) · 个人 — Naval Ravikant 的格言与长文（创业、财富、幸福）
- **A** [图拉鼎](https://imtx.me/) · 个人 — 老牌独立开发者的产品与生活记录（独立开发、Mac）
- **B** [Sam Altman](https://blog.samaltman.com/) · 个人 — OpenAI CEO 的创业与思考笔记（创业、AI、能源） `低频更新`
- **B** [Gibson Biddle](https://www.gibsonbiddle.com/) · 个人 — Netflix 与 Etsy 前产品 VP 的产品战略写作（产品战略）
- **B** [Reforge](https://www.reforge.com/blog) · 小团队 — 产品与增长从业者的深度博客（产品、增长、职业）
- **B** [Elad Gil](https://blog.eladgil.com/) · 个人 — 创业者与投资人视角的 AI 观察（创业、AI 投资）
- **B** [The Personal MBA](https://personalmba.com/) · 个人 — Josh Kaufman 的商业思维手册（商业思维）
- **B** [Tony Dinh](https://www.tonydinh.com/) · 个人 — Typing Mind 作者的公开构建记录（独立开发、AI）
- **B** [Marc Lou](https://marclou.com/) · 个人 — 独立开发者的快速发布与产品实验（独立开发、AI）
- **B** [Tw93](https://tw93.fun/) · 个人 — 独立开发者的工具与生活博客（独立开发、效率工具）
- **B** [ezindie](https://www.ezindie.com/) · 个人 — 已出 170 期的独立开发变现周刊，附产品库与实战案例（独立开发、产品变现、周刊）
- **B** [Aswath Damodaran](https://pages.stern.nyu.edu/~adamodar/) · 个人 — “估值大师”的讲义、数据与博客（估值、公司财务）
- **C** [Ken Norton](https://www.kenorton.com/) · 个人 — 产品经理经典长文的作者（产品管理） `低频更新`
- **C** [Hunter Walk](https://hunterwalk.com/) · 个人 — 风投人关于产品与创业的随笔（风投、产品）
- **C** [Rob Walling](https://robwalling.com/) · 个人 — 面向初创者的 SaaS 创业写作（SaaS、创业）

<a id="learning"></a>

### 学习方法、知识管理与数字花园（26）

- **S** [Maggie Appleton](https://maggieappleton.com/) · 个人 — 数字花园概念的传播者，文章配图精美（数字花园、设计工程）
- **S** [Andy Matuschak](https://andymatuschak.org/) · 个人 — Evergreen Notes 的提出者，笔记与学习研究（常青笔记、学习科学）
- **S** [Cal Newport](https://calnewport.com/) · 个人 — 《深度工作》作者的长期博客（深度工作、注意力）
- **A** [Farnam Street](https://fs.blog/) · 个人 — 心智模型与决策思维最流行的博客（心智模型、决策）
- **A** [Anne-Laure Le Cunff](https://nesslabs.com/) · 个人 — 把认知科学变成可执行的学习方法（神经科学、元认知）
- **A** [Tiago Forte (Forte Labs)](https://fortelabs.com/) · 个人 — 《打造第二大脑》作者的方法论（第二大脑、效率）
- **A** [Craig Mod](https://craigmod.com/) · 个人 — 关于书籍、设计与行走的长篇随笔（阅读、写作、行走）
- **A** [David Perell](https://perell.com/) · 个人 — Write of Passage 创始人的写作思考（写作、在线教育）
- **A** [Austin Kleon](https://austinkleon.com/) · 个人 — 《Steal Like an Artist》作者的创作随笔（创作、分享）
- **A** [James Clear](https://jamesclear.com/) · 个人 — 《原子习惯》作者的文章库（习惯、写作）
- **A** [Scott H. Young](https://www.scotthyoung.com/) · 个人 — Ultralearning 作者的学习实验（学习法、自学）
- **A** [产品沉思录](https://pmthinking.com/) · 小团队 — 少楠的产品与思维精选通讯（产品、思维、精选）
- **B** [Ali Abdaal](https://aliabdaal.com/) · 个人 — 把效率研究讲得轻松的创作者（效率、学习）
- **B** [Mark Manson](https://markmanson.net/) · 个人 — 直率的人生与写作文章（人生策略、写作）
- **B** [Nick Milo](https://www.linkingyourthinking.com/) · 个人 — LINKING YOUR THINKING 方法创始人（笔记、链接思考）
- **B** [Tom Critchlow](https://tomcritchlow.com/) · 个人 — 关于网络写作与数字花园的实验（数字花园、网络写作）
- **B** [Chris Aldrich](https://boffosocko.com/) · 个人 — IndieWeb 与个人知识管理的长期实践者（IndieWeb、笔记）
- **B** [Robb Knight](https://rknight.me/) · 个人 — 独立网站与工具的持续建设者（独立网络、开发）
- **B** [Manuel Moreale](https://manuelmoreale.com/) · 个人 — 为个人博客奔走呼唤的写作者（博客、独立网络）
- **B** [PKMer](https://pkmer.cn/) · 社区 — 中文 Obsidian 与知识管理社区（Obsidian、知识管理）
- **B** [Obsidian 文档咖啡豆版](https://obsidian.vip/) · 小团队 — 中文 Obsidian 文档与使用技巧（Obsidian、知识管理）
- **B** [书伴](https://kindlefere.com/) · 个人 — 电子书与 Kindle 技巧的中文站（电子书、阅读）
- **C** [Nat Eliason](https://www.nateliason.com/) · 个人 — 阅读面极广的写作者（学习、写作）
- **C** [Joel Hooks](https://joelhooks.com/) · 个人 — Egghead 联合创始人的笔记（学习、创作）
- **C** [Raptitude](https://www.raptitude.com/) · 个人 — 关于日常生活的长期随笔（习惯、生活哲学）
- **C** [Zen Habits](https://zenhabits.net/) · 个人 — Leo Babauta 的极简生活博客（极简、习惯）

<a id="curation"></a>

### 精选导读、通讯与科技媒体（30）

- **S** [Kottke.org](https://kottke.org/) · 个人 — 持续二十多年的链接博客鼻祖（链接博客、设计、文化）
- **S** [The Browser](https://thebrowser.com/) · 个人 — 每天只推荐五篇好文章的付费通讯（每日五篇精选）
- **S** [Dense Discovery](https://www.densediscovery.com/) · 个人 — Kai Brach 每周一封的克制精选（科技、设计、伦理）
- **S** [Hacker News](https://news.ycombinator.com/) · 社区 — 技术圈最重要的链接与讨论社区（技术社区）
- **S** [Daring Fireball](https://daringfireball.net/) · 个人 — John Gruber 写了二十年的 Apple 评论（Apple、科技）
- **S** [LWN.net](https://lwn.net/) · 媒体 — 内核与自由软件新闻最可靠的报道来源（Linux、内核、安全）
- **S** [少数派](https://sspai.com/) · 媒体 — 中文效率工具与数字生活的头部媒体（效率、工具、数字生活）
- **A** [Not Boring](https://www.notboring.co/) · 个人 — Packy McCormick 的深度商业科技通讯（科技、商业）
- **A** [The Diff](https://www.thediff.co/) · 个人 — Byrne Hobart 每日一篇的科技与金融分析（科技、金融）
- **A** [Platformer](https://www.platformer.news/) · 个人 — Casey Newton 的科技新闻通讯（科技、平台）
- **A** [MIT Technology Review](https://www.technologyreview.com/) · 媒体 — 麻省理工旗下科技媒体的深度报道（科技、深度报道）
- **A** [ACM Queue](https://queue.acm.org/) · 小团队 — ACM 面向实践者的软件工程刊物（软件工程、实践）
- **A** [Lobsters](https://lobste.rs/) · 社区 — 邀请制的技术链接社区，讨论质量高（技术社区）
- **A** [InfoQ](https://www.infoq.com/) · 媒体 — 面向架构师的软件技术媒体（软件架构、敏捷）
- **A** [Six Colors](https://sixcolors.com/) · 个人 — Jason Snell 的 Apple 深度评论（Apple）
- **A** [MacStories](https://www.macstories.net/) · 个人 — Federico Viticci 的 Apple 与工作流（Apple、效率）
- **A** [Pointer](https://www.pointer.io/) · 个人 — 每周精选的软件工程阅读清单（工程、阅读清单）
- **A** [JavaScript Weekly](https://javascriptweekly.com/) · 小团队 — JavaScript 每周精选（JavaScript）
- **A** [PyCoder's Weekly](https://pycoders.com/) · 小团队 — Python 每周精选（Python）
- **A** [Postgres Weekly](https://postgresweekly.com/) · 小团队 — PostgreSQL 每周精选（PostgreSQL）
- **A** [机器之心](https://www.jiqizhixin.com/) · 媒体 — 中文 AI 资讯与论文解读的头部媒体（AI 资讯、论文）
- **A** [InfoQ 中文站](https://www.infoq.cn/) · 媒体 — 中文软件研发领域的深度媒体（软件架构、研发）
- **A** [小众软件](https://www.appinn.com/) · 个人 — 十余年持续更新的软件推荐站（软件、效率）
- **A** [MetaFilter](https://www.metafilter.com/) · 社区 — 老牌高质量链接社区（社区、链接）
- **B** [Recomendo](https://www.recomendo.com/) · 个人 — Kevin Kelly 等人每周六条推荐（推荐、工具）
- **B** [Kevin Kelly](https://kk.org/) · 个人 — 《失控》作者的随笔与推荐（科技、长期主义）
- **B** [Arts & Letters Daily](https://www.aldaily.com/) · 小团队 — 每天更新的人文思想链接（人文、思想）
- **B** [Open Culture](https://www.openculture.com/) · 小团队 — 免费的公开课与文化资源精选（公开课、文化资源）
- **B** [TidBITS](https://tidbits.com/) · 小团队 — Apple 领域最早的电子刊物之一（Apple）
- **B** [The Sunday Long Read](https://sundaylongread.com/) · 个人 — 每周最佳长文精选（长文精选）

<a id="science"></a>

### 数学、科学与数据可视化（32）

- **S** [3Blue1Brown](https://www.3blue1brown.com/) · 个人 — 把数学讲出直觉的动画课程（数学、可视化、视频）
- **S** [Bret Victor](https://worrydream.com/) · 个人 — Inventing on Principle，可探索解释的思想源头（可探索的解释、界面）
- **S** [Nicky Case](https://ncase.me/) · 个人 — 把复杂系统做成可玩的小网页（可探索的解释、游戏）
- **S** [The Pudding](https://pudding.cool/) · 小团队 — 用网页讲文化现象的视觉随笔（数据叙事、视觉随笔）
- **S** [Wait But Why](https://waitbutwhy.com/) · 个人 — 用火柴人画长文的传奇博客（长文、科普、思考）
- **S** [Scott Aaronson](https://scottaaronson.blog/) · 个人 — 量子计算最有影响力的个人博客（量子计算、复杂度）
- **S** [Terence Tao](https://terrytao.wordpress.com/) · 个人 — 菲尔兹奖得主的数学博客（数学）
- **S** [Quanta Magazine](https://www.quantamagazine.org/) · 小团队 — 科学与数学报道的最高水准（科学、数学、科普）
- **S** [Aeon](https://aeon.co/) · 媒体 — 长篇思想随笔的顶级刊物（哲学、科学、思想）
- **S** [Our World in Data](https://ourworldindata.org/) · 小团队 — 把全球重大问题的数据做成可交互图表（数据、全球问题）
- **A** [Works in Progress](https://worksinprogress.co/) · 小团队 — 关于进步何以发生的图文研究（进步、经济、科技）
- **A** [From Data to Viz](https://www.data-to-viz.com/) · 小团队 — 按数据类型选择图表的决策指南（数据可视化、选图）
- **A** [卢昌海](https://www.changhai.org/) · 个人 — 中文里最优雅的物理与数学随笔（物理、数学、科普）
- **A** [FlowingData](https://flowingdata.com/) · 个人 — Nathan Yau 的数据可视化博客（数据可视化、R）
- **A** [Storytelling with Data](https://www.storytellingwithdata.com/) · 小团队 — 让图表讲清楚事情的方法论（数据沟通）
- **A** [Mike Bostock](https://bost.ocks.org/mike/) · 个人 — D3 作者的文章与可探索解释（D3、数据可视化）
- **A** [Datawrapper Blog](https://www.datawrapper.de/blog) · 小团队 — 数据可视化团队的经验文章（数据可视化）
- **A** [Sean Carroll](https://preposterousuniverse.com/blog/) · 个人 — 理论物理学家的科普与哲学博客（物理、宇宙学、哲学）
- **A** [Evan Miller](https://www.evanmiller.org/) · 个人 — 如何不被统计骗到的方法论名文（统计、实验方法）
- **A** [统计之都](https://cosx.org/) · 社区 — 中文统计与数据科学社区（统计、数据科学）
- **B** [Mathigon](https://mathigon.org/) · 小团队 — 交互式数学课程与图形计算器（数学、交互课程）
- **B** [BetterExplained](https://betterexplained.com/) · 个人 — 把数学讲出直觉的文章库（数学直觉）
- **B** [Math3ma](https://www.math3ma.com/) · 个人 — 把抽象数学讲得美的个人博客（数学、范畴论）
- **B** [Explorable Explanations](https://explorabl.es/) · 社区 — 可探索解释的作品目录（可探索的解释）
- **B** [Tim Gowers](https://gowers.wordpress.com/) · 个人 — 菲尔兹奖得主的数学博客（数学）
- **B** [Derek Lowe (In the Pipeline)](https://www.science.org/blogs/pipeline) · 个人 — 药物化学行业最有名的博客（药物化学、制药）
- **B** [Nautilus](https://nautil.us/) · 媒体 — 把科学与文化连起来的科普杂志（科学、文化）
- **B** [Gapminder](https://www.gapminder.org/) · 小团队 — 汉斯·罗斯林留下的事实认知工具（数据、事实认知）
- **B** [The Conversation](https://theconversation.com/us) · 媒体 — 学者撰写的新闻解读，多语言版本（学术解读）
- **B** [知识分子](https://zhishifenzi.com/) · 媒体 — 科学、人文与思想类的中文平台（科学、人文）
- **C** [Information is Beautiful](https://informationisbeautiful.net/) · 个人 — 大卫·麦克坎德莱斯的信息图（信息图）
- **C** [D3 Graph Gallery](https://d3-graph-gallery.com/) · 小团队 — 按图表类型索引的 D3 示例库（D3、图表代码）

<a id="security"></a>

### 安全、密码学与系统底层（20）

- **S** [Schneier on Security](https://www.schneier.com/) · 个人 — 安全领域最有影响力的个人博客（安全、隐私、密码学）
- **S** [Krebs on Security](https://krebsonsecurity.com/) · 个人 — 网络安全调查报道的标杆（网络安全、调查报道）
- **S** [Troy Hunt](https://www.troyhunt.com/) · 个人 — Have I Been Pwned 作者的安全博客（安全、Have I Been Pwned）
- **S** [Matthew Green](https://blog.cryptographyengineering.com/) · 个人 — 约翰霍普金斯密码学家的加密与隐私评述（密码学、隐私）
- **S** [Google Project Zero](https://projectzero.google/) · 公司团队 — Google 漏洞研究团队的技术文章（漏洞研究）
- **S** [PortSwigger Research](https://portswigger.net/research) · 公司团队 — Burp 团队高质量的 Web 安全研究（Web 安全、研究）
- **A** [kuketz-blog](https://www.kuketz-blog.de/) · 个人 · 德文 — 德语圈最严谨的隐私与安全博客（隐私、安全）
- **A** [徳丸浩の日記](https://blog.tokumaru.org/) · 个人 · 日文 — 日本 Web 安全领域最有影响力的技术博客（Web 安全、日语）
- **A** [The Citizen Lab](https://citizenlab.ca/) · 小团队 — 多伦多大学针对定向攻击与隐私的调查研究（定向攻击、隐私研究）
- **A** [DEVCORE Blog](https://devco.re/blog/) · 小团队 — 台湾 DEVCORE 的漏洞研究文章（渗透测试、漏洞研究）
- **A** [zerforschung](https://zerforschung.org/) · 小团队 · 德文 — 德语安全研究团队的原创逆向与数据泄露披露（逆向工程、数据泄露）
- **A** [hackplayers](https://www.hackplayers.com/) · 个人 · 西班牙文 — 由两位作者维护的西语安全博客，漏洞分析与攻击技术文章密集（安全、Hacking、漏洞）
- **B** [LiveOverflow](https://liveoverflow.com/) · 个人 — 把二进制安全讲得像侦探剧（二进制安全、视频）
- **B** [Soatok's Blog](https://soatok.blog/) · 个人 — 年轻密码学实现者的犀利长文（密码学、实现安全）
- **B** [Talos Intelligence](https://blog.talosintelligence.com/) · 公司团队 — Cisco 威胁研究团队的深度报告（威胁研究）
- **B** [Securelist (Kaspersky)](https://securelist.com/) · 公司团队 — APT 与恶意代码研究的经典来源（威胁研究、APT）
- **B** [安全客](https://www.anquanke.com/) · 媒体 — 中文安全资讯与技术文章站（安全资讯、技术）
- **B** [FreeBuf](https://www.freebuf.com/) · 媒体 — 中文网络安全行业媒体（安全资讯、技术）
- **B** [Daniel Miessler](https://danielmiessler.com/) · 个人 — 持续十余年的安全与 AI 周报（AI 安全、Unsupervised Learning）
- **B** [Orange Tsai](https://blog.orange.tw/) · 个人 — DEVCORE 研究员的重磅漏洞复盘（Web 安全、利用研究）

<a id="humanities"></a>

### 人文、思想与写作（22）

- **S** [Astral Codex Ten (Scott Alexander)](https://www.astralcodexten.com/) · 个人 — 当代最会写长文的博学写作者（思想、医学、社会）
- **S** [The Marginalian (Maria Popova)](https://www.themarginalian.org/) · 个人 — 持续近二十年的文化随笔与书摘（阅读、艺术、思想）
- **S** [LessWrong](https://www.lesswrong.com/) · 社区 — 理性主义社区的核心讨论区（理性、AI、认识论）
- **S** [Marginal Revolution](https://marginalrevolution.com/) · 个人 — 两位经济学家每天更新的链接与评论（经济学、思想）
- **A** [Noahpinion (Noah Smith)](https://www.noahpinion.blog/) · 个人 — 经济学家的经济与科技长文（经济、科技、日本）
- **A** [Edge.org](https://www.edge.org/) · 小团队 — 各领域思想家的年度提问与对话（思想、科学、对话）
- **A** [Long Now](https://longnow.org/ideas/) · 小团队 — 长线思考基金会的文章与讲座（长期主义、文明）
- **A** [Roots of Progress](https://rootsofprogress.org/) · 小团队 — Jason Crawford 关于人类进步的研究与书评（进步研究、历史）
- **A** [Overcoming Bias (Robin Hanson)](https://www.overcomingbias.com/) · 个人 — 经济学家关于偏见与未来的长期博客（经济学、未来）
- **A** [Psyche](https://psyche.co/) · 小团队 — Aeon 旗下关于心理与美好生活的杂志（心理学、生活）
- **A** [1000-Word Philosophy](https://1000wordphilosophy.com/) · 小团队 — 千字讲清一个哲学问题（哲学入门）
- **A** [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/) · 小团队 — 哲学最权威的开放百科（哲学参考）
- **B** [Slate Star Codex（存档）](https://slatestarcodex.com/) · 个人 — Astral Codex Ten 的前身，存档仍值得通读（思想、医学、社会） `已停更`
- **B** [The Unit of Caring](https://theunitofcaring.tumblr.com/) · 个人 — Ozy Brennan 关于伦理与理性主义的写作（伦理、理性）
- **B** [Slow Boring (Matt Yglesias)](https://www.slowboring.com/) · 个人 — 慢思考的政策分析通讯（政治、政策）
- **B** [Grasping Reality (Brad DeLong)](https://braddelong.substack.com/) · 个人 — 经济学家的经济史与政策长文（经济史、经济学）
- **B** [Grumpy Economist (John Cochrane)](https://johnhcochrane.blogspot.com/) · 个人 — 芝加哥经济学家的政策评论（经济学、金融）
- **B** [Paul Krugman](https://paulkrugman.substack.com/) · 个人 — 诺贝尔经济学奖得主的专栏（经济学、政策）
- **B** [Tim Harford](https://timharford.com/) · 个人 — 《卧底经济学家》作者的文章（经济学、写作）
- **B** [Collaborative Fund Blog](https://collabfund.com/blog/) · 小团队 — Morgan Housel 关于金钱与行为的短文（金钱、心理、决策）
- **C** [Ribbonfarm](https://ribbonfarm.com/) · 个人 — Venkatesh Rao 关于文明与软件的随笔（思想、文化、技术） `已停更`
- **C** [Melting Asphalt](https://meltingasphalt.com/) · 个人 — Kevin Simler 关于社会与心智的长文（社会、技术、演化） `已停更`

<a id="tutorials"></a>

### 教程与结构化知识库（36）

- **S** [freeCodeCamp](https://www.freecodecamp.org/) · 社区 — 免费的编程课程与技术文章库（编程、课程）
- **S** [roadmap.sh](https://roadmap.sh/) · 小团队 — 各技术方向的学习路线图（学习路线）
- **S** [Teach Yourself Computer Science](https://teachyourselfcs.com/) · 小团队 — 计算机科学自学路线的经典页面（计算机自学）
- **S** [Crafting Interpreters](https://craftinginterpreters.com/) · 小团队 — 免费在线的编译器实现教程（编译器、书籍）
- **S** [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) · 小团队 — 免费操作系统教材（操作系统、教材）
- **S** [System Design Primer](https://github.com/donnemartin/system-design-primer) · 小团队 — GitHub 上最系统的系统设计入门仓库（系统设计）
- **S** [The Missing Semester](https://missing.csail.mit.edu/) · 小团队 — MIT 教你学校没教的工具课（命令行、工具）
- **S** [CS 自学指南](https://csdiy.wiki/) · 社区 — 中文化的计算机自学路线与课程点评（计算机自学）
- **S** [廖雪峰的官方网站](https://www.liaoxuefeng.com/) · 个人 — 中文圈使用最广的编程教程站（Python、JavaScript、Git）
- **S** [OI Wiki](https://oi-wiki.org/) · 社区 — 竞赛编程知识库（算法、竞赛）
- **S** [Hello 算法](https://www.hello-algo.com/) · 个人 — 动画图解数据结构与算法的开源教程（算法、图解）
- **S** [JavaGuide](https://javaguide.cn/) · 个人 — Java 学习与面试的知识体系（Java、面试）
- **S** [小林 coding](https://www.xiaolincoding.com/) · 个人 — 图解计算机基础系列的作者（网络、操作系统、MySQL、Redis）
- **A** [The Odin Project](https://www.theodinproject.com/) · 小团队 — 免费开源的全栈 Web 开发课程（全栈、课程）
- **A** [Nand2Tetris](https://www.nand2tetris.org/) · 小团队 — 从与非门到俄罗斯方块的课程（计算机系统、课程）
- **A** [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/) · 个人 — socket 编程最经典的入门指南（网络编程、socket）
- **A** [Build Your Own X](https://github.com/codecrafters-io/build-your-own-x) · 小团队 — 自己实现数据库、Git、容器的教程合集（动手造轮子）
- **A** [现代 JavaScript 教程](https://zh.javascript.info/) · 小团队 — 被翻译成多语言的现代 JavaScript 教程（JavaScript）
- **A** [ECMAScript 6 入门](https://es6.ruanyifeng.com/) · 个人 — 阮一峰的 ES6 入门开源书（ES6）
- **A** [鸟哥的 Linux 私房菜](https://linux.vbird.org/) · 小团队 — 中文最经典的 Linux 入门书（Linux）
- **A** [动手学深度学习](https://zh.d2l.ai/) · 小团队 — 李沐等人的交互式深度学习教材（深度学习、李沐）
- **A** [CS50](https://cs50.harvard.edu/x/) · 小团队 — 哈佛最有名的计算机入门课（计算机科学、课程）
- **A** [MIT OpenCourseWare](https://ocw.mit.edu/) · 小团队 — 麻省理工的免费公开课（公开课）
- **A** [网道](https://wangdoc.com/) · 小团队 — 阮一峰主持的中文技术文档系列（JavaScript、TypeScript、文档）
- **A** [labuladong 的算法小抄](https://labuladong.online/) · 个人 — 算法框架化学习的中文站（算法）
- **A** [TLCL（Linux 命令行）](https://billie66.github.io/TLCL/) · 小团队 — The Linux Command Line 的中文翻译（Linux 命令行）
- **B** [Exercism](https://exercism.org/) · 小团队 — 带真人点评的编程练习平台（练习、代码点评）
- **B** [Refactoring.Guru](https://refactoring.guru/) · 小团队 — 重构与设计模式的图解教程（重构、设计模式）
- **B** [VisuAlgo](https://visualgo.net/en) · 小团队 — 数据结构与算法的可视化演示（算法可视化）
- **B** [Learn Git Branching](https://learngitbranching.js.org/) · 小团队 — 交互式的 Git 分支练习（Git）
- **B** [TypeScript 入门教程](https://ts.xcatliu.com/) · 个人 — 简明清晰的 TypeScript 入门（TypeScript）
- **B** [图解 React](https://react.iamkasong.com/) · 个人 — 图解 React 原理的中文站（React、源码）
- **B** [二哥的 Java 进阶之路](https://javabetter.cn/) · 小团队 — Java 进阶路线的中文教程（Java）
- **B** [代码随想录](https://programmercarl.com/) · 个人 — 按顺序刷算法题的路线（算法）
- **B** [Docker —— 从入门到实践](https://yeasy.gitbook.io/docker_practice) · 个人 — Docker 中文开源书（Docker）
- **B** [cppreference 中文](https://zh.cppreference.com/w/zh) · 小团队 — C++ 参考文档中文版（C++、参考）

<a id="team"></a>

### 顶级团队工程博客（28）

- **S** [Stripe Blog](https://stripe.com/blog) · 公司团队 — 工程与写作都一流的团队博客（支付、工程、设计）
- **S** [Cloudflare Blog](https://blog.cloudflare.com/) · 公司团队 — 把底层网络讲明白的高产团队博客（网络、边缘、安全）
- **S** [Netflix Tech Blog](https://netflixtechblog.com/) · 公司团队 — 流媒体巨头的技术实践（流媒体、分布式系统）
- **S** [Anthropic Engineering](https://www.anthropic.com/engineering) · 公司团队 — Claude 团队的工程实践文章（LLM、Agent、安全）
- **S** [OpenAI Cookbook](https://developers.openai.com/cookbook) · 公司团队 — 官方可运行的 LLM 应用示例库（LLM 应用、示例代码）
- **A** [Meta Engineering](https://engineering.fb.com/) · 公司团队 — 超大规模工程的实践（规模、基础设施）
- **A** [Shopify Engineering](https://shopify.engineering/) · 公司团队 — Rails 规模化的工程实践（Ruby、规模）
- **A** [Google Research Blog](https://research.google/blog/) · 公司团队 — Google 研究的官方博客（AI 研究）
- **A** [Google DeepMind Blog](https://deepmind.google/blog/) · 公司团队 — DeepMind 的研究与模型发布（AI 研究）
- **A** [Figma Blog](https://www.figma.com/blog/) · 公司团队 — 设计与工程结合的团队博客（设计、工程、产品）
- **A** [Vercel Blog](https://vercel.com/blog) · 公司团队 — 前端部署平台的工程与设计文章（前端、Next.js）
- **A** [GitHub Blog](https://blog.github.com/) · 公司团队 — GitHub 的工程与产品博客（开发工具、Copilot）
- **A** [ClickHouse Blog](https://clickhouse.com/blog) · 公司团队 — 分析型数据库的硬核博客（OLAP、数据库）
- **A** [DuckDB Blog](https://duckdb.org/news/) · 公司团队 — DuckDB 的发布说明与技术文章（OLAP、数据库）
- **A** [Neon Blog](https://neon.com/blog) · 公司团队 — 把 Postgres 内核讲清楚的团队博客（PostgreSQL、Serverless）
- **A** [Fly.io Blog](https://fly.io/blog) · 公司团队 — 小型云厂商的技术深度长文（基础设施、系统）
- **A** [Cerebras Blog](https://www.cerebras.ai/blog) · 公司团队 — 晶圆级 AI 芯片的工程博客（AI 硬件、推理）
- **A** [Langfuse Blog](https://langfuse.com/blog) · 公司团队 — LLM 应用的工程实践（LLM 工程、可观测性）
- **A** [Humanloop Blog](https://humanloop.com/blog) · 公司团队 — LLM 产品团队的实践笔记（LLM 工程、评估）
- **A** [美团技术团队](https://tech.meituan.com/) · 公司团队 — 国内本地生活领域的技术博客代表（本地生活、工程）
- **B** [Uber Engineering](https://www.uber.com/us/en/blog/engineering/) · 公司团队 — Uber 工程技术博客（地图、调度、ML）
- **B** [Discord Blog](https://discord.com/blog) · 公司团队 — Discord 的技术博客（实时、基础设施）
- **B** [Dropbox Tech](https://dropbox.tech/) · 公司团队 — Dropbox 的技术博客（存储、同步）
- **B** [Slack Engineering](https://slack.engineering/) · 公司团队 — Slack 的工程博客（协作、基础设施）
- **B** [Cognition Blog](https://cognition.com/blog) · 公司团队 — Devin 团队的开发日志（AI、Agent）
- **B** [Cursor Blog](https://cursor.com/blog) · 公司团队 — Cursor 团队的产品与工程文章（AI 编程）
- **B** [Supabase Blog](https://supabase.com/blog) · 公司团队 — Supabase 的工程与发布文章（PostgreSQL、开源）
- **B** [Confluent Blog](https://www.confluent.io/blog/) · 公司团队 — Kafka 原厂的工程博客（Kafka、流处理）

<a id="other-lang"></a>

### 其他语种科技站（47）

- **S** [Habr](https://habr.com/ru/) · 社区 · 俄文 — 俄语圈最大的技术社区（俄语、技术社区）
- **S** [Naver D2](https://d2.naver.com/) · 公司团队 · 韩文 — Naver 的工程技术博客（韩语、工程）
- **A** [Toss Tech](https://toss.tech/) · 公司团队 · 韩文 — Toss 的工程与设计文章（韩语、金融科技）
- **A** [Kakao Tech](https://tech.kakao.com/) · 公司团队 · 韩文 — Kakao 的技术博客（韩语、工程）
- **A** [Publickey](https://www.publickey1.jp/) · 媒体 · 日文 — 日语圈质量最高的科技新闻站之一（日语、科技新闻）
- **A** [Korben](https://korben.info/) · 个人 · 法文 — 法语圈最受欢迎的科技博客之一（法语、科技）
- **A** [Next INpact](https://next.ink/) · 媒体 · 法文 — 法语深度科技新闻（法语、科技政策）
- **A** [AkitaOnRails](https://akitaonrails.com/) · 个人 · 葡萄牙文 — 巴西最有影响力的开发者博客（葡语、Ruby）
- **A** [Niebezpiecznik](https://niebezpiecznik.pl/) · 小团队 · 波兰文 — 波兰语最重要的安全新闻站（波兰语、安全）
- **A** [Web Scratch](https://efcl.info/) · 个人 · 日文 — azu 的个人技术博客，持续记录开源工具开发与 AI 辅助工程实践（textlint、React/Vite、AI 辅助开发）
- **A** [t-wadaのブログ](https://t-wada.hatenablog.jp/) · 个人 · 日文 — 围绕 TDD 与自动化测试持续写作的个人博客，近期有 Claude Code 与 TDD 结合的实战（TDD、自动化测试、Claude Code）
- **A** [JavaScript Primer](https://jsprimer.net/) · 小团队 · 日文 — 日语开源 JavaScript 入门知识库，仍在持续更新（JavaScript、入门书、开源）
- **A** [기억보단 기록을](https://jojoldu.tistory.com/) · 个人 · 韩文 — 围绕应用实现与设计的韩语个人博客，附 IntelliJ 与 Spring Boot 指南（Spring Boot、AWS、数据库）
- **A** [netzpolitik.org](https://netzpolitik.org/) · 媒体 · 德文 — 定位为“数字自由权利媒体”的德语站点，每日多篇原创报道（数字权利、隐私、监控）
- **A** [MTU Ninja (Vincent Bernat)](https://vincent.bernat.ch/fr/blog) · 个人 · 法文 — 网络工程师的个人博客，BGP、DNS 等协议的深度文章（网络、BGP、DNS、Python）
- **A** [Записки программиста](https://eax.me/) · 个人 · 俄文 — 俄语圈知名的个人技术博客，主题为编程、电子、无线电与 3D 打印（编程、电子、无线电、3D 打印）
- **B** [LINE Engineering](https://engineering.linecorp.com/ko/) · 公司团队 · 韩文 — LINE 的工程技术博客（韩语、工程）
- **B** [Developpez.com](https://developpez.com/) · 社区 · 法文 — 法语开发者社区与教程（法语、开发）
- **B** [LinuxFr.org](https://linuxfr.org/) · 社区 · 法文 — 法语自由软件社区新闻站（法语、自由软件）
- **B** [Toidicodedao](https://toidicodedao.com/) · 个人 · 越南文 — 越南语编程与技术的知名博客（越南语、编程）
- **B** [أكاديمية حسوب](https://academy.hsoub.com/) · 小团队 · 阿拉伯文 — 阿拉伯语最系统的编程学习平台（阿拉伯语、编程教育）
- **B** [jgc.org](https://jgc.org/) · 个人 · 日文 — 日本工程师的硬件与复古计算博客（日语、硬件）
- **B** [はてなブックマーク テクノロジー](https://b.hatena.ne.jp/hotentry/it) · 社区 · 日文 — 日语圈科技热门链接（日语、科技聚合）
- **B** [Tproger](https://tproger.ru/) · 媒体 · 俄文 — 俄语编程与职业媒体（俄语、编程）
- **B** [Xakep](https://xakep.ru/) · 媒体 · 俄文 — 俄语安全杂志（俄语、安全）
- **B** [OpenNet](https://www.opennet.ru/) · 媒体 · 俄文 — 俄语开源与 Linux 新闻（俄语、开源）
- **B** [midu.dev](https://midu.dev/) · 个人 · 西班牙文 — 西语圈最受欢迎的前端创作者之一（西班牙语、前端）
- **B** [Microsiervos](https://www.microsiervos.com/) · 小团队 · 西班牙文 — 西语圈的科技奇闻博客（西班牙语、科技）
- **B** [Wwwhat's new](https://wwwhatsnew.com/) · 媒体 · 西班牙文 — 西语圈 App 与网络应用推荐（西班牙语、应用）
- **B** [Manual do Usuário](https://manualdousuario.net/) · 媒体 · 葡萄牙文 — 巴西最有口碑的科技博客之一（葡语、科技）
- **B** [Tecnoblog](https://tecnoblog.net/) · 媒体 · 葡萄牙文 — 巴西科技媒体（葡语、科技）
- **B** [Tableless](https://tableless.com.br/) · 社区 · 葡萄牙文 — 巴西前端开发社区（葡语、前端）
- **B** [Tweakers](https://tweakers.net/) · 媒体 · 荷兰文 — 荷兰语最大的科技与硬件社区（荷兰语、硬件）
- **B** [Frankwatching](https://www.frankwatching.com/) · 媒体 · 荷兰文 — 荷兰语数字营销与科技博客（荷兰语、营销科技）
- **B** [heise Developer](https://www.heise.de/developer) · 媒体 · 德文 — 德语圈的开发者技术杂志（德语、开发）
- **B** [Lupa.cz](https://www.lupa.cz/) · 媒体 · 捷克文 — 捷克语互联网与数字政策深度报道（捷克语、互联网）
- **B** [GeekNews](https://news.hada.io/) · 社区 · 韩文 — 韩国开发者们的科技链接社区（韩语、科技社区）
- **B** [Antyweb](https://antyweb.pl/) · 媒体 · 波兰文 — 波兰语科技新闻（波兰语、科技）
- **B** [Il Software](https://www.ilsoftware.it/) · 媒体 · 意大利文 — 意大利语老牌软件资讯站（意大利语、软件）
- **B** [Frandroid](https://www.frandroid.com/) · 媒体 · 法文 — 法语安卓与移动科技媒体（法语、安卓）
- **B** [渋谷駅前で働くデータサイエンティストのブログ](https://tjo.hatenablog.com/) · 个人 · 日文 — 数据科学家的个人博客，连续评析生成式 AI 与智能体的真实能力（数据科学、生成式 AI、智能体）
- **B** [ゆーすけべー日記](https://yusukebe.com/) · 个人 · 日文 — 个人开发日志，近期文章涉及 AI 与前端（AI、前端、Web 开发）
- **B** [$shibayu36->blog;](https://blog.shibayu36.org/) · 个人 · 日文 — LayerX 软件工程师的个人博客，围绕工程实践与阅读（软件工程、技术书、Go）
- **B** [ももいろテクノロジー](https://inaz2.hatenablog.com/) · 个人 · 日文 — 以 CTF writeup 与算法为主的个人安全博客（安全、CTF、密码学） `更新较少`
- **B** [@znz blog](https://blog.n-z.jp/) · 个人 · 日文 — 以 Ruby 工具链与 Debian 系统问题为主的技术备忘（Ruby、Debian、安全）
- **B** [詩と創作・思索のひろば](https://motemen.hatenablog.com/) · 个人 · 日文 — 个人博客，近期集中记录 Claude Code、Kaggle 竞赛与硬件实验（Claude Code、Kaggle、Go、硬件）
- **B** [azukiazusaのテックブログ2](https://azukiazusa.dev/) · 个人 · 日文 — 每周更新的前端开发个人博客（Web 开发、前端、周刊）
