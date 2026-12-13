import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S=[tuple(map(float,l.split())) for l in open('segs.txt') if l.strip()]
def run(k):
    a,b=S[k]; d=round(b-a,3)
    subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(a),'-i','src/src.mov','-i','glow.png','-t',str(d),'-filter_complex',
      f"[0:v]scale=1080:1920:flags=lanczos,format=rgb24,lut3d=warm.cube[g];[g][1:v]overlay=format=auto,vignette=angle=PI/4.5:mode=forward,format=yuv420p[v];[0:a]afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a]",
      '-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','medium','-threads','4','-c:a','pcm_s16le',f'seg/s{k+1}.mov'],check=True)
    return k
with ThreadPoolExecutor(3) as ex: print(list(ex.map(run,range(len(S)))))
open('list.txt','w').write(''.join(f"file 'seg/s{k+1}.mov'\n" for k in range(len(S))))
