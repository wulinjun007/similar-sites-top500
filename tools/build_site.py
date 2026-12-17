#!/usr/bin/env python3
"""生成「五百站 SiteAtlas」静态网站。

用法:
    python3 -I tools/build_site.py sites.json _state/shots.json _raw .

读取名单与截图结果，产出:
    thumbs/<slug>.webp、thumbs/<slug>.400.webp   缩略图（800×500 / 400×250）
    index.html                                    全部卡片静态渲染，筛选在浏览器端完成
截图是把不可信网页渲染成的图片，这里只用图像库读取像素，不做任何解析或执行。
"""
import colorsys
import hashlib
import html
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402  品类与评级的定义

from PIL import Image, ImageOps  # noqa: E402

SITE_URL = "https://wulinjun007.github.io/similar-sites-top500/"
REPO_URL = "https://github.com/wulinjun007/similar-sites-top500"
# GitHub Pages 只会把 README.md 当纯文本下发，方法说明指向 GitHub 上渲染好的页面
README_URL = REPO_URL + "#readme"
SITE_TITLE = "五百站 SiteAtlas · 500 个值得收藏的知识型网站"
SITE_DESC = "以个人主导、内容驱动、以实操和深度见长为标准，从 846 个候选里逐一访问核验后选出的 500 个知识型网站。每张卡片取自该站首页的截图与自述，点开直达原站。"
CHECK_DATE = "2026-12-17"


def safe_name(url: str, colliding) -> str:
    """与 tools/shoot.cjs 的 safeName 保持一致。"""
    parts = urlsplit(url)
    host = parts.netloc.lower()
    base = re.sub(r"[^a-z0-9.-]", "-", re.sub(r"^www\.", "", host)).replace(".", "-")
    if re.sub(r"^www\.", "", host) in colliding:
        base += "-" + hashlib.sha1(parts.path.rstrip("/").encode()).hexdigest()[:6]
    return base


def tint_of(image: Image.Image) -> str:
    """截图的平均色，压低饱和度并提亮，作为图片加载前和占位卡的底色。"""
    red, green, blue = (channel / 255 for channel in image.resize((1, 1), Image.BOX).getpixel((0, 0)))
    hue, light, sat = colorsys.rgb_to_hls(red, green, blue)
    sat = min(sat, 0.22)
    light = min(max(light, 0.80), 0.93)
    red, green, blue = colorsys.hls_to_rgb(hue, light, sat)
    return "#%02x%02x%02x" % (round(red * 255), round(green * 255), round(blue * 255))


def clip(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def make_thumbs(raw: Path, thumbs_dir: Path, slug: str):
    with Image.open(raw) as source:
        image = source.convert("RGB")
        large = ImageOps.fit(image, (800, 500), Image.LANCZOS, centering=(0.5, 0.0))
        large.save(thumbs_dir / f"{slug}.webp", "WEBP", quality=72, method=6)
        large.resize((400, 250), Image.LANCZOS).save(thumbs_dir / f"{slug}.400.webp", "WEBP", quality=68, method=6)
        return tint_of(large)


def render_card(site, shot, slug) -> str:
    name = site["名称"]
    url = site["网址"]
    host = re.sub(r"^www\\.", "", urlsplit(url).netloc)
    category = site["品类"]
    category_key = next(key for key, label in build.CATEGORIES.items() if label == category)
    lang_code = next((code for code, label in build.LANGS.items() if label == site["语种"]), "en")
    desc = clip(shot.get("description", ""), 150) if shot else ""
    why = clip(site["入选理由"], 120)
    tags = [tag.strip() for tag in site["主题"].split("、") if tag.strip()][:3]
    search = " ".join([name, host, category, site["类型"], site["语种"], site["主题"], desc, why, url]).lower()

    own = f'<span class="card__desc">{html.escape(desc)}</span>' if desc else ""
    why_line = f'<span class="card__why">{html.escape(why)}</span>' if desc else f'<span class="card__desc">{html.escape(why)}</span>'
    meta = "".join(f"<span>{html.escape(item)}</span>" for item in [category, site["类型"], site["语种"]])
    tag_html = "".join(f"<i>{html.escape(tag)}</i>" for tag in tags)

    if shot and shot.get("status") == "ok":
        shot_html = (
            f'<span class="card__shot" style="--tint:{shot["tint"]}">'
            f'<img src="thumbs/{slug}.webp" srcset="thumbs/{slug}.webp 800w, thumbs/{slug}.400.webp 400w" '
            f'sizes="(max-width: 560px) 90vw, (max-width: 900px) 42vw, 320px" '
            f'width="800" height="500" loading="lazy" decoding="async" alt="{html.escape(name)} 首页截图">'
        )
    else:
        monogram = html.escape((name.strip()[:1] or "·").upper())
        shot_html = (
            f'<span class="card__shot card__shot--empty" style="--tint:#e9dcc0">'
            f'<span class="card__monogram">{monogram}</span><span class="card__ph-host">{html.escape(host)}</span>'
        )
    shot_html += '<span class="card__tier" title="' + {"S": "标杆", "A": "优秀", "B": "优质", "C": "值得收藏"}[site["评级"]] + '">' + site["评级"] + '</span>'
    shot_html += '<span class="card__open">打开 ↗</span></span>'

    return (
        f'<a class="card" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener" '
        f'data-cat="{category_key}" data-tier="{site["评级"]}" data-lang="{lang_code}" data-type="{html.escape(site["类型"])}" '
        f'data-search="{html.escape(search, quote=True)}">'
        f'{shot_html}'
        f'<span class="card__body">'
        f'<span class="card__name">{html.escape(name)}</span>'
        f'<span class="card__host">{html.escape(host)}</span>'
        f'{own}{why_line}'
        f'<span class="card__meta">{meta}</span>'
        f'<span class="card__tags">{tag_html}</span>'
        f'</span></a>'
    )


THEME_SCRIPT = (
    "(function(){try{var t=localStorage.getItem('siteatlas:theme');"
    "if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches)){"
    "document.documentElement.setAttribute('data-theme','dark')}}catch(e){}})()"
)


def render_page(cards: str, sites) -> str:
    category_counts = Counter(site["品类"] for site in sites)
    chips = ['<button class="chip" type="button" data-cat-btn="all" aria-pressed="true">全部<small>500</small></button>']
    for key, label in build.CATEGORIES.items():
        chips.append(
            f'<button class="chip" type="button" data-cat-btn="{key}" aria-pressed="false">{label}<small>{category_counts[label]}</small></button>'
        )
    personal = sum(1 for site in sites if site["类型"] == "个人")
    chinese = sum(1 for site in sites if site["语种"] == "中文")
    languages = len({site["语种"] for site in sites})
    tier_counts = Counter(site["评级"] for site in sites)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE_TITLE}</title>
