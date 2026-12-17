/**
 * 首页截图与自述抓取
 *
 * 用法:
 *   NODE_PATH=$(npm root -g) node tools/shoot.cjs <sites.json> <rawDir> <state.json> [--only-failed] [--limit N] [--conc N] [--http1]
 *
 * 用本机 Chrome（Playwright channel: chrome）逐站打开首页：
 *   等页面加载 → 隐藏 cookie 横幅与订阅弹窗 → 取 meta description / og:image → 截首屏
 * 结果增量写入 state.json，可反复运行（默认只补拍没有成功记录的站点）。
 * --http1 关掉 HTTP/2 与 QUIC，留给个别握手失败的站点重试。
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const positional = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
const [sitesPath, rawDir, statePath] = positional;
const flags = new Set(process.argv.slice(2).filter((arg) => arg.startsWith("--")));
const option = (name, fallback) => {
  const index = process.argv.indexOf(name);
  return index === -1 ? fallback : process.argv[index + 1];
};
if (!sitesPath || !rawDir || !statePath) {
  console.error("usage: node tools/shoot.cjs <sites.json> <rawDir> <state.json> [--only-failed] [--limit N] [--conc N] [--http1]");
  process.exit(2);
}

const CONCURRENCY = Number(option("--conc", 5));
const LIMIT = Number(option("--limit", 0));
const ONLY_FAILED = flags.has("--only-failed");
const HTTP1 = flags.has("--http1");
const VIEWPORT = { width: 1280, height: 800 };
// Chrome 会把 http 自动升级为 https，只有 http 可用的站点会直接报 ERR_BLOCKED_BY_CLIENT
const LAUNCH_ARGS = [
  "--disable-features=HttpsUpgrades,HttpsFirstBalancedModeAutoEnable,HttpsFirstModeV2",
  ...(HTTP1 ? ["--disable-http2", "--disable-quic"] : []),
];
// 同一域名对应多个站点的域名（JSON 数组）：这些站点的截图文件名需要带上路径哈希
const COLLIDING_HOSTS = new Set(JSON.parse(fs.readFileSync(path.join(path.dirname(statePath), "colliding-hosts.json"), "utf8")));
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36";

const BLOCKED_HOSTS = [
  "doubleclick.net", "googlesyndication.com", "googletagmanager.com", "google-analytics.com",
  "facebook.net", "connect.facebook.net", "hotjar.com", "scorecardresearch.com", "quantserve.com",
  "adnxs.com", "taboola.com", "outbrain.com", "criteo.com", "adsrvr.org", "amazon-adsystem.com",
];
// 音视频与 manifest 与首屏无关，直接拦掉；图片即使以预加载等形式出现（类型计为 other）也要放行
const BLOCKED_TYPES = new Set(["media", "manifest"]);

// 常见的同意管理与弹窗容器
const HIDE_CSS = `
#onetrust-consent-sdk, .onetrust-pc-dark-filter, #onetrust-banner-sdk,
#CybotCookiebotDialog, #CybotCookiebotDialogBodyUnderlay, .CybotCookiebotDialogActive,
#didomi-popup, .didomi-popup-backdrop, .didomi-notice-popup, .didomi-mobile-popup,
#gdpr-cookie-message, .gdpr-cookie-banner, #gdprBanner,
.cookie-banner, .cookie_banner, .cookieBanner, .cookie-notice, .cookieNotice, .cookie-popup,
.cookie-popin, .cookie-consent, .cookieConsent, .cookie-law-info-bar, #cookie-law-info-bar,
.cookiebar, .cookie-bar, .cookieBar, #cookie-banner, #cookieBar, #cookieNotice, #cookieModal,
.cookies-banner, .cookiesBanner, #cookiesConsent, .cookies-consent, #cookies-popup,
.jnp-global-consent, .jnp-global-banner, #snppush-welcome-popover, .pum-active, .pum-overlay,
.qc-cmp2-container, #qc-cmp2-container, .quantumcmp, [id^="sp_message"], [id^="sp_message_container"],
.iubenda-cs-container, #iubenda-cs-banner, .iubenda-cs-content, #hs-eu-cookie-confirmation,
#hs-eu-deprecation-banner, .hs-cookie-notification, #hso-cookie-message, .hubspot-cookie-banner,
#cmplz-cookiebanner-container, .cmplz-cookiebanner, .cmplz-blocker, #cookie-consent-banner,
`;

// 启发式：贴边的小块横幅（cookie、订阅、通知、打开 App），以及盖住大半视口的同意墙
const HIDE_JS = `(() => {
  const vw = innerWidth, vh = innerHeight;
  const BANNER = /cookie|consent|gdpr|隐私|同意|接受|订阅|newsletter|subscribe|adblock|ad blocker|广告拦截|notification|通知|打开\\\\s*app|立即打开|下载\\\\s*app/i;
  const WALL = /cookie|consent|gdpr|隐私|接受所有|全部接受|accept all|i agree|我同意|continue reading|继续阅读|keep reading|unlock|订阅以|newsletter|sign (up|in) to continue|log in to continue|create (a free )?account|关注公众号|访问首页|打开\\\\s*app|立即打开|下载\\\\s*app/i;
  let removed = 0;
  const text = (el) => (el.innerText || '').replace(/\\s+/g, ' ').trim();
  const hide = (el) => { el.style.setProperty('display', 'none', 'important'); removed++; };
  const isChrome = (el) => el.matches('header, nav, dialog') || el.querySelector('nav, header') || el.closest('header, nav');
  // 弹窗之外总该有正文；一个元素占了页面几乎全部文字，说明它是页面本身（如 Substack 的固定定位根节点），不能隐藏
  const bodyText = document.body ? text(document.body).length : 0;
  const isWholePage = (t) => bodyText - t.length < 100;
  // 1) 贴边的小块固定层
  for (const el of Array.from(document.body.querySelectorAll('*'))) {
    const cs = getComputedStyle(el);
    if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
    const r = el.getBoundingClientRect();
    if (r.width < 200 || r.height < 30 || r.height > vh * 0.6) continue;
    if (isChrome(el)) continue;
    const t = text(el);
    if (!t || t.length > 900 || !BANNER.test(t) || isWholePage(t)) continue;
    if (!(r.top < 4 || r.bottom > vh - 4 || r.left < 4 || r.right > vw - 4)) continue;
    hide(el);
  }
  // 2) 模态遮罩与同意墙：dialog、aria-modal，或盖住大半视口且层级很高的固定层
  const isModal = (el) => {
    if (el.matches('dialog[open], [role="dialog"][aria-modal="true"]')) return true;
    const cs = getComputedStyle(el);
    if (cs.position !== 'fixed') return false;
    const r = el.getBoundingClientRect();
    const z = parseInt(cs.zIndex, 10);
    return r.width / vw >= 0.8 && r.height / vh >= 0.5 && (Number.isFinite(z) ? z >= 10 : true);
  };
  for (const el of Array.from(document.body.querySelectorAll('*'))) {
    if (!isModal(el)) continue;
    if (el === document.body || el.querySelector('main, article')) continue;
    const t = text(el);
    if (!t || t.length > 5000 || !WALL.test(t) || isWholePage(t)) continue;
    hide(el);
  }
  for (const el of [document.documentElement, document.body]) {
    el.style.setProperty('overflow', '', 'important');
  }
  return removed;
})()`;

function safeName(site) {
  // 文件名 = 域名；同一域名下有多个站（如 github.com/xxx/yyy）时加上路径的短哈希，避免互相覆盖
  const crypto = require("crypto");
  let host = "site", pathname = "";
  try {
    const parsed = new URL(site["网址"]);
    host = parsed.host;
    pathname = parsed.pathname.replace(/\/+$/, "");
  } catch (error) { /* 保留默认值 */ }
  const base = host.replace(/^www\./, "").replace(/[^a-z0-9.-]/gi, "-").replace(/\./g, "-");
  const needed = COLLIDING_HOSTS.has(host.replace(/^www\./, ""));
  return needed ? base + "-" + crypto.createHash("sha1").update(pathname).digest("hex").slice(0, 6) : base;
}

