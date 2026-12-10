// render each scene [a,b) at 30 fps to scenes/<id>.mp4
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs');
(async () => {
  const html = process.argv[2], outdir = process.argv[3]; fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + html); await pg.evaluate(() => document.fonts.ready);
  const scenes = await pg.evaluate(() => [...document.querySelectorAll('.scene')].map(s => [s.id, +s.dataset.a, +s.dataset.b]));
  const only = process.argv[4];
  for (const [id, a, bb] of scenes) {
    if (only && !only.split(',').includes(id)) continue;
    const n = Math.round((bb - a) * 30), tmp = `${outdir}/${id}.tmp.mp4`;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', tmp]);
    for (let i = 0; i < n; i++) { await pg.evaluate(t => seek(t), a + i / 30); const buf = await pg.screenshot({ type: 'jpeg', quality: 92 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code === 0) fs.renameSync(tmp, `${outdir}/${id}.mp4`); console.log(id, n, 'frames', code === 0 ? 'ok' : 'FAILED');
  }
  await b.close();
})();
