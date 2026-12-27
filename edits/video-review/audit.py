import json,subprocess,numpy as np
pos=json.load(open('pos.json')); F='final3.mp4'
def rd(f,s,d): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,s):.3f}','-t',f'{d:.3f}','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(float)
def aoff(ref,rs,f,fs,d=1.2,w=0.8):
    x=rd(ref,rs,d); y=rd(f,fs-w,d+2*w)
    if np.abs(x).max()<300: return None
    m=len(x)+len(y); c=np.fft.irfft(np.fft.rfft(x[::-1],m)*np.fft.rfft(y,m),m); return round((np.argmax(c)-len(x)+1)/16000-w,3)
def fr(f,t,crop=''): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',f,'-frames:v','1','-vf',(crop+',' if crop else '')+'scale=54:96','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8).astype(float)
def voff(ref,rt,f,ft):
    r=fr(ref,rt); return round(min(((abs(fr(f,ft+d)-r).mean(),d) for d in np.arange(-0.1,0.11,1/29.97)))[1],3)
bad=[]
for p,(a,b) in sorted(pos.items(),key=lambda kv:kv[1][0]):
    d=b-a
    if p.startswith('seg/'):
        ts=[x for x in (0.5,d/2,d-1.4) if 0.3<=x<=d-1.25] or [max(0,d/2-0.6)]
        A=[aoff(p,x,F,a+x) for x in ts]; V=voff(p,min(d/2,d-0.1),F,a+min(d/2,d-0.1))
        ok=all(v is None or abs(v)<=0.02 for v in A) and abs(V)<=0.034
        if not ok: bad.append(p)
        print(f'{p:20s} at {a:7.2f}  audio {A}  video {V}', '' if ok else '  <-- CHECK')
print('problems:',bad or 'none')
