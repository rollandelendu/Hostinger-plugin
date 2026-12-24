import cv2, numpy as np, subprocess, json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1080,1920
SRC='src/A.mov'; OUT=sys.argv[1] if len(sys.argv)>1 else 'video.mp4'
ONLY=None
if len(sys.argv)>2: ONLY=[float(x) for x in sys.argv[2].split(',')]   # stills mode: times
WIN=[(1.40,14.0),(24.15,70.45),(73.30,88.62),(94.85,100.8)]
TR=0.32
INK=(22,36,59)  # BGR of #3B2416
def EI(x):
    x=min(max(x,0),1); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def splitp(t):
    for a,b in WIN:
        if a<=t<b: return EI((t-a)/TR)
        if b<=t<b+TR: return 1-EI((t-b)/TR)
    return 0.
def winof(t):
    for a,b in WIN:
        if a<=t<b+TR: return a,b
    return None
# full-mode zoom keys (time, scale); snap 0.08s, slow push between
KEYS=[(0,1.32),(0.02,1.32),(14.0,1.0),(15.85,1.08),(18.34,1.17),(19.93,1.0),(20.98,1.23),(21.70,1.0),(24.2,1.0),
      (70.45,1.0),(71.33,1.19),(72.6,1.05),(88.62,1.0)]
AX,AY=540,840
def zoom(t):
    if t<1.4: return 1.0+0.32*(1-EI(t/1.1))
    prev=[k for k in KEYS if k[0]<=t][-1]; i=KEYS.index(prev)
    z0=KEYS[i-1][1] if i>0 else prev[1]
    e=1-(1-min((t-prev[0])/0.08,1))**3
    base=z0+(prev[1]-z0)*e
    return base*(1+0.010*(t-prev[0]))
S_,X0,Y0,CUT=0.925,40,144,1250
def affine(t):
    p=splitp(t); z=zoom(t)
    Mf=np.array([[z,0,AX-z*AX],[0,z,AY-z*AY]],np.float32)
    w=winof(t); k=1.0
    if w: k=1+0.03*min(max((t-w[0])/(w[1]-w[0]),0),1)
    s=S_*k; cx,cy=540,1300
    Ms=np.array([[s,0,cx-(cx-X0-0)*k - 0],[0,s,0]],np.float32)
    # split: x' = k*(S*x+X0-cx)+cx ; y' = k*(S*y+Y0-cy)+cy
    Ms=np.array([[S_*k,0,k*(X0-cx)+cx],[0,S_*k,k*(Y0-cy)+cy]],np.float32)
    e=p
    return Mf*(1-e)+Ms*e, p
# card mask (rounded top corners) for given p
def cardmask(p):
    cut=int(round(CUT*p)); x0=int(round(X0*p)); x1=W-x0; r=int(34*p)
    m=np.zeros((H,W),np.uint8)
    if p<=0: m[:]=255; return m,0
    cv2.rectangle(m,(x0+r,cut),(x1-r,H),255,-1); cv2.rectangle(m,(x0,cut+r),(x1,H),255,-1)
    if r>0: cv2.circle(m,(x0+r,cut+r),r,255,-1,cv2.LINE_AA); cv2.circle(m,(x1-r,cut+r),r,255,-1,cv2.LINE_AA)
    return m,cut
# captions
WORDS=[]
d=json.load(open('out/a.json'))
FIX={'Ebay':'eBay','Invented':'Vinted','use':'used','bills':'bales','bail':'BALE'}
for s in d['segments']:
    for w in s['words']:
        if 'start' not in w: continue
        tx=w['word'].strip(); core=tx.strip('.,?!')
        if core in FIX: tx=tx.replace(core,FIX[core])
        WORDS.append([tx.rstrip(',.'),w['start'],w['end']])
HL=set(['$100,000','9','million','half','wrong','WRONG','boat','leaking','Buffett','1985','vessels','leaks','Goodwill','keywords','outside','wholesale','bales','2027','BALE','nonstop','lowest','consistent','resellers'])
FB=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',70)
def caption(img,t,p):
    if 22.25<=t<24.15: return img
    cw=None
    for i,(w,a,b) in enumerate(WORDS):
        nx=WORDS[i+1][1] if i+1<len(WORDS) else 1e9
        if a-0.02<=t<min(nx-0.02,b+0.5): cw=(w,a); break
    if not cw: return img
    w,a=cw; y=int(1260*(1-p)+1660*p)
    col=(232,118,45) if w.strip("'") in HL or w.replace('.','') in HL else (251,244,232)
    sc=1+0.18*max(0,1-(t-a)/0.12)
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',int(70*sc))
    pil=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)); dr=ImageDraw.Draw(pil)
    bb=dr.textbbox((0,0),w,font=f,stroke_width=9); tw=bb[2]-bb[0]
    sh=Image.new('L',pil.size,0); ImageDraw.Draw(sh).text((540-tw/2+4,y+8),w,font=f,fill=160,stroke_width=10,anchor='lm')
    sh=sh.filter(ImageFilter.GaussianBlur(8)); pil.paste((40,24,14),(0,0),sh)
    dr.text((540-tw/2,y),w,font=f,fill=col,stroke_width=9,stroke_fill=(59,36,22),anchor='lm')
    return cv2.cvtColor(np.array(pil),cv2.COLOR_RGB2BGR)
cap=cv2.VideoCapture(SRC); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
if ONLY is None:
    p_=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
     '-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',OUT],stdin=subprocess.PIPE)
frames=range(N) if ONLY is None else [int(round(x*30)) for x in ONLY]
for f in frames:
    if ONLY is not None: cap.set(cv2.CAP_PROP_POS_FRAMES,f)
    ok,fr=cap.read()
    if not ok: break
    t=f/FPS; M,p=affine(t)
    V=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if p<=0.001: out=V
    else:
        st=cv2.imread(f'stf/f{f:05d}.jpg')
        if st is None: st=np.full((H,W,3),(211,231,243),np.uint8)
        m,cut=cardmask(p); a=(m.astype(np.float32)/255.)[...,None]
        out=(V*a+st*(1-a))
        # card outline
        ol=cv2.dilate(m,np.ones((11,11),np.uint8))-m
        oa=(ol.astype(np.float32)/255.*p)[...,None]; out=out*(1-oa)+np.array(INK,np.float32)*oa
        # head pop: matte above cut (extends 10px into the card to cover the outline)
        mt=cv2.imread(f'matte/m{f:05d}.png',0)
        if mt is not None and cut>0:
            mt=cv2.resize(mt,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255.
            mt=np.clip((mt-0.28)/0.50,0,1)
            mw=cv2.warpAffine(mt,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
            mw=cv2.GaussianBlur(mw,(3,3),0)
            mw[min(H,cut+10):,:]=0
            shd=cv2.GaussianBlur(np.roll(np.roll(mw,12,0),16,1),(0,0),10)*0.30*p
            shd[cut:,:]=0
            out=out*(1-shd[...,None])+np.array((20,30,45),np.float32)*shd[...,None]
            out=V*mw[...,None]+out*(1-mw[...,None])
        out=np.clip(out,0,255).astype(np.uint8)
    out=caption(out,t,p)
    if ONLY is None: p_.stdin.write(out.tobytes())
    else: cv2.imwrite(f'chk/c{t:.2f}.jpg',out)
if ONLY is None: p_.stdin.close(); p_.wait()
print('ok')
