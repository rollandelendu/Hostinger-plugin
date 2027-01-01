"""Bakes every paper piece into parts/*.png + parts/manifest.json. B = pixels per world unit."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collage_lib as C
ROOT = C.ROOT; OUT = os.path.join(ROOT, 'parts'); os.makedirs(OUT, exist_ok=True)
B = 1.5
PAPER, CARD, INK = [np.array(c, float) for c in ((236,223,194),(246,238,219),(34,28,23))]
OCHRE, TEAL, MUST = [np.array(c, float) for c in ((198,82,48),(47,127,122),(225,171,59))]
C.PAPER, C.PAPER_HI, C.INK = PAPER, CARD, INK
M = {}
def save(n, rgb, a, k=B, **m):
    im = np.dstack([np.clip(rgb,0,255), np.clip(a,0,1)*255]).astype(np.uint8)
    Image.fromarray(im).save(f'{OUT}/{n}.png'); M[n] = dict(w=im.shape[1], h=im.shape[0], k=k, **m)
F = lambda f, s: ImageFont.truetype(f'{ROOT}/fonts/{f}', int(s*B))
FELL, COUR, ABRIL, ALFA = 'IMFeENrm28P.ttf', 'CourierPrime-Bold.ttf', 'AbrilFatface-Regular.ttf', 'AlfaSlabOne-Regular.ttf'
def tex(h, w, col, seed, amt=.035):
    return col[None,None]*(1+amt*C.fbm(h, w, scales=(2,10,34), weights=(.3,.4,.3), seed=seed))[...,None]

# paper table
t = C.paper_texture(1500, 1500, seed=3, fibers=1500)
Image.fromarray(np.clip(PAPER[None,None]*t[...,None],0,255).astype(np.uint8)).save(f'{OUT}/paper.jpg', quality=92)

# torn colour sheets
def sheet(n, w, h, col, seed, shape='rect', rough=5):
    W, H, p = int(w*B), int(h*B), 30
    if shape == 'rect':
        m = np.zeros((H+2*p, W+2*p)); r = np.random.default_rng(seed)
        yy, xx = np.mgrid[:H+2*p, :W+2*p]
        wob = lambda L, s: 9*ndi.gaussian_filter1d(np.random.default_rng(s).standard_normal(L)*12, 45)
        T, Bt, L, R = wob(W+2*p,seed), wob(W+2*p,seed+1), wob(H+2*p,seed+2), wob(H+2*p,seed+3)
        m = ((yy > p+10+T[None]) & (yy < H+p-10+Bt[None]) & (xx > p+10+L[:,None]) & (xx < W+p-10+R[:,None])).astype(float)
    else: m = C.ellipse_mask(H+2*p, W+2*p, W/2+p, H/2+p, W/2, H/2).astype(float)
    body, fr = C.torn(m, rough=rough, seed=seed); a = np.maximum(body, fr)
    rgb = tex(*m.shape, col, seed)*body[...,None] + CARD*1.02*(1-body[...,None])
    save(n, rgb, a)
sheet('teal', 960, 1060, TEAL, 21); sheet('sun', 860, 860, MUST, 31, 'disc'); sheet('sun2', 430, 430, MUST, 37, 'disc')
sheet('strip', 1000, 150, CARD, 41); sheet('wave', 1500, 230, TEAL*.72, 47)

# coat (hand-traced outline on the 1872 plate)
g = np.asarray(Image.open(f'{ROOT}/raw/coat.jpg').convert('L'), float)
HAND = C.poly_mask(*g.shape, [(755,578),(767,553),(774,566),(786,582),(800,592),(801,614),(784,615),(770,603)], 2) > .3
_ok = ((~ndi.binary_dilation(HAND, iterations=3)) & (np.arange(g.shape[1])[None] < 803) & ~C.poly_mask(*g.shape, [(765,548),(800,520),(850,575),(803,590)], 2).astype(bool)).astype(float)
_lo = ndi.gaussian_filter(g*_ok, 9)/(ndi.gaussian_filter(_ok, 9)+1e-6); _gr = 1.5*(g-ndi.gaussian_filter(g, 4))[700:762, 745:807]
_pt = _lo.copy(); _pt[550:612, 745:807] += _gr
_w = ndi.gaussian_filter(ndi.binary_dilation(HAND, iterations=2).astype(float), 1.0); g = g*(1-_w)+_pt*_w   # the hand on the hip is filled with coat shading
OUTL = [(682,250),(684,302),(700,287),(725,266),(757,241),(763,250),(770,262),(790,272),(812,288),(835,307),(852,318),(865,330),(875,345),(882,360),(890,370),(900,375),(912,392),(928,405),(940,420),(950,440),(957,462),(959,478),(952,492),(940,505),(925,522),(900,545),(880,558),(860,570),(843,576),(842,580),(848,620),(856,680),(866,740),(875,800),(882,850),(888,895),(890,912),(884,922),(865,927),(830,924),(810,927),(790,933),(765,938),(740,939),(710,937),(680,932),(650,927),(620,925),(600,927),(570,922),(540,914),(508,905),(510,893),(520,850),(532,800),(545,750),(556,700),(560,675),(558,668),(540,667),(525,669),(517,676),(514,672),(518,640),(521,600),(522,565),(527,530),(535,500),(545,470),(555,430),(562,400),(572,365),(582,338),(590,320),(603,306),(630,292),(652,280),(670,265)]
m = C.poly_mask(*g.shape, OUTL, 2)*(1-C.poly_mask(*g.shape, [(833,455),(835,487),(850,468)], 2))
WS = 1.35                                                            # world units per source pixel
s = WS*B
den = ndi.gaussian_filter(g, .7); den = np.clip(den + .9*(den-ndi.gaussian_filter(den, 2.2)), 0, 255)
ct = C.cutout(den, m, s, margin=6, seed=5, tint=np.array([240,226,196.]))
rgb, a = ct[...,:3], ct[...,3]
save('coat', rgb, a)
H, W = a.shape; body = a > .5; tot = body.sum()
yy, xx = np.mgrid[:H, :W]
jag = ndi.gaussian_filter1d(np.random.default_rng(3).standard_normal(H), 16); jag = jag/abs(jag).max()*5
def xcut(frac):
    lo, hi = 0, W
    while hi-lo > 1:
        mid = (lo+hi)//2
        if (body & (xx < mid+jag[:,None])).sum()/tot < frac: lo = mid
        else: hi = mid
    return lo
cx = xcut(.45); left = xx < cx+jag[:,None]
save('coatL', rgb, a*left); save('coatR', rgb, a*~left)
# the other 55 %, cut by height: 30 (rags), 20 (fiber), 5 (left over)
cs = np.cumsum((body & ~left).sum(1))/tot
y1, y2 = int(np.searchsorted(cs, .30)), int(np.searchsorted(cs, .50))
print('share', (body&left).sum()/tot, cs[y1], cs[y2]-cs[y1], cs[-1]-cs[y2], 'cut x', cx/B, 'y', y1/B, y2/B, 'size', W/B, H/B)
M['_cut'] = dict(x=cx/B, y1=y1/B, y2=y2/B, w=W/B, h=H/B)
rgbT = rgb
def piece(n, msk):
    aa = a*msk; ys, xs = np.nonzero(aa > .3)
    if len(ys) < 900: return None
    b = (ys.min(), ys.max()+1, xs.min(), xs.max()+1); save(n, rgbT[b[0]:b[1], b[2]:b[3]], aa[b[0]:b[1], b[2]:b[3]], cx=(b[2]+b[3])/2/B, cy=(b[0]+b[1])/2/B)
    return n
rags, fib = [], []
q = int(104*B); nx = int(np.ceil((W-cx)/q)); ny = int(round(y1/q)); hy = y1/ny
for j in range(ny):
    for i in range(nx):
        n = piece(f'rag{j}_{i}', ~left & (yy >= j*hy) & (yy < (j+1)*hy) & (xx >= cx-12+i*q) & (xx < cx-12+(i+1)*q))
        if n: rags.append(n)
fw = 9*B; k = 0
for i in range(int((W-cx)/fw)+1):
    wob = 5*np.sin(yy/37+i*1.7)+3*np.sin(yy/13+i)
    n = piece(f'fib{i}', ~left & (yy >= y1) & (yy < y2) & (xx >= cx-8+i*fw+wob) & (xx < cx-8+(i+.72)*fw+wob))
    if n: fib.append(n)
piece('fibsheet', ~left & (yy >= y1) & (yy < y2)); piece('sliver', ~left & (yy >= y2))
M['_rags'], M['_fib'] = rags, fib; print(len(rags), 'rags', len(fib), 'strands')

# steamer: line art → silhouette by closing
im = Image.open(f'{ROOT}/raw/steamer.png').convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im)
g = np.asarray(bg.convert('L'), float); ink = np.pad(g < 170, 60)
yyy, xxx = np.ogrid[-13:14, -13:14]; disc = yyy**2+xxx**2 <= 169
ms = ndi.binary_fill_holes(ndi.binary_closing(ink, disc)); lab, nn = ndi.label(ms); ms = lab == 1+np.argmax(ndi.sum(ms, lab, range(1, nn+1)))
g = np.pad(g, 60, constant_values=255); ms[int(60+490):] = False
ct = C.cutout(g, ms.astype(float), .78*B, margin=7, seed=9); save('ship', ct[...,:3], ct[...,3])

# scissors: cut into its two levers so they can hinge at the screw
g = np.asarray(Image.open(f'{ROOT}/raw/scissors.png').convert('L'), float); g = np.pad(g, 40, constant_values=255)
sil = ndi.binary_fill_holes(g < 128)
for (x, y) in ((96+40, 130+40), (973-700+40, 130+40), (180+40, 300+40), (870-700+42, 1000+40)):      # finger holes, the gap between the shanks, the gap between the tips
    lab, _ = ndi.label(g > 128); sil &= lab != lab[y, x] if lab[y, x] else True
yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]; X, Y = xx-40, yy-40
edge = np.interp(Y, [400, 440, 575, 760, 900, 1059], [178, 143, 150, 161, 178, 205])
A_ = ((Y < 440) & (X < 180) & (Y < 425)) | ((Y >= 400) & (X >= edge))
B_ = ((Y < 440) & (X >= 180)) | ((Y >= 400) & (X < edge+4)) | ((Y > 400) & (Y < 600) & (X > 130))
for n, mk in (('scA', A_), ('scB', B_)):
    mm = (sil & mk).astype(float); ys, xs = np.nonzero(mm > .5); sc = .66*B
    ct = C.cutout(g, mm, sc, margin=5, seed=15, tint=np.array([214,160,66.]), tint_mask=((Y < 410)).astype(float))
    pad = int(5/sc)+12; x0, y0 = max(0, xs.min()-pad), max(0, ys.min()-pad)
    save(n, ct[...,:3], ct[...,3], px=(184+40-x0)*.66, py=(535+40-y0)*.66)

# hanger and rail: black paper
def black(n, w, h, draw, seed):
    im = Image.new('L', (int(w*B), int(h*B)), 0); draw(ImageDraw.Draw(im)); mm = np.asarray(im) > 127
    al, _ = C.torn(ndi.binary_dilation(mm, iterations=4), rough=1, seed=seed, amp=.25)
    mf = ndi.gaussian_filter(mm.astype(float), .7)[...,None]
    save(n, tex(*mm.shape, INK+12, seed)*mf + CARD*(1-mf), al)
def hanger(d):
    b = B
    d.line([(20*b,150*b),(200*b,84*b),(380*b,150*b)], fill=255, width=int(20*b), joint='curve')
    d.line([(200*b,90*b),(200*b,58*b)], fill=255, width=int(8*b)); d.arc([172*b,10*b,228*b,62*b], 150, 90, fill=255, width=int(8*b))
black('hanger', 400, 175, hanger, 61)
def rail(d):
    d.rounded_rectangle([12*B,12*B,1008*B,34*B], 10*B, fill=255)
    for x in (70, 950): d.ellipse([(x-20)*B,3*B,(x+20)*B,43*B], fill=255)
black('rail', 1020, 46, rail, 67)

# type: one slip per character / per line
def slip(n, text, font, size, col, paper, seed, px=22, py=14, sp=0):
    f = F(font, size); L, T, R, Bo = f.getbbox(text); p = 8
    w, h = int(R-L+2*px*B)+2*p, int(Bo-T+2*py*B)+2*p
    im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((p+px*B-L, p+py*B-T), text, font=f, fill=255)
    ink = np.asarray(im, float)/255; r = np.random.default_rng(seed)
    q_ = [(p+r.uniform(-4,4), p+r.uniform(-4,4)), (w-p+r.uniform(-4,4), p+r.uniform(-4,4)), (w-p+r.uniform(-4,4), h-p+r.uniform(-4,4)), (p+r.uniform(-4,4), h-p+r.uniform(-4,4))]
    al, _ = C.torn(C.poly_mask(h, w, q_) > .5, rough=1.1, seed=seed, amp=.25)
    ink = ink*(1-.10*np.clip(C.fbm(h, w, scales=(1,3), weights=(.5,.5), seed=seed+1), 0, 2))
    save(n, tex(h, w, paper, seed)*(1-ink[...,None])+np.asarray(col)*ink[...,None], al, text=text)
CR, DK = CARD, INK+6
for n, tx, ft, sz, c, p in [('n4','4',ALFA,190,OCHRE,CR),('n5','5',ABRIL,215,CR,DK),('np','%',ALFA,150,OCHRE,CR),
    ('r3','3',ABRIL,140,CR,DK),('r0','0',ALFA,125,OCHRE,CR),('rp','%',ABRIL,112,OCHRE,CR),
    ('f2','2',ALFA,125,OCHRE,CR),('f0','0',ABRIL,140,CR,DK),('fp','%',ALFA,104,OCHRE,CR)]: slip(n, tx, ft, sz, c, p, hash(n) % 1 + sum(map(ord, n)), 16, 12)
slip('worn', 'is worn again', FELL, 88, INK, CR, 101); slip('abroad', 'here, or shipped abroad', COUR, 56, CR, DK, 103)
slip('ragT', 'cut into rags', FELL, 74, INK, CR, 105); slip('fibT', 'shredded to fiber', FELL, 66, INK, CR, 107)
slip('src', 'Estimates: MassDEP fact sheet, 2026', COUR, 27, INK, CR, 109, 14, 9)
# typed slip: blank + glyph strip drawn by the page from 24 baked states
T = 'You donated this coat.'; f = F(COUR, 54); adv = f.getlength('M'); w, h = int(adv*len(T)+80*B), int(104*B)
al, _ = C.torn(C.poly_mask(h, w, [(9,12),(w-8,8),(w-12,h-9),(8,h-12)]) > .5, rough=1.1, seed=113, amp=.25); base = tex(h, w, CR, 113)
for i in range(0, len(T)+1, 2):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    for j, ch in enumerate(T[:i]): d.text((40*B+j*adv, 26*B), ch, font=f, fill=255)
    k_ = np.asarray(im, float)[...,None]/255*.95; save(f'typed{i//2:02d}', base*(1-k_)+INK*k_, al, text=T)
M['_typed'] = len(T)//2
# stamp: ochre rubber impression on a torn card
w, h = int(960*B), int(330*B); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
d.rounded_rectangle([34*B,32*B,926*B,298*B], 18*B, outline=255, width=int(9*B)); d.rounded_rectangle([50*B,48*B,910*B,282*B], 10*B, outline=255, width=int(3*B))
for tx, y, sz in (('HALF IS NEVER', 104, 92), ('WORN AGAIN.', 206, 104)): d.text((480*B, (y+6)*B), tx, font=F(ALFA, sz), fill=255, anchor='mm')
ink = np.asarray(im, float)/255; n1 = C.fbm(h, w, scales=(1,3,20), weights=(.45,.35,.2), seed=71); ink = ink*np.clip(1.02-.30*np.clip(n1-.9, 0, 1.6), 0, 1)
al, fr = C.torn(C.poly_mask(h, w, [(14,16),(w-16,10),(w-10,h-16),(18,h-10)]) > .5, rough=3, seed=73)
save('stamp', tex(h, w, CARD, 73)*(1-ink[...,None])+OCHRE*ink[...,None], np.maximum(al, fr), text='HALF IS NEVER WORN AGAIN.')
M['_'] = dict(B=B); json.dump(M, open(f'{OUT}/manifest.json', 'w'))
for n in ('coat','coatL','ship','hanger','stamp','teal','worn','n4'): print(n, M[n]['w']/B, M[n]['h']/B)
