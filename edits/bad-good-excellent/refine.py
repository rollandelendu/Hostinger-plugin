import numpy as np,wave,json
w=wave.open('a.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
def db(t,d=0.03):
    x=a[int(t*16000):int((t+d)*16000)];return 20*np.log10(np.sqrt((x**2).mean())+1)
fl=np.percentile([db(t) for t in np.arange(20,730,0.05)],8);TH=fl+9
print('floor',fl)
R=[(45.51,47.6),(48.33,50.9),(51.57,54.7),(54.87,57.5),(85.87,90.0),(117.5,121.7),(151.18,156.9),(167.22,168.3),
(206.16,210.3),(220.46,222.9),(261.92,267.2),(360.6,361.8),(364.6,372.0),(406.73,410.9),(413.0,414.2),(459.89,466.5),
(466.82,472.4),(524.53,531.6),(549.3,552.4),(593.3,600.3),(653.25,659.0),(682.98,688.9),(712.57,713.3),(714.2,720.6),(729.13,732.6)]
out=[]
for s,e in R:
    # start: walk back from s until 3 consecutive quiet windows
    t=s+0.1;q=0
    while t>s-0.6:
        q=q+1 if db(t)<TH else 0
        if q>=3: break
        t-=0.01
    st=t+0.02-0.05
    t=e-0.15;q=0
    while t<e+0.8:
        q=q+1 if db(t)<TH else 0
        if q>=4: break
        t+=0.01
    en=t-0.03+0.10
    out.append((st,en));print(f'{s:7.2f}->{st:7.2f}  {e:7.2f}->{en:7.2f}')
open('segs.txt','w').write(''.join(f'{s:.3f} {e:.3f}\n' for s,e in out))
