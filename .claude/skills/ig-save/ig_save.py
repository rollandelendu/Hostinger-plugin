"""Instagram Reel save animation over a 1080x1920 video (Rolland's standing rule for "save this video").

usage: python3 ig_save.py in.mp4 out.mp4 SAVE_T TAP_T OUT_T "caption line" [screen_src.mp4]
  SAVE_T: start of the word "Save" (card pops in 0.05 s before it)
  TAP_T : word right after "video" (finger taps the bookmark, it fills, "Saved" toast)
  OUT_T : ~0.25 s before his next sentence (card drops out over 0.25 s)
  screen_src: what plays inside the phone (default: in.mp4, i.e. his own reel; use the
              un-texted source so captions don't show twice)
Video only is re-encoded; audio is copied. Add sounds in the mix: swish at SAVE_T-0.05 (-10 dB
in fact-flash mix.py "sfx"), pop at TAP_T.
"""
import cv2, numpy as np, subprocess, os, sys, tempfile, urllib.parse
IN, OUT_F, SA, TAP, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
# keep the input's exact frame rate (a 29.97 fps cut re-encoded at 30 drifts out of sync, Dec 2026)
RATE = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', IN], capture_output=True, text=True).stdout.strip() or '30'
_n, _, _d = RATE.partition('/'); FPS = float(_n) / float(_d or 1)
CAP = sys.argv[6] if len(sys.argv) > 6 else ''
SCR = sys.argv[7] if len(sys.argv) > 7 else IN
HERE = os.path.dirname(os.path.abspath(__file__))
A = SA - 0.05
tmp = tempfile.mkdtemp()
# avatar / thumb from the screen source
for name, vf in [('avatar.png', 'crop=500:500:290:640,scale=120:120'), ('thumb.jpg', 'scale=120:-1')]:
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(max(0, A - 3)), '-i', SCR, '-frames:v', '1', '-vf', vf,
                    os.path.join(HERE, 'assets', name)], check=True)
q = urllib.parse.urlencode({'a': A, 'tap': TAP, 'out': OUT, 'cap': CAP})
f0, f1 = int(A * FPS), int((OUT + 0.3) * FPS) + 1
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{HERE}/assets/save.html?{q}');await p.waitForTimeout(400);
for(let f={f0};f<{f1};f++){{await p.evaluate(t=>seek(t),f/{FPS});await p.screenshot({{path:'{tmp}/f'+String(f).padStart(5,'0')+'.png',omitBackground:true}});}}await b.close();}})();"""
open(os.path.join(tmp, 'r.js'), 'w').write(js)
subprocess.run(['node', os.path.join(tmp, 'r.js')], check=True)
C = lambda x: max(0, min(1, x)); ease = lambda t: 1 - (1 - t) ** 3
def back(t): t = C(t); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
W, H = 1080, 1920; CX, CY, CW, CH = 250, 190, 580, 1031
m = np.zeros((CH, CW), np.uint8); r = 46
cv2.rectangle(m, (r, 0), (CW - r, CH), 255, -1); cv2.rectangle(m, (0, r), (CW, CH - r), 255, -1)
for x, y in [(r, r), (CW - r, r), (r, CH - r), (CW - r, CH - r)]: cv2.circle(m, (x, y), r, 255, -1)
cap = cv2.VideoCapture(IN); src = cv2.VideoCapture(SCR)
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', RATE, '-i', '-',
     '-i', IN, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
     '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', OUT_F], stdin=subprocess.PIPE)
f = 0
while True:
    ok, fr = cap.read(); ok2, sf = src.read()
    if not ok: break
    t = f / FPS
    if A <= t < OUT + 0.25 and ok2:
        ki = C((t - A) / .35); ko = C((t - OUT) / .25); op = C(ki * 2) * (1 - ko)
        fr = (fr * (1 - 0.62 * ease(ki) * (1 - ko))).astype(np.uint8)
        sc = (.82 + .18 * back(ki)) * (1 - .06 * ko); ty = (1 - ease(ki)) * 90 + ko * 40
        scr = cv2.resize(sf, (CW, CH), interpolation=cv2.INTER_AREA)
        cx, cy = CX + CW / 2, CY + CH / 2 + ty
        M = np.float32([[sc, 0, cx - sc * CW / 2], [0, sc, cy - sc * CH / 2]])
        mk = cv2.warpAffine(m, M, (W, H)).astype(np.float32)[..., None] / 255 * op
        fr = (cv2.warpAffine(scr, M, (W, H)) * mk + fr * (1 - mk)).astype(np.uint8)
    o = f'{tmp}/f{f:05d}.png'
    if os.path.exists(o):
        ov = cv2.imread(o, cv2.IMREAD_UNCHANGED); a = ov[..., 3:4].astype(np.float32) / 255
        fr = (ov[..., :3] * a + fr * (1 - a)).astype(np.uint8)
    p.stdin.write(fr.tobytes()); f += 1
p.stdin.close(); p.wait(); print('frames', f)
