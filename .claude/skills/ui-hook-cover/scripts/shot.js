// render a cover page to PNG: node shot.js page.html out.png [width height]
const { chromium } = require('playwright');
(async () => {
  const [, , html, out, w = 1080, h = 1920] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto('file://' + require('path').resolve(html)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: out }); await b.close();
})();
