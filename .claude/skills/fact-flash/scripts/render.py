import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
# usage: render.py spec.json source.mov transcript.json out_text.mp4
SPEC = json.load(open(sys.argv[1]))
SRC, TX, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
_wh = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout.strip().split(',')
W, H = int(_wh[0]), int(_wh[1])   # 1080x1920 for reels; landscape works too (see block_center_x)
# keep his frame rate (a fixed 30 played 60 fps footage in slow motion)
_r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout.strip()
FPS_S = str(SPEC.get('fps', _r or '30')); _n, _, _d = FPS_S.partition('/'); FPS = float(_n) / float(_d or 1)
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout)
FS = SPEC.get('font_scale', 1.0)   # e.g. 0.75 on a 1080-high landscape frame
FONTS = {
    'eyebrow': ('/usr/share/fonts/opentype/inter/Inter-Regular.otf', int(52 * FS), 0.0),
    'caption': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', int(62 * FS), -0.01),
    'big': ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', int(230 * FS), -0.05),
    'italic': (os.path.join(REPO, 'brand-kit/fonts/InstrumentSerif-Italic.ttf'), int(175 * FS), -0.01),
}
MAXW = SPEC.get('max_width', 960)
BCX = SPEC.get('block_center_x', W / 2)   # horizontal centre of the fact blocks
CAPX = SPEC.get('caption_x', W / 2)
CAP_Y = SPEC.get('caption_y', 1060)
PAD = 40

def fit_font(style, text):
    path, size, track = FONTS[style]
    while True:
        f = ImageFont.truetype(path, size)
        if line_width(f, text, track, style) <= MAXW or size < 30:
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
FIX = {k.lower(): v for k, v in SPEC.get('word_fixes', {}).items()}
for w in words:
    core = w['word'].rstrip('.,!?')
    if core.lower() in FIX:
        w['word'] = FIX[core.lower()] + w['word'][len(core):]

# ---------- hero blocks: (start, end, [lines]) line = (style, [(word, t_solid)]) ----------
B = [(b['start'], b['end'] if b.get('end') is not None else DUR + 1,
      [(st, [tuple(x) for x in ws]) for st, ws in b['lines']]) for b in SPEC['blocks']]

def in_block(t):
    return any(s <= t < e for s, e, _ in B)

# layout each block
LINE_GAP = {'eyebrow': 10 * FS, 'big': -10 * FS, 'italic': -40 * FS}
blocks = []
for s, e, lines in B:
    laid = []
    y = 0
    for i, (style, ws) in enumerate(lines):
        text = ' '.join(w for w, _ in ws)
        f, track = fit_font(style, text)
        asc, desc = f.getmetrics()
        lw = line_width(f, text, track, style)
        x = BCX - lw / 2
        items = []
        for w, t in ws:
            items.append(dict(t=t, x=x, solid=sprite(f, w, track), ghost=None if style == 'eyebrow' else sprite(f, w, track, True)))
            x += word_width(f, w, track) + word_gap(f, style)
        if i > 0:
            y += LINE_GAP[style]
        laid.append(dict(style=style, y=y, items=items, asc=asc))
        y += asc + desc * (0.3 if style != 'eyebrow' else 0.6)
    top = SPEC.get('block_center_y', 1180) - y / 2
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
ZOOM = [tuple(z) for z in SPEC.get('zoom', [])]
ZC = tuple(SPEC.get('zoom_anchor', [540, 500]))  # zoom anchor: his face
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

# decode and encode as BT.709 so his grade comes out exactly as he made it
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS_S},scale=in_color_matrix=bt709:in_range=tv:out_range=pc',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-',
                        '-i', SRC, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
                        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
# optional "scrim": [y0, y1, strength] - darken a band (peak strength at the block centre) behind blocks
SCRIM = SPEC.get('scrim')
if SCRIM:
    SCRIM_Y0, SCRIM_Y1, st = SCRIM
    yy = np.arange(SCRIM_Y0, SCRIM_Y1, dtype=np.float32)
    c = SPEC.get('block_center_y', 1180)
    SCRIM_G = (st * np.clip(1 - np.abs(yy - c) / np.maximum(c - SCRIM_Y0, SCRIM_Y1 - c), 0, 1) ** 0.8)[:, None, None]
n = 0
FADE = 0.15
GHOST_LEAD = 0.15
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3:
        break
    t = n / FPS
    img = apply_zoom(Image.frombuffer('RGB', (W, H), raw), zoom_at(t))
    frame = np.asarray(img).astype(np.float32) / 255
    if SCRIM:  # soft dark band behind the blocks on a bright background, only while a block is up
        k = max([ease((t - b['s'] + 0.1) / 0.2) * (1 - ease((t - b['e'] + 0.1) / 0.2)) for b in blocks] + [0])
        if k > 0.001:
            frame = frame.copy()
            frame[SCRIM_Y0:SCRIM_Y1] *= 1 - SCRIM_G * k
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
            paste(frame, c['spr'], CAPX - w / 2, CAP_Y + (1 - p) * 6, p)
    enc.stdin.write((np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    n += 1
enc.stdin.close()
enc.wait()
print('frames', n)
