import sys
W,Y,TOP,mode,kind=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5]
grid=mode=='grid';H=1440 if grid else 1920
ws,ys=(120,70) if grid else (165,92)
cardtop=860 if grid else 1080;scale=.8 if grid else 1
NOTES='''<div class="hd"><div class="ico"><svg width="30" height="30" viewBox="0 0 30 30"><rect width="30" height="9" fill="#FFD60A"/><path d="M7 16h16M7 21h16M7 26h10" stroke="#c7c7cc" stroke-width="2.4" stroke-linecap="round"/></svg></div>NOTES<span class="ct">Today</span></div>
 <div class="nt">If I started from scratch</div>
 <div class="ln s">Goodwill bins</div>
 <div class="ln s">Listing online</div>
 <div class="ln s">Competing with resellers</div>
 <div class="ln big">Instead: <span class="bl">sell bales to resellers</span></div>'''
LOCK='''<div class="hd"><div class="ico"><svg width="30" height="30" viewBox="0 0 30 30"><rect width="30" height="9" fill="#FFD60A"/></svg></div>NOTES<span class="ct">Locked</span></div>
 <div class="lk"><svg width="70" height="84" viewBox="0 0 20 24"><rect x="2" y="10" width="16" height="13" rx="3" fill="#FFB800"/><path d="M5.5 10V7a4.5 4.5 0 019 0v3" fill="none" stroke="#FFB800" stroke-width="2.4"/></svg></div>
 <div class="nt" style="text-align:center">How I&rsquo;d restart from $0</div>
 <div class="ln" style="text-align:center;color:#8e8e93">This note is locked.</div>
 <div class="vb">View Note</div>'''
BODY=NOTES if kind=='notes' else LOCK
print(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: IS; src: url(/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:{H}px; position:relative; overflow:hidden; font-family:Inter,sans-serif; }}
img.l {{ position:absolute; left:{-54 if grid else -189}px; top:{TOP}px; width:{1188 if grid else 1458}px; height:{2112 if grid else 2592}px; }}
.title {{ position:absolute; left:0; right:0; top:{14 if grid else 50}px; text-align:center; }}
.w {{ font-family:IS; font-size:{ws}px; line-height:.95; color:#fff; letter-spacing:-4px; text-shadow:0 10px 40px rgba(0,0,0,.45); }}
.y {{ display:inline-block; margin-top:6px; background:#D4FF1A; color:#111; font-weight:800; font-size:{ys}px; letter-spacing:-3px; line-height:1; padding:2px 28px 12px; transform:rotate(-2deg); box-shadow:0 14px 40px rgba(0,0,0,.25); }}
.card {{ position:absolute; left:150px; top:{cardtop}px; width:780px; background:rgba(250,250,252,.97); border-radius:46px; padding:44px 0 0; box-shadow:0 30px 80px rgba(0,0,0,.5); transform:scale({scale}); transform-origin:top center; text-align:center; }}
.card {{ text-align:left; padding:36px 46px 40px; }}
.hd {{ display:flex; align-items:center; gap:16px; font-size:27px; font-weight:600; color:#8a8a8e; letter-spacing:.5px; }}
.ico {{ width:50px; height:50px; border-radius:12px; border:2px solid #e5e5ea; display:grid; place-items:center; overflow:hidden; background:#fff; }}
.hd .ct {{ margin-left:auto; font-weight:700; font-size:30px; color:#C69200; letter-spacing:0; }}
.nt {{ margin:20px 0 10px; font-size:54px; font-weight:800; color:#111; letter-spacing:-1.5px; }}
.ln {{ font-size:40px; font-weight:500; color:#222; padding:9px 0; }}
.ln.s {{ color:#9a9aa0; text-decoration:line-through; text-decoration-thickness:4px; text-decoration-color:#FF3B30; }}
.ln.big {{ font-size:46px; font-weight:800; letter-spacing:-1px; padding-top:16px; white-space:nowrap; }}
.bl {{ filter:blur(15px); background:#FFE45C; border-radius:8px; padding:0 10px; }}
.lk {{ text-align:center; margin-top:26px; }}
.vb {{ margin:26px auto 0; width:330px; text-align:center; background:#FFB800; color:#fff; font-weight:800; font-size:38px; border-radius:22px; padding:18px 0; }}
.ic {{ width:120px; height:120px; margin:0 auto; border-radius:28px; background:linear-gradient(#8e8e93,#636366); display:grid; place-items:center; }}
.at {{ font-size:52px; font-weight:800; color:#111; margin-top:26px; letter-spacing:-1px; }}
.ab {{ font-size:40px; color:#3a3a3c; margin:16px 50px 0; line-height:1.35; }}
.ab s {{ text-decoration-color:#FF3B30; text-decoration-thickness:4px; color:#8e8e93; }}
.ab b {{ color:#111; }}
.bt {{ display:flex; margin-top:36px; border-top:2px solid #d1d1d6; }}
.bt span {{ flex:1; font-size:42px; font-weight:600; color:#0A84FF; padding:28px 0 30px; }}
.bt .del {{ color:#FF3B30; font-weight:800; border-left:2px solid #d1d1d6; }}
</style></head><body>
<img class="l" src="base.png">
<div class="title"><div class="w">{W}</div><div class="y">{Y}</div></div>
<img class="l" src="cutout.png">
<div class="card">{BODY}</div></body></html>''')
