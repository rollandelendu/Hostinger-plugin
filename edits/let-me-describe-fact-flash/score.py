import numpy as np, subprocess
SR=48000; DUR=77.07
def load(f,off,dur):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(off),'-t',str(dur),'-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True)
    return np.frombuffer(r.stdout,np.float32).reshape(-1,2).copy()
out=np.zeros((int(SR*DUR),2),np.float32)
def put(x,start,fin,fout,ramp_db=0,target=-26,dips=()):
    rms=np.sqrt(np.mean(x**2)); x=x*(10**(target/20)/rms)
    n=len(x); t=np.arange(n)/SR
    g=np.ones(n)
    g*=np.clip(t/fin,0,1); g*=np.clip((t[-1]-t)/fout,0,1)
    g*=10**((ramp_db*t/t[-1])/20)
    for a,b,db in dips:
        m=(t+start>=a)&(t+start<b); g[m]*=10**(db/20)
    i=int(start*SR); out[i:i+n]+=x[:len(out)-i]*g[:len(out)-i,None]
put(load('music/act1.mp3',44,41.7),0,0.6,1.5)               # struggle, fades out by 41.7 (before "But what if")
put(load('music/act2.mp3',70,DUR-42.93),42.93,0.6,1.2,ramp_db=3.5,target=-27.5,dips=[(74.7,DUR,-2.5)])  # rise on "BETTER WAY"
w=(np.clip(out,-1,1)*32767).astype(np.int16)
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','score.wav'],input=w.tobytes())
