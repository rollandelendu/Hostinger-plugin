import re, sys
STORM = '''<svg width="{s}" height="{s}" viewBox="0 0 100 100" style="display:block"><path d="M28 62 Q12 62 12 47 Q12 33 27 32 Q31 16 49 16 Q65 16 70 31 Q88 31 88 47 Q88 62 72 62 Z" fill="{c}"/><path d="M52 58 L40 78 L51 78 L44 96 L64 70 L53 70 L60 58 Z" fill="#FFD60A"/></svg>'''
def card(css_pos):
    months = ''.join(f'<div class="m"><div class="mn">{m}</div>{STORM.format(s=54, c="#cfd8e3")}</div>' for m in ['Jan','Feb','Mar','Apr','May','Jun'])
    return f'''<style>
.wx {{ position:absolute; {css_pos} width:840px; border-radius:46px; padding:36px 46px 34px; color:#fff;
  background:linear-gradient(180deg,#3a4a5e 0%,#232c38 100%); box-shadow:0 30px 80px rgba(0,0,0,.5); font-family:Inter,sans-serif; }}
.wx .hd {{ display:flex; align-items:center; gap:12px; font-size:34px; font-weight:700; }}
.wx .hd .r {{ margin-left:auto; font-size:28px; font-weight:600; color:rgba(255,255,255,.65); }}
.wx .main {{ display:flex; align-items:center; gap:26px; margin-top:14px; }}
.wx .big {{ font-size:96px; font-weight:800; letter-spacing:-4px; line-height:1; }}
.wx .sub {{ font-size:34px; font-weight:600; color:rgba(255,255,255,.7); margin-top:6px; }}
.wx .row {{ display:flex; justify-content:space-between; margin-top:24px; padding-top:22px; border-top:2px solid rgba(255,255,255,.15); }}
.wx .m {{ display:flex; flex-direction:column; align-items:center; gap:8px; }}
.wx .mn {{ font-size:26px; font-weight:600; color:rgba(255,255,255,.75); }}
.wx .ft {{ margin-top:18px; font-size:28px; font-weight:600; color:#FF6B5E; }}
</style>
<div class="wx">
  <div class="hd"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M3 11 L21 3 L13 21 L11 13 Z" fill="#fff"/></svg>Goodwill Bins<span class="r">2027 Forecast</span></div>
  <div class="main">{STORM.format(s=170, c="#e8eef5")}<div><div class="big">Worst year</div><div class="sub">financially</div></div></div>
  <div class="row">{months}</div>
  <div class="ft">Storms likely all year</div>
</div>'''
for src, out, pos, wfs, yfs, top in [
    ('alt_30.5_2027.html', 'wx_cover.html', 'left:120px; top:1300px;', 190, 92, -395),
    ('grid_30_2027.html', 'wx_grid.html', 'left:212px; top:1010px; transform:scale(.78); transform-origin:top left;', 138, 66, -470)]:
    h = open(src).read()
    h = re.sub(r'(img\.l \{[^}]*top:)-?\d+px', rf'\g<1>{top}px', h)
    h = re.sub(r'font-size:\d+px; line-height:\.95', f'font-size:{wfs}px; line-height:.95', h)
    h = re.sub(r'(\.y \{[^}]*font-size:)\d+px; letter-spacing:[-\d.]+px', rf'\g<1>{yfs}px; letter-spacing:-3px', h)
    h = h.replace('<div class="y">your worst financial year?</div>', '<div class="y">your worst</div><br><div class="y" style="margin-top:4px">financial year?</div>')
    h = h[:h.index('<div class="card">')] + card(pos) + '\n</body></html>'
    open(out, 'w').write(h)
