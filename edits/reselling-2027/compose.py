"""Fact Flash + explainer cutaways: put the 4-step glow meter on the camera shots, then hard-cut the
white explainer scenes in over their windows.
usage: compose_explainers.py text.mp4 scenes_dir out.mp4
Edit SCENES (id, start, end) and SEGS (fill time, label, colour) for each video; SHOW/DRAIN/HIDE time the meter."""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TXT, SC, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
SCENES = [('s1', 13.45, 19.45), ('s2', 21.15, 26.25), ('s3', 38.40, 43.35), ('s4', 47.80, 55.90)]
# meter: 4 segments fill as he reaches each number; drains on "get your time BACK"
SEGS = [(13.933, 'BUY A BALE', (255, 45, 45)), (20.698, 'SELL AS IS', (212, 255, 26)), (38.681, 'REPEAT', (46, 184, 255))]
SHOW, DRAIN, HIDE = 11.811, 99, 47.3
Y0, BX, BW, BH, GAP = 1480, 170, 740, 40, 10
SW = (BW - (len(SEGS) - 1) * GAP) / len(SEGS)
lab = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26)

def clamp(x): return min(max(x, 0.0), 1.0)
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3

def meter(t):
    """RGBA strip (W x 200) for time t, or None."""
    vis = ease((t - SHOW) / 0.25) * (1 - ease((t - HIDE) / 0.3))
    if vis <= 0.001:
        return None
    base = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
    fill = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
    db, df = ImageDraw.Draw(base), ImageDraw.Draw(fill)
    y = 20
    for i, (tf, name, col) in enumerate(SEGS):
        x = BX + i * (SW + GAP)
        db.rounded_rectangle([x, y, x + SW, y + BH], 6, fill=(30, 30, 30, 150), outline=(255, 255, 255, 110), width=2)
        p = ease((t - tf) / 0.35)
        if t > DRAIN:  # empties right to left
            p *= 1 - ease((t - DRAIN - (len(SEGS) - 1 - i) * 0.12) / 0.3)
        if p > 0:
            df.rounded_rectangle([x, y, x + SW * p, y + BH], 6, fill=col + (255,))
        la = clamp((t - tf) / 0.2) * (1 - clamp((t - DRAIN) / 0.4))
        tw = db.textlength(name, font=lab)
        db.text((x + SW / 2 - tw / 2 + 1, y + BH + 15), name, font=lab, fill=(0, 0, 0, int(120 * la)))
        db.text((x + SW / 2 - tw / 2, y + BH + 14), name, font=lab, fill=(255, 255, 255, int(255 * la)))
    glow = fill.filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(base, glow)
    out = Image.alpha_composite(out, glow)
    out = Image.alpha_composite(out, fill)
    a = np.asarray(out).astype(np.float32) / 255
    a[..., 3] *= vis
    return a

def reader(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=W * H * 6)
    def nxt():
        b = p.stdout.read(W * H * 3)
        return None if len(b) < W * H * 3 else np.frombuffer(b, np.uint8).reshape(H, W, 3)
    return nxt

cam = reader(TXT)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', TXT, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', OUT], stdin=subprocess.PIPE)
cur, cur_read = None, None
n = 0
while True:
    f = cam()
    if f is None:
        break
    t = n / FPS
    sc = next((s for s in SCENES if s[1] <= t + 1e-6 < s[2]), None)
    if sc:
        if cur != sc[0]:
            cur, cur_read = sc[0], reader(os.path.join(SC, sc[0] + '.mp4'))
        g = cur_read()
        if g is not None:
            f = g
    else:
        cur = None
        m = meter(t)
        if m is not None:
            f = f.astype(np.float32) / 255
            reg = f[Y0 - 20:Y0 + 180]
            f[Y0 - 20:Y0 + 180] = reg * (1 - m[..., 3:4]) + m[..., :3] * m[..., 3:4]
            f = (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)
    enc.stdin.write(np.ascontiguousarray(f).tobytes())
    n += 1
enc.stdin.close(); enc.wait()
print('frames', n)
