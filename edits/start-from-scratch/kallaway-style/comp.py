import cv2, numpy as np, subprocess, math
FPS=30; W,H=1080,1920; AX,AY=560,940
SPLIT=[(0.76,4.95),(8.40,10.62),(10.62,22.25),(25.0,37.25),(38.12,48.45),(54.0,56.65)]
# full-mode zoom keys: (time, target, snap) ; between keys a slow push of +0.03
KEYS=[(4.95,1.0),(6.16,1.17),(7.16,1.0),(22.25,1.0),(23.11,1.20),(24.13,1.0),(37.25,1.0),(37.28,1.16),
      (48.45,1.0),(49.42,1.15),(50.93,1.0),(52.89,1.20),(56.65,1.0),(59.85,1.22)]
eo=lambda x:1-(1-min(max(x,0),1))**3
def zoom(t):
    if t<0.76: return 1.0+0.5*(1-eo(t/0.6))          # zoom-out open
    prev=None
    for i,(k,z) in enumerate(KEYS):
        if k<=t: prev=(i,k,z)
    if prev is None: return 1.0
    i,k,z=prev; z0=KEYS[i-1][1] if i>0 and KEYS[i-1][0]>k-3.5 and KEYS[i-1][0]<k else z
    s=eo((t-k)/0.07); base=z0+(z-z0)*s
    return base*(1+0.012*(t-k))                      # slow push
def full(fr,z):
    M=np.float32([[z,0,AX-z*AX],[0,z,AY-z*AY]])
    return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
CX,CY,CW,CH=60,1392,960,528
mask=np.zeros((CH,CW),np.uint8); r=38
cv2.rectangle(mask,(r,0),(CW-r,CH),255,-1); cv2.rectangle(mask,(0,r),(CW,CH),255,-1)
cv2.circle(mask,(r,r),r,255,-1); cv2.circle(mask,(CW-r,r),r,255,-1)
mask=cv2.GaussianBlur(mask,(3,3),0)[...,None]/255.
def card(fr,t,a):
    s=(CW/W)*(1.0+0.04*(t-a)/4)                    # slow push in the card
    # map: card pixel (u,v) <- source ((u-CW/2)/s+AX, (v-?)/s + ...) ; head top at card top
    sy=AY-300 # source y at card centre-ish
    M=np.float32([[s,0,CW/2-s*AX],[0,s,CH*0.5-s*(AY+40)]])
    return cv2.warpAffine(fr,M,(CW,CH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
cap=cv2.VideoCapture('cut.mp4'); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
 '-i','cut.mp4','-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-shortest','video.mp4'],stdin=subprocess.PIPE)
f=0
while True:
    ok,fr=cap.read()
    if not ok: break
    t=f/FPS; sp=[a for a,b in SPLIT if a<=t<b]
    if sp:
        out=np.zeros((H,W,3),np.uint8); c=card(fr,t,sp[0]).astype(np.float32)
        reg=out[CY:CY+CH,CX:CX+CW].astype(np.float32); out[CY:CY+CH,CX:CX+CW]=(c*mask+reg*(1-mask)).astype(np.uint8)
    else: out=full(fr,zoom(t))
    ov=cv2.imread(f'ov/f{f:05d}.png',cv2.IMREAD_UNCHANGED)
    if ov is not None:
        al=ov[...,3:4].astype(np.float32)/255.; out=(ov[...,:3]*al+out*(1-al)).astype(np.uint8)
    p.stdin.write(out.tobytes()); f+=1
p.stdin.close(); p.wait(); print('frames',f,n)
