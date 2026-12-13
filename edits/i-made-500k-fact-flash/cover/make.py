import sys
W,Y,TOP,mode,card,base=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6]
grid=mode=='grid'; H=1440 if grid else 1920
ws,ys=(120,70) if grid else (165,92)
if card=='notes':
    cardtop=995 if grid else 1215; scale=.78 if grid else 1
    body='''<div class="hd"><div class="ico" style="background:linear-gradient(#FFD60A 0 30%,#fff 30%)"><svg width="30" height="30" viewBox="0 0 30 30"><path d="M7 16h16M7 21h16M7 26h10" stroke="#c7c7cc" stroke-width="2.4" stroke-linecap="round"/></svg></div>NOTES<span class="ct" style="color:#C69200">Today</span></div>
 <div class="nt">How I made $500,000</div>
 <div class="ln s">eBay, Depop, Vinted, Poshmark</div>
 <div class="ln s">Hours in Goodwill bins</div>
 <div class="ln">Just my phone + laptop</div>
 <div class="ln big">Money down: <mark>$0</mark></div>'''
else:
    cardtop=1030 if grid else 1290; scale=.74 if grid else 1
    icon=lambda f,bg='#fff': f'<div class="app"><div class="tile" style="background:{bg}"><img src="{f}"></div><b>&minus;</b></div>'
    body=f'''<div class="apps">{icon('ebay.png')}{icon('depop.png')}{icon('vinted.png')}</div>
 <div class="at">Remove 3 apps?</div>
 <div class="ab">I don&rsquo;t sell used clothing on these anymore.</div>
 <div class="bt"><span class="del">Delete Apps</span><span>Cancel</span></div>'''
print(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: IS; src: url(/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:{H}px; position:relative; overflow:hidden; font-family:Inter,sans-serif; }}
img.l {{ position:absolute; left:{0 if grid else -108}px; top:{TOP}px; width:{1080 if grid else 1296}px; height:{1920 if grid else 2304}px; }}
.title {{ position:absolute; left:0; right:0; top:{12 if grid else 50}px; text-align:center; }}
.w {{ font-family:IS; font-size:{ws}px; line-height:.95; color:#fff; letter-spacing:-4px; text-shadow:0 10px 40px rgba(0,0,0,.45); }}
.y {{ display:inline-block; margin-top:6px; background:#D4FF1A; color:#111; font-weight:800; font-size:{ys}px; letter-spacing:-3px; line-height:1; padding:2px 28px 12px; transform:rotate(-2deg); box-shadow:0 14px 40px rgba(0,0,0,.25); }}
.card {{ position:absolute; left:120px; top:{cardtop}px; width:840px; background:#fff; border-radius:46px; padding:36px 46px 38px; box-shadow:0 30px 80px rgba(0,0,0,.45); transform:scale({scale}); transform-origin:top center; }}
.hd {{ display:flex; align-items:center; gap:16px; font-size:27px; font-weight:600; color:#8a8a8e; letter-spacing:.5px; }}
.ico {{ width:50px; height:50px; border-radius:12px; border:2px solid #e5e5ea; display:grid; place-items:center; overflow:hidden; }}
.hd .ct {{ margin-left:auto; font-weight:700; font-size:30px; letter-spacing:0; }}
.nt {{ margin:20px 0 10px; font-size:56px; font-weight:800; color:#111; letter-spacing:-1.5px; }}
.ln {{ font-size:40px; font-weight:500; color:#222; padding:10px 0; }}
.ln.s {{ color:#9a9aa0; text-decoration:line-through; text-decoration-thickness:4px; text-decoration-color:#FF3B30; }}
.ln.big {{ font-size:52px; font-weight:800; letter-spacing:-1px; padding-top:16px; }}
mark {{ background:#FFE45C; padding:0 12px; border-radius:8px; }}
.apps {{ display:flex; justify-content:center; gap:46px; padding:14px 0 6px; }}
.app {{ position:relative; }}
.tile {{ width:170px; height:170px; border-radius:40px; border:2px solid #e5e5ea; box-shadow:0 6px 18px rgba(0,0,0,.12); display:grid; place-items:center; padding:20px; }}
.tile img {{ max-width:100%; max-height:100%; }}
.app b {{ position:absolute; left:-14px; top:-14px; width:50px; height:50px; border-radius:50%; background:#8e8e93; color:#fff; font-size:44px; line-height:46px; text-align:center; font-weight:700; }}
.at {{ text-align:center; font-size:50px; font-weight:800; color:#111; margin-top:30px; letter-spacing:-1px; }}
.ab {{ text-align:center; font-size:34px; color:#555; margin-top:10px; line-height:1.3; }}
.bt {{ display:flex; margin-top:30px; border-top:2px solid #e5e5ea; }}
.bt span {{ flex:1; text-align:center; font-size:40px; font-weight:600; color:#0A84FF; padding-top:26px; }}
.bt .del {{ color:#FF3B30; font-weight:700; border-right:2px solid #e5e5ea; }}
</style></head><body>
<img class="l" src="{base}/base.png">
<div class="title"><div class="w">{W}</div><div class="y">{Y}</div></div>
<img class="l" src="{base}/cutout.png">
<div class="card">{body}</div></body></html>''')
