import cv2,numpy as np,subprocess,os,math
cap=cv2.VideoCapture('text.mp4');src=cv2.VideoCapture('src_ext.mp4');W,H=1080,1920
C=lambda x:max(0,min(1,x));ease=lambda t:1-(1-t)**3
def back(t):t=C(t);c=1.7;return 1+(c+1)*(t-1)**3+c*(t-1)**2
A,OUT=8.43,10.38;CX,CY,CWd,CHt=250,190,580,1031
m=np.zeros((CHt,CWd),np.uint8);r=46
cv2.rectangle(m,(r,0),(CWd-r,CHt),255,-1);cv2.rectangle(m,(0,r),(CWd,CHt-r),255,-1)
for x,y in[(r,r),(CWd-r,r),(r,CHt-r),(CWd-r,CHt-r)]:cv2.circle(m,(x,y),r,255,-1)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','text.mp4','-map','0:v','-map','1:a?','-c:a','copy',
 '-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','video.mp4'],stdin=subprocess.PIPE)
f=0
while True:
    ok,fr=cap.read();ok2,sf=src.read()
    if not ok:break
    t=f/30
    if A<=t<OUT+0.25:
        ki=C((t-A)/.35);ko=C((t-OUT)/.25);op=C(ki*2)*(1-ko)
        fr=(fr*(1-0.62*ease(ki)*(1-ko))).astype(np.uint8)
        sc=(.82+.18*back(ki))*(1-.06*ko);ty=(1-ease(ki))*90+ko*40
        scr=cv2.resize(sf,(CWd,CHt),interpolation=cv2.INTER_AREA)
        cx,cy=CX+CWd/2,CY+CHt/2+ty
        M=np.float32([[sc,0,cx-sc*CWd/2],[0,sc,cy-sc*CHt/2]])
        warped=cv2.warpAffine(scr,M,(W,H));mk=cv2.warpAffine(m,M,(W,H)).astype(np.float32)[...,None]/255*op
        fr=(warped*mk+fr*(1-mk)).astype(np.uint8)
    o=f'ov/f{f:05d}.png'
    if os.path.exists(o):
        ov=cv2.imread(o,cv2.IMREAD_UNCHANGED);a=ov[...,3:4].astype(np.float32)/255;fr=(ov[...,:3]*a+fr*(1-a)).astype(np.uint8)
    p.stdin.write(fr.tobytes());f+=1
p.stdin.close();p.wait();print(f)
