# Payoff cover: a clean frame of the video + a 3-line payoff headline (white setup lines, big yellow payoff).
# usage: cover.py video.mov TIME out.png "small line" "medium line" "BIG YELLOW LINE" [top_y]
#   Any line can be "" to skip it. Text is centred, fits 960 px wide, sits above his head (default top 255,
#   inside the 3:4 profile-grid crop y 240-1680). Prints the text bottom: keep it above the top of his hair.
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V, T, OUT, L1, L2, L3 = sys.argv[1:7]; TOP = int(sys.argv[7]) if len(sys.argv) > 7 else 255
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', T, '-i', V, '-frames:v', '1', '_base.png'], check=True)
base = Image.open('_base.png').convert('RGBA'); W, H = base.size
_y = os.environ.get("YEL", "FFC400").lstrip("#")
YEL, WHT = tuple(int(_y[i:i+2], 16) for i in (0, 2, 4)) + (255,), (250, 250, 247, 255)
def width(t, f, tr): return sum(f.getlength(c) for c in t) + tr * (len(t) - 1)
def fit(t, w, s):
    while True:
        f = ImageFont.truetype(f'{FD}/Poppins-{w}.ttf', s); tr = -0.045 * s
        if width(t, f, tr) <= 960: return f, tr, s
        s -= 2
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = TOP
for t, w, s, col, gap in [(L1, 'SemiBold', 70, WHT, 6), (L2, 'Bold', 96, WHT, 0), (L3, 'Bold', 210, YEL, 0)]:
    if not t: continue
    f, tr, _ = fit(t, w, s); x = (W - width(t, f, tr)) / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + tr
    y += int(s * 0.98) + gap
a = txt.split()[3]
soft = Image.new('RGBA', (W, H), (0, 0, 0, 0)); soft.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
hard = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hard.putalpha(a.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.35)))
img = Image.alpha_composite(base, soft); img = Image.alpha_composite(img, hard.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -4)))
Image.alpha_composite(img, txt).convert('RGB').save(OUT, quality=95); os.remove('_base.png'); print(OUT, 'text bottom', y)
