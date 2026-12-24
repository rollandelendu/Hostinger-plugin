import sys
W,Y,TOP,mode=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
grid=mode=='grid';H=1440 if grid else 1920
ws,ys=(120,70) if grid else (165,92)
cardtop=860 if grid else 1080;scale=.8 if grid else 1
print(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: IS; src: url(/home/user/Hostinger-plugin/brand-kit/fonts/InstrumentSerif-Italic.ttf); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:{H}px; position:relative; overflow:hidden; font-family:Inter,sans-serif; }}
img.l {{ position:absolute; left:{-54 if grid else -189}px; top:{TOP}px; width:{1188 if grid else 1458}px; height:{2112 if grid else 2592}px; }}
.title {{ position:absolute; left:0; right:0; top:{14 if grid else 50}px; text-align:center; }}
.w {{ font-family:IS; font-size:{ws}px; line-height:.95; color:#fff; letter-spacing:-4px; text-shadow:0 10px 40px rgba(0,0,0,.45); }}
.y {{ display:inline-block; margin-top:6px; background:#D4FF1A; color:#111; font-weight:800; font-size:{ys}px; letter-spacing:-3px; line-height:1; padding:2px 28px 12px; transform:rotate(-2deg); box-shadow:0 14px 40px rgba(0,0,0,.25); }}
.card {{ position:absolute; left:150px; top:{cardtop}px; width:780px; background:rgba(250,250,252,.97); border-radius:46px; padding:44px 0 0; box-shadow:0 30px 80px rgba(0,0,0,.5); transform:scale({scale}); transform-origin:top center; text-align:center; }}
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
<div class="card">
 <div class="ic"><svg width="70" height="70" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><path d="M3 3.5v5h5" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
 <div class="at">Start from scratch?</div>
 <div class="ab"><s>9M lbs sold</s> &nbsp;<s>$500K a year</s><br>Everything goes back to <b>$0</b>.</div>
 <div class="bt"><span>Cancel</span><span class="del">Start Over</span></div>
</div></body></html>''')
