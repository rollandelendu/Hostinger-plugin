"""(bale) Pop a still cut-out image in above him while he points up, muted, each with its view count; his raised arm
and hair stay in front (difference key against a clean plate of the static room).
usage: image_overlay.py spec.json src.mov text.mp4 out.mp4"""
import json, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SPEC, SRC, TXT, OUT = sys.argv[1:5]
spec = json.load(open(SPEC))
W, H, FPS = 1080, 1920, 30
CW, CH, CY = 310, 551, 70                       # card size and top
IMG, IT, IEND, IX, IY, IH = 'img/bale.png', 19.557, 21.0, 650, 40, 640  # image, pop time, gone by, centre x, top, height
REELS = [  # file, appears at (his "this"), card x, views label, platform
    ('reels/ig.mp4', 31.41, 740, '28,985 views', 'Instagram'),
    ('reels/fb1.mp4', 33.153, 385, '215K views', 'Facebook'),
    ('reels/fb2.mp4', 34.355, 30, '38K views', 'Facebook'),
]
T0, T1 = IT - 0.12, IEND   # overlay window; exit animation ends at T1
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
plate = np.median(np.stack([grab(t) for t in np.arange(T0 - 3.5, T1 + 3.0, 0.25)]), axis=0).astype(np.int16)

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


im = Image.open(IMG).convert('RGBA'); im = im.resize((int(im.width * IH / im.height), IH), Image.LANCZOS)
sh = Image.new('L', (im.width + 120, im.height + 120), 0); sh.paste(im.getchannel('A').point(lambda v: int(v * .55)), (60, 80))
sh = sh.filter(ImageFilter.GaussianBlur(22))
def reader(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    def nxt():
        b = p.stdout.read(W * H * 3)
        return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 else None
    return nxt
txt = reader(TXT); src = reader(SRC)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', TXT, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    f = txt(); sf = src()
    if f is None or sf is None: break
    t = n / FPS
    if T0 <= t < T1:
        img = Image.fromarray(f).convert('RGBA')
        out_k = 1 - ease((t - (T1 - 0.25)) / 0.25)
        s = (0.55 + 0.45 * back((t - (IT - 0.1)) / 0.28)) * (0.85 + 0.15 * out_k)
        a = clamp((t - (IT - 0.1)) / 0.12) * out_k
        cx, cy = IX, IY + IH / 2
        ss = sh.resize((int(sh.width * s), int(sh.height * s)))
        img.paste((0, 0, 0, 255), (int(cx - ss.width / 2), int(cy - ss.height / 2)), ss.point(lambda v: int(v * a)))
        c = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        c.putalpha(c.getchannel('A').point(lambda v: int(v * a)))
        img.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
        m = apply_zoom(Image.fromarray(key(sf[:KEY_H])), zoom_at(t))
        img.paste(Image.fromarray(f), (0, 0), m)
        f = np.asarray(img.convert('RGB'))
    enc.stdin.write(np.ascontiguousarray(f).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
