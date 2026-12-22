import { execFileSync } from "node:child_process";
import assert from "node:assert/strict";
import { existsSync, readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { chromium } from "playwright-core";
import { marked } from "marked";
import axe from "axe-core";

const executablePath =
  process.env.CHROME_BIN ||
  [
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].find(existsSync);
const browser = await chromium.launch({ executablePath });
const markdown = readFileSync("README.md", "utf8");
const css = `
*{box-sizing:border-box}body{--fg:#1f2328;--bg:#fff;--border:#d1d9e0;--link:#0969da;--quote:#53616e;background:var(--bg);color:var(--fg);margin:0;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
@media(prefers-color-scheme:dark){body{--fg:#e6edf3;--bg:#0d1117;--border:#30363d;--link:#79b8ff;--quote:#afbdca}}
main{max-width:904px;border:1px solid var(--border);border-radius:8px;padding:24px;margin:16px auto;overflow-wrap:anywhere}
h1,h2{padding-bottom:.3em;border-bottom:1px solid var(--border);line-height:1.25}h1{margin-top:0}h3{margin-block:12px 8px}h2{margin-top:24px}
p{margin:0 0 16px}a{color:var(--link);text-decoration:none}img{max-width:100%;vertical-align:middle}table{border-collapse:collapse;width:100%;table-layout:fixed}
td,th{border:1px solid var(--border);padding:8px 12px;text-align:left}th:first-child{width:31%}
blockquote{margin:0 0 16px;border-left:4px solid var(--border);padding:0 1em;color:var(--quote)}
details{margin-top:16px}summary{cursor:pointer}
@media(min-width:768px) and (max-width:1024px){main{max-width:calc(100% - 310px)}}@media(max-width:750px){main{padding:16px;margin:8px}h1{font-size:1.75rem}td,th{padding:6px}th:first-child{width:38%}}
`;
const content = marked.parse(markdown);
assert.equal((content.match(/<h1>/g) || []).length, 1);
assert(!content.includes("<code>##"));
mkdirSync("preview", { recursive: true });
writeFileSync(
  "preview/index.html",
  `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="../"><title>Demetrius Leonardo · Profile preview</title><style>${css}</style></head><body><main>${content}</main></body></html>`,
);
try {
  for (const theme of ["light", "dark"]) {
    const page = await browser.newPage({
      colorScheme: theme,
      reducedMotion: "reduce",
      deviceScaleFactor: 1,
    });
    await page.route(/^https?:/, (r) => r.abort());
    for (const width of [375, 390, 768, 1024, 1440, 1920]) {
      await page.setViewportSize({ width, height: 1000 });
      await page.goto(pathToFileURL(resolve("preview/index.html")).href);
      await page.evaluate(async () => {
        await Promise.all([...document.images].map((x) => x.decode()));
        await document.fonts.ready;
      });
      const pictures = await page
        .locator("picture img")
        .evaluateAll((els) => els.map((el) => el.currentSrc));
      assert.equal(pictures.length, 2);
      assert.match(pictures[0], /terminal-/);
      assert.match(pictures[1], /launch-still-/);
      assert.deepEqual(await page.locator("h2").allTextContents(), [
        "Experience",
        "Selected projects",
      ]);
      assert.equal(await page.locator("h3 a").count(), 3);
      const play = page.getByRole("link", { name: /Play DOOM/ });
      assert.equal(
        await play.getAttribute("href"),
        "https://www.dosgamesarchive.com/play/doom",
      );
      assert.equal(await play.locator("picture img").count(), 1);
      for (const url of pictures)
        assert(
          url.endsWith((width <= 900 ? "-compact" : "") + "-" + theme + ".svg"),
          url,
        );
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await page
        .locator("details")
        .evaluateAll((els) => els.forEach((e) => (e.open = true)));
      assert(
        await page.evaluate(
          () =>
            document.querySelector("main").scrollWidth <=
            document.querySelector("main").clientWidth,
        ),
      );
      await page.addScriptTag({ content: axe.source });
      const violations = await page.evaluate(async () =>
        (
          await window.axe.run({
            runOnly: {
              type: "tag",
              values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"],
            },
          })
        ).violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
      );
      assert.deepEqual(violations, []);
      await page
        .locator("details")
        .evaluateAll((els) => els.forEach((e) => (e.open = false)));
      // Capture settled frames without triggering viewport changes in nested SVGs.
      const height = await page.evaluate(
        () => document.documentElement.scrollHeight,
      );
      await page.setViewportSize({ width, height });
      await page.waitForTimeout(2700);
      const full = await page.screenshot({
        fullPage: true,
        animations: "allow",
        path: `preview/${theme}-${width}.png`,
      });
      const second = await page.screenshot({
        fullPage: true,
        animations: "allow",
      });
      if (!full.equals(second)) {
        // Chromium can vary a rounded edge by one RGB level between frames.
        const file = "preview/second.png";
        writeFileSync(file, second);
        execFileSync("python", [
          "-c",
          `
import sys
from PIL import Image, ImageChops
a,b=[Image.open(p).convert("RGB") for p in sys.argv[1:]]
assert a.size==b.size
diff=ImageChops.difference(a,b)
assert max(v for _,v in diff.getextrema())<=1,diff.getbbox()
`,
          "preview/" + theme + "-" + width + ".png",
          file,
        ]);
      }
      await page.emulateMedia({ reducedMotion: "no-preference" });
      await page.waitForFunction(() => {
        const image = document.querySelector("a picture img");
        return (
          image.complete &&
          image.currentSrc.includes("launch-") &&
          !image.currentSrc.includes("still")
        );
      });
      await page.emulateMedia({ reducedMotion: "reduce" });
      console.log("PASS", theme, width);
    }
    await page.close();
  }
} finally {
  await browser.close();
}
