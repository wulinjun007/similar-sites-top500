#!/usr/bin/env python3
"""加载、校验候选名单并生成最终产物。

数据格式（src/*.txt，每行一条，竖线分隔）:
    tier|lang|type|category|name|url|tags|why|note

用法:
    python3 -I tools/build.py check      校验并统计
    python3 -I tools/build.py urls       输出去重后的网址列表
    python3 -I tools/build.py build      合并验证结果，定稿并生成 README.md / sites.csv / sites.json
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = ROOT / "data"
TARGET = 500
# 每个品类的名额：保证全球与各主题的平衡，避免候选多的品类挤占其他品类
QUOTA = {"ai-eng": 40, "ai-research": 24, "ai-zh": 28, "eng-en": 55, "eng-zh": 48, "frontend": 40,
         "product": 24, "learning": 26, "curation": 30, "science": 32, "security": 20,
         "humanities": 22, "tutorials": 36, "team": 28, "other-lang": 47}

TIERS = OrderedDict([("S", "标杆"), ("A", "优秀"), ("B", "优质"), ("C", "值得收藏")])
LANGS = {"en": "英文", "zh": "中文", "ja": "日文", "ko": "韩文", "de": "德文", "fr": "法文",
         "es": "西班牙文", "ru": "俄文", "pt": "葡萄牙文", "it": "意大利文", "nl": "荷兰文",
         "pl": "波兰文", "cs": "捷克文", "vi": "越南文", "ar": "阿拉伯文"}
TYPES = {"个人": "个人", "小团队": "小团队", "媒体": "媒体", "社区": "社区", "公司团队": "公司团队"}
CATEGORIES = OrderedDict([
    ("ai-eng", "AI 工程与实践"),
    ("ai-research", "AI 研究、解读与通讯"),
    ("ai-zh", "AI 中文实践与知识库"),
    ("eng-en", "软件工程与编程（英文）"),
    ("eng-zh", "编程与工程（中文）"),
    ("frontend", "前端、设计与交互"),
    ("product", "产品、创业与独立开发"),
    ("learning", "学习方法、知识管理与数字花园"),
    ("curation", "精选导读、通讯与科技媒体"),
    ("science", "数学、科学与数据可视化"),
    ("security", "安全、密码学与系统底层"),
    ("humanities", "人文、思想与写作"),
    ("tutorials", "教程与结构化知识库"),
    ("team", "顶级团队工程博客"),
    ("other-lang", "其他语种科技站"),
])


def normalize(url: str) -> str:
    parts = urlsplit(url)
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/")
    return f"{host}{path}" + (f"?{parts.query}" if parts.query else "")


# 这些后缀下每个子域才是一个站点，平台本身的域名热度没有意义
PLATFORM_SUFFIXES = (
    "github.io", "github.com", "blogspot.com", "substack.com", "medium.com", "wordpress.com",
    "tumblr.com", "typepad.com", "hatena.ne.jp", "notion.site", "vercel.app", "netlify.app",
    "pages.dev", "gitbook.io", "readthedocs.io", "feishu.cn", "larksuite.com", "yuque.com",
    "zhihu.com", "csdn.net", "cnblogs.com", "jianshu.com", "dev.to", "hashnode.dev",
    "bearblog.dev", "neocities.org", "githubusercontent.com", "streamlit.app", "gitee.io",
    "oschina.io", "segmentfault.com", "juejin.cn", "douyin.com", "bilibili.com",
)
TWO_PART_SUFFIXES = (
    "co.uk", "org.uk", "me.uk", "com.br", "com.au", "net.au", "co.jp", "ne.jp", "or.jp", "ac.jp",
    "co.kr", "or.kr", "com.cn", "net.cn", "org.cn", "com.tw", "org.tw", "idv.tw", "com.hk",
    "org.hk", "com.sg", "co.in", "co.za", "com.mx", "com.ar", "co.nz", "co.il", "com.tr",
    "com.ua", "com.pl", "com.es", "co.at", "com.co", "com.pe", "com.ve", "com.ph",
)


def registrable(host: str) -> str:
    host = host.lower().rstrip(".")
    labels = host.split(".")
    if len(labels) > 2 and ".".join(labels[-2:]) in PLATFORM_SUFFIXES:
        return host
    for suffix in PLATFORM_SUFFIXES:
        if host.endswith("." + suffix):
            return host
    if len(labels) > 2 and ".".join(labels[-2:]) in TWO_PART_SUFFIXES:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def load_tranco():
    # 只保留本名单涉及的域名；完整榜单（约 22MB）未随名单分发，可到 tranco-list.eu 重新下载
    path = DATA / "tranco-ranks.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["ranks"]
    return {}


def tranco_of(record, ranks):
    """返回 (热度或 "platform", 注册域名, 是否平台托管, 是否为母域名下的子站)。"""
    host = urlsplit(record["url"]).netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    labels = host.split(".")
    base = ".".join(labels[-2:])
    if base in ("ne.jp", "co.jp", "or.jp", "ac.jp", "com.au", "com.br", "com.cn", "com.tw", "com.hk", "com.sg", "com.ua", "com.mx", "com.ar", "co.uk", "co.kr", "co.za", "co.nz", "co.in", "com.es", "com.tr", "com.co", "com.pe", "com.pl"):
        base = ".".join(labels[-3:])
    if base in PLATFORM_SUFFIXES:
        return "platform", host, True, False
    key = registrable(host)
    return ranks.get(key), key, False, host != key


def load():
    records, errors = [], []
    order = 0
    for path in sorted(SRC.glob("[0-9][0-9]-*.txt")):
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            fields = [field.strip() for field in line.split("|")]
            where = f"{path.name}:{number}"
            if len(fields) not in (8, 9):
                errors.append(f"{where}: 字段数 {len(fields)} → {line[:80]}")
                continue
            tier, lang, kind, category, name, url, tags, why = fields[:8]
            note = fields[8] if len(fields) == 9 else ""
            problem = None
            if tier not in TIERS:
                problem = f"评级 {tier}"
            elif lang not in LANGS:
                problem = f"语种 {lang}"
            elif kind not in TYPES:
                problem = f"类型 {kind}"
            elif category not in CATEGORIES:
                problem = f"品类 {category}"
            elif not url.startswith(("http://", "https://")):
                problem = "网址"
            if problem:
                errors.append(f"{where}: {problem} 非法 → {line[:80]}")
                continue
            order += 1
            records.append({"tier": tier, "lang": lang, "type": kind, "category": category,
                            "name": name, "url": url, "tags": tags, "why": why, "note": note,
                            "src": path.name, "order": order})
    # 去重：同一站点只保留一条（先出现者优先）
    seen, unique = set(), []
    for record in records:
        key = normalize(record["url"])
        if key in seen:
            errors.append(f"重复网址 {record['url']} ({record['name']})，已忽略")
            continue
        seen.add(key)
        unique.append(record)
    # 评级覆盖：tier-overrides.tsv 里一行一条 "名称 => 评级"，用来统一校准各档数量
    override_path = SRC / "tier-overrides.tsv"
    if override_path.exists():
        by_name = {}
        for record in unique:
            by_name.setdefault(record["name"], []).append(record)
        for number, line in enumerate(override_path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, _, tier = line.rpartition("=>")
            name, tier = name.strip(), tier.strip()
            if tier not in TIERS:
                errors.append(f"tier-overrides.tsv:{number}: 评级 {tier} 非法")
                continue
            matches = by_name.get(name, [])
            if len(matches) != 1:
                errors.append(f"tier-overrides.tsv:{number}: '{name}' 匹配到 {len(matches)} 条")
                continue
            matches[0]["tier"] = tier
    return unique, errors


def load_verification():
    results = {}
    path = DATA / "verify.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                results[item["url"]] = item
    # 本机网络访问不了、但经远程代取确认在线的站点
    remote_path = DATA / "remote-verified.json"
    if remote_path.exists():
        remote = json.loads(remote_path.read_text(encoding="utf-8"))
        for url, item in remote["sites"].items():
            local = results.get(url)
            if not local or int(local.get("status") or 0) not in (200, 301, 302, 303, 307, 308):
                results[url] = {"url": url, "status": "remote", "final_url": url, "title": item["title"],
                                "error": "", "method": "remote:" + item["via"],
                                "elapsed": local.get("elapsed", 0) if local else 0,
                                "checked_at": remote["checked_at"], "note": item.get("note", "")}
    return results


def is_alive(result) -> bool:
    status = result.get("status")
    if status == "remote":  # 远程代取确认在线
        return True
    if not str(status).isdigit():
        return False
    status = int(status)
    return status == 200 or status in (301, 302, 303, 307, 308) or status in (401, 403, 429)


def title_matches(name: str, title: str) -> bool:
    """名称里任一显著词出现在标题中即视为吻合（粗筛，供人工复核）。"""
    title_lower = (title or "").lower()
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9'\-]{3,}|[\u4e00-\u9fff]{2,}", name)
    for token in tokens:
        token_lower = token.lower()
        if token_lower in ("blog", "the", "with", "from", "and", "official", "website", "newsletter", "weekly"):
            continue
        if token_lower in title_lower:
            return True
    return False


def park_signals(title: str) -> bool:
    text = (title or "").lower()
    signals = ["domain for sale", "buy this domain", "parking", "registered at", "hugedomains",
               "godaddy", "namecheap.com", "this domain", "almost here", "域名出售", "域名停放", "not found", "404"]
    return any(signal in text for signal in signals)


def cmd_check(records, errors):
    for error in errors:
        print("!", error)
    print(f"records: {len(records)}")
    print("tiers:", dict(Counter(record["tier"] for record in records)))
    print("langs:", dict(Counter(record["lang"] for record in records)))
    print("types:", dict(Counter(record["type"] for record in records)))
    print("categories:")
    for key, label in CATEGORIES.items():
        count = sum(1 for record in records if record["category"] == key)
        print(f"  {key:12s} {label:20s} {count}")
    names = Counter(record["name"] for record in records)
    for name, count in names.items():
        if count > 1:
            print("! 重名", name)
    return 1 if errors else 0


def cmd_build(records):
    verification = load_verification()
    alive, dead, unverified = [], [], []
    for record in records:
        result = verification.get(record["url"])
        record["verify"] = result
        if not result:
            unverified.append(record)
        elif is_alive(result):
            alive.append(record)
        else:
            dead.append(record)
    print(f"alive {len(alive)}, dead {len(dead)}, unverified {len(unverified)}")

    # 定稿：每个品类有名额，品类内按评级 → 文件内顺序取前 N 个；名额没用完时用其余候选里评级最高的补齐
    def sort_key(record):
        return (list(TIERS).index(record["tier"]), list(CATEGORIES).index(record["category"]), record["order"])

    kept, rest = [], []
    for category in CATEGORIES:
        rows = sorted((record for record in alive if record["category"] == category), key=sort_key)
        take = QUOTA[category]
        kept.extend(rows[:take])
        rest.extend(rows[take:])
    shortfall = TARGET - len(kept)
    if shortfall > 0:
        rest.sort(key=sort_key)
        kept.extend(rest[:shortfall])
        rest = rest[shortfall:]
    alive, dropped = kept, rest
    alive.sort(key=sort_key)
    for rank, record in enumerate(alive, 1):
        record["rank"] = rank

    DATA.mkdir(exist_ok=True)
    ranks = load_tranco()
    rows = []
    for record in alive:
        verify = record["verify"] or {}
        status = verify.get("status", "")
        local_status = "" if status == "remote" else status
        method = "远程代取" if status == "remote" else ("反爬受限" if status in (401, 403, 429) else "本机直连")
        note = record["note"]
        if status == "remote" and verify.get("note"):
            note = (note + "；" if note else "") + verify["note"]
        rank, key, platform, sub = tranco_of(record, ranks)
        if platform:
            tranco_label = "平台托管"
        elif not rank:
            tranco_label = "未入前 100 万"
        elif sub:
            tranco_label = f"{key} 第 {rank} 名"
        else:
            tranco_label = rank
        rows.append({
            "排名": record["rank"], "评级": record["tier"], "品类": CATEGORIES[record["category"]],
            "名称": record["name"], "网址": record["url"], "最终地址": verify.get("final_url", ""),
            "语种": LANGS.get(record["lang"], record["lang"]), "类型": record["type"],
            "域名热度(Tranco)": tranco_label,
            "主题": record["tags"], "入选理由": record["why"], "备注": note,
            "HTTP": local_status, "页面标题": verify.get("title", ""),
            "核验方式": method, "核验日期": verify.get("checked_at", ""),
        })
    with open(ROOT / "sites.csv", "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(ROOT / "sites.json", "w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2)

    # 供人工复核：标题与名称对不上、被裁掉、死链
    with open(DATA / "review.md", "w", encoding="utf-8") as handle:
        handle.write("# 复核清单\n\n## 标题与名称不吻合（需人工确认是否换域名/停放/内容变更）\n\n")
        for record in alive:
            title = (record["verify"] or {}).get("title", "")
            if not title or not title_matches(record["name"], title) or park_signals(title):
                status = (record["verify"] or {}).get("status")
                handle.write(f"- {record['name']} | {record['url']} | HTTP {status} | {title or '(无标题)'}\n")
        handle.write("\n## 被裁掉（超出 500）\n\n")
        for record in dropped:
            handle.write(f"- [{record['tier']}] {record['name']} | {record['url']}\n")
        handle.write("\n## 死链或无法访问\n\n")
        for record in dead:
            verify = record["verify"]
            handle.write(f"- [{record['tier']}] {record['name']} | {record['url']} | HTTP {verify['status']} | {verify.get('error', '')} | {verify.get('final_url', '')}\n")
        handle.write("\n## 未核验\n\n")
        for record in unverified:
            handle.write(f"- {record['name']} | {record['url']}\n")
    print(f"final {len(alive)} (dropped {len(dropped)}) → sites.csv, sites.json, data/review.md")
    write_readme(alive, dead, dropped)
    return 0


METHODOLOGY = """## 这份名单怎么来的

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
- 合并后按域名去重，共得到 {candidates} 个候选。

