import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, TX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 30
DUR = 50.83
FONTS = {
    'eyebrow': ('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 52, 0.0),
    'caption': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 62, -0.01),
    'big': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 230, -0.05),
    'italic': ('/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf', 175, -0.01),
}
MAXW = 960
CAP_Y = 1060
PAD = 40

def fit_font(style, text):
    path, size, track = FONTS[style]
    while True:
        f = ImageFont.truetype(path, size)
        if line_width(f, text, track, style) <= MAXW or size < 40:
            return f, track
        size -= 6

def word_gap(f, style):
    sp = f.getlength(' ')
    return sp * (2.0 if style == 'eyebrow' else 1.0)

def word_width(f, w, track):
    return f.getlength(w) + track * f.size * max(len(w) - 1, 0)

def line_width(f, text, track, style):
    ws = text.split(' ')
    return sum(word_width(f, w, track) for w in ws) + word_gap(f, style) * (len(ws) - 1)

def sprite(f, text, track, ghost=False):
    """RGBA sprite of one word with soft shadow. Returns (img, x_offset, y_offset)."""
    asc, desc = f.getmetrics()
    w = int(word_width(f, text, track)) + 2 * PAD
    h = asc + desc + 2 * PAD
    txt = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(txt)
    x = PAD
    for ch in text:
        d.text((x, PAD), ch, font=f, fill=255)
        x += f.getlength(ch) + track * f.size
    if ghost:
        a = txt.filter(ImageFilter.GaussianBlur(f.size * 0.035))
        img = Image.new('RGBA', (w, h), (255, 255, 255, 0))
        img.putalpha(a.point(lambda v: int(v * 0.28)))
        return np.asarray(img).astype(np.float32) / 255
    sh = txt.filter(ImageFilter.GaussianBlur(max(6, f.size * 0.05))).point(lambda v: int(v * 0.45))
    base = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    base.putalpha(sh)
    shifted = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    shifted.paste(base, (0, 3))
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    white.putalpha(txt)
    out = Image.alpha_composite(shifted, white)
    return np.asarray(out).astype(np.float32) / 255

# ---------- transcript ----------
d = json.load(open(TX))
words = [w for s in d['segments'] for w in s['words'] if 'start' in w]
for w in words:
    if w['word'].lower().startswith('axis'):
        w['word'] = 'ACCESS'

# ---------- hero blocks: (start, end, [lines]) line = (style, [(word, t_solid)]) ----------
B = [
    (0.0, 4.3, [('eyebrow', [('you', 0.042), ("don't", 0.222), ('need', 0.422), ('money', 0.682), ('to', 0.983), ('make', 1.123)]),
                ('big', [('$100,000', 1.403)]),
                ('italic', [('a', 2.463), ('year', 2.544), ('flipping', 2.844), ('used', 3.364), ('clothing.', 3.604)])]),
    (4.38, 5.12, [('italic', [('I', 4.405), ('was', 4.485), ('broke.', 4.685)])]),
    (5.45, 9.45, [('eyebrow', [('started', 5.485), ('flipping', 5.866), ('truckloads', 6.306), ('with', 7.627)]),
                  ('big', [('$0', 7.787)]),
                  ('italic', [('upfront.', 8.847)])]),
    (13.88, 15.95, [('eyebrow', [('about', 13.91)]),
                    ('big', [('43,000', 14.191)]),
                    ('italic', [('lbs', 15.091), ('each.', 15.491)])]),
    (17.88, 19.6, [('eyebrow', [('quoted', 17.913), ('me', 18.193)]),
                   ('big', [('30¢', 18.393)]),
                   ('italic', [('a', 18.873), ('pound.', 18.953)])]),
    (22.17, 24.5, [('eyebrow', [('same', 22.195), ('load', 22.496), ('at', 22.856)]),
                   ('big', [('35¢', 23.276)]),
                   ('italic', [('a', 23.816), ('pound.', 23.876)])]),
    (24.5, 26.55, [('eyebrow', [('now', 24.537), ("here's", 24.797), ('the', 25.177)]),
                   ('big', [('$0', 25.337)]),
                   ('italic', [('trick.', 25.998)])]),
    (26.55, 29.25, [('eyebrow', [('wholesaler', 26.722), ('pays', 27.202), ('me', 27.482)]),
                    ('big', [('BEFORE', 27.663)]),
                    ('italic', [('the', 27.963), ('truck', 28.203), ('gets', 28.483), ('loaded,', 28.723)])]),
    (29.25, 32.5, [('eyebrow', [('I', 29.503), ('pay', 29.684), ('the', 29.884), ('thrift', 30.004), ('store', 30.264)]),
                   ('big', [('AFTER', 30.924)]),
                   ('italic', [('the', 31.244), ('truck', 31.384), ('gets', 31.665), ('loaded.', 31.925)])]),
    (32.55, 36.3, [('eyebrow', [('that', 32.585), ('5¢', 32.985), ('gap', 33.606), ('is', 33.946)]),
                   ('big', [('$2,150', 34.286)]),
                   ('italic', [('in', 35.306), ('profit.', 35.506)])]),
    (36.35, 39.25, [('eyebrow', [('at', 36.387), ('10¢', 36.607), ("that's", 37.407)]),
                    ('big', [('$4,300', 38.228)])]),
    (39.28, 41.3, [('italic', [('No', 39.308), ('fluff,', 39.568), ('just', 40.369), ('math.', 40.689)])]),
    (41.33, 44.1, [('eyebrow', [("I've", 41.349), ('sold', 41.549), ('over', 41.83)]),
                   ('big', [('9M', 42.21)]),
                   ('italic', [('pounds', 42.71), ('of', 43.03), ('used', 43.21), ('clothing.', 43.39)])]),
    (48.18, DUR + 1, [('eyebrow', [('comment', 48.213), ('the', 48.613), ('word', 48.733)]),
                      ('big', [('ACCESS', 49.073)]),
                      ('italic', [('&', 49.533), ("I'll", 49.654), ('send', 49.814), ('you', 50.034), ('the', 50.234), ('link.', 50.294)])]),
]

