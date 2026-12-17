#!/usr/bin/env python3
"""生成「五百站 SiteAtlas」静态网站。

用法:
    python3 -I tools/build_site.py sites.json _state/shots.json _raw .

读取名单与截图结果，产出:
    thumbs/<slug>.webp、thumbs/<slug>.400.webp   缩略图（800×500 / 400×250）
    index.html                                    全部卡片静态渲染，筛选与快速预览在浏览器端完成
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
# GitHub Pages 只会把 README.md 当纯文本下发，说明文档指向 GitHub 上渲染好的页面
README_URL = REPO_URL + "#readme"
DESIGN_URL = REPO_URL + "/blob/main/DESIGN.md"
SITE_TITLE = "五百站 SiteAtlas · 500 个知识型网站的首页截图"
SITE_DESC = "500 个个人或小团队主导、内容驱动的知识型网站：每张卡片是那个站首页的截图与自述，按品类、评级、语种、类型筛选，点开直达原站。"
CHECK_DATE = "2026-12-17"
PICKS_COUNT = 6

# 侧栏用短名，保证每行一行放得下；完整品类名仍用于卡片与提示
SHORT_CATEGORY = {
    "ai-eng": "AI 工程与实践",
    "ai-research": "AI 研究与通讯",
    "ai-zh": "AI 中文实践",
    "eng-en": "软件工程（英文）",
    "eng-zh": "编程与工程（中文）",
    "frontend": "前端与设计",
    "product": "产品与独立开发",
    "learning": "学习方法与知识管理",
    "curation": "精选导读与媒体",
    "science": "数学与科学",
    "security": "安全与底层",
    "humanities": "人文与写作",
    "tutorials": "教程与知识库",
    "team": "团队工程博客",
    "other-lang": "其他语种",
}

TIER_LABELS = {"S": "标杆", "A": "优秀", "B": "优质", "C": "值得收藏"}
TIER_NOTES = {
    "S": "所在品类公认的第一梯队",
    "A": "持续产出高质量内容，有鲜明专长",
    "B": "稳定可靠、有明确价值",
    "C": "小众独特，或把握较低",
}

SEARCH_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
)
PEEK_ICON = (
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="2.8"/></svg>'
)
SUN_ICON = (
    '<svg class="icon-sun" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/>'
    '<path d="M12 2.5v2.2M12 19.3v2.2M4.2 4.2l1.6 1.6M18.2 18.2l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.2 19.8l1.6-1.6M18.2 5.8l1.6-1.6"/></svg>'
)
MOON_ICON = (
    '<svg class="icon-moon" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20.5 14.2A8.6 8.6 0 1 1 9.8 3.5a7 7 0 0 0 10.7 10.7Z"/></svg>'
)
CLOSE_ICON = (
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
)
CHEVRON_LEFT = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m14.5 6-6 6 6 6"/></svg>'
)
CHEVRON_RIGHT = (
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9.5 6 6 6-6 6"/></svg>'
)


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


def category_key(label: str) -> str:
    return next(key for key, value in build.CATEGORIES.items() if value == label)


def lang_code(label: str) -> str:
    return next((code for code, value in build.LANGS.items() if value == label), "en")


def render_card(site, shot, slug) -> str:
    name = site["名称"]
    url = site["网址"]
    host = re.sub(r"^www\.", "", urlsplit(url).netloc)
    category = site["品类"]
    cat_key = category_key(category)
    tier = site["评级"]
    desc = clip(shot.get("description", ""), 150) if shot else ""
    why = clip(site["入选理由"], 120)
    tags = [tag.strip() for tag in site["主题"].split("、") if tag.strip()][:3]
    search = " ".join([name, host, category, site["类型"], site["语种"], site["主题"], desc, why, url]).lower()

    if shot:
        shot_html = (
            f'<div class="shot" style="--tint:{shot["tint"]}">'
            f'<img src="thumbs/{slug}.webp" srcset="thumbs/{slug}.webp 800w, thumbs/{slug}.400.webp 400w" '
            f'sizes="(max-width: 640px) 92vw, (max-width: 1080px) 46vw, 360px" width="800" height="500" '
            f'loading="lazy" decoding="async" alt="">'
        )
    else:
        monogram = html.escape((name.strip()[:1] or "·").upper())
        shot_html = (
            f'<div class="shot shot--ph">'
            f'<span class="shot__mono" aria-hidden="true">{monogram}</span><span class="shot__host">{html.escape(host)}</span>'
        )
    shot_html += f'<span class="tier" data-tier="{tier}" title="{TIER_LABELS[tier]}">{tier}</span></div>'

    why_html = (
        f'<p class="card__why"><span class="card__why-label">入选理由</span>'
        f'<span class="card__why-text">{html.escape(why)}</span></p>'
        if desc else ""
    )
    return (
        f'<article class="card" data-cat="{cat_key}" data-tier="{tier}" data-lang="{lang_code(site["语种"])}" '
        f'data-type="{html.escape(site["类型"])}" data-tags="{html.escape("、".join(tags), quote=True)}" '
        f'data-search="{html.escape(search, quote=True)}">'
        f'<a class="card__link" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener" '
        f'aria-label="{html.escape(name, quote=True)}">'
        f'{shot_html}'
        f'<div class="card__body">'
        f'<h3 class="card__name">{html.escape(name)}</h3>'
        f'<p class="card__host">{html.escape(host)}</p>'
        f'<p class="card__desc">{html.escape(desc or why)}</p>'
        f'{why_html}'
        f'<p class="card__meta"><i class="dot" style="--c:var(--cat-{cat_key})"></i>'
        f'<span class="card__cat">{html.escape(category)}</span>'
        f'<span>{html.escape(site["类型"])}</span>'
        f'<span>{html.escape(site["语种"])}</span></p>'
        f'</div></a>'
        f'<button class="card__peek" type="button" aria-label="快速预览：{html.escape(name, quote=True)}" data-peek>{PEEK_ICON}</button>'
        f'</article>'
    )


def render_sidebar(category_counts, covers) -> str:
    items = [
        '<button class="side__item" type="button" data-cat-btn="all" aria-pressed="true">'
        '<span class="side__cover side__cover--all" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'
        f'<span class="side__name">全部</span><span class="side__count">{sum(category_counts.values())}</span></button>'
    ]
    for key, label in build.CATEGORIES.items():
        cover = covers.get(key)
        if cover:
            cover_html = (f'<img class="side__cover" src="thumbs/{cover}.400.webp" alt="" width="44" height="28" '
                          f'loading="lazy" decoding="async">')
        else:
            cover_html = '<span class="side__cover side__cover--empty" aria-hidden="true"></span>'
        items.append(
            f'<button class="side__item" type="button" data-cat-btn="{key}" aria-pressed="false" title="{html.escape(label)}">'
            f'{cover_html}<span class="side__name">{html.escape(SHORT_CATEGORY[key])}</span>'
            f'<span class="side__count">{category_counts[label]}</span></button>'
        )
    return "\n          ".join(items)


def render_chips(category_counts) -> str:
    chips = [f'<button class="chip" type="button" data-cat-btn="all" aria-pressed="true">全部<small>{sum(category_counts.values())}</small></button>']
    for key, label in build.CATEGORIES.items():
        chips.append(
            f'<button class="chip" type="button" data-cat-btn="{key}" aria-pressed="false">'
            f'{html.escape(label)}<small>{category_counts[label]}</small></button>'
        )
    return "".join(chips)


def render_seg() -> str:
    return (
        '<div class="seg" role="group" aria-label="按评级筛选">'
        + "".join(
            f'<button class="seg__btn" type="button" data-tier-btn="{tier}" aria-pressed="false" title="{TIER_LABELS[tier]}">{tier}</button>'
            for tier in build.TIERS
        )
        + "</div>"
    )


def render_select(kind: str, options) -> str:
    return (
        f'<label class="select"><span class="select__wrap">'
        f'<select data-select="{kind}" aria-label="{"按语种筛选" if kind == "lang" else "按类型筛选"}">{options}</select>'
        f"</span></label>"
    )


def render_picks(picks) -> str:
    tiles = []
    for site, shot, slug in picks:
        name = site["名称"]
        host = re.sub(r"^www\.", "", urlsplit(site["网址"]).netloc)
        tiles.append(
            f'<a class="pick" href="{html.escape(site["网址"], quote=True)}" target="_blank" rel="noopener" aria-label="{html.escape(name, quote=True)}">'
            f'<div class="shot" style="--tint:{shot["tint"]}">'
            f'<img src="thumbs/{slug}.webp" srcset="thumbs/{slug}.webp 800w, thumbs/{slug}.400.webp 400w" '
            f'sizes="(max-width: 640px) 45vw, (max-width: 980px) 30vw, 250px" width="800" height="500" '
            f'loading="eager" decoding="async" alt=""></div>'
            f'<span class="pick__name">{html.escape(name)}</span><span class="pick__host">{html.escape(host)}</span></a>'
        )
    return "\n          ".join(tiles)


THEME_SCRIPT = (
    "(function(){var t='dark';try{var s=localStorage.getItem('siteatlas:theme');if(s==='light')t='light';}catch(e){}"
    "document.documentElement.setAttribute('data-theme',t);})()"
)


def render_page(cards: str, sites, picks, covers) -> str:
    category_counts = Counter(site["品类"] for site in sites)
    personal = sum(1 for site in sites if site["类型"] == "个人")
    chinese = sum(1 for site in sites if site["语种"] == "中文")
    languages = len({site["语种"] for site in sites})
    tier_counts = Counter(site["评级"] for site in sites)

    facts = [
        (f"{len(sites)}", " 个站点"),
        (f"{len(build.CATEGORIES)}", " 个品类"),
        (f"{personal}", " 个个人站点"),
        (f"{chinese}", " 个中文站点"),
        (f"{languages}", " 种语种"),
        ("S", f" 级 {tier_counts['S']} 个"),
    ]
    facts_html = '<span class="sep" aria-hidden="true">·</span>'.join(
        f'<span><strong>{number}</strong>{text}</span>' for number, text in facts
    )
    lang_options = '<option value="all">全部语种</option><option value="zh">中文</option><option value="en">英文</option><option value="other">其他语种</option>'
    type_options = '<option value="all">全部类型</option>' + "".join(
        f"<option>{html.escape(item)}</option>" for item in ["个人", "小团队", "公司团队", "媒体", "社区"]
    )
    tier_rows = "".join(
        f'<div><dt><span class="tier tier--inline" data-tier="{tier}">{tier}</span>{TIER_LABELS[tier]}</dt><dd>{TIER_NOTES[tier]}</dd></div>'
        for tier in build.TIERS
    )

    return f"""<!doctype html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE_TITLE}</title>
