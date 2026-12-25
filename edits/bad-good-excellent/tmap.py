import subprocess,json,os
SKIP={20}
def _d(f): return float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
_H=os.path.dirname(os.path.abspath(__file__))
_c=os.path.join(_H,'tmap3.json')
if not os.path.exists(_c):
    S1=[tuple(map(float,l.split())) for l in open(f'{_H}/segs.txt')];S2=[tuple(map(float,l.split())) for l in open(f'{_H}/segs2.txt')]
    O=[];N=[];D=[];a=b=0
    for k in range(len(S1)):
        O.append(a);N.append(b);D.append(S1[k][0]-S2[k][0]);a+=_d(f'{_H}/seg/s{k+1:02d}.mov')
        if k not in SKIP: b+=_d(f'{_H}/seg3/s{k+1:02d}.mov')
    json.dump([O,N,D],open(_c,'w'))
O,N,D=json.load(open(_c))
def M(t):
    if t is None: return None
    k=max(i for i in range(len(O)) if O[i]<=t+1e-6) if t>=0 else 0
    if k in SKIP: return round(N[k],3)
    return round(N[k]+D[k]+(t-O[k]),3)
