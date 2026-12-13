import sys
W,Y,TOP,mode=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
grid = mode=='grid'
H = 1440 if grid else 1920
items=["Dig through Goodwill bins","Pay for the clothes","Take pictures","Upload pictures","Add description","Find the right keywords"]
rows="".join(f'<div class="r done"><i><svg width="26" height="26" viewBox="0 0 26 26"><path d="M6 13.5l4.6 4.6L20 8.5" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i><span>{t}</span></div>' for t in items)
rows+='<div class="r last"><i></i><span>Make real money</span></div>'
ws,ys = (120,70) if grid else (165,92)
cardtop = 925 if grid else 1190
scale = .74 if grid else 1
print(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: IS; src: url(/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:{H}px; position:relative; overflow:hidden; font-family:Inter,sans-serif; }}
img.l {{ position:absolute; left:{0 if grid else -108}px; top:{TOP}px; width:{1080 if grid else 1296}px; height:{1920 if grid else 2304}px; }}
.title {{ position:absolute; left:0; right:0; top:{12 if grid else 50}px; text-align:center; }}
.w {{ font-family:IS; font-size:{ws}px; line-height:.95; color:#fff; letter-spacing:-4px; text-shadow:0 10px 40px rgba(0,0,0,.45); }}
.y {{ display:inline-block; margin-top:6px; background:#D4FF1A; color:#111; font-weight:800; font-size:{ys}px; letter-spacing:-3px; line-height:1; padding:2px 28px 12px; transform:rotate(-2deg); box-shadow:0 14px 40px rgba(0,0,0,.25); }}
.card {{ position:absolute; left:120px; top:{cardtop}px; width:840px; background:#fff; border-radius:46px; padding:36px 46px 34px; box-shadow:0 30px 80px rgba(0,0,0,.45); transform:scale({scale}); transform-origin:top center; }}
.hd {{ display:flex; align-items:center; gap:16px; font-size:27px; font-weight:600; color:#8a8a8e; letter-spacing:.5px; }}
.ico {{ width:50px; height:50px; border-radius:12px; background:#fff; border:2px solid #e5e5ea; display:grid; place-items:center; }}
.hd .ct {{ margin-left:auto; color:#FF9500; font-weight:700; font-size:30px; letter-spacing:0; }}
.lt {{ margin-top:18px; font-size:54px; font-weight:800; color:#FF9500; letter-spacing:-1.5px; }}
.r {{ display:flex; align-items:center; gap:22px; padding:11px 0; border-bottom:2px solid #f0f0f2; font-size:34px; font-weight:500; }}
.r i {{ flex:none; width:40px; height:40px; border-radius:50%; display:grid; place-items:center; }}
.done i {{ background:#FF9500; }}
.done span {{ color:#9a9aa0; }}
.last {{ border-bottom:none; padding-top:16px; }}
.last i {{ border:3.5px solid #c7c7cc; }}
.last span {{ color:#111; font-weight:800; font-size:42px; letter-spacing:-.5px; }}
</style></head><body>
<img class="l" src="../base.png">
<div class="title"><div class="w">{W}</div><div class="y">{Y}</div></div>
<img class="l" src="../cutout.png">
<div class="card">
 <div class="hd"><div class="ico"><svg width="32" height="32" viewBox="0 0 32 32"><circle cx="7" cy="8" r="4" fill="#FF9500"/><circle cx="7" cy="16" r="4" fill="#0A84FF"/><circle cx="7" cy="24" r="4" fill="#FF3B30"/><path d="M15 8h14M15 16h14M15 24h14" stroke="#c7c7cc" stroke-width="2.4" stroke-linecap="round"/></svg></div>REMINDERS<span class="ct">6 of 7 done</span></div>
 <div class="lt">Reseller week</div>
 {rows}
</div></body></html>''')