const NAVIGATION_ERROR = /Execution context was destroyed|navigation/i;
// 人机验证页的标题，以及正文很短却要求"确认你是人类"的页面
const CHALLENGE_TITLE = /just a moment|attention required|正在确认|正在检查|checking your browser|请稍候|verify you are human|verifying your browser|security check|access denied|momentarily/i;
const CHALLENGE_TEXT = /verify you are human|confirm you are human|verify the security of your connection|security of your connection/i;
const isChallenge = (info) => CHALLENGE_TITLE.test(info.title) || (info.head.length < 900 && CHALLENGE_TEXT.test(info.head));

async function peek(page) {
  return retryOnNavigation(() => page.evaluate(() => ({
    title: (document.title || "").trim(),
    head: ((document.body && document.body.innerText) || "").replace(/\s+/g, " ").trim().slice(0, 900),
  })));
}

async function settleDom(page, timeout) {
  // 等当前文档稳定下来：页面存活超过 2.5 秒且正文已出现。页面中途自行跳转（Substack 会这样）会打断等待，
  // 只要还没到截止时间就从新文档重新等
  const deadline = Date.now() + timeout;
  for (;;) {
    const left = deadline - Date.now();
    if (left <= 0) return;
    try {
      await page.waitForFunction(
        () => performance.now() > 2500 && (document.body && document.body.innerText || "").trim().length > 80,
        null, { timeout: left });
      return;
    } catch (error) {
      if (!NAVIGATION_ERROR.test(String(error.message || error))) return;
    }
  }
}

