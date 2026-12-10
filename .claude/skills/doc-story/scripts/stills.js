const { chromium } = require('playwright');
(async () => {
  const [, , html, outdir, ...ts] = process.argv;
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + html); await pg.evaluate(() => document.fonts.ready);
  for (const t of ts) { await pg.evaluate(t => seek(+t), t); await pg.screenshot({ path: `${outdir}/still_${t}.jpg`, type: 'jpeg', quality: 80 }); }
  await b.close();
})();