<meta name="description" content="{SITE_DESC}">
<meta name="author" content="wulinjun007">
<meta name="robots" content="index, follow">
<meta name="color-scheme" content="dark light">
<link rel="canonical" href="{SITE_URL}">
<meta property="og:title" content="{SITE_TITLE}">
<meta property="og:description" content="{SITE_DESC}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}">
<meta name="theme-color" content="#0a0a0a">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/app.css">
<script>{THEME_SCRIPT}</script>
</head>
<body>
<a class="skip" href="#browse">跳到站点列表</a>

<header class="topbar">
  <div class="shell topbar__inner">
    <a class="brand" href="./" aria-label="五百站 SiteAtlas 首页">
      <span class="brand__mark" aria-hidden="true">五</span>
      <span class="brand__name">五百站<small>SiteAtlas</small></span>
    </a>
    <nav class="topnav" aria-label="站内导航">
      <a href="{README_URL}" target="_blank" rel="noopener">方法说明</a>
      <a href="sites.csv">数据表</a>
      <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
    </nav>
    <button class="icon-btn" id="theme-toggle" type="button" aria-label="切换到浅色外观">{SUN_ICON}{MOON_ICON}</button>
  </div>
</header>

<main>
  <section class="hero">
    <div class="shell hero__inner">
      <div class="hero__copy">
        <p class="hero__eyebrow">SiteAtlas · {CHECK_DATE} 逐站核验</p>
        <h1>500 个知识型网站<span>截图即入口</span></h1>
        <p class="hero__lead">以 Oil Book 为参照，收录个人或小团队主导、内容驱动、以实操和深度见长的网站。从 846 个候选里逐一访问核验，留下 500 个，分 15 个品类、四档评级；每张卡片是该站首页的截图与自述，点开直达原站。</p>
        <p class="hero__facts">{facts_html}</p>
      </div>
      <div class="hero__picks">
        <div class="picks__head">
          <span class="picks__label">S 级标杆</span>
          <button class="link-btn" type="button" data-see-tier="S">查看全部 {tier_counts["S"]} 个</button>
        </div>
        <div class="picks__grid">
          {render_picks(picks)}
        </div>
      </div>
    </div>
  </section>

  <section class="browse" id="browse">
    <div class="shell browse__layout">
      <aside class="side" aria-label="筛选">
        <div class="side__label">品类</div>
        <div class="side__list">
          {render_sidebar(category_counts, covers)}
        </div>
        <div class="side__divider" aria-hidden="true"></div>
        <div class="side__group">
          <div class="side__label">评级</div>
          {render_seg()}
        </div>
        <div class="side__group">
          <div class="side__label">语种</div>
          {render_select("lang", lang_options)}
        </div>
        <div class="side__group">
          <div class="side__label">类型</div>
          {render_select("type", type_options)}
        </div>
      </aside>

      <div class="main">
        <div class="toolbar">
          <label class="search">
            {SEARCH_ICON}
            <input id="q" type="search" placeholder="搜索名称、主题或域名" autocomplete="off" spellcheck="false" aria-label="搜索站点">
            <kbd aria-hidden="true">⌘K</kbd>
          </label>
          <div class="toolbar__status">
            <span class="count" id="count" aria-live="polite"></span>
            <button class="link-btn" id="reset" type="button" hidden>清除筛选</button>
          </div>
          <div class="toolbar__mobile">
            <div class="chips" role="group" aria-label="按品类筛选">{render_chips(category_counts)}</div>
            <div class="filters">
              {render_seg()}
              {render_select("lang", lang_options)}
              {render_select("type", type_options)}
            </div>
          </div>
        </div>

        <div class="grid" id="grid" aria-label="站点列表">
{cards}
        </div>
        <p class="empty" id="empty" hidden><strong>没有匹配的站点</strong><span id="empty-query"></span>换个关键词，或放宽评级、语种和类型的条件试试。</p>
      </div>
    </div>
  </section>