async function retryOnNavigation(action) {
  // 页面加载后自行跳转（脚本重定向、同意管理的回跳）会打断注入与取值，等它跳完再来
  let lastError;
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      return await action();
    } catch (error) {
      lastError = error;
      if (!NAVIGATION_ERROR.test(String(error.message || error))) throw error;
      await new Promise((resolve) => setTimeout(resolve, 1500));
    }
  }
  throw lastError;
}

async function open(page, url, timeout) {
  try {
    await page.goto(url, { waitUntil: "domcontentloaded", timeout });
  } catch (error) {
    if (!/Timeout/.test(String(error.message || error))) throw error;
    // 超时不一定没内容：正文已经出来就接着往下走，否则照旧报超时
    const length = await Promise.race([
      page.evaluate(() => (document.body && document.body.innerText || "").length).catch(() => 0),
      new Promise((resolve) => setTimeout(() => resolve(0), 3000)),
    ]);
    if (length < 40) throw error;
  }
  // load 事件常被个别慢资源拖住，等一会儿即可，等不到也照常截图
  await page.waitForLoadState("load", { timeout: 8000 }).catch(() => {});
}

async function dismiss(page) {
  // 首次访问常见的订阅引导页 / 弹窗 / cookie 弹层：点掉覆盖层里的"全部拒绝"或关闭按钮，正文才会露出来
  const before = page.url();
  const clicked = await page.evaluate(() => {
    const CLOSE = /close|dismiss|关闭/i;
    const REFUSE = /^(reject all|decline all|decline|refuse|reject|deny|拒绝全部|全部拒绝|拒绝|不同意|仅必要|只使用必要|仅所需|necessar(y|ies) only|only necessary|do not sell|continue without accepting|alles ablehnen|alle ablehnen|rifiuta tutto|rechazar todo|recusar tudo)/i;
    const insideOverlay = (el) => {
      for (let node = el, depth = 0; node && depth < 10; node = node.parentElement, depth++) {
        if (node.matches('dialog, [role="dialog"], [aria-modal="true"]')) return true;
        const box = node.getBoundingClientRect();
        if (getComputedStyle(node).position === "fixed" && box.width >= innerWidth * 0.6 && box.height >= innerHeight * 0.6) return true;
      }
      return false;
    };
    const buttons = Array.from(document.querySelectorAll("button, [role=\"button\"], a")).filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width >= 12 && r.width <= 460 && r.height >= 12 && r.height <= 90 && r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight;
    });
    // "全部拒绝"这类文案本身足够明确，不要求它在整屏覆盖层里，只要不在正文区域内
    const refuse = buttons.find((el) => REFUSE.test((el.textContent || "").trim()) && !el.closest("main, article, header, nav"));
    if (refuse) {
      refuse.click();
      return "refuse";
    }
    // 关闭按钮要在页面右上角，或居中弹窗自己的右上角（即视口上半部的右侧一半）
    const close = buttons.find((el) => {
      const label = [el.getAttribute("aria-label"), el.getAttribute("title"), el.className, el.id].join(" ");
      const glyph = el.tagName === "BUTTON" && /^[✕✖×✗xX]$/.test((el.textContent || "").trim());
      if (!CLOSE.test(label) && !glyph) return false;
      const r = el.getBoundingClientRect();
      if (r.width > 80 || r.height > 80) return false;
      return r.right >= innerWidth * 0.5 && r.bottom <= innerHeight * 0.45 && insideOverlay(el);
    });
    if (close) {
      close.click();
      return "close";
    }
    return "";
  }).catch(() => "");
  if (!clicked) return false;
  await page.waitForTimeout(800);
  // 关闭按钮若其实是跳转链接，就退回原页
  try {
    const now = new URL(page.url());
    const old = new URL(before);
    if (now.origin + now.pathname !== old.origin + old.pathname) await page.goBack().catch(() => {});
  } catch (error) { /* 地址无效时无需处理 */ }
  await settleDom(page, 10000);
  await page.waitForTimeout(1500);
  return clicked;
}

