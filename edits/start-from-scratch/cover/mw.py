import sys
img,lines=sys.argv[1],sys.argv[2:]
rows=''.join(f'<div style="font-size:{s}px">{t}</div>' for s,t in (l.split('|',1) for l in lines))
print(f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0}}body{{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Inter,sans-serif}}
img{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.t{{position:absolute;left:96px;top:1090px;color:#fff;font-weight:800;text-transform:uppercase;line-height:.98;letter-spacing:-1px;text-shadow:0 3px 18px rgba(0,0,0,.45),0 1px 3px rgba(0,0,0,.4)}}
</style></head><body><img src="{img}"><div class="t">{rows}</div></body></html>''')
