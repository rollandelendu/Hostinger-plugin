# Point & Rate overlay: clip cards when he points, Liquid Glass rating meter, 3-step progress bar.
# usage: overlay.py spec.json in.mp4 out.mp4            (full render)
#        overlay.py spec.json in.mp4 STILLS t1 t2 ...    (writes stills/<t>.jpg for checking)
# All times in spec.json are seconds on the FINAL cut's timeline. See SKILL.md for the spec format.
import sys, subprocess, math, random, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
SPEC = json.load(open(sys.argv[1])); IN, OUT = sys.argv[2], sys.argv[3]
STILLS = [float(x) for x in sys.argv[4:]] if OUT == 'STILLS' else []
_r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', IN], capture_output=True, text=True).stdout.strip()
FPS_S = _r or '30'; _n, _, _d = FPS_S.partition('/'); FPS = float(_n) / float(_d or 1)
FD = '/usr/share/fonts/opentype/inter/'
def F(n, s): return ImageFont.truetype(FD + n, s)

RED, YEL, GRN = (255, 59, 48), (255, 204, 0), (52, 199, 89)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x, s=1.9):
    x = min(max(x, 0), 1); x -= 1; return x * x * ((s + 1) * x + s) + 1
def inout(x): x = min(max(x, 0), 1); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

# ---------- clips ----------
CW, CH = 340, 604
def load(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS_S},scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(p, np.uint8).reshape(-1, CH, CW, 3); return a
CLIPS = {k: load(v['path']) for k, v in SPEC['clips'].items()}          # clips are video only: always muted
META = {k: (v.get('label'), v.get('views')) for k, v in SPEC['clips'].items()}