<meta name="description" content="{SITE_DESC}">
<meta name="author" content="wulinjun007">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{SITE_URL}">
<meta property="og:title" content="{SITE_TITLE}">
<meta property="og:description" content="{SITE_DESC}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}">
<meta name="theme-color" content="#f6f3ec">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/app.css">
<script>{THEME_SCRIPT}</script>
</head>
<body>
<a class="skip" href="#grid">跳到站点列表</a>

<header class="topbar">
  <div class="shell topbar__inner">
    <a class="brand" href="./" aria-label="五百站 SiteAtlas 首页">
      <span class="brand__mark" aria-hidden="true">五</span>
      <span class="brand__name">五百站<small>SiteAtlas</small></span>
    </a>
    <nav class="topnav" aria-label="站内导航">
      <a href="#about">关于</a>
      <a href="{README_URL}" target="_blank" rel="noopener">方法说明</a>
      <a href="sites.csv">数据表</a>
      <a class="topnav__icon" href="{REPO_URL}" target="_blank" rel="noopener">GitHub ↗</a>
    </nav>
    <button class="ctrl" id="theme-toggle" type="button" aria-label="切换为深色模式">
      <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>
      <span>深色</span>
    </button>
  </div>
</header>

<main>
  <section class="hero">
    <div class="shell">
      <p class="hero__eyebrow">{CHECK_DATE} 逐站核验 · {len(sites)} 个在线</p>
      <h1>500 个值得收藏的<br><em>知识型网站</em></h1>
      <p class="hero__lead">以 Oil Book 为参照：个人主导、内容驱动、以实操和深度见长。从 846 个候选里逐一访问核验后选出 500 个，
        每张卡片取自该站首页的截图与自述，点开直达原站。</p>
      <dl class="hero__stats">
        <div><dt>站点</dt><dd>{len(sites)}</dd></div>
        <div><dt>品类</dt><dd>{len(build.CATEGORIES)}</dd></div>
        <div><dt>个人站点</dt><dd>{personal}</dd></div>
        <div><dt>中文站点</dt><dd>{chinese}</dd></div>
        <div><dt>语种</dt><dd>{languages}</dd></div>
        <div><dt>标杆 S 级</dt><dd>{tier_counts["S"]}</dd></div>
      </dl>
    </div>
  </section>

  <section class="toolbar" aria-label="搜索与筛选">
    <div class="shell">
      <label class="search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input id="q" type="search" placeholder="搜索名称、主题或域名，比如「Agent」「CSS」「独立开发」" autocomplete="off" spellcheck="false" aria-label="搜索站点">
        <kbd aria-hidden="true">⌘K</kbd>
      </label>
      <div class="chips" role="group" aria-label="按品类筛选">{''.join(chips)}</div>
      <div class="filters">
        <div class="group" role="group" aria-label="按评级筛选">
          <span class="group__label">评级</span>
          <button class="tier-btn" type="button" data-tier="S" aria-pressed="false" title="标杆">S</button>
          <button class="tier-btn" type="button" data-tier="A" aria-pressed="false" title="优秀">A</button>
          <button class="tier-btn" type="button" data-tier="B" aria-pressed="false" title="优质">B</button>
          <button class="tier-btn" type="button" data-tier="C" aria-pressed="false" title="值得收藏">C</button>
        </div>
        <div class="group">
          <label class="group__label" for="lang">语种</label>
          <select id="lang"><option value="all">全部语种</option><option value="zh">中文</option><option value="en">英文</option><option value="other">其他语种</option></select>
        </div>
        <div class="group">
          <label class="group__label" for="type">类型</label>
          <select id="type"><option value="all">全部类型</option><option>个人</option><option>小团队</option><option>公司团队</option><option>媒体</option><option>社区</option></select>
        </div>
        <div class="filters__tail">
          <span class="count" id="count" aria-live="polite"></span>
          <button class="link-btn" id="reset" type="button" hidden>清除筛选</button>
        </div>
      </div>
    </div>
  </section>

  <div class="shell">
    <section class="grid" id="grid" aria-label="站点列表">
{cards}
    </section>
    <p class="empty" id="empty" hidden><strong>没有匹配的站点</strong><span id="empty-query"></span> 换个关键词，或放宽评级、语种和类型的条件试试。</p>
  </div>
