"""Pop the example reels in above him while he points up, muted, each with its view count; his raised arm
and hair stay in front (difference key against a clean plate of the static room).
usage: reels_overlay.py spec.json src.mov text.mp4 out.mp4"""
import json, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SPEC, SRC, TXT, OUT = sys.argv[1:5]
spec = json.load(open(SPEC))
W, H, FPS = 1080, 1920, 30
CW, CH, CY = 310, 551, 70                       # card size and top
REELS = [  # file, appears at (his "this"), card x, views label, platform
    ('reels/ig.mp4', 31.41, 740, '28,985 views', 'Instagram'),
    ('reels/fb1.mp4', 33.153, 385, '215K views', 'Facebook'),
    ('reels/fb2.mp4', 34.355, 30, '38K views', 'Facebook'),
]
T0, T1 = min(r[1] for r in REELS) - 0.12, 38.30   # overlay window; exit animation ends at T1
KEY_H = 860                                        # rows used for the arm key

def clamp(x): return min(max(x, 0.0), 1.0)
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---- zoom: same as render.py so the key lines up with the zoomed text.mp4 frame
ZOOM = [tuple(z) for z in spec.get('zoom', [])]
ZC = tuple(spec.get('zoom_anchor', [540, 500]))
def zoom_at(t):
    prev = 1.0
    for s, e, a, b in ZOOM:
        if s <= t < e:
            z = a + (b - a) * (t - s) / (e - s)
            if t - s < 0.07 and z > prev:
                z = prev + (z - prev) * ease((t - s) / 0.07)
            return z
        prev = b
    return 1.0
