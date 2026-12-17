/**
 * 单站诊断：打印导航过程中的请求与失败原因，用来定位截图失败的原因。
 *
 *   NODE_PATH=$(npm root -g) node tools/diag.cjs <url> [--plain]
 *
 * --plain  不做任何请求拦截（与 shoot.cjs 的对照）
 */
const { chromium } = require("playwright");

const [url] = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
const plain = process.argv.includes("--plain");
if (!url) {
  console.error("usage: node tools/diag.cjs <url> [--plain]");
  process.exit(2);
}

(async () => {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    locale: "zh-CN",
  });
  const page = await context.newPage();
  if (!plain) {
    const BLOCKED_TYPES = new Set(["media", "manifest", "other"]);
    const BLOCKED_HOSTS = ["doubleclick.net", "googletagmanager.com", "google-analytics.com", "facebook.net", "connect.facebook.net"];
    await page.route("**/*", (route) => {
      const request = route.request();
      const type = request.resourceType();
      const host = new URL(request.url()).host;
      const blocked = BLOCKED_TYPES.has(type) || BLOCKED_HOSTS.some((item) => host.endsWith(item));
      console.log(`${blocked ? "ABORT" : "pass "} [${type}] ${request.url().slice(0, 120)} redirectFrom=${request.redirectedFrom() ? request.redirectedFrom().url().slice(0, 80) : "-"}`);
      return blocked ? route.abort() : route.continue();
    });
  }
  page.on("requestfailed", (request) => console.log(`FAILED [${request.resourceType()}] ${request.url().slice(0, 120)} :: ${request.failure() && request.failure().errorText}`));
  page.on("response", (response) => { if (response.status() >= 400) console.log(`HTTP ${response.status()} ${response.url().slice(0, 120)}`); });
  page.on("console", (message) => { if (message.type() === "error") console.log(`CONSOLE ${message.text().slice(0, 160)}`); });
  page.on("pageerror", (error) => console.log(`PAGEERROR ${String(error).slice(0, 160)}`));
  page.on("framenavigated", (frame) => { if (frame === page.mainFrame()) console.log(`NAVIGATED ${frame.url().slice(0, 120)}`); });
  const probe = (label) => page.evaluate((tag) => {
    const body = document.body;
    const style = body ? getComputedStyle(body) : null;
    return `${tag}: text=${body ? (body.innerText || "").trim().length : -1} html=${document.documentElement.outerHTML.length} bodyDisplay=${style && style.display} bodyVisibility=${style && style.visibility} bodyOpacity=${style && style.opacity} children=${body ? body.children.length : -1} images=${document.images.length} broken=${Array.from(document.images).filter((img) => img.complete && !img.naturalWidth).length}`;
  }, label).catch((error) => `${label}: probe failed ${String(error.message).split("\n")[0]}`);
  const started = Date.now();
  try {
    await page.goto(url, { waitUntil: "load", timeout: 25000 });
    console.log(`LOADED in ${Date.now() - started}ms → ${page.url()}`);
  } catch (error) {
    console.log(`GOTO ERROR after ${Date.now() - started}ms: ${String(error.message).split("\n")[0]}`);
  }
  console.log(await probe("t+0s"));
  await page.waitForTimeout(3000);
  console.log(await probe("t+3s"));
  await page.waitForTimeout(5000);
  console.log(await probe("t+8s"));
  console.log("title:", await page.title().catch(() => "(n/a)"));
  await browser.close();
})();
