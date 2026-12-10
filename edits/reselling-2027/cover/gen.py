import sys
HOOKS={'a':("I can&rsquo;t believe","resellers still dig bins"),
       'b':("If you resell,","do this in 2027"),
       'c':("Can I double","your $100?")}
def page(k, grid=False):
    w,y=HOOKS[k]
    if grid:
        body_css="width:1080px;height:1440px"; top=-505; title_top=34; wfs=120; yfs=70; card="left:212px;top:965px;transform:scale(.78);transform-origin:top left"
    else:
        body_css="width:1080px;height:1920px"; top=-470; title_top=50; wfs=165; yfs=92; card="left:120px;top:1225px"
    sc=1.2 if grid else 1.28; iw=int(1080*sc); ih=int(1920*sc); left=-(iw-1080)//2
    if not grid: top=-510
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: IS; src: url(/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ {body_css}; position:relative; overflow:hidden; background:#000; font-family:Inter,sans-serif; }}
img.l {{ position:absolute; left:{left}px; top:{top}px; width:{iw}px; height:{ih}px; }}
.title {{ position:absolute; left:0; right:0; top:{title_top}px; text-align:center; }}
.w {{ font-family:IS; font-size:{wfs}px; line-height:.95; color:#fff; letter-spacing:-4px; text-shadow:0 10px 40px rgba(0,0,0,.35); }}
.y {{ display:inline-block; margin-top:6px; background:#D4FF1A; color:#111; font-weight:800; font-size:{yfs}px; letter-spacing:-3px; line-height:1; padding:2px 28px 12px; transform:rotate(-2deg); box-shadow:0 14px 40px rgba(0,0,0,.25); }}
.card {{ position:absolute; {card}; width:840px; background:rgba(255,255,255,.96); border-radius:46px; padding:38px 46px 34px; box-shadow:0 30px 80px rgba(0,0,0,.45); }}
.hd {{ display:flex; align-items:center; gap:16px; font-size:27px; font-weight:600; color:#8a8a8e; letter-spacing:.5px; }}
.ico {{ width:50px; height:50px; border-radius:12px; background:#34C759; display:grid; place-items:center; color:#fff; font-weight:800; font-size:32px; letter-spacing:0; }}
.hd .t {{ margin-left:auto; color:#8a8a8e; font-size:26px; letter-spacing:0; font-weight:500; }}
.lab {{ margin-top:24px; font-size:30px; color:#8a8a8e; font-weight:500; }}
.num {{ font-size:140px; font-weight:800; letter-spacing:-6px; line-height:1; color:#111; }}
.num small {{ display:inline-block; vertical-align:middle; margin-left:18px; font-size:40px; letter-spacing:-.5px; font-weight:800; color:#1a7f37; background:#DDF7E3; border-radius:40px; padding:6px 20px 8px; }}
.row {{ display:flex; align-items:center; gap:20px; margin-top:22px; padding-top:22px; border-top:2px solid #eee; font-size:31px; font-weight:600; color:#222; }}
.row .d {{ width:58px; height:58px; border-radius:50%; display:grid; place-items:center; font-size:30px; font-weight:800; color:#fff; }}
.row .s {{ display:block; font-size:24px; color:#8a8a8e; font-weight:500; margin-top:2px; }}
.row b {{ margin-left:auto; font-size:36px; }}
</style></head><body>
<img class="l" src="base.png">
<div class="title"><div class="w">{w}</div><div class="y">{y}</div></div>
<img class="l" src="cutout.png">
<div class="card">
  <div class="hd"><div class="ico">$</div>PAYMENTS<span class="t">now</span></div>
  <div class="lab">Payment received</div>
  <div class="num">$200<small>2x</small></div>
  <div class="row"><div class="d" style="background:#34C759">&#8593;</div><div>Sold 100 lb bale<span class="s">To a reseller &middot; unopened</span></div><b style="color:#1a7f37">+$200</b></div>
  <div class="row"><div class="d" style="background:#8E8E93">&#8595;</div><div>Bought 100 lb bale<span class="s">Used clothing</span></div><b>&minus;$100</b></div>
</div>
</body></html>'''
for k in HOOKS:
    open(f'cover_{k}.html','w').write(page(k))
open('grid.html','w').write(page(sys.argv[1] if len(sys.argv)>1 else 'a',True))