def apply_zoom(img, z):
    if z <= 1.0005:
        return img
    w, h = W / z, H / z
    x0 = min(max(ZC[0] - w * ZC[0] / W, 0), W - w); y0 = min(max(ZC[1] - h * ZC[1] / H, 0), H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def grab(t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', SRC, '-frames:v', '1', '-vf', f'crop={W}:{KEY_H}:0:0',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(KEY_H, W, 3)
plate = np.median(np.stack([grab(t) for t in np.arange(T0 - 1.5, T1 + 0.8, 0.25)]), axis=0).astype(np.int16)

def key(src_top):
    f = src_top.astype(np.int16)
    lum = f @ np.array([0.3, 0.59, 0.11]); plum = plate @ np.array([0.3, 0.59, 0.11])
    d = np.abs(f - plate).max(axis=2)
    # skin, hair and watch are darker than the lit wall; bright curtain shifts are ignored
    m = ((((plum - lum) > 30) | (d > 28)) & (lum < 150)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 2500:
            keep[lab == i] = 255
    inv = 255 - keep; n2, l2, s2, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n2):
        if s2[i, 4] < 20000:
            keep[l2 == i] = 255
    keep = cv2.erode(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    keep = cv2.GaussianBlur(keep, (0, 0), 2.5)
    full = np.zeros((H, W), np.uint8); full[:KEY_H] = keep
    return full

# ---- card chrome
bold = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 34)
semi = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 22)
R = 26
cmask = Image.new('L', (CW, CH), 0); ImageDraw.Draw(cmask).rounded_rectangle([0, 0, CW - 1, CH - 1], R, fill=255)
def chrome(views, plat):
    """overlay drawn on top of the video inside the card: bottom gradient, views pill, platform tag"""
    ov = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    g = np.zeros((CH, CW), np.uint8); g[CH - 170:] = np.linspace(0, 170, 170)[:, None].astype(np.uint8)
    ov = Image.alpha_composite(ov, Image.merge('RGBA', [Image.new('L', (CW, CH), 0)] * 3 + [Image.fromarray(g)])); d = ImageDraw.Draw(ov)
    tw = d.textlength(views, font=bold); pw = tw + 74
    d.rounded_rectangle([16, CH - 76, 16 + pw, CH - 22], 27, fill=(255, 255, 255, 245))
    d.polygon([(34, CH - 62), (34, CH - 36), (56, CH - 49)], fill=(17, 17, 17, 255))
    d.text((64, CH - 70), views, font=bold, fill=(17, 17, 17, 255))
    tw2 = d.textlength(plat, font=semi)
    d.rounded_rectangle([14, 14, 14 + tw2 + 28, 52], 19, fill=(0, 0, 0, 140))
    d.text((28, 19), plat, font=semi, fill=(255, 255, 255, 255))
    return ov
def frame_card(vid_rgb, ov):
    c = Image.fromarray(vid_rgb).convert('RGBA'); c = Image.alpha_composite(c, ov)
    out = Image.new('RGBA', (CW + 12, CH + 12), (0, 0, 0, 0))
    border = Image.new('L', (CW + 12, CH + 12), 0); ImageDraw.Draw(border).rounded_rectangle([0, 0, CW + 11, CH + 11], R + 6, fill=255)
    out.paste((255, 255, 255, 255), (0, 0), border)
    out.paste(c, (6, 6), cmask)
    return out
shadow_base = Image.new('L', (CW + 80, CH + 80), 0)
ImageDraw.Draw(shadow_base).rounded_rectangle([40, 52, CW + 52, CH + 64], R + 6, fill=150)
shadow_base = shadow_base.filter(ImageFilter.GaussianBlur(18))

def reader(path, w=None, h=None):
    vf = [] if w is None else ['-vf', f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path] + vf + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-an', '-'], stdout=subprocess.PIPE)
    ww, hh = (w, h) if w else (W, H)
    last = [None]
    def nxt():
        b = p.stdout.read(ww * hh * 3)
        if len(b) == ww * hh * 3:
            last[0] = np.frombuffer(b, np.uint8).reshape(hh, ww, 3)
        return last[0]           # a reel that ends holds its last frame
    return nxt

reels = [dict(f=f, t=t, x=x, ov=chrome(v, p), rd=None) for f, t, x, v, p in REELS]
txt = reader(TXT)
src = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', TXT, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    f = txt()
    sb = src.stdout.read(W * H * 3)
    if f is None or len(sb) < W * H * 3 or (n and f is prev_f):
        break
    prev_f = f
    t = n / FPS
    if T0 <= t < T1:
        img = Image.fromarray(f).convert('RGBA')
        out_k = 1 - ease((t - (T1 - 0.25)) / 0.25)
        for r in reels:
            if t < r['t'] - 0.1:
                continue
            if r['rd'] is None:
                r['rd'] = reader(r['f'], CW, CH)
            card = frame_card(r['rd'](), r['ov'])
            s = (0.55 + 0.45 * back((t - (r['t'] - 0.1)) / 0.28)) * (0.85 + 0.15 * out_k)
            a = clamp((t - (r['t'] - 0.1)) / 0.12) * out_k
            cw, ch = int(card.width * s), int(card.height * s)
            cx, cy = r['x'] + CW / 2, CY + CH / 2
            sh = shadow_base.resize((int(shadow_base.width * s), int(shadow_base.height * s)))
            img.paste((0, 0, 0, 255), (int(cx - sh.width / 2), int(cy - sh.height / 2)), sh.point(lambda v: int(v * a)))
            cs = card.resize((cw, ch), Image.BICUBIC)
            cs.putalpha(cs.getchannel('A').point(lambda v: int(v * a)))
            img.alpha_composite(cs, (int(cx - cw / 2), int(cy - ch / 2)))
        # his arm / hair back in front of the cards
        srcf = np.frombuffer(sb, np.uint8).reshape(H, W, 3)
        m = Image.fromarray(key(srcf[:KEY_H]))
        z = zoom_at(t)
        m = apply_zoom(m, z)
        img.paste(Image.fromarray(f), (0, 0), m)
        f = np.asarray(img.convert('RGB'))
    enc.stdin.write(np.ascontiguousarray(f).tobytes())
    n += 1
enc.stdin.close(); enc.wait()
print('frames', n)