</main>

<footer class="foot" id="about">
  <div class="shell">
    <div class="foot__cols">
      <div class="foot__about">
        <span class="brand__mark" aria-hidden="true">五</span>
        <p>参照 <a href="https://book.oiloil.org/" target="_blank" rel="noopener">Oil Book</a> 的标准：个人或小团队主导，内容驱动，以实操和深度见长。分 15 个品类、四档评级；每个网址都在 {CHECK_DATE} 实际访问核验过，缩略图与自述取自各站首页。</p>
      </div>
      <div>
        <h2>评级</h2>
        <dl class="foot__tiers">{tier_rows}</dl>
      </div>
      <div>
        <h2>数据与说明</h2>
        <ul class="foot__links">
          <li><a href="sites.csv">sites.csv</a>：全部站点与核验记录</li>
          <li><a href="{README_URL}" target="_blank" rel="noopener">方法说明</a>：名单怎么选出来的</li>
          <li><a href="{DESIGN_URL}" target="_blank" rel="noopener">设计说明</a>：版式、配色与动效的出处</li>
          <li><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub 仓库</a> · <a href="{REPO_URL}/issues" target="_blank" rel="noopener">提 issue</a></li>
        </ul>
      </div>
    </div>
    <div class="foot__bar">
      <span>缩略图与站点自述的版权归各站作者所有，这里只作索引与跳转。</span>
      <span>⌘K 搜索 · / 聚焦搜索框 · Esc 清空</span>
    </div>
  </div>