async function capture(browser, site, attempt) {
  const context = await browser.newContext({
    viewport: VIEWPORT,
    deviceScaleFactor: 1,
    userAgent: UA,
    ignoreHTTPSErrors: true,
    locale: "zh-CN",
    extraHTTPHeaders: { "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8" },
  });
  const page = await context.newPage();
  const started = Date.now();
  const result = { url: site["网址"], status: "error", title: "", description: "", ogImage: "", lang: "", finalUrl: "", file: "", ms: 0 };
  try {
    context.on("page", (opened) => { if (opened !== page) opened.close().catch(() => {}); });
    await page.route("**/*", (route) => {
      const request = route.request();
      try {
        const type = request.resourceType();
        if (BLOCKED_TYPES.has(type)) return route.abort();
        const host = new URL(request.url()).host;
        if (BLOCKED_HOSTS.some((blocked) => host.endsWith(blocked))) return route.abort();
      } catch (error) { /* 非 http(s) 请求放行 */ }
      return route.continue();
    });
    await open(page, site["网址"], attempt === 0 ? 20000 : 30000);
    // 单页应用要等脚本把正文渲染出来，等不到也照常截图
    await settleDom(page, 15000);
    await page.waitForTimeout(attempt === 0 ? 2500 : 4000);
    // 人机验证页一般几秒后自动放行并跳到正文，多等几轮再放弃
    for (let round = 0; round < 3; round++) {
      const seen = await peek(page).catch(() => ({ title: "", head: "" }));
      if (!isChallenge(seen)) break;
      await page.waitForTimeout(5000);
      await settleDom(page, 10000);
    }
    await dismiss(page);
    const info = await retryOnNavigation(async () => {
      // 文档刚换新说明跳转还在进行，等它稳定
      if (await page.evaluate(() => performance.now() < 1500).catch(() => true)) throw new Error("document too young: navigation in progress");
      await page.addStyleTag({ content: HIDE_CSS }).catch(() => {});
      await page.addStyleTag({ content: "html,body{scroll-behavior:auto!important}" }).catch(() => {});
      await page.evaluate(HIDE_JS).catch(() => {});
      // 首屏内还没加载完的图片再等一会儿，免得截到一片灰色占位块
      await Promise.race([
        page.evaluate(() => Promise.all(Array.from(document.images)
          .filter((img) => !img.complete && img.getBoundingClientRect().top < innerHeight).slice(0, 20)
          .map((img) => new Promise((done) => { img.addEventListener("load", done, { once: true }); img.addEventListener("error", done, { once: true }); })))),
        new Promise((resolve) => setTimeout(resolve, 4000)),
      ]);
      // 订阅、优惠、cookie 弹层常常延迟一两秒才出现，截图前再关一次
      if (await dismiss(page)) await page.evaluate(HIDE_JS).catch(() => {});
      await page.waitForTimeout(350);
      return page.evaluate(() => {
        const pick = (sel) => { const el = document.querySelector(sel); return el ? (el.getAttribute("content") || "").trim() : ""; };
        return {
          title: (document.title || "").trim(),
          description: pick('meta[name="description"]') || pick('meta[property="og:description"]') || pick('meta[name="twitter:description"]') || "",
          ogImage: pick('meta[property="og:image"]') || pick('meta[name="twitter:image"]') || "",
          lang: document.documentElement.lang || "",
          finalUrl: location.href,
          head: ((document.body && document.body.innerText) || "").replace(/\s+/g, " ").trim().slice(0, 900),
          textLength: (document.body && document.body.innerText || "").trim().length,
        };
      });
    });
    Object.assign(result, info);
    if (isChallenge(result)) throw new Error("bot-check page: " + result.title);
    if (result.textLength < 30) throw new Error("blank page: " + result.title);
    const file = safeName(site) + ".jpg";
    await retryOnNavigation(async () => {
      // 最后一道：延迟弹出的订阅 / 优惠层此刻还在就关掉再截
      if (await dismiss(page)) {
        await page.addStyleTag({ content: HIDE_CSS }).catch(() => {});
        await page.evaluate(HIDE_JS).catch(() => {});
      }
      await page.waitForTimeout(500);
      await page.screenshot({ path: path.join(rawDir, file), type: "jpeg", quality: 90 });
    });
    result.file = file;
    result.status = "ok";
  } catch (error) {
    result.error = String(error.message || error).split("\n")[0].slice(0, 160);
    if (/bot-check/.test(result.error)) result.status = "blocked";
  } finally {
    result.ms = Date.now() - started;
    await context.close().catch(() => {});
  }
  return result;
}

