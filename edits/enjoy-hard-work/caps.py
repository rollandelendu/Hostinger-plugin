import json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d = json.load(open('ff/c_ff.json'))
W = [w for s in d['segments'] for w in s['words'] if 'start' in w]
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 60)
MAXL = 24   # chars per line
P = json.load(open('cap/phrases.json')); ph = []; i = 0
for p in P:
    k = len(p.split()); ph.append(W[i:i+k]); i += k
def lines(words):
    t = ' '.join(words)
    if len(t) <= MAXL: return [t]
    best = min(range(1, len(words)), key=lambda k: abs(len(' '.join(words[:k])) - len(' '.join(words[k:]))))
    return [' '.join(words[:best]), ' '.join(words[best:])]
out = []
for k, p in enumerate(ph):
    s = p[0]['start'] - 0.05
    e = ph[k + 1][0]['start'] - 0.05 if k + 1 < len(ph) else p[-1]['end'] + 0.6
    e = min(e, p[-1]['end'] + 0.7)
    L = lines([x['word'] for x in p])
    img = Image.new('RGBA', (1080, 260), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    y = 20 if len(L) == 2 else 55
    for ln in L:
        wpx = dr.textlength(ln, font=FONT)
        dr.text(((1080 - wpx) / 2, y), ln, font=FONT, fill='white', stroke_width=2, stroke_fill=(40, 40, 40, 200))
        y += 76
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(img.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
    comp = Image.alpha_composite(sh, img); fn = f'cap/p{k:03d}.png'; comp.save(fn)
    out.append((fn, round(s, 3), round(e, 3), ' / '.join(L)))
json.dump(out, open('cap/caps.json', 'w'))
for o in out: print(f'{o[1]:6.2f}-{o[2]:6.2f}  {o[3]}')
