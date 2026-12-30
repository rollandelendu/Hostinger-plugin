import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = json.load(open('words.json')); P = json.load(open('phrases.json')); spec = json.load(open('spec_base.json'))
BL = [(b['start'], b['end']) for b in spec['blocks']] + [(74.35, 76.65)]
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 60)
MAXL = 24
ph = []; i = 0
for p in P:
    k = len(p.replace('lit a', 'lit_a').split()); ph.append((p, W[i:i+k])); i += k
def lines(t):
    ws = t.split()
    if len(t) <= MAXL: return [t]
    best = min(range(1, len(ws)), key=lambda k: abs(len(' '.join(ws[:k])) - len(' '.join(ws[k:]))))
    return [' '.join(ws[:best]), ' '.join(ws[best:])]
def minus(a, b):
    segs = [(a, b)]
    for s, e in BL:
        out = []
        for x, y in segs:
            if e <= x or s >= y: out.append((x, y)); continue
            if s > x: out.append((x, s))
            if e < y: out.append((e, y))
        segs = out
    return [(x, y) for x, y in segs if y - x > 0.25]
out = []
for k, (p, ws) in enumerate(ph):
    s = ws[0]['start'] - 0.05
    e = ph[k+1][1][0]['start'] - 0.05 if k + 1 < len(ph) else 79.3
    e = min(e, ws[-1]['end'] + 0.8)
    L = lines(p)
    img = Image.new('RGBA', (1080, 260), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    y = 20 if len(L) == 2 else 55
    for ln in L:
        wpx = dr.textlength(ln, font=FONT)
        dr.text(((1080 - wpx) / 2, y), ln, font=FONT, fill='white', stroke_width=2, stroke_fill=(40, 40, 40, 200)); y += 76
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(img.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
    fn = f'caps/p{k:03d}.png'; Image.alpha_composite(sh, img).save(fn)
    for a, b in minus(s, e): out.append((fn, round(a, 3), round(b, 3)))
json.dump(out, open('caps/caps.json', 'w')); print(len(out), 'caption windows')
