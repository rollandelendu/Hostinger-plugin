import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; YEL=(240,222,135); WHT=(250,250,247)
def font(w,s): return ImageFont.truetype(f'Poppins-{w}.ttf',s)
def width(t,f,tr): return sum(f.getlength(c) for c in t)+tr*(len(t)-1)
def fit(t,w,s,maxw,trk):
    while True:
        f=font(w,s); tr=trk*s
        if width(t,f,tr)<=maxw: return f,tr
        s-=2
def draw_line(lay,t,f,tr,y,col):
    d=ImageDraw.Draw(lay); x=(W-width(t,f,tr))/2
    for c in t: d.text((x,y),c,font=f,fill=col); x+=f.getlength(c)+tr
def make(lines,out,top=250):
    base=Image.open('base.png').convert('RGBA')
    txt=Image.new('RGBA',(W,H),(0,0,0,0)); y=top
    for t,w,s,col,gap in lines:
        f,tr=fit(t,w,s,960,-0.045); a,_=f.getmetrics()
        draw_line(txt,t,f,tr,y-f.getbbox('Hg')[1]*0+0,col+(255,)); y+=int(s*0.98)+gap
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(txt.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.55)))
    sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.putalpha(txt.split()[3].filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*0.35)))
    img=Image.alpha_composite(base,sh)
    img=Image.alpha_composite(img,sh2.transform((W,H),Image.AFFINE,(1,0,0,0,1,-4))); img=Image.alpha_composite(img,txt)
    img.convert('RGB').save(out,quality=95); print(out,'text bottom',y)
make([("10 years of selling used clothing",'SemiBold',70,WHT,6),("explained in",'Bold',96,WHT,0),("90 seconds",'Bold',210,YEL,0)],'A.png',top=255)
make([("10 years",'Bold',220,YEL,34),("of selling used clothing",'SemiBold',82,WHT,4),("explained in 90 seconds",'SemiBold',82,WHT,0)],'B.png',top=262)
