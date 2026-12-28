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
R=[('hook',0.89,6.83,0,0),('hard',20.42,21.86,0,0),('soft',25.77,28.53,0,1),('last',45.34,49.56,0,0),
   ('money',194.17,208.16,0,1),('nerd',266.04,275.01,0,1),('what',276.29,277.01,0,0),('salute',287.10,290.92,0,0),
   ('owners',297.76,302.62,0,0),('way',310.17,312.37,0,0),('cta',421.94,430.30,0,1),('pause',431.19,431.56,0,0)]
segs=[]
for tag,s,e,fe,sp in R:
    setth(s,e); s2=start_of(s); e2=fe or end_of(e)
    parts=split(s2,e2) if sp else [(s2,e2)]
    for i,(x,y) in enumerate(parts): segs.append((f'{tag}{i:02d}' if sp else tag,round(x,3),round(y,3)))
json.dump(segs,open('segs.json','w'))
print(len(segs),'pieces', round(sum(y-x for _,x,y in segs),1),'s')
for g in segs: print(g)
