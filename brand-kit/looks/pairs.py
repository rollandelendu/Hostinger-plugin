import subprocess,numpy as np
from PIL import Image
B='/tmp/claude-0/s/422269713706/scratchpad/bge/src/'
def fr(f,t,w=270,h=480):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i',B+f,'-frames:v','1','-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(h,w,3)
def ncc(a,b):
    a=a.mean(2);b=b.mean(2);a=(a-a.mean())/a.std();b=(b-b.mean())/b.std();return (a*b).mean()
X=[];Y=[]
for t in np.linspace(8,725,36):
    r=fr('raw.mov',t)
    best=max(((ncc(r,g:=fr('graded.mov',t+0.0233+d)),d,g) for d in (-1/30,0,1/30)),key=lambda z:z[0])
    print(round(t,1),'ncc',round(best[0],4),'shift',round(best[1],3))
    if best[0]>0.985: X.append(r.reshape(-1,3));Y.append(best[2].reshape(-1,3))
np.save('X.npy',np.concatenate(X));np.save('Y.npy',np.concatenate(Y));print('pairs',len(X))
