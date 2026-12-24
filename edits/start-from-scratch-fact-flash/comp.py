import cv2,numpy as np,subprocess,os
cap=cv2.VideoCapture('text.mp4');W,H=1080,1920
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','text.mp4','-map','0:v','-map','1:a?','-c:a','copy',
 '-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','video.mp4'],stdin=subprocess.PIPE)
f=0
while True:
    ok,fr=cap.read()
    if not ok:break
    o=f'ov/f{f:05d}.png'
    if os.path.exists(o):
        ov=cv2.imread(o,cv2.IMREAD_UNCHANGED);a=ov[...,3:4].astype(np.float32)/255;fr=(ov[...,:3]*a+fr*(1-a)).astype(np.uint8)
    p.stdin.write(fr.tobytes());f+=1
p.stdin.close();p.wait();print(f)
