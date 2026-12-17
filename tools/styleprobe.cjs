/**
 * 设计参考抓样：对一个页面逐屏截图，并读出主要文字与按钮的计算样式，供重做设计时对照。
 *
 * 用法:
 *   NODE_PATH=$(npm root -g) node tools/styleprobe.cjs <url> <outDir> <name> [--slices N] [--width W] [--height H]
 *
 * 只渲染公开页面并保存截图与样式数据；输出目录里只有图片和 JSON，不执行页面里的任何内容。
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const positional = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
const [url, outDir, name] = positional;
const option = (key, fallback) => {
  const index = process.argv.indexOf(key);
  return index === -1 ? fallback : Number(process.argv[index + 1]);
};
if (!url || !outDir || !name) {
  console.error("usage: node tools/styleprobe.cjs <url> <outDir> <name> [--slices N] [--width W] [--height H]");
  process.exit(2);
}
const SLICES = option("--slices", 6);
const WIDTH = option("--width", 1440);
const HEIGHT = option("--height", 900);

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  const context = await browser.newContext({
    viewport: { width: WIDTH, height: HEIGHT },
    deviceScaleFactor: 1,
    userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    locale: "zh-CN",
  });
  const page = await context.newPage();
  await page.goto(url, { waitUntil: "load", timeout: 45000 }).catch(() => {});
  await page.waitForTimeout(3000);
  const styles = await page.evaluate(() => {
    const describe = (selector) => {
      const el = Array.from(document.querySelectorAll(selector)).find((node) => {
        const r = node.getBoundingClientRect();
        return r.width > 8 && r.height > 8 && getComputedStyle(node).visibility !== "hidden";
      });
      if (!el) return null;
      const cs = getComputedStyle(el);
      return {
        text: (el.innerText || el.textContent || "").replace(/\s+/g, " ").trim().slice(0, 70),
        fontFamily: cs.fontFamily.slice(0, 110), fontSize: cs.fontSize, fontWeight: cs.fontWeight, letterSpacing: cs.letterSpacing,
        lineHeight: cs.lineHeight, color: cs.color, background: cs.backgroundColor, radius: cs.borderRadius,
        padding: cs.padding, textTransform: cs.textTransform, boxShadow: cs.boxShadow === "none" ? "none" : cs.boxShadow.slice(0, 90),
      };
    };
    const root = getComputedStyle(document.documentElement);
    const variables = {};
    for (const property of Array.from(document.styleSheets).slice(0, 12)) {
      let rules;
      try { rules = property.cssRules; } catch (error) { continue; }
      for (const rule of Array.from(rules || [])) {
        if (rule.selectorText === ":root" || rule.selectorText === "html") {
          for (const key of Array.from(rule.style)) if (key.startsWith("--") && !(key in variables)) variables[key] = rule.style.getPropertyValue(key).trim().slice(0, 60);
        }
      }
    }
    const backgrounds = Array.from(document.querySelectorAll("section, header, footer, main, div")).map((el) => {
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height), bg: cs.backgroundColor, image: cs.backgroundImage.slice(0, 60) };
    }).filter((item) => item.w >= innerWidth * 0.8 && item.h > 200).slice(0, 8);
    return {
      title: document.title, lang: document.documentElement.lang, rootFontSize: root.fontSize,
      body: { ...describe("body"), height: document.documentElement.scrollHeight },
      backgrounds,
      fonts: Array.from(new Set(Array.from(document.querySelectorAll("h1,h2,h3,p,a,button,span")).map((el) => getComputedStyle(el).fontFamily.split(",")[0].replace(/"/g, "").trim()))).slice(0, 8),
      h1: describe("h1"), h2: describe("h2"), h3: describe("h3"), p: describe("main p, p"), link: describe("main a, a"),
      buttonPrimary: Array.from(document.querySelectorAll("button, a")).map((el) => {
        const cs = getComputedStyle(el), r = el.getBoundingClientRect();
        return { text: (el.innerText || "").trim().slice(0, 30), bg: cs.backgroundColor, color: cs.color, radius: cs.borderRadius, fontSize: cs.fontSize, fontWeight: cs.fontWeight, w: Math.round(r.width), h: Math.round(r.height) };
      }).filter((item) => item.text && item.w > 40 && item.w < 400 && item.h >= 30 && item.h <= 80).slice(0, 10),
      variables,
    };
  });
  fs.writeFileSync(path.join(outDir, `${name}.json`), JSON.stringify(styles, null, 1));
  const height = styles.body ? styles.body.height : HEIGHT;
  const slices = [];
  for (let index = 0; index < SLICES; index++) {
    const top = Math.min(index * (HEIGHT - 120), Math.max(0, height - HEIGHT));
    await page.evaluate((y) => { document.documentElement.style.scrollBehavior = "auto"; window.scrollTo(0, y); }, top);
    await page.waitForTimeout(1400);
    const file = path.join(outDir, `${name}-${index}.jpg`);
    await page.screenshot({ path: file, type: "jpeg", quality: 78 });
    slices.push(file);
  }
  console.log(JSON.stringify(styles, null, 1));
  console.log("slices:", slices.join(" "));
  await browser.close();
})().catch((error) => { console.error(error); process.exit(1); });
