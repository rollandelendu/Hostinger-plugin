import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, TX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 30
DUR = 49.266
FONTS = {
    'eyebrow': ('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 52, 0.0),
    'caption': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 62, -0.01),
    'big': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 230, -0.05),
    'italic': ('/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf', 175, -0.01),
}
MAXW = 960
CAP_Y = 1120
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
    (1.15, 5.45, [('eyebrow', [('saying', 1.187), ('no', 1.527), ('can', 1.887), ('turn', 2.127)]),
                  ('big', [('$10,000', 2.368)]),
                  ('italic', [('into', 3.629)]),
                  ('big', [('$30,000.', 3.909)])]),
    (6.72, 9.98, [('eyebrow', [('first', 6.771), ('load', 7.111), ('picking', 7.431), ('up', 7.812)]),
                  ('big', [('Dec', 8.112), ('3rd', 8.692)]),
                  ('italic', [('to', 9.293), ('Kenya.', 9.393)])]),
    (13.1, 15.2, [('eyebrow', [("we're", 13.235)]),
                  ('big', [('5', 13.456), ('days', 13.716)]),
                  ('italic', [('out.', 13.976)])]),
    (17.48, 19.98, [('eyebrow', [('so', 17.519), ('I', 17.679), ('told', 17.839), ('the', 18.099), ('supplier', 18.219), ('to', 18.699)]),
                    ('italic', [('give', 18.84), ('our', 19.06), ('spot', 19.2), ('away.', 19.5)])]),
    (20.0, 21.05, [('big', [('2', 20.06), ('days', 20.321)]),
                   ('italic', [('later,', 20.601)])]),
    (28.05, 30.0, [('eyebrow', [('and', 28.106), ('now', 28.226), ('he', 28.406), ('wants', 28.527)]),
                   ('big', [('3–4', 28.867)]),
                   ('italic', [('loads', 29.628)])]),
    (34.98, 39.15, [('eyebrow', [('1', 35.014), ('load', 35.174), ('for', 35.394)]),
                    ('big', [('$10,000', 35.555)]),
                    ('italic', [('to', 36.416), ('3', 37.096), ('loads', 37.397), ('for', 37.697)]),
                    ('big', [('$30,000.', 38.258)])]),
    (43.8, 47.0, [('eyebrow', [('flip', 43.824), ('truckloads', 44.124), ('with', 45.426)]),
                  ('big', [('$0', 45.586)]),
                  ('italic', [('upfront.', 46.307)])]),
    (47.0, DUR + 1, [('eyebrow', [('comment', 47.028), ('the', 47.328), ('word', 47.448)]),
                     ('big', [('ACCESS', 47.708)]),
                     ('italic', [('&', 48.049), ("I'll", 48.149), ('send', 48.309), ('you', 48.509), ('the', 48.649), ('link.', 48.77)])]),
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
    top = 1270 - y / 2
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
    (0.0, 2.37, 1.00, 1.03), (2.37, 3.91, 1.14, 1.15), (3.91, 5.6, 1.24, 1.26),
    (5.6, 10.91, 1.00, 1.05), (10.91, 13.1, 1.16, 1.17),
    (13.1, 18.84, 1.00, 1.06), (18.84, 20.0, 1.20, 1.21),
    (20.0, 22.2, 1.00, 1.02), (22.2, 23.3, 1.12, 1.13),
    (23.3, 27.2, 1.00, 1.05), (27.2, 28.05, 1.18, 1.19),
    (28.05, 28.87, 1.00, 1.01), (28.87, 30.0, 1.12, 1.13),
    (30.0, 33.4, 1.00, 1.04), (33.4, 35.55, 1.04, 1.08), (35.55, 38.26, 1.13, 1.15),
    (38.26, 39.2, 1.25, 1.27), (39.2, 45.59, 1.00, 1.05), (45.59, 47.0, 1.15, 1.16),
    (47.0, 60, 1.08, 1.13),
]
ZC = (540, 600)  # zoom anchor: his face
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