### 3. 核验：每个网址都实际访问过

{checked_date} 对全部候选逐个发起了访问，记录 HTTP 状态、跳转后的最终地址和页面标题。连不上的再分两步确认，避免把网络问题误判成站点下线：

1. **直接访问**：取回首页并记录标题。返回 403/429 的多为反爬限制，保留但在 `核验方式` 列如实标注；
2. **查域名是否还在**：对访问失败的域名用公共 DNS 逐个查询。域名已不存在的（如 cooltools.org、linux.cn）、证书签给了别的域名的、跳到停放页的，确认下线并剔除；
3. **远程代取**：域名还在但本机连不上的，换一条远程通路取回页面，确认在线的才保留（6 个，如只有 IPv6 地址的 rachelbythebay.com）。

此外，凡是页面标题与站名对不上的都逐条人工复核，据此更正了约 40 个换了域名的地址（如 Draveness、OpenAI Cookbook），
并剔除了已关停或域名被改作他用的站（如 FiveThirtyEight、mlops.community）。

核验过程中共有 49 个候选被排除：35 个在复核时确认失效并已从名单移除，{dead} 个到最后仍无法访问。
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
"""


def write_readme(alive, dead, dropped):
    dead_count, dropped_count = len(dead), len(dropped)
    by_tier = Counter(record["tier"] for record in alive)
    by_lang = Counter(record["lang"] for record in alive)
    by_type = Counter(record["type"] for record in alive)
    checked = next((record["verify"]["checked_at"] for record in alive if record["verify"]), "")
    protected = sum(1 for record in alive if str((record["verify"] or {}).get("status")) in ("401", "403", "429"))
    remote_count = sum(1 for record in alive if (record["verify"] or {}).get("status") == "remote")
    redirected = sum(1 for record in alive if (record["verify"] or {}).get("final_url", "").rstrip("/") not in ("", record["url"].rstrip("/")))

    lines = []
    lines.append("# 类似 Oil Book 的高质量知识型网站 · 全球 500\n")
    lines.append("一份面向“个人主导、内容驱动、以实操和深度见长”的知识型网站名单。"
                 "每一条都实际访问核验过，附入选理由、评级和核验记录。\n")
    lines.append("## 在线浏览\n")
    lines.append("这份名单已做成可筛选的网站：<https://wulinjun007.github.io/similar-sites-top500/>。"
                 "每个站点一张卡片，取该站首页的截图与自述作为入口，支持按品类、评级、语种、类型筛选和搜索；"
                 "深色画廊版式，首屏是 6 张 S 级标杆拼图，卡片可打开快速预览逐站浏览。"
                 "设计取舍与参考出处见 [`DESIGN.md`](DESIGN.md)。\n")
    shots_path = ROOT / "_state" / "shots.json"
    if shots_path.exists():
        shots = json.loads(shots_path.read_text(encoding="utf-8"))
        with_shot = sum(1 for record in alive if (shots.get(record["url"]) or {}).get("status") == "ok")
        lines.append(f"缩略图与站点自述抓取于 {checked}：{with_shot} 个站点有首页截图，其余 {len(alive) - with_shot} 个"
                     "因人机验证未放行或本机网络无法直连，以占位卡显示。\n")
    lines.append("截图抓取与网站生成（需要本机 Chrome、Playwright、Pillow）：\n")
    lines.append("```bash\n"
                 "NODE_PATH=$(npm root -g) node tools/shoot.cjs sites.json _raw _state/shots.json --conc 5\n"
                 "python3 -I tools/flag.py sites.json _state/shots.json _raw\n"
                 "python3 -I tools/build_site.py sites.json _state/shots.json _raw .\n"
                 "```\n")
    lines.append("`shoot.cjs` 可反复运行，只补拍没有成功记录的站点；`flag.py` 列出空白页和没人机验证放行的截图，"
                 "这些站点在网站上显示为占位卡。\n")
    lines.append("| 文件 | 内容 |\n|---|---|\n"
                 "| `index.html` | 网站页面：500 张卡片静态渲染，筛选与快速预览在浏览器端完成 |\n"
                 "| `assets/` | 网站样式、脚本与图标 |\n"
                 "| `thumbs/` | 各站首页缩略图（800×500 与 400×250 两档 WebP） |\n"
                 "| `DESIGN.md` | 设计说明：版式方向、设计令牌、动效规则与参考项目 |\n"
                 "| `README.md` | 本文件：方法说明与完整目录 |\n"
                 "| `sites.csv` | 结构化数据（含 HTTP 状态、页面标题、最终地址、核验日期），可用 Excel 或脚本筛选 |\n"
                 "| `sites.json` | 同样的数据，JSON 格式 |\n"
                 "| `src/*.txt` | 候选名单源数据（竖线分隔），可在此基础上增删 |\n"
                 "| `tools/` | 核验脚本（`verify.py`）、名单生成（`build.py`）、首页截图（`shoot.cjs`）、网站生成（`build_site.py`），"
                 "以及截图质检用的可疑截图标记（`flag.py`）、联络表（`sheet.py`）、多轮截图汇总（`pick.py`）和单站诊断（`diag.cjs`） |\n"
                 "| `data/` | 核验原始记录、Tranco 排名映射、落选与复核清单（`review.md`）、三路发现的原始结果（`agents/`） |\n")
    lines.append("## 速览\n")
    lines.append(f"- 共 **{len(alive)}** 个站点，来自 {checked} 对 {len(alive) + dead_count + dropped_count} 个候选的核验"
                 f"（剔除 {dead_count} 个无法访问的{f'，另有 {dropped_count} 个因超出 500 被裁掉' if dropped_count else ''}）")
    lines.append(f"- 个人站点 {by_type['个人']} 个，小团队 {by_type['小团队']} 个，公司团队 {by_type['公司团队']} 个，"
                 f"媒体 {by_type['媒体']} 个，社区 {by_type['社区']} 个")
    lines.append(f"- 英文 {by_lang['en']} 个，中文 {by_lang['zh']} 个，其他语种 {len(alive) - by_lang['en'] - by_lang['zh']} 个")
    lines.append(f"- {protected} 个站点因反爬限制只拿到状态码、未取回页面标题；{remote_count} 个站点本机网络访问不了、经远程代取确认在线；"
                 f"{redirected} 个站点的最终地址与收录地址不同（见 `最终地址` 列）\n")
    lines.append("| 品类 | S | A | B | C | 合计 |\n|---|---|---|---|---|---|")
    for key, label in CATEGORIES.items():
        rows = [record for record in alive if record["category"] == key]
        counts = Counter(record["tier"] for record in rows)
        if rows:
            lines.append(f"| [{label}](#{key}) | {counts['S']} | {counts['A']} | {counts['B']} | {counts['C']} | {len(rows)} |")
    lines.append(f"| **合计** | {by_tier['S']} | {by_tier['A']} | {by_tier['B']} | {by_tier['C']} | **{len(alive)}** |\n")
    lines.append(METHODOLOGY.format(candidates=len(alive) + dead_count + dropped_count, checked_date=checked, dead=dead_count))
    lines.append("## 怎么用\n")
    lines.append("- 想系统学习：优先看 **教程与结构化知识库** 和各品类的 S 级站点；")
    lines.append("- 想找订阅源：在 `sites.csv` 里按 `品类`、`语种`、`类型` 筛选，`评级` 列可用于分级订阅；")
    lines.append("- 想研究这类网站本身（设计、信息架构、作者运营方式）：优先看 `类型` 为“个人”且 `评级` 为 S/A 的站点；")
    lines.append("- `备注` 列标了“已停更”的站点，存量内容仍有价值，但不要再期待更新。\n")
    # 未能核验的站点：域名还在，但连接被重置或超时，无法确认内容；如实列出，不计入 500
    unverifiable = []
    for record in dead:
        verify = record["verify"] or {}
        status, error = str(verify.get("status")), verify.get("error", "")
        if record["tier"] in ("S", "A", "B") and status == "0" and any(code in error for code in ("exit 35", "exit 28", "exit 52", "exit 92", "timed out", "Timeout")):
            unverifiable.append(record)
    if unverifiable:
        lines.append("## 附：未能核验的站点（未计入 500）\n")
        lines.append("下面这些站点在核验时连接被重置或超时，没能取回页面。它们**不在上面 500 个里**，因为“在线”没有得到确认；"
                     "域名目前仍然存在，其中多数应该是拒绝自动化访问，或只是核验所在网络不通。仅供参考，不构成推荐。\n")
        for record in sorted(unverifiable, key=lambda item: (list(TIERS).index(item["tier"]), item["order"])):
            lines.append(f"- [{record['name']}]({record['url']}) — {record['why']}")
        lines.append("")
    lines.append("## 目录\n")
    lines.append("每个品类内按 S → A → B → C 排列。条目格式：**评级** 名称 — 入选理由（主题）。\n")
    for key, label in CATEGORIES.items():
        rows = [record for record in alive if record["category"] == key]
        if not rows:
            continue
        lines.append(f"<a id=\"{key}\"></a>\n")
        lines.append(f"### {label}（{len(rows)}）\n")
        for record in rows:
            note = f" `{record['note']}`" if record["note"] else ""
            lang = "" if record["lang"] in ("en", "zh") else f" · {LANGS.get(record['lang'], record['lang'])}"
            lines.append(f"- **{record['tier']}** [{record['name']}]({record['url']}) · {record['type']}{lang} — "
                         f"{record['why']}（{record['tags']}）{note}")
        lines.append("")
    (ROOT / "README.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print("README.md written")


def cmd_ranks(records):
    """评级校准辅助：按评级列出域名热度，便于找出评级与影响力明显不符的站点。"""
    ranks = load_tranco()
    for tier in TIERS:
        rows = []
        for record in records:
            if record["tier"] != tier:
                continue
            rank, key, platform, sub = tranco_of(record, ranks)
            if platform:
                rank = 10 ** 7
            elif rank is None:
                rank = 5 * 10 ** 6
            rows.append((rank, record, key, sub))
        rows.sort(key=lambda item: -item[0])
        print(f"\n=== {tier}（{len(rows)}）===")
        print("  平台托管或母域名下的子站（热度不可比）:")
        for rank, record, key, sub in rows:
            if rank == 10 ** 7:
                print(f"    平台  {record['name']} [{key}]")
        print("  热度较低:")
        for rank, record, key, sub in rows:
            if rank == 5 * 10 ** 6:
                print(f"    未入榜  {record['name']} [{key}] {record['category']}")
            elif 200000 < rank < 10 ** 6:
                print(f"    {rank:8d} {record['name']} {record['category']}")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["check", "urls", "build", "ranks"])
    args = parser.parse_args()
    records, errors = load()
    if args.command == "check":
        return cmd_check(records, errors)
    if args.command == "urls":
        DATA.mkdir(exist_ok=True)
        (DATA / "urls.txt").write_text("\n".join(record["url"] for record in records) + "\n", encoding="utf-8")
        print(len(records), "urls →", DATA / "urls.txt")
        return 0
    if args.command == "ranks":
        return cmd_ranks(records)
    return cmd_build(records)


if __name__ == "__main__":
    sys.exit(main())
