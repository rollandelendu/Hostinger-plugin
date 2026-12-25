import subprocess,json,os
def _d(f): return float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
_H=os.path.dirname(os.path.abspath(__file__))
_c=os.path.join(_H,'tmap.json')
if not os.path.exists(_c):
    n=len(os.listdir(os.path.join(_H,'segg')));O=[];N=[];a=b=0
    for k in range(n):
        O.append(a);N.append(b);a+=_d(f'{_H}/seg/s{k+1:02d}.mov');b+=_d(f'{_H}/segg/s{k+1:02d}.mov')
    json.dump([O,N],open(_c,'w'))
O,N=json.load(open(_c))
def M(t):
    if t is None: return None
    k=max(i for i in range(len(O)) if O[i]<=t+1e-6) if t>=0 else 0
    return round(N[k]+(t-O[k]),3)