</footer>

<dialog class="peek" id="peek" aria-labelledby="peek-name">
  <div class="peek__shot"><div class="shot" id="peek-shot"></div></div>
  <div class="peek__body">
    <div class="peek__head">
      <div>
        <p class="peek__eyebrow"><span class="tier tier--inline" id="peek-tier" data-tier="S">S</span><i class="dot" id="peek-dot"></i><span id="peek-eyebrow"></span></p>
        <h2 class="peek__name" id="peek-name"></h2>
        <p class="peek__host" id="peek-host"></p>
      </div>
      <button class="peek__close" id="peek-close" type="button" aria-label="关闭预览">{CLOSE_ICON}</button>
    </div>
    <p class="peek__desc" id="peek-desc"></p>
    <div class="peek__why" id="peek-why-wrap"><b>入选理由</b><p id="peek-why"></p></div>
    <div class="peek__tags" id="peek-tags"></div>
    <div class="peek__foot">
      <a class="btn btn--primary" id="peek-visit" href="#" target="_blank" rel="noopener">访问网站</a>
      <span class="peek__pos" id="peek-pos"></span>
      <div class="peek__nav">
        <button id="peek-prev" type="button" aria-label="上一个站点">{CHEVRON_LEFT}</button>
        <button id="peek-next" type="button" aria-label="下一个站点">{CHEVRON_RIGHT}</button>
      </div>
    </div>
  </div>
</dialog>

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
    cards, missing, rendered = [], [], []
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
        rendered.append((site, shot, slug))

    picks, covers = [], {}
    for site, shot, slug in rendered:
        if not shot:
            continue
        if site["评级"] == "S" and len(picks) < PICKS_COUNT:
            picks.append((site, shot, slug))
        covers.setdefault(category_key(site["品类"]), slug)

    page = render_page("\n".join(cards), sites, picks, covers)
    (Path(out_dir) / "index.html").write_text(page, encoding="utf-8")
    print(f"cards {len(cards)}, with thumbnails {len(cards) - len(missing)}, without {len(missing)}")
    print(f"hero picks {len(picks)}: " + "、".join(site["名称"] for site, _, _ in picks))
    print(f"category covers {len(covers)}")
    if missing:
        print("no thumbnail:", "、".join(missing))


if __name__ == "__main__":
    sys.exit(main())