def in_block(t):
    return any(s <= t < e for s, e, _ in B)

# layout each block
LINE_GAP = {'eyebrow': 10, 'big': -10, 'italic': -40}
blocks = []
for s, e, lines in B:
    laid = []
    y = 0
    for i, (style, ws) in enumerate(lines):
        text = ' '.join(w for w, _ in ws)
        f, track = fit_font(style, text)
        asc, desc = f.getmetrics()
        lw = line_width(f, text, track, style)
        x = (W - lw) / 2
        items = []
        for w, t in ws:
            items.append(dict(t=t, x=x, solid=sprite(f, w, track), ghost=None if style == 'eyebrow' else sprite(f, w, track, True)))
            x += word_width(f, w, track) + word_gap(f, style)
        if i > 0:
            y += LINE_GAP[style]
        laid.append(dict(style=style, y=y, items=items, asc=asc))
        y += asc + desc * (0.3 if style != 'eyebrow' else 0.6)
    top = 1180 - y / 2
    for L in laid:
        L['y'] += top
    blocks.append(dict(s=s, e=e, lines=laid))

# captions
caps = []
cf, ctrack = fit_font('caption', 'x')
cw = [w for w in words if not in_block(w['start'])]
for i, w in enumerate(cw):
    nxt = cw[i + 1]['start'] if i + 1 < len(cw) else w['end'] + 0.4
    end = min(nxt, w['end'] + 0.5)
    # stop caption if a block begins
    for s, e, _ in B:
        if w['start'] < s < end:
            end = s
    spr = sprite(cf, w['word'], ctrack)
    caps.append(dict(s=w['start'], e=end, spr=spr))

def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def paste(frame, spr, x, y, alpha):
    if alpha <= 0.001:
        return
    h, w = spr.shape[:2]
    x0, y0 = int(round(x)) - PAD, int(round(y)) - PAD
    xs, ys = max(x0, 0), max(y0, 0)
    xe, ye = min(x0 + w, W), min(y0 + h, H)
    if xe <= xs or ye <= ys:
        return
    s = spr[ys - y0:ye - y0, xs - x0:xe - x0]
    a = s[..., 3:4] * alpha
    region = frame[ys:ye, xs:xe]
    frame[ys:ye, xs:xe] = region * (1 - a) + s[..., :3] * a


