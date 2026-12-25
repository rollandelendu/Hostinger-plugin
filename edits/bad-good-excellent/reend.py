import numpy as np,wave
w=wave.open('a.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
def db(t,d=0.025):
    x=a[int(t*16000):int((t+d)*16000)];return 20*np.log10(np.sqrt((x**2).mean())+1)
fl=np.percentile([db(t) for t in np.arange(20,730,0.05)],8);TH=fl+6
S=[tuple(map(float,l.split())) for l in open('segs.txt')]
out=[]
for k,(s,e) in enumerate(S):
    if k==20: out.append((s,e));continue
    # end: first quiet run >=0.30s starting after e-0.35
    t=e-0.35;q=0;ne=None
    while t<e+1.5:
        if db(t)<TH: q+=1
        else: q=0
        if q*0.01>=0.30: ne=t-0.30+0.12;break
        t+=0.01
    # start: last quiet run >=0.25s ending before s+0.1
    t=s+0.1;q=0;ns=None
    while t>s-1.0:
        if db(t)<TH: q+=1
        else: q=0
        if q*0.01>=0.25: ns=t+0.25-0.08;break
        t-=0.01
    ne=max(e,ne or e); ns=min(s,ns or s)
    out.append((ns,ne))
    flag=('END +%.2f'%(ne-e) if ne-e>0.03 else '')+('  START -%.2f'%(s-ns) if s-ns>0.03 else '')
    print(k+1,f'{s:.2f}-{e:.2f} -> {ns:.2f}-{ne:.2f}',flag)
open('segs2.txt','w').write(''.join(f'{s:.3f} {e:.3f}\n' for s,e in out))
