// render the whole page on a new timeline: warp.json = {"dur": D, "anchors": [[newT, oldT], ...]} (piecewise linear)
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs');
(async () => {
  const [html, warpf, out] = process.argv.slice(2); const W = JSON.parse(fs.readFileSync(warpf));
  const A = W.anchors; const map = t => { for (let i = 1; i < A.length; i++) if (t <= A[i][0]) { const [n0, o0] = A[i - 1], [n1, o1] = A[i]; return o0 + (t - n0) * (o1 - o0) / (n1 - n0); } return A[A.length - 1][1]; };
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + html); await pg.evaluate(() => document.fonts.ready);
  const n = Math.round(W.dur * 30);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out]);
  for (let i = 0; i < n; i++) { await pg.evaluate(t => seek(t), Math.min(map(i / 30), 60.98)); const buf = await pg.screenshot({ type: 'jpeg', quality: 92 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); console.log('done', n, await new Promise(r => ff.on('close', r))); await b.close();
})();