# ---------- punch-in zooms: (start, end, scale_from, scale_to) ----------
ZOOM = [
    (0.0, 1.403, 1.00, 1.03), (1.403, 4.38, 1.12, 1.14), (4.38, 5.45, 1.20, 1.21),
    (5.45, 7.787, 1.00, 1.03), (7.787, 9.5, 1.15, 1.16),
    (9.5, 14.191, 1.00, 1.05), (14.191, 16.0, 1.12, 1.13),
    (16.0, 18.393, 1.00, 1.03), (18.393, 19.6, 1.10, 1.11),
    (19.6, 23.276, 1.00, 1.04), (23.276, 24.5, 1.14, 1.15),
    (24.5, 25.998, 1.00, 1.02), (25.998, 26.55, 1.18, 1.19),
    (26.55, 27.663, 1.00, 1.01), (27.663, 29.25, 1.10, 1.11),
    (29.25, 30.924, 1.00, 1.01), (30.924, 32.5, 1.16, 1.17),
    (32.5, 34.286, 1.02, 1.06), (34.286, 36.3, 1.20, 1.21),
    (36.3, 38.228, 1.02, 1.06), (38.228, 39.25, 1.26, 1.27),
    (39.25, 40.369, 1.00, 1.01), (40.369, 41.3, 1.12, 1.13),
    (41.3, 42.21, 1.00, 1.01), (42.21, 44.1, 1.10, 1.11),
    (44.1, 48.18, 1.00, 1.04), (48.18, 60, 1.06, 1.12),
]
ZC = (540, 420)  # zoom anchor: his face
SNAP = 0.07     # seconds to snap into a punch

def zoom_at(t):
    prev = 1.0
    for s, e, a, b in ZOOM:
        if s <= t < e:
            z = a + (b - a) * (t - s) / (e - s)
            if t - s < SNAP and z > prev:  # quick snap into a punch-in
                k = ease((t - s) / SNAP)
                z = prev + (z - prev) * k
            return z
        prev = b
    return 1.0

def apply_zoom(img, z):
    if z <= 1.0005:
        return img
    w, h = W / z, H / z
    x0 = min(max(ZC[0] - w * ZC[0] / W, 0), W - w)
    y0 = min(max(ZC[1] - h * ZC[1] / H, 0), H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# ---------- B-cam (AI side angle) windows: (clip_file, clip_src_start, use_from, use_to) ----------
BCAM_SPEC = [
    # ('cam/outA.mp4', 9.95, 10.0, 13.1),
    # ('cam/outB.mp4', 23.25, 23.3, 27.2),
    # ('cam/outC.mp4', 39.15, 39.2, 43.1),
]
BCAM = []
import os
for f, cs, a, b in BCAM_SPEC:
    if not os.path.exists(f):
        continue
    d = f[:-4] + '_frames'
    os.makedirs(d, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos',
                    '-q:v', '2', f'{d}/%04d.jpg'], check=True)
    frames = sorted(os.path.join(d, x) for x in os.listdir(d))
    BCAM.append((cs, a, b, frames))

def bcam_frame(t):
    for cs, a, b, frames in BCAM:
        if a <= t < b:
            i = min(int(round((t - cs) * FPS)), len(frames) - 1)
            return np.asarray(Image.open(frames[i]).convert('RGB'))
    return None

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
n = 0
FADE = 0.15
GHOST_LEAD = 0.15
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3:
        break
    t = n / FPS
    bf = bcam_frame(t)
    if bf is not None:
        img = Image.fromarray(bf)
    else:
        img = apply_zoom(Image.frombuffer('RGB', (W, H), raw), zoom_at(t))
    frame = np.asarray(img).astype(np.float32) / 255
    for b in blocks:
        if not (b['s'] <= t < b['e']):
            continue
        out = 1 - ease((t - (b['e'] - FADE)) / FADE) if t > b['e'] - FADE else 1
        for L in b['lines']:
            for it in L['items']:
                p = ease((t - it['t']) / (0.12 if L['style'] in ('eyebrow',) else 0.22))
                yoff = 0
                if L['style'] == 'eyebrow':
                    yoff = (1 - p) * 10
                else:
                    gin = ease((t - (it['t'] - GHOST_LEAD)) / 0.06)
                    paste(frame, it['ghost'], it['x'], L['y'], gin * (1 - p) * out)
                    yoff = (1 - p) * 8
                paste(frame, it['solid'], it['x'], L['y'] + yoff, p * out)
    for c in caps:
        if c['s'] <= t < c['e']:
            p = ease((t - c['s']) / 0.08)
            w = c['spr'].shape[1] - 2 * PAD
            paste(frame, c['spr'], (W - w) / 2, CAP_Y + (1 - p) * 6, p)
    enc.stdin.write((np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    n += 1
enc.stdin.close()
enc.wait()
print('frames', n)
