# builds segs.txt (raw his times) with pause-splitting on long ranges; prints the piece list
import wave, numpy as np, json
w=wave.open('a.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
def db(t,d=0.025):
    x=a[int(t*16000):int((t+d)*16000)]; return 20*np.log10(np.sqrt((x**2).mean())+1) if len(x) else 0
TH=45.0
def setth(s,e):
    global TH
    TH=np.percentile([db(t) for t in np.arange(max(0,s-20),e+20,0.05)],10)+5.5
def end_of(e):
    t,q=e-0.35,0
    while t<e+1.5:
        q=q+1 if db(t)<TH else 0
        if q*0.01>=0.30: return max(e,t-0.30+0.12)
        t+=0.01
    return e
def start_of(s):
    t,q=s+0.1,0
    while t>s-1.0:
        q=q+1 if db(t)<TH else 0
        if q*0.01>=0.25: return min(s,t+0.25-0.08)
        t-=0.01
    return s
def split(s,e,minsil=0.65,pad=0.16):
    out=[];cur=s;t=s;q=0
    while t<e:
        if db(t)<TH: q+=1
        else:
            if q*0.01>=minsil:
                gs=t-q*0.01; out.append((cur,gs+pad)); cur=t-pad
            q=0
        t+=0.01
    out.append((cur,e)); return out
# (tag, start, end, fixed_end?, split?)
R=[('intro',153.42,163.23,0,0),('cpp1',186.72,187.70,0,0),('bs1',408.50,424.00,0,0),('cpp2',478.77,479.62,0,0),
   ('bs2a',532.91,545.56,0,0),('bs2b',610.43,616.45,0,0),('bs2c',727.47,747.88,0,0),('cpp3',811.75,814.16,0,0),
   ('bs3a',1074.74,1077.66,1077.74,0),('bs3b',1079.41,1314.57,0,1),('fix',1338.28,1344.37,0,0),('how',1365.08,1418.39,0,1),('cta',1463.90,1473.38,0,0)]
segs=[]
for tag,s,e,fe,sp in R:
    setth(s,e)
    s2=start_of(s); e2=fe or end_of(e)
    parts=split(s2,e2) if sp else [(s2,e2)]
    for i,(x,y) in enumerate(parts): segs.append((f'{tag}{i:02d}' if sp else tag,round(x,3),round(y,3)))
json.dump(segs,open('segs.json','w'))
tot=sum(y-x for _,x,y in segs); print(len(segs),'pieces, his total',round(tot,1),'s')
for g in segs:
    if not g[0][-2:].isdigit() or g[0].endswith('00'): print(g)