async function main() {
  fs.mkdirSync(rawDir, { recursive: true });
  let state = {};
  try { state = JSON.parse(fs.readFileSync(statePath, "utf8")); } catch (error) { state = {}; }
  let sites = JSON.parse(fs.readFileSync(sitesPath, "utf8"));
  sites = sites.filter((site) => !state[site["网址"]] || state[site["网址"]].status !== "ok");
  if (ONLY_FAILED) sites = sites.filter((site) => state[site["网址"]]);
  if (LIMIT) sites = sites.slice(0, LIMIT);
  console.log(`sites to capture: ${sites.length} (concurrency ${CONCURRENCY})`);
  // 不带"正由自动测试控制"标记启动，行为更接近普通浏览器；个别站点的人机验证仍可能不放行，那时留空占位
  const browser = await chromium.launch({ channel: "chrome", headless: true, args: LAUNCH_ARGS, ignoreDefaultArgs: ["--enable-automation"] });
  let index = 0, done = 0;
  const save = () => fs.writeFileSync(statePath, JSON.stringify(state, null, 1));
  async function worker() {
    while (index < sites.length) {
      const site = sites[index++];
      const attempt = state[site["网址"]] ? 1 : 0;
      let result;
      try {
        result = await capture(browser, site, attempt);
      } catch (error) {
        result = { url: site["网址"], status: "error", error: String(error.message || error).slice(0, 160) };
      }
      state[site["网址"]] = result;
      done++;
      process.stdout.write(`[${done}/${sites.length}] ${result.status} ${site["网址"]} ${result.ms || 0}ms ${result.error || ""}\n`);
      if (done % 10 === 0) save();
    }
  }
  await Promise.all(Array.from({ length: CONCURRENCY }, worker));
  save();
  await browser.close();
  const summary = {};
  for (const item of Object.values(state)) summary[item.status] = (summary[item.status] || 0) + 1;
  console.log("summary:", JSON.stringify(summary));
}

main().catch((error) => { console.error(error); process.exit(1); });
