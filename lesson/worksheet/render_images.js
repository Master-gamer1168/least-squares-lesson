// Renders the worksheet's math (TeX, via KaTeX) and figures (SVG) to PNG with headless Chromium.
// Usage: node render_images.js <items.json> <out-dir> <katex-dir>
// items.json: [{ "id": "...", "tex": "..." } | { "id": "...", "svg": "<svg ...>" }]
// Writes <out-dir>/<id>.png and <out-dir>/sizes.json ({ id: [cssWidth, cssHeight] }).
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const [itemsPath, outDir, katexDir] = process.argv.slice(2);
const katex = require(path.join(katexDir, "katex"));
const items = JSON.parse(fs.readFileSync(itemsPath, "utf8"));
fs.mkdirSync(outDir, { recursive: true });

const body = items.map((it) => {
  const inner = it.tex !== undefined
    ? katex.renderToString(it.tex, { displayMode: true, throwOnError: true, trust: true, strict: false })
    : it.svg;
  return `<div class="item" id="${it.id}">${inner}</div>`;
}).join("\n");

const css = path.join(katexDir, "katex", "dist", "katex.min.css");
const html = `<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="file://${css}">
<style>
  body { margin: 0; background: #fff; font-family: "Open Sans", sans-serif; }
  .item { display: inline-block; padding: 2px 4px; background: #fff; }
  .item .katex-display { margin: 0; }
  .katex { font-size: 1.15em; }
</style></head><body>${body}</body></html>`;
const htmlPath = path.join(outDir, "_render.html");
fs.writeFileSync(htmlPath, html);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 4 });
  await page.goto("file://" + htmlPath);
  await page.evaluate(() => document.fonts.ready);
  const sizes = {};
  for (const it of items) {
    const el = await page.$("#" + it.id);
    const box = await el.boundingBox();
    sizes[it.id] = [box.width, box.height];
    await el.screenshot({ path: path.join(outDir, it.id + ".png") });
  }
  fs.writeFileSync(path.join(outDir, "sizes.json"), JSON.stringify(sizes, null, 1));
  await browser.close();
  fs.unlinkSync(htmlPath);
  console.log(`rendered ${items.length} images`);
})();