def rrmask(w, h, r, ss=3):
    m = Image.new('L', (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def tri(d, x, y, s, fill):
    d.polygon([(x, y), (x, y + s), (x + s * 0.87, y + s / 2)], fill=fill)

_cardcache = {}
def card_chrome(w, h, key):
    """border/shadow/pills layer (RGBA) for card size w x h, plus inner mask"""
    k = (w, h, key)
    if k in _cardcache: return _cardcache[k]
    P = 40; B = max(4, int(w * 0.018)); R = int(w * 0.075)
    img = Image.new('RGBA', (w + 2 * P, h + 2 * P), (0, 0, 0, 0))
    sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([P, P + 10, P + w, P + h + 10], R, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.putalpha(sh)
    white = Image.new('RGBA', (w, h), (GRN + (255,)) if key.endswith('_g') else (255, 255, 255, 255)); white.putalpha(rrmask(w, h, R))
    img.alpha_composite(white, (P, P))
    inner = rrmask(w - 2 * B, h - 2 * B, max(R - B, 4))
    top = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    lab, views = META[key.replace('_g', '')]
    s = w / 340
    if lab:
        f = F('Inter-SemiBold.otf', int(19 * s)); tw = d.textlength(lab, font=f)
        x0, y0 = P + B + 12 * s, P + B + 12 * s
        d.rounded_rectangle([x0, y0, x0 + tw + 22 * s, y0 + 34 * s], 17 * s, fill=(0, 0, 0, 120))
        d.text((x0 + 11 * s, y0 + 6 * s), lab, font=f, fill='white')
    if views:
        f = F('Inter-Bold.otf', int(23 * s)); tw = d.textlength(views, font=f)
        x0, y1 = P + B + 12 * s, P + h - B - 12 * s
        d.rounded_rectangle([x0, y1 - 40 * s, x0 + tw + 50 * s, y1], 20 * s, fill=(255, 255, 255, 245))
        tri(d, x0 + 13 * s, y1 - 29 * s, 18 * s, (0, 0, 0))
        d.text((x0 + 38 * s, y1 - 33 * s), views, font=f, fill='black')
    _cardcache[k] = (img, inner, top, P, B)
    return _cardcache[k]

def card(key, fi, w, h):
    img, inner, top, P, B = card_chrome(w, h, key)
    a = CLIPS[key.replace('_g', '')]; fr = a[fi % len(a)]
    v = Image.fromarray(fr).resize((w - 2 * B, h - 2 * B), Image.BILINEAR).convert('RGBA'); v.putalpha(inner)
    out = img.copy(); out.alpha_composite(v, (P + B, P + B)); out.alpha_composite(top)
    return out, P

def place(ov, im, cx, cy, sc, alpha, rot=0):
    if alpha <= 0.01 or sc <= 0.02: return
    if abs(sc - 1) > 0.003 or rot:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pill(text, col, fg, s=1.0):
    f = F('Inter-Black.otf', int(40 * s)); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    tw = d0.textlength(text, font=f); w, h = int(tw + 56 * s), int(70 * s)
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([15, 21, 15 + w, 21 + h], h / 2, fill=140)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(7)))
    b = Image.new('RGBA', (w, h), col + (255,)); b.putalpha(rrmask(w, h, h // 2)); im.alpha_composite(b, (15, 15))
    ImageDraw.Draw(im).text((15 + w / 2, 15 + h / 2 + 1), text, font=f, fill=fg, anchor='mm')
    return im
RLAB = SPEC.get('rating_labels', ['BAD', 'GOOD', 'EXCELLENT'])
PILLS = [pill(RLAB[0], RED, 'white', .9), pill(RLAB[1], YEL, 'black', .9), pill(RLAB[2], GRN, 'white', .8 if len(RLAB[2]) > 6 else .9)]

# ---------- timeline (from spec) ----------
_h = SPEC.get('hook', {})
HOOK = [tuple(c) for c in _h.get('cards', [])]          # [clip, pop_t, label_t] x3, labels = RLAB
HOOK_OUT = _h.get('out', -1)
POINTS = [(p[0] + ('_g' if len(p) > 3 and p[3] == 'green' else ''), p[1], p[2]) for p in SPEC.get('points', [])]
DUOS = [tuple(d) for d in SPEC.get('duos', [])]           # [clipA, clipB, a_t, b_t, end]
GAUGES = [tuple(g) for g in SPEC.get('ratings', [])]      # [start, land_t, end, level 0/1/2]
_p = SPEC.get('progress')
PROG = (_p['start'], _p['end']) if _p else (-1, -1); FILLS = _p['fills'] if _p else []

# ---------- gauge ----------

# ---------- liquid glass rating meter ----------
TX, TY, TW, TH = 330, 80, 170, 560          # tube box (full-frame coords)
GX0, GY0, GX1, GY1 = 280, 50, 880, 690      # group region
LEVEL = [0.34, 0.66, 0.97]
LABS = [(RLAB[0], RED), (RLAB[1], YEL), (RLAB[2], GRN)]
CAP = rrmask(TW, TH, TW // 2)
INS = 12; ICAP = rrmask(TW - 2 * INS, TH - 2 * INS, (TW - 2 * INS) // 2)
def rim(w, h, r, width=3):
    ss = 3; m = Image.new('L', (w * ss, h * ss), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, outline=255, width=width * ss)
    m = m.resize((w, h), Image.LANCZOS)
    g = np.linspace(1.0, 0.35, h)[:, None] * np.ones((1, w))   # brighter on top
    gx = np.linspace(1.0, 0.6, w)[None, :]
    a = (np.asarray(m, np.float32) * g * gx).clip(0, 255).astype(np.uint8)
    im = Image.new('RGBA', (w, h), (255, 255, 255, 0)); im.putalpha(Image.fromarray(a)); return im
TRIM = rim(TW, TH, TW // 2, 3)
def streak(w, h):
    a = np.zeros((h, w), np.float32)
    x0 = int(w * 0.22); a[int(h * 0.08):int(h * 0.75), x0:x0 + max(6, w // 14)] = 1
    im = Image.fromarray((a * 120).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    o = Image.new('RGBA', (w, h), (255, 255, 255, 0)); o.putalpha(im); return o
TSTREAK = streak(TW, TH)
PW, PH = 290, 84
PCAP = rrmask(PW, PH, PH // 2); PRIM = rim(PW, PH, PH // 2, 2)
FL = F('Inter-Black.otf', 38); FL2 = F('Inter-Black.otf', 32)

def glass(base, x, y, w, h, mask, tint=(18, 18, 24), ta=0.42, mag=1.06):
    pad = 30
    crop = base.crop((x - pad, y - pad, x + w + pad, y + h + pad)).convert('RGB')
    cw, ch = crop.size
    crop = crop.resize((int(cw * mag), int(ch * mag)), Image.BILINEAR)
    ox, oy = (crop.width - cw) // 2, (crop.height - ch) // 2
    crop = crop.crop((ox, oy, ox + cw, oy + ch)).filter(ImageFilter.GaussianBlur(16))
    crop = Image.blend(crop, Image.new('RGB', crop.size, tint), ta).crop((pad, pad, pad + w, pad + h)).convert('RGBA')
    crop.putalpha(mask); return crop

def liquid_col(lv):
    stops = [(0.0, RED), (0.34, RED), (0.66, YEL), (0.97, GRN), (1.2, GRN)]
    for (a, c1), (b, c2) in zip(stops, stops[1:]):
        if a <= lv <= b:
            u = (lv - a) / (b - a + 1e-9); return tuple(int(c1[i] + (c2[i] - c1[i]) * u) for i in range(3))
    return GRN

BUB = [(random.Random(i).uniform(0.15, 0.85), random.Random(i * 7).uniform(0, 1), random.Random(i * 13).uniform(4, 9)) for i in range(14)]
CONF = []
random.seed(4)
for i in range(90):
    ang = math.radians(random.uniform(25, 155)); sp = random.uniform(650, 1400)
    CONF.append((math.cos(ang) * sp, -math.sin(ang) * sp, random.choice([RED, YEL, GRN, (255, 255, 255), (90, 170, 255)]), random.uniform(0, 6.28), random.uniform(-14, 14), random.uniform(10, 18)))

def level_at(t, s, T, k):
    tgt = LEVEL[k]; a = s + 0.15
    if t < a: return 0.0, 0.0
    if t < T:
        u = (t - a) / (T - a); lv = tgt * (1 - (1 - u) ** 2.2) if u < 1 else tgt
        return lv, 1.0
    u = t - T
    return tgt + 0.035 * math.exp(-4 * u) * math.sin(13 * u), math.exp(-2.2 * u) + 0.15

def draw_gauge(ov, t, s, T, e, k, base):
    if not (s <= t < e): return
    pin = back((t - s) / 0.32); pout = 1 - ease((t - (e - 0.22)) / 0.22)
    sc = (0.6 + 0.4 * pin) * (0.9 + 0.1 * pout); al = min(1, (t - s) / 0.12) * pout
    g = Image.new('RGBA', (GX1 - GX0, GY1 - GY0), (0, 0, 0, 0))
    ox, oy = TX - GX0, TY - GY0
    # glass tube with drop shadow
    sh = Image.new('L', g.size, 0); ImageDraw.Draw(sh).rounded_rectangle([ox, oy + 14, ox + TW, oy + TH + 14], TW // 2, fill=110)
    shi = Image.new('RGBA', g.size, (0, 0, 0, 0)); shi.putalpha(sh.filter(ImageFilter.GaussianBlur(20))); g.alpha_composite(shi)
    g.alpha_composite(glass(base, TX, TY, TW, TH, CAP), (ox, oy))
    # ticks
    d = ImageDraw.Draw(g)
    iw, ih = TW - 2 * INS, TH - 2 * INS
    for j, lvj in enumerate(LEVEL):
        yy = oy + INS + ih * (1 - lvj)
        d.line([(ox + TW - 34, yy), (ox + TW - 16, yy)], fill=(255, 255, 255, 150), width=3)
    # liquid
    lv, wav = level_at(t, s, T, k)
    if lv > 0.002:
        col = liquid_col(lv)
        liq = Image.new('RGBA', (iw, ih), (0, 0, 0, 0)); ld = ImageDraw.Draw(liq)
        top = ih * (1 - lv); amp = 7 * wav + 2
        pts = [(x, top + amp * math.sin(x / iw * 6.28 * 1.2 + t * 7) + amp * 0.5 * math.sin(x / iw * 6.28 * 2.3 - t * 5)) for x in range(0, iw + 1, 4)]
        ld.polygon(pts + [(iw, ih), (0, ih)], fill=col + (235,))
        # vertical shading + glossy band
        sh = np.linspace(0.0, 0.35, ih)[:, None] * np.ones((1, iw))
        dark = Image.new('RGBA', (iw, ih), (0, 0, 0, 0)); dark.putalpha(Image.fromarray((sh * 255).astype(np.uint8)))
        m = liq.getchannel('A')
        dk = Image.composite(dark, Image.new('RGBA', (iw, ih), (0, 0, 0, 0)), m); liq.alpha_composite(dk)
        lt = ImageDraw.Draw(liq)
        lt.line([(p[0], p[1] + 3) for p in pts], fill=(255, 255, 255, 140), width=4)
        for bx, ph, r in BUB:
            yb = ih - ((t * 0.35 + ph) % 1.0) * ih
            if yb > top + 12:
                lt.ellipse([bx * iw - r, yb - r, bx * iw + r, yb + r], outline=(255, 255, 255, 150), width=2)
        a = np.minimum(np.asarray(liq.getchannel('A')), np.asarray(ICAP)); liq.putalpha(Image.fromarray(a))
        g.alpha_composite(liq, (ox + INS, oy + INS))
        # glow on landing
        if t >= T:
            gl = Image.new('RGBA', g.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
            gd.rounded_rectangle([ox - 6, oy + INS + top - 10, ox + TW + 6, oy + TH + 6], TW // 2, fill=col + (int(150 * math.exp(-2.5 * (t - T)) + 40),))
            gl = gl.filter(ImageFilter.GaussianBlur(26)); g = Image.alpha_composite(gl, g)
    g.alpha_composite(TSTREAK, (ox, oy)); g.alpha_composite(TRIM, (ox, oy))
    # glass label pills
    land = ease((t - T) / 0.2) if t >= T else 0
    for j, (lab, c) in enumerate(LABS):
        yy = oy + INS + ih * (1 - LEVEL[j]); px, py = ox + TW + 40, int(yy - PH / 2)
        reached = lv >= LEVEL[j] - 0.01
        p = glass(base, GX0 + px, GY0 + py, PW, PH, PCAP, ta=0.42)
        if j == k and land > 0:
            fill = Image.new('RGBA', (PW, PH), c + (int(235 * land),)); fill.putalpha(PCAP.point(lambda v: int(v * 0.92 * land))); p.alpha_composite(fill)
        elif reached and j < k:
            fill = Image.new('RGBA', (PW, PH), c + (0,)); fill.putalpha(PCAP.point(lambda v: int(v * 0.35))); p.alpha_composite(fill)
        p.alpha_composite(PRIM)
        pd = ImageDraw.Draw(p)
        fg = (0, 0, 0) if (j == 1 and j == k and land > 0.5) else (255, 255, 255)
        dimv = 255 if (j == k or land == 0) else int(255 - 140 * land)
        pd.text((PW / 2, PH / 2 + 1), lab, font=FL if j < 2 else FL2, fill=fg + (dimv,), anchor='mm')
        pop = 1.0
        if j == k and t >= T:
            q = (t - T) / 0.25; pop = 1 + 0.22 * math.sin(min(q, 1) * math.pi) * (1 if q < 1 else 0) + 0.08 * min(1, q)
        if j != k and land > 0:
            p.putalpha(p.getchannel('A').point(lambda v: int(v * (1 - 0.45 * land))))
        if abs(pop - 1) > 0.002:
            p = p.resize((int(PW * pop), int(PH * pop)), Image.BILINEAR)
        g.alpha_composite(p, (int(px + PW / 2 - p.width / 2), int(py + PH / 2 - p.height / 2)))
    cx, cy = (GX0 + GX1) / 2, (GY0 + GY1) / 2
    if k == 0 and t >= T:
        u = t - T; cx += 16 * math.exp(-7 * u) * math.sin(55 * u)
    if k == 2 and t >= T:
        u = t - T; d2 = ImageDraw.Draw(ov); sx, sy = TX + TW / 2, TY + 20
        for vx, vy, c, ph, spin, sz in CONF:
            x = sx + vx * u * 0.75; y = sy + vy * u * 0.75 + 0.5 * 1900 * u * u
            if y > 1150 or u > 2.2: continue
            a2 = int(255 * max(0, 1 - u / 2.2)); r = ph + spin * u; dx, dy = math.cos(r) * sz, math.sin(r) * sz * 0.5
            d2.polygon([(x - dx, y - dy - 4), (x + dx, y + dy - 4), (x + dx, y + dy + 4), (x - dx, y - dy + 4)], fill=c + (a2,))
    place(ov, g, cx, cy, sc, al)

# ---------- progress bar ----------
PY = 1700; SW, SG = 276, 16; PX0 = (W - (3 * SW + 2 * SG)) / 2
PLAB = _p['labels'] if _p else ['', '', '']; PCOL = [RED, YEL, GRN]
def draw_prog(ov, t):
    s, e = PROG
    if not (s <= t < e): return
    al = ease((t - s) / 0.3) * (1 - ease((t - (e - 0.3)) / 0.3))
    lay = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F('Inter-Bold.otf', 28)
    for i in range(3):
        x = PX0 + i * (SW + SG)
        d.rounded_rectangle([x, 10, x + SW, 36], 13, fill=(0, 0, 0, 120), outline=(255, 255, 255, 70), width=2)
        p = ease((t - FILLS[i]) / 0.45)
        if p > 0:
            d.rounded_rectangle([x, 10, x + max(26, SW * p), 36], 13, fill=PCOL[i] + (255,))
            la = int(255 * ease((t - FILLS[i]) / 0.3))
            d.text((x + SW / 2 + 1, 64), PLAB[i], font=f, fill=(0, 0, 0, la // 2), anchor='mm')
            d.text((x + SW / 2, 62), PLAB[i], font=f, fill=(255, 255, 255, la), anchor='mm')
    if al < 0.999: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * al)))
    ov.alpha_composite(lay, (0, PY - 10))

def frame_overlay(t, base):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # hook trio
    if HOOK and t < HOOK_OUT + 0.25:
        xs = [195, 540, 885]
        for i, (key, ts, tp) in enumerate(HOOK):
            if t < ts: continue
            pin = back((t - ts) / 0.3); pout = 1 - ease((t - HOOK_OUT - i * 0.04) / 0.2)
            sc = (0.55 + 0.45 * pin) * (0.85 + 0.15 * pout); al = min(1, (t - ts) / 0.1) * pout
            im, P = card(key, int((t - ts) * FPS), 300, 533)
            place(ov, im, xs[i], 80 + 533 / 2, sc, al)
            if t >= tp:
                q = (t - tp) / 0.2; ps = 1.7 - 0.7 * ease(q) if q < 1 else 1.0
                place(ov, PILLS[i], xs[i], 80 + 533 - 6, ps * (0.85 + 0.15 * pout), min(1, q * 3) * pout, rot=-4 if i != 1 else 3)
    for key, s, e in POINTS:
        if s <= t < e:
            pin = back((t - s) / 0.32); pout = 1 - ease((t - (e - 0.22)) / 0.22)
            sc = (0.5 + 0.5 * pin) * (0.85 + 0.15 * pout); al = min(1, (t - s) / 0.1) * pout
            im, P = card(key, int((t - s) * FPS), CW, CH)
            place(ov, im, W / 2, 62 + CH / 2, sc, al)
    for ka, kb, a0, a1, e in DUOS:
      if a0 <= t < e:
          pout = 1 - ease((t - (e - 0.22)) / 0.22)
          sl = inout((t - a1) / 0.3) if t >= a1 else 0
          pin = back((t - a0) / 0.32); sc = (0.5 + 0.5 * pin) * (0.85 + 0.15 * pout) * (1 - 0.06 * sl)
          im, P = card(ka, int((t - a0) * FPS), CW, CH)
          place(ov, im, W / 2 - 190 * sl, 62 + CH / 2, sc, min(1, (t - a0) / 0.1) * pout)
          if t >= a1:
              p2 = back((t - a1) / 0.32); sc2 = (0.5 + 0.5 * p2) * (0.85 + 0.15 * pout) * 0.94
              im2, P = card(kb, int((t - a1) * FPS), CW, CH)
              place(ov, im2, W / 2 + 190, 62 + CH / 2, sc2, min(1, (t - a1) / 0.1) * pout)
    for g in GAUGES: draw_gauge(ov, t, *g, base)
    draw_prog(ov, t)
    return ov

if STILLS:
    dur = 106
    for t in STILLS:
        fi = int(t * FPS)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', IN, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        base = Image.frombuffer('RGB', (W, H), raw).convert('RGBA'); base.alpha_composite(frame_overlay(t, base))
        os.makedirs('stills', exist_ok=True); base.convert('RGB').resize((540, 960)).save(f'stills/{t:06.2f}.jpg', quality=88)
    sys.exit()

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', FPS_S, '-i', '-', '-i', IN, '-map', '0:v', '-map', '1:a',
                        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', '-shortest', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = n / FPS
    base = Image.frombuffer('RGB', (W, H), raw).convert('RGBA')
    ov = frame_overlay(t, base)
    if ov.getbbox():
        base.alpha_composite(ov); raw = base.convert('RGB').tobytes()
    enc.stdin.write(raw); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
