import subprocess,json,os
SKIP={20}   # 0-based: segment 21 ("And I just record-" false start) removed
def _d(f): return float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
_H=os.path.dirname(os.path.abspath(__file__))
_c=os.path.join(_H,'tmap2.json')
if not os.path.exists(_c):
    n=len([f for f in os.listdir(os.path.join(_H,'segg')) if f.endswith('.mov')]);O=[];N=[];a=b=0
    for k in range(n):
        O.append(a);N.append(b);a+=_d(f'{_H}/seg/s{k+1:02d}.mov')
        if k not in SKIP: b+=_d(f'{_H}/segg/s{k+1:02d}.mov')
    json.dump([O,N],open(_c,'w'))
O,N=json.load(open(_c))
def M(t):
    if t is None: return None
    k=max(i for i in range(len(O)) if O[i]<=t+1e-6) if t>=0 else 0
    if k in SKIP: return round(N[k],3)
    return round(N[k]+(t-O[k]),3)