</main>

<footer class="colophon" id="about">
  <div class="shell">
    <div class="colophon__inner">
      <div>
        <h2>这份名单是什么</h2>
        <p>参照 <a href="https://book.oiloil.org/" target="_blank" rel="noopener">Oil Book</a> 这样的个人知识型站点，按「个人或小团队主导、内容驱动、以实操和深度见长」的标准，
          分 15 个品类收录 AI 工程、编程、设计与产品、学习方法、精选导读、科学、安全、人文等方向的网站。</p>
        <p>每个网址都在 {CHECK_DATE} 实际访问核验过；缩略图截取自各站首页，自述取自各站首页的 description。</p>
      </div>
      <div>
        <h2>评级怎么定</h2>
        <ul>
          <li><b>S 标杆</b>：所在品类公认的第一梯队</li>
          <li><b>A 优秀</b>：持续产出高质量内容，有鲜明专长</li>
          <li><b>B 优质</b>：稳定可靠、有明确价值</li>
          <li><b>C 值得收藏</b>：小众独特，或把握较低</li>
        </ul>
        <p>评级是编辑判断而非测量结果，同档内先后不代表高下。完整方法见 <a href="{README_URL}" target="_blank" rel="noopener">方法说明</a>。</p>
      </div>
      <div>
        <h2>数据与源码</h2>
        <ul>
          <li><a href="sites.csv">sites.csv</a>：全部站点的结构化数据，含核验记录</li>
          <li><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub 仓库</a>：名单源数据与生成脚本</li>
          <li><a href="{REPO_URL}/issues" target="_blank" rel="noopener">提 issue</a>：推荐新站点，或申请移除</li>
        </ul>
      </div>
    </div>
    <div class="colophon__bar">
      <span>缩略图与站点自述的版权归各站作者所有，此处仅作索引与跳转。</span>
      <span>数据核验与截图：{CHECK_DATE}</span>
      <span>快捷键：<kbd>⌘K</kbd> 搜索，<kbd>/</kbd> 聚焦搜索框，<kbd>Esc</kbd> 清空</span>
    </div>
  </div>
</footer>

<script src="assets/app.js" defer></script>
</body>
</html>
"""


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    sites_path, shots_path, raw_dir, out_dir = sys.argv[1:]
    sites = json.loads(Path(sites_path).read_text(encoding="utf-8"))
    shots = json.loads(Path(shots_path).read_text(encoding="utf-8")) if Path(shots_path).exists() else {}
    colliding_path = Path(shots_path).parent / "colliding-hosts.json"
    colliding = set(json.loads(colliding_path.read_text(encoding="utf-8"))) if colliding_path.exists() else set()

    thumbs_dir = Path(out_dir) / "thumbs"
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    cards, missing = [], []
    for site in sites:
        shot = shots.get(site["网址"])
        slug = safe_name(site["网址"], colliding)
        raw = Path(raw_dir) / f"{slug}.jpg"
        if shot and shot.get("status") == "ok" and raw.exists():
            shot = dict(shot, tint=make_thumbs(raw, thumbs_dir, slug))
        else:
            shot = None
            missing.append(site["名称"])
        cards.append(render_card(site, shot, slug))
    page = render_page("\n".join(cards), sites)
    (Path(out_dir) / "index.html").write_text(page, encoding="utf-8")
    print(f"cards {len(cards)}, with thumbnails {len(cards) - len(missing)}, without {len(missing)}")
    if missing:
        print("no thumbnail:", "、".join(missing))


if __name__ == "__main__":
    sys.exit(main())
